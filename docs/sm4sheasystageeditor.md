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
                               a part animatable (dyr_ folder, one-bone skeleton, meshes on it), the game's loop;
                               (1.9) once, material / visibility keys (the model.mta: bake_mta), the start event
    events.py                  (1.9) each keyed part's clock: when it starts (an event, its preview), once
    gimmicks.py                (1.6) the lvd's gimmick sections (damage shapes, general shapes / points, enemy
                               generators read): what the game does with each, geometry and handles, the game's
                               naming, the checks, the damage floors
    project.py                 Sm4shCloneTool projects: open a clone / a vanilla stage, save, save as a new clone,
                               build; removed parts kept hidden; sm4sheasystageeditor.json
    render.py, gl.py           what to draw (batches, bones, material curves) and the moderngl renderer / camera
    ppcemu.py, stagesim.py     (1.14) the game's executable in unicorn (paired singles, null objects, the heap) and a
                               stage's own class run there against a stand-in engine: its preview track, cached
    presets.py                 (1.14) gimmick looks: a stage's ladder / spring / water / conveyor model fitted to one
    forms.py, bake.py          (1.16) a transforming stage's forms / events from its track (switched off, forced, the
                               live lvd record); the track baked into a clone's parts and its form schedule
    placing.py, thumbs.py      (1.17) placing with the mouse: the recent list, the ghost of each kind (Take parts,
                               import, gimmick looks) where a click puts it, the click; the palette's pictures (cached)
    layerview.py               (1.17) layers in plain words: the filter's choices, moving models (light set / order),
                               what a move does in game
    templates.py               (1.12) File > New from template (Miiverse rising; (1.17) Blank Stage A)
    shading.py, glgame.py,     the game view: the stage shaders' maths (from shader/texas_cross.nsh), its GPU programs,
    stagefx.py                 HDR picture and glare; the stage's always-on particle effects (locator, .ptcl, particles)
    gui/                       the window: app, mainwindow, viewport (+ overlay), panels, scenetree (1.3), keys (1.5:
                               the key editor in the Timeline tab), dialogs, theme, icons, shots, (1.9) masterpacks
                               (the Master & packs tab: Sm4shCloneTool 2.2's master scan, pack export and merge),
                               (1.16) formspanel (the Forms panel), (1.17) partspalette (the Parts palette)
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
  from above that way; settled in the game view's work: the game's own code, "The game view", with the Z angle too). `param/light2.bin` (64 bytes, one light) isn't used.
- **MTA**: colour gain, effect gain (with opacity), `NU_colorSamplerUV` (scale / move, a uniform on the UVs), texture
  patterns (keys = (texture id, start frame); the default id before the first), visibility tracks by mesh name.
- **Timeline** (`timing.elements`): lighting, each omo (its frame count), each mta (what it animates, its markers:
  texture swaps, visibility keys), `sound/sequence.bin` (little-endian 'SQB': 16-byte entries from 0x1C, sound id,
  1, a 16-bit frame; -2 = the loop frame: Battlefield's ambience at 0 / 3120 / 5040 / 5760, loop 7200), and the
  elements timed by code (when animations start, `dyr_` parts without an omo, effects, the stage's `_stdat` gimmicks).

## The game view (shading.py, glgame.py, stagefx.py, gui/gameview.py)

View > Game view (V, the `game_view` setting, on by default) draws the stage as the game does; off, the simple view
(gl.Renderer, unchanged). `glgame.GameRenderer` sits on the simple renderer's uploaded models and textures (its own
vertex buffers: every UV set; `render.Batch` now keeps its NUD material and UV sets), draws into an RGBA16F picture
(opaque, blended far to near, then the particles), adds the glare and clamps into the window's framebuffer; the
overlay is drawn over it as before. Tests: P in `tests/run_all.py` (`render_checks.py`, `render_gl_test.py`).

### The stage shaders (shader/texas_cross.nsh)

The game's model shaders: 620 records (from 0x20: u32 id, u32 program count, offsets, the record's size as its last
word), each a GX2 vertex + pixel program; **a NUD material's flags are its shader's id** (every flag of the four test
stages is a record). `tools/texas_shader_sym.py NSH ID` prints a shader as maths: decaf-emu's latte-dis output run
symbolically (sympy) clause by clause, the uniforms named from the GX2 headers (pixel blocks / variables at +0xB0,
vertex at +0xDC), vertex inputs from SQ_VTX_SEMANTIC, the pixel inputs matched to the vertex exports by semantic,
the control flow followed with the effect lights off (buffer 139's light count = 0). All 620 were run; the stage
ones (0xA..., 0xB0..., 0xE..., 430) come down to (CB2 PerDraw, CB4 MC = the material's NU_ properties, CB6 FB0 scene,
CB7 FB1 the model instance, CB9 FB3 hdrRange):

- Vertex: N = normalize(bgRotInv x (LocalToWorld3x3 n)); PARAM light 1 = lightDirColor1 x sat(dot(N, -lightDir1)),
  PARAM rest = ambientColor + lightDirColor2 x sat(N . -lightDir2) + lightDirColor3 x sat(N . -lightDir3) (lit
  shaders); fog f = min(fogParams.w, max(fogParams.z, s)), s = t^2 (3 - 2t), t = sat((|eye - world pos| - fogParams.x)
  / (fogParams.y - fogParams.x)); colour = a_Color x g_constantVolume x 2 hdrRange x (1 - f) (alpha 2 a_Color.w x
  g_constantVolume.w; without a_Color: g_constantVolume x hdrRange x (1 - f)); fog term = fogColor x g_constantVolume
  x hdrRange x f + g_constantOffset x hdrRange; UV = a_TexCoord0 x colorSamplerUV.xy, (+ zw) x xy, or (+ zw x
  uvScrollCounter) x xy.
- Pixel (0xA4011001): rgb = max(g_constantMin, diffuseColor x t0 x colour x (light 1 + rest) + fog term), a = t0.a x
  colour a. Unlit: no light factor. 0xA3C... / 0xA3E...: NU_finalColorGain x the vertex colour (rgb and a). 0xB0...:
  NU_effColorGain x the vertex colour, no diffuseColor. Layers (0xADA19101 / 0xABA15101 / 0xABA09601): t0 g1 + g2.w t1.a
  (g2 t1 - t0 g1) + g3 t2 g3.w t2.a, a = t0.a. Grass (0xE4605109): t1 + t0 g g.w t1.a, a = t1.a (UV set 2 x
  normalSamplerBUV). Reflection (0xA6101045): max(c, r + sat(c) sat(1 - r)), r = t0.a x cube(R) x reflectionGain x
  reflectionParams.x, R = reflect(-V, N) (the shadow term 1 without characters). Fighter-family 0x9...: sat(2 a_Color).
- The flags (checked over all 430 stage shaders by what each program reads): **lit** = nibble 0x0F000000 in 4-8 or
  0xD, or 0xA / 0xB with 0x4000 and neither 0x8000 nor 0x800 (429 / 430; 0xA6111067 not); **fog** = 0x10000 except
  0xB0... (429; 0xE2A01109 not); **vertex colour** = 0x1000 (429; 0xB0A01001 not); **UV** scroll 0x800, offset 0x100
  or a second colour layer (294 of the 318 with a colour sampler); 0x40 the characters' shadow (VSM sampler 15).
- hdrRange: every program writes colour x hdrRange (FB3) and the game divides the picture by it (docs/native-notes.md
  "Outline shell v7"): it cancels; the glare takes what is over 1.

Values the programs read that the editor sets without reading them from the game: g_constantVolume 1, g_constantOffset
and g_constantMin 0 (the instance's +0x2D0 / +0x2E0 / +0x2F0, written into FB1 at 0x03422EE4; the game changes them
for its effects), reflectionGain 1 (FB0), bgRotInv identity, the reflection cube's average colour (its faces aren't
decoded), uvScrollCounter = frames / 60 (the instance's +0x724 += frames x rate +0x728 x +0x74C / 60, `fmodf` by
+0x720: 0x03422F18).

### Light sets and fog colours (cross_f.rpx v288)

- A model's FB1 (0x2A0 bytes, written once a frame by 0x034237E8) takes its light set (0xC0 bytes at
  [manager + 8] + 0xC0 x (set + 1); the manager `[r3 + 0x1F30]`, 0x034139EC / 0x034139F4; MI + 0x794 set by
  0x03305EC0 / 0x03305F04): +0x00 ambientColor (FB1 +0x150), +0x10 / +0x20 / +0x30 lightDirColor1-3 (+0x160 ...),
  +0x40 / +0x50 / +0x60 lightDir1-3 (+0x190 ...), +0x70 fogColor (+0x1C0).
- light_set_param.bin's builder 0x03413008 (four lights a set, 0x20 bytes each: enabled, type, h, s, v, three angles):
  enabled 0 skipped, type 0 the ambient (the colour only), type 1 a directional light, others skipped; HSV through the
  colour class 0x0334A63C; the angles degrees -> radians (0x03339ACC: x 0.017453292), sinf 0x04ADEB48 / cosf
  0x04ADF434 (their polynomials' -1/6 and -1/2), then **(0, 0, -1) turned: (-sx sz - sy cx cz, sx cz - sy sz cx,
  -cx cy)** (paired-single words 0x03413A8C-0x03413C28 run symbolically: `lighting.angle_direction`); an extra
  rotation by [r30 + 0x38C] when it isn't 0. For z = 0 this is 1.x's "(0, 0, -1) by X then Y" (settled).
- light.bin: each 116-byte block's last 4 bytes are the set's fog colour (0x62, R, G, B): Battlefield's set 1 (110,
  182, 255) all day, the colour its materials' NU_fogColor were made with; its ring's set 4 none (its materials
  aren't fogged). light_set_param.bin's group of 17 (h, s, v) is the same per set (Smash Forge's LightSetParam reads
  it so). The materials' own NU_fogColor is read by no stage program.

### Effects (stagefx.py)

effect_locator.xmb (its names pool at header word 9, values at 10; model.xmb has 8 = 9): entries effect_name, pos,
rot, scale, joint, model, type, id. **type 1 plays by itself** (Battlefield's `PtcBattlefield_f_00_always_leaf`), type
0 is a place for the stage's code (Kongo Jungle 64's `Chara_Smoke`, Gaur Plain's `loc_L` / `loc_R`); `_always_` sets
without an entry (Gaur Plain's fireflies, Battlefield's `unique_hotaru`) are the code's too. The .ptcl is read with the
offsets of tools/ptcl.py (emission 0x444-0x458, volume 0x340-0x35C, velocities 0x45C-0x474, air 0x484, gravity
0x4A4, life 0x4B0, particle type 0x4BC, flipbook cells 0x4D7 / 0x4D8, colour 0 0x648-0x778, alpha 0x784-0x794,
scale 0x7C4-0x7EC, rotation 0x7F8-0x81C, texture slot 0 TexRes 0x40) and its textures decoded with the vendored nut
(GX2, comp_sel). Particles in closed form at any frame (emission k at start + k (interval + 1), floor((k + 1) rate) -
floor(k rate) particles, a seeded random per emission; p = p0 + v0 (1 - a^n) / (1 - a) + g / (1 - a) (n - (1 - a^n) /
(1 - a))), drawn as textured quads (types 0 / 7 / 8 facing the camera, 3 along the motion, others in the emitter's
frame; the particle's rotation Rx Rz Ry), blend 0 alpha / 1 add / 2 subtract, depth tested, not written.

### Not done / approximate

The glare's settings (render_param.bin's values aren't mapped: the over-bright part blurred at a quarter size, x 1);
normal / sphere / light / AO maps; the characters' shadow; blending factors (Smash Forge's table, sources 3 / 4 as
one); the colour-correction matrix (copy_color.nsh, identity unless an effect sets it); effects' key animations,
fields, children, colour 1, fluctuation, flipbook playback, their own pixel programs; event animations (Gaur Plain's
revival flash) loop as every MTA; `light.bin`'s five colour tracks.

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
patch packs"). The master / packs panel is in Sm4shCloneTool's window only (Phase 4: the editor shows it too; done in
1.9: "Master & packs (1.9)").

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

## Gimmicks (1.6)

Research on the game's v288 code (`cross_f.rpx`) and on every vanilla collision file (the user's "stage - unmodified"
dump: all 207 `.lvd` files, 3 MB, read member by member). Addresses are the RPX's (Cemu's); stage classes are named by
the stage factory `0x03163B3C`'s constructor for each kind (class code is attributed to the nearest constructor,
which is approximate between two classes). Manifold's `src/cross/gimmick` / `src/cross/stage` headers (read as data,
docs/manifold-notes.md) gave the vtable slot names; every address below was checked in the RPX.

### What the collision files hold

`tools/lvd.py`'s fifteen sections, over the 206 files of the current layout (`Pyrosphere25B_00.lvd` is an older one,
header `04 01`, not a stage's main file; it is kept as bytes like any file):

| section | in the game's files | what it is |
|---|---|---|
| 0-4 collisions, spawns, respawns, camera, blast | every stage | (1.0) |
| 5 enemy generators (Smash Forge's EnemyGenerator) | End_f's `End_f_enemy_03 / 04.lvd` (9 and 10) | spawn and zone shapes, ids: the Master Core battle's |
| 6-10 (two unknown, two camera-box lists) | empty everywhere | |
| 11 damage shapes | Cave (`DamagerSphere_00_Truck01Front`, linked to `dyr_truck01_set`), Luigi's Mansion (`DamageeCapsule_00_*_Pillar`), Castle Siege `XEmblem01` (`DamageeCapsule_01_Zou1/2`), End_f's Hit files (`DamageeSphere_01_WeakPoint`, `_Heart`) | type 2 sphere (centre, radius), 3 capsule (start, vector, radius); Damager = hurts, Damagee = takes hits |
| 12 item spawners | every stage | (1.0) |
| 13 general shapes | Cave (4 `GeneralRect` wind areas `_tag_AIR000n_00_WindNN`), Gamer (234 rects / circles: hiding places), Mario Maker (187), Flat Zone X (20 `GeneralPoint` fire-step places), Wrecking Crew (paths per floor), Peach's Castle 64 (conveyor points), Mushroom Kingdom U (paths), Smash Run's Allstar_f (paths), End_f's Hit files | type 1 point, 2 circle (x, y, r), 3 rectangle (left, right, bottom, top), 4 path (points) |
| 14 general points | every stage: three Final Smash points (`_tag____0000_Kirifuda{Pikmin, Ike1, Ness}`); Cave (barrel cannons, treasure boxes), Luigi's Mansion (pillar places), ... | id, type 4, x, y, z |

Names: an element's name is its kind's prefix + its tag, cut to 31 characters (`GeneralRect__tag_AIR0001_00_Win`);
the tag's id is the three letters, 5 bits each (A = 1), shifted left 14, plus its number (`AIR0001` = `0x014C8001`,
`GEN0001` = `0x072B8001`), `____` tags 0. Each element's start is its middle (a few of the game's aren't: Skyworld's
Final Smash points, End_f's camera planes; the game reads x / y, not the start). The bytes after a name's end are whatever the game's exporter left (kept as read).

### What the game reads (StageBase, the generic stage)

- `0x03147410` loads every `param/*.lvd` of the stage (`*.lvd`, the string at `0x1016BBCD`), files the elements by
  kind, and calls the class's `notify_loaded_lvd_element` / `filter_loaded_lvd_element` (vtable `+0x34C` / `+0x354`;
  StageBase's do nothing: `0x0314B9C8` `blr`, `0x0314B9CC` `li r3, 1; blr`; only Mario Maker overrides the filter,
  `0x024825F8`). The generic stage's vtable is `0x1011D27C` (StageBaseCafe, at stage `+0x111C`).
- **Final Smash points (generic)**: the lvd setup `0x0314B060` calls `0x03160E78` (`0x0314B458`) for each lvd, which
  looks up `_tag____0000_Kirifuda{Pikmin, Ike1, Ike2, Ness, Pit}` (strings `0x1016C5A4`..`0x1016C614`) with the tag
  lookup `0x03160DBC` (the element list `+0x74`, 0x10C bytes each, the tag at `+0x40`), takes those of type 4 (`+0xEC`)
  and keeps their x, y, z (`+0xF0`..`+0xF8`): Ike2 falls back to Ike1, Ness to Ike2. So the Final Smash points work on
  a new stage slot as on every stage.
- **Everything else is the stage class's**: damage shapes are looked up by name with `0x03142A48(stage, name)` (callers
  `0x02D0E610` / `0x02D0E6B0` Castle Siege, `0x02D19C44` Luigi's Mansion's pillars); general points / shapes by their
  tag or tag id in each class's own code (Peach's Castle 64's conveyor by name at `0x023F14F0`). A new stage slot runs
  StageBaseCafe, which calls none of them: the editor writes them and the game keeps them, unused.

### Damage floors (generic, partly)

A surface kind's CollisionAttribute_cafe row (`stage +0x4D8`, 0x54 bytes a kind, `0x0314273C`) has a damage type at
`+8`: 1 spikes (0x12), 2 lava (0x13), 3 frostbite (0x14), 4 hurt (0x1F) (the community sheet's column after
traction). The fighter's ground code (`0x02C38780`, the call at `0x02C3895C`) asks the stage with `0x03142764(stage,
type, &attack)`: types 1-3 call vtable `+0x35C` (with type - 1), type 4 calls `+0x364`; a 1 back means "hurt with
this attack" (0x68 bytes copied into the fighter's). StageBase's answers:

- `+0x35C` = `0x0314C218`: fills a default attack and returns **0**: spikes, lava and frostbite floors **don't hurt**
  on a stage whose class doesn't override it. Overrides: Mario Maker `0x024886B8`, Orbital Gate (Assault) `0x02C9BC8C`,
  the Great Cave Offensive `0x02CA49EC` (its attack from `stage +0x1368`), My Stage (StageEdit) `0x0264AF88`, and
  `0x024D1B24` (vtable `0x10067C20`).
- `+0x364` = `0x0314C330`: fills a default attack (25.0 at `+0x1C`, 1.0 at `+0x20`, angle 361 at `+0x24`, 100 at
  `+0x28`, 50 at `+0x30`, the rest of the attack data's defaults) and returns **1**: **Hurt floors hurt on every
  stage**, a new slot included (the Great Cave Offensive and `0x024D1B8C` override it). What those fields are in a
  match (the damage especially) is the attack data's layout as read elsewhere (docs/native-notes.md): not seen in game.

### Gimmick objects (stage code only)

Made by stage classes' own code, with their places in that code; none reads an lvd section:

- **GimmickControllerBase** `0x03133A8C(w, kind, flags, groups)` (0x34 bytes; docs/minecraft-world.md v18), 95
  constructions in stage code.
- **Ladders**: GconEventLadder (`0x02A878D4`, 0xD8 bytes, owns a GconArea): `0x0256FD58` (75m, XDonkey: the
  `StgXDonkeyLadderNN` names), `0x02558CD4` (Wrecking Crew's), `0x02C91788` (Angeland: `stc_Ladder_set`). Manifold's
  StageXMadein shows the calls: ctor (model folder), `set_gimmick_data` `0x02A87E0C` (width, height), place
  `0x02A87C2C`, activate `0x03133DAC`, `0x03133E4C(w, 0)`.
- **Springs**: GconEventSpring (`0x0312B814`, 0xF8 bytes, owns a GconArea): `0x02CE86F4` (Windy Hill), `0x02CBBEE0`
  (PAC-LAND), `0x0244E0B8` (Flat Zone X), `0x02C90AC8` (Angeland: `dys_Spring_set`), `0x02563254`, `0x02CD0EC4`; set
  up with `0x0312BB48` (data: rate, width, height) and `0x0312BACC(w, &pos, rate)`.
- **Areas** (water, wind and the like): GconArea (`0x031280C0`, 0xA0 bytes, kind 0xA, flags 0x80, vtable
  `0x10167AEC`; 23 callers): Delfino Plaza `0x02D06E80` (one area at `stage +0x1208`, its data by `0x0312893C`, turned
  on / off as the platform travels), Wuhu Island `0x02CEB1C0` (data through vtable `+0x94` = `0x03128998`), Kalos
  (two), Orbital Gate (two), Wrecking Crew (two), the ladder and the spring. The data goes into the gimmick object's
  module (`0x03136BEC` / `0x03136CFC`: shape groups 0x12 / 0x1B / 0x15); which data makes a fighter swim was not
  found. The water surface kind 0x0A (Delfino's `XDolpic_06 / 10`, Wuhu's `_09`, Kalos) is a splash sound / effect only
  (its attribute row: no damage type).
- **Damage shapes** in a stage's code: Luigi's Mansion's pillars (GconXMansionPillar, ctor `0x02D17220`, set up at
  `0x02D19788` with `0x03142A48` and `0x03134014`), the Great Cave Offensive's trucks, Castle Siege's statues.
- **Enemies**: the only lvd enemy generators are the Master Core battle's (End_f), read by that class; the stages'
  own enemies (PAC-LAND's ghosts, Wrecking Crew's, Find Mii's...) are stage code.

### Every stage's own hazards (survey)

Each vanilla stage class's code, by its calls to the game's generic gimmick functions (call sites attributed to the
nearest stage constructor: approximate where two classes' code meets, e.g. Wrecking Crew's ladder lands under
"WiiFit/O"): `area` GconArea `0x031280C0`, `ladder` `0x02A878D4`, `spring` `0x0312B814`, `gimmick` a gimmick
controller `0x03133A8C`, `attack` its attack data `0x031343CC` (a hazard that hits), `dmgshape` `0x03142A48`,
`link` a link by name `0x03142954`, `linkmove` moving a link's collision `0x0315EF88`, `linkonoff` turning it off / on
`0x0315EDD8` (falling / breaking platforms), `newground` collision made at run time `0x02D49F2C`, `obj60` a 0x60-byte
stage object `0x0313CDD4` (Peach's Castle 64's conveyors are built with it, `0x023F1264`), `model` a model by name
`0x03141D2C`, `jointfollow` `0x0312CD5C`:

```
64Jungle           model 2
64Jungle/O         model 4
?                  model 4
Allstar_f          area 1, model 7
Angeland           gimmick 1, ladder 1, link 8, linkonoff 2, model 9, spring 1
Assault            area 2, linkmove 1, linkonoff 3, model 6
Assault/O          model 1
BattleFieldL_f     area 1, attack 3, gimmick 3, linkmove 3, linkonoff 4, model 7, obj60 2
Battlefieldk_f     model 1, newground 3
Bomb_f             attack 3, model 7, newground 5
Cave               attack 1, gimmick 1, linkmove 1, linkonoff 4, model 4
Colloseum_f        area 1, attack 3, gimmick 2, model 4
DKReturns          gimmick 1, linkmove 1, linkonoff 5, model 19, obj60 1
DxOnett            link 1, model 1
DxShrine           gimmick 1, model 1, newground 1
DxYorster          area 2, attack 2, gimmick 4, linkmove 3, linkonoff 12, model 27
End_f              model 2, newground 3
Gamer              attack 3, gimmick 1, linkonoff 1, model 9
Gw3                attack 6, gimmick 2, linkmove 4, linkonoff 16, model 2, spring 1
Homerun_f          gimmick 1, model 17
Hyrule64_f         area 1, gimmick 1, model 5
Kalos              area 2, attack 15, gimmick 2, link 12, linkmove 3, linkonoff 26, model 13, obj60 1
MarioKart          attack 3, gimmick 1, link 1, linkmove 1, linkonoff 2, model 10, newground 1
MarioMaker_f       area 1, attack 3, gimmick 10, model 12, newground 6
MarioMaker_f/O     model 3
MarioU             model 1
MarioU/O           model 1
Metroid            attack 4, gimmick 2, linkonoff 3, model 4
Midgar_f           attack 1, gimmick 4, linkonoff 1, model 4
Miiverse           jointfollow 1
Pacland            attack 2, gimmick 1, linkmove 8, linkonoff 9, model 1, newground 6, spring 1
PeachCastle64_f    area 1, attack 1, gimmick 4, link 2, linkmove 1, model 7, obj60 2
PikminU            area 1, attack 2, gimmick 3, linkonoff 15, model 11
Pilotwings         model 3
Pilotwings/O       model 1
Playable_roll_f    area 2, model 10, newground 1
PunchOut2          area 1, model 3, spring 1
Rush_f             attack 2, newground 1
Skyward            link 1, linkmove 8, linkonoff 6, model 10
StageEdit          area 1, attack 1, gimmick 1, link 2, linkonoff 1, model 1, newground 2
StreetFighter_f    gimmick 2, linkmove 1, linkonoff 3, model 21, obj60 2
StreetFighter_f/O  model 2
Village2           linkonoff 2, model 3
Village2/O         model 6
WiiFit             linkonoff 2, model 2, newground 1
WiiFit/O           attack 7, gimmick 5, ladder 1, model 10, newground 2
Wily               model 24
Windyhill          attack 6, link 1, linkmove 1, model 4, spring 1
Wrecking           area 2, attack 2, link 1, linkonoff 1, model 6
Wufu               area 1, link 18, linkmove 3, model 42, newground 1
Wufu/O             model 2
XDolpic            area 1, linkmove 3, linkonoff 2, model 20
XDonkey            attack 10, gimmick 8, ladder 1, linkmove 1, linkonoff 2, model 4, newground 1
XEmblem            dmgshape 2, gimmick 2, linkonoff 2, model 7, newground 3
XFzero             model 17, newground 2
XFzero/O           model 2
XHalberd           gimmick 2, linkmove 6, linkonoff 20, model 12, obj60 4
XHalberd/O         model 1
XKart/O            gimmick 1, linkmove 1, linkonoff 5, model 1
XMansion           area 1, attack 1, dmgshape 2, gimmick 9, link 1, linkmove 2, linkonoff 8, model 11, newground 2, obj60 3
XNorfair           attack 2, gimmick 6, link 2, linkmove 1, model 13
XOldin             attack 3, gimmick 5, linkonoff 14, model 5
XPalutena          model 5
XPirates_f         attack 1, gimmick 4, linkmove 1
XPirates_f/O       gimmick 2, model 6
XStadium           gimmick 2, model 25
XStarfox           area 1, link 1, model 12, obj60 2
XStarfox/O         model 2
XVillage           gimmick 1, link 1, linkmove 1, linkonoff 1, model 18
XVillage/O         model 4
XenoBlade          link 1, linkmove 2, linkonoff 1, model 15, obj60 1, spring 1
XenoBlade/O        model 1
YoshiU             link 3, linkmove 1, linkonoff 2, model 9
YoshiU/O           link 1, model 5
```

What a custom stage could reuse, and why none is in 1.6:

| hazard | stage(s) | driven by | why not in 1.6 |
|---|---|---|---|
| conveyor (treadmill) | Peach's Castle 64 (`_tag____0000_conveyer_l / _r` points, read at `0x023F14B4` / `0x023F14F0`, built by `0x023F1264` with `0x0313CDD4`, `0x0313D40C`, `0x0313DAC0`), Mario Maker (its block kinds `Conveyor` / `ConveyorGrip`, `0x0247F708`) | each stage's class | how the belt moves riders (the ground's speed) not traced yet |
| barrel cannon | Kongo Jungle 64 (`dyr_Barrel_in_set`, its class `0x023EEF1C`), the Great Cave Offensive (barrel cannon points `_tag_BLC000n`), Jungle Hijinxs | each stage's class | the capture / launch (a gimmick event on the fighter) not traced; a copied barrel part moves (1.4) but doesn't launch |
| moving platforms | many | the part's animation + its bound collision | **done** (1.4 / 1.5: copy one, or key your own) |
| falling / breaking platforms | Pyrosphere (`dyr_Ring_ashibaN_set_break`), Wrecking Crew, Gaur Plain, Halberd, Kalos | `linkonoff` (and `attack` for what breaks them) in the class | needs code per hazard (a timer or a life, then the link off): an executable part |
| wind | the Great Cave Offensive (its `GeneralRect` AIR areas), Hyrule Castle 64's tornado | GconArea + class code | the area's push not traced |
| Pyrosphere's Ridley / Metroid, Halberd's cannon / laser, Norfair's lava waves | Metroid, XHalberd, XNorfair | `gimmick` + `attack` + animated parts in the class | whole hazards of their own (their state machines in their classes) |
| springs, ladders, water, spikes / lava / frostbite floors | above | above | 1.7 plan below |

No hazard of another stage runs on a new stage slot from its files alone (the generic stage calls none of the
functions above), so each needs a Sm4shCloneTool executable part; 1.6 ships none (no word diff), and copying a
hazard's parts (Take parts from another stage) brings its models, animations and bound collision but not its code.

### What 1.6 does with it

`gimmicks.py`: the sections as scene kinds `dmg` / `shape` / `gpt` (ids `dmg:<k>` ...; `scene.GIMMICK_KINDS`), their
In game status (`live` for the Final Smash points, `code` for the rest), labels, geometry (outline, middle, handles:
middle / corners / capsule end / radius / path points), moves (`move`, `drag`, `transform` for a parent's move),
Properties fields (`fields`, `set_field`), the game's naming (`new_rect`, `new_circle`, `new_path`, `new_point`,
`final_smash_point`, `new_damage`, `tag_id`), the checks, and `LVD`: vendor/lvd.py's reader with the enemy generators
read (`EnemyGenerator`, Smash Forge's layout, the marker bytes kept), so End_f's enemy files read whole (the
vendored module is unchanged: the clone tool's core is 2.5.0 as before). `StageDoc` reads the main collision file
with it. `Editor.add_gimmick / set_gimmick / move_gimmick / delete_gimmick / add_final_smash_points`; `Editor.edit`
now drops a selection the edit deleted. The viewport draws them (live: solid in the `live` colour; stage code: dashed
in the `gimmick` colour; handles on the selected one), picks a handle or the inside of a closed shape, drags as one
undo step; View > Show > Gimmicks (setting `show.gimmicks`). Surface kinds 0x12-0x14 are named "(damage: stage code
only)", 0x1F "(damage floor, works in a new stage)".

**Tests** (`tests/gimmick_checks.py`, `tests/gimmicks_gui_test.py`, section O): every collision file under VSTAGES
(the three stage folders and `VSTAGES/lvd_only/`, the game's 207 .lvd files) read whole and written back byte for
byte (the older Pyrosphere file skipped and named); the constructors rebuild the game's rectangles, circles, paths and
Final Smash points byte for byte (872 of 872 compared, the leftover name bytes aside); editing on Battlefield's folder
with the Great Cave Offensive's collision file (every kind added, corner / end / radius drags, typed values, renamed,
under a part, deleted, undo of all steps to the byte, redo, saved and read back); the checks; with the executable,
the code words the statements rest on (the vtable slots, the two default answers, the dispatch, the fighter's call,
the Final Smash tags and the setup's call); and the window (the Scene panel's status, drawn and hidden, a click inside
an area, middle / corner / radius drags, typed width, Add gimmick, Del, undo / redo to the byte).

### Not done (1.7 plan)

(1.7 did items 1-3 (water as Delfino Plaza's water area, whose data was found: `0x0312893C`): see "Gimmicks in game
(1.7)" below; item 4 and the other stages' hazards are traced there as far as they were.)

No executable change in 1.6 (Sm4shCloneTool stays 2.5.0). What a stage-code gimmick would need on a new stage slot,
as a Sm4shCloneTool part on the generic stage's post-setup / update (the way 2.5's stage motion hooks its update,
kind-checked to the tool's clones):

1. **Ladders and springs**: for each general rectangle the editor tags as one (e.g. `_tag_LDR` / `_tag_SPR`), make the
   game's own GconEventLadder / GconEventSpring with its place and size (the calls above; the model folder named in the
   tag). Their constructors, data setters and activation are known; to do: run them in unicorn on the game's code
   (the allocator and the battle object manager they need), then in game.
2. **Spikes / lava / frostbite floors**: answer vtable `+0x35C` for the tool's clones with an attack (the Great Cave
   Offensive's override copying 0x78 bytes from its params is the model): a small patch of the generic stage's slot
   (`0x0314C218` is StageBase's: it would get a kind check). The attack's fields (damage, angle, knockback, element)
   would come from the editor (per surface kind).
3. **Water**: find which GconArea data makes fighters swim (run Delfino's `0x02D06E58` and a fighter's swim check in
   unicorn), then a GconArea per water rectangle the editor tags.
4. **Damage shapes**: a Damager shape needs an attack each frame (`as_set_attack_data` `0x031343CC` on a gimmick
   controller), a Damagee one a life and what happens at 0 (docs/minecraft-world.md v18's blocks are the model).

## Gimmicks in game (1.7, on Sm4shCloneTool 2.6)

1.7 makes the stage file's **ladders, springs and water** and the **spikes / lava / frostbite floors' attack** work on
the stage clones, through Sm4shCloneTool 2.6's stage gimmicks (`tools/sm4shclonetool/sm4shclonetool/stage_gimmicks.py`,
docs/sm4shclonetool.md "2.6: stage gimmicks"): the game's own objects and calls, made the way the vanilla stages make
them, from elements the editor tags. All of it read in the game's code (v288) and run on it in unicorn.

### What the game does (the trace)

- **The lvd files stay loaded** with the stage: stage `+0x1D4` / `+0x1D8` a vector of 0x9C-byte records,
  `0x0314C5B8(stage)` their count, `0x0314C5F0(stage, i)` the i-th record's holder (via `0x03156660`), holder `+8` the
  parsed document. A document's general shapes: count `+0x6C`, array `+0x70`; general points: count `+0x74`, array
  `+0x78` (`0x0315E060` / `0x0315E088` index them, the Final Smash lookup `0x03160DBC` walks `+0x74`); 0x10C bytes an
  element: its name at `+0x08` (0x38), its subname (the tag, `_tag_LDR0001...`) at `+0x40` (what the game's lookups
  compare: `0x03160DBC`, Peach's Castle 64's `0x023F0E90`), start `+0x80`, joint `+0xA0`, bone `+0xA4`, a point's /
  shape's type `+0xEC`, its values `+0xF0` (a rectangle's left, right, bottom, top; a point's x, y, z): the file's
  head (0xE8 bytes in memory: a spawn is 0xF0, its x / y at `+0xE8`, read so at `0x0314B190`) then the section's own
  fields (a general point: id `+0xE8`, type, x, y, z, 16 bytes = 0x10C).
- **Damage floors** (1.6's trace, finished): `0x03142764(stage, type, &attack)` from the fighter's ground code
  (`0x02C3895C`) dispatches types 1-3 to the class's vtable `+0x35C` (`0x0314279C lwz r0, 0x35C(r12)`), type 4 to
  `+0x364`. StageBase's `+0x35C` (`0x0314C218`) fills the generic attack (damage 25.0 `+0x1C`, angle 361 `+0x24`, growth
  100 `+0x28`, set 0 `+0x2C`, base 50 `+0x30`, effect 0 `+0x47`, the rest the attack data's defaults) and answers 0;
  `+0x364` (`0x0314C330`) fills the same with effect 0x10 and answers 1. The fighter copies 0x68 bytes from `+4` into
  its attack data (`0x02C38968` - `0x02C38988`), so the fields are the hitbox's: damage `+0x18`, angle `+0x20`, growth
  `+0x24`, set `+0x28`, base `+0x2C`, effect `+0x43` (docs/native-notes.md). The stages whose floors hurt override
  `+0x35C` with that fill and their own values (My Stage `0x0264AF88` from `stage +0x1148`, Mario Maker `0x024886B8`
  from its params `stage +0x1238..`). **Hurt (type 4) on a new stage slot: answer 1, damage 25.0, angle 361, growth
  100, base 50** (run in unicorn: 1.6's note confirmed).
- **Gimmick objects**: a GimmickControllerBase (`0x03133A8C(w, kind, flags, groups)`: links itself into the global
  gimmick list `0x10492E54` / `0x10497820`, makes its battle object with `0x02BF1E6C([0x102F6C30], 3, kind, -1)` (the
  battle object manager, category 3 = gimmick, `0x02BF4488`) and its modules with `0x0312E850`); the game owns it from
  then on (no stage deletes its ladder / spring; they go with the stage, `0x03141020` -> `0x03134BCC`). Its gimmick
  module (accessor `+0xE4`, its vtable `+0x16C`) holds areas: 32 bytes each from `+0x2C` (a header byte 0, the group,
  0x12; x, y, width, height: the centre and the full size, relative to the gimmick's place `+0x38`), and per kind its
  parameters: water `+0x1A0` (`0x03136BEC`, group 0x1B; read by `0x03137064`, which the fighter's swim code `0x027F7388`
  / `0x02BFC5DC` / `0x02D3C3C4` reads), event `+0x1B0` (`0x03136CFC`, group 0x15; read by `0x0313709C`: the ladder
  `0x02A87BF4`, the spring `0x0312BA94`, the fighter's event code `0x02E6E4F8` via `0x02BEFDF0`, its kind short at
  `+0x1B4`: 0x10 ladder, 0xE spring), and a third kind `+0x180` (`0x03136F24`, group 0x1A; `0x03137008`, the fighter's
  `0x02C66254` -> `0x020014A4`).
- **GconArea** (`0x031280C0(0, model name or 0, flag)`, 0xA0 bytes, kind 0xA, flags 0x80, vtable `0x10167AEC`): a
  gimmick with an area; no name = no model (`0x0312837C`). Its data: vtable `+0x94` = `0x03128998` (event area:
  `0x03136CFC`), `0x0312893C` (water: `0x03136BEC`); `+0x8C` = `0x03128808` applies its place to the module.
- **Ladders**: GconEventLadder `0x02A878D4(0, model name or 0, 0)` (0xD8 bytes, vtable `0x100CEEE4`); its data
  (vtable `+0x94` = `0x02A87E0C`) takes the area {x 0, y 0, width, height, 0, 0 (short), 0, 0, 0x50000000, -1, 0, 0,
  0x50000000} (Angeland `0x02C917A0`, 75m `0x0256FD68`) and makes it event 0x10, centred `height / 2` above the place,
  then `0x03128AAC(ladder, 0x16, 0)`; place `0x02A87C2C(ladder, &pos, 0, 0)`: with no model its bottom (`+0xAC`) is
  the place, its top (`+0xA0`) the place + height (with a model, its joints `under_O_OBJ_O_HIR` / `upper_O_OBJ_O_HIR`,
  `0x02A87A18`); then `0x03133DAC` (activate) and `0x03133E4C(ladder, 0)` (start: activates and tells the manager,
  `0x02BF223C`).
- **Springs**: GconEventSpring `0x0312B814(0, 0, 0, 0, 0)` (0xF8 bytes, vtable `0x101680A4`; Windy Hill `0x02CE86E4`
  and Flat Zone X `0x0244E0B8` make theirs so, no model); data (`0x0312BB48`, r5 1: the size given; 13 x 7 when both
  are 0) the same area, event 0xE; place `0x0312BACC(spring, &pos, f1, 0)` (pos at `+0x38`; f1 at `+0xB4`, a model
  frame threshold: Flat Zone X's 0.0); **power** `+0xAC` (2.0 from its constructor; Flat Zone X 3.5, Windy Hill its
  param `stage +0x1280`), sent with `+0xB0` to whoever is in it (`0x0312BC98`, battle object message 0x1B, `0x03134F60`);
  `0x03133E4C(spring, 0)` (both those stages then switch theirs off with `0x03133DFC` until it shows).
- **Water**: Delfino Plaza's (`0x02D06E54`): GconArea, `0x0312893C(area, {x 0, y -25, width 500, height 50, short 1,
  0.0, 0.0, byte 1}, 0)` (the centre and size, then "water on" 1, two speeds, a flag 1), vtable `+0x8C`,
  `0x03133E4C(area, 0)` (then `0x03133DFC` until its platform reaches the water; its update `0x02D0A58C` sends new data
  with the platform's speed). 0x02560xxx sends short 0 (off) the same way.
- **When**: the generic setup (`0x02D1C65C`, vtable `+0x1C`, which every stage class calls first: Angeland
  `0x02C92238`, then its gimmicks `0x02C922C4` - `0x02C92310`) ends at `0x02D1CF64` (`lmw r26, 0x240(r1)`, every
  path's; r30 the stage all along).

### What Sm4shCloneTool 2.6 does with it

Two branch hooks, for the tool's stage kinds only (vanilla stages run the game's words as before):

- `0x0314279C` -> the floor answer: on a stage clone with a general point `_tag_DMG000k` (k = 1 spikes, 2 lava, 3
  frostbite; x damage, y angle, z growth) and optionally `_tag_DMK000k` (x base, y set knockback, z effect), the attack
  is StageBase's own fill (`0x0314C218`) with those values and the answer 1 (back to `0x031427C0`); without the point,
  the class's answer as before (the displaced word, back to `0x031427A0`).
- `0x02D1CF64` -> the setup's end: every general rectangle of the stage's lvd files tagged `_tag_LDR` (a ladder: its
  bottom centre the place, its width / height), `_tag_SPR` (a spring: its centre, its size; the general point with the
  same 12-character tag sets the power, x) or `_tag_WTR` (water: the rectangle) is made with the calls above, then the
  displaced word.

The editor (1.7): Stage > Add gimmick > Ladder / Spring / Water (tagged rectangles, next free number; drawn with rungs
/ a coil / waves; status **live (works in game)** on the stage clones), a spring's **Power** in Properties (its
point; the game's own 2.0 without one), Stage > **Damage floors** (a type's attack: damage, angle, growth, base, set
knockback, effect; off = no attack), deleting a spring deletes its power point, the settings points aren't drawn or
picked; the checks (a spikes / lava / frostbite line without an attack: warning; with one: info; an attack no line
uses; a power point no spring has; hazards sharing a tag). `gimmicks.py`: `HAZARDS`, `hazard`, `settings_point`,
`new_hazard`, `spring_power` / `set_spring_power`, `floor_settings` / `set_floor_settings`, `FLOOR_*`, `EFFECTS`;
`Editor.damage_floor` / `set_damage_floor`.

**Tests**: Sm4shCloneTool's `tests/stage_gimmicks_test.py` (27 checks, on the patched executable and on every
relocated image `patchset_test.py` makes: the plugin through FunctionPatcher, a console's loader, Cemu): the floor
answers through `0x03142764` (the settings' values, every other byte StageBase's fill; lava with only a damage; no
settings / vanilla kinds / kinds past the tool's as the unpatched game; the hurt floor's 25 / 361 / 100 / 50; settings
in a second lvd file), the setup from its hook with the epilogue's frame (the ladder, two springs and the water made
by the game's classes with the data the vanilla stages give, placed, started, their areas read back with the game's
own getters as the fighter reads them; nothing for other tags, points / circles so tagged, vanilla kinds; the result
and r26-r31 kept). Only the battle object world under the gimmicks is stood in for (the battle object maker
`0x02BF1E6C`, its module set-up `0x0312E850`, the manager's registrations `0x02BF21FC`, `0x02BF223C`, `0x02BFDD4C`,
`0x02BFEA2C`; a gimmick module of 0x400 bytes whose virtuals return 0). The editor's P checks (`tests/hazard_checks.py`,
`gimmicks_gui_test.py`): the editor's side, and the project's build (EditedField with a ladder, a spring of power 3.5,
water, spikes and lava attacks, a spikes line) in that machine: the floors answer with the editor's values and the
setup makes the three where the editor draws them.

### Not done, and why

(1.8 / Sm4shCloneTool 2.7 did conveyors, barrel cannons, breaking / falling platforms, damage shapes and wind: see
"Gimmicks, part 3 (1.8)" below; the rows are kept as 1.7 left them.)

| hazard | what the game does (traced) | why not in 2.6 |
|---|---|---|
| **conveyors** (Mario Maker's treadmills) | Mario Maker reads its lvd rectangles named `Conveyor` / `ConveyorGrip` (strings `0x100643C0` / `0x100643CC`, `0x0247F6F8` - `0x0247F7F0`, a list by `0x02492958`) and makes an object of its own class for each (`0x0247D374`, 0x34 bytes, at `0x0247FBE8`) | how that object moves a fighter wasn't traced, and no generic conveyor was found: no ground attribute, gimmick area kind or common function for it (the gimmick module's third area kind, `0x03136F24`, is used by Peach's Castle 64's rotating triangles `0x023F106C` (kind 4) and a Mario Maker part `0x0248A630`; the fighter reacts to its kinds 2 / 3, `0x02C66348`, not traced further). Peach's Castle 64's `_tag____0000_conveyer_l / _r` points are its **triangle** platforms (`dyr_triangle_l_set` / `_r_set`, `0x023F1264`), not a belt |
| **barrel cannons** (Kongo Jungle 64's) | the capture is a GconArea event area like the ladder's (`0x023EE9C4`: `0x03128998` with event kind `barrel +0xB4`, from its params, `0x03128808`) | the launch (when, the angle, letting the fighter go) is Kongo Jungle 64's own per-frame code (its class around `0x023E9000` - `0x023EFD3A`), not traced: a barrel made from the area alone would hold a fighter and never fire |
| **breaking / falling platforms** | a link's grounds off / on `0x0315EDD8(0x03142954(stage, name), 1 / 0)` (Minecraft World v18c; its off value run in unicorn), moving a link `0x0315EF88` / `0x0315F0A0` | needs state per platform each frame (a timer, a life): a per-frame part of its own with data; planned (the calls are known) |
| **damage shapes that take hits** | a gimmick `0x03133A8C(0, 0, 2, 1)`, its shapes `0x03134014(w, 0, 0x03142A48(stage, subname))`, each frame the damage taken `0x0313408C`, at 0 `0x03133DFC` and the link off (Minecraft World v18: the blocks took hits and lost their lives in game) | per-frame state (the life); with breaking platforms |
| **damage shapes that hurt** | a gimmick with flags 4 (the game's attacking gimmicks: `0x02406054`, `0x0241D580`...), `as_set_attack_data 0x031343CC(w, 0, &attack)` (AttackModule `+0xEC`, `set_attack`), its shapes `0x03134328(w, list, 0, 0)` (StageBase's own `0x0314C454`), `0x03133E4C` | not run in unicorn yet (the attack module is the battle object's, which the test machine stands in for), so not shipped |
| **wind** (the Great Cave Offensive's `_tag_AIR` rectangles) | the Great Cave Offensive's class makes no GconArea (survey: no `area` call): its wind is its own per-frame code; Hyrule Castle 64's tornado is a gimmick with an area | not traced |
| **enemies** | the only lvd enemy generators are the Master Core battle's (`End_f_enemy_03 / 04.lvd`), read by that stage's own code; the stages' own enemies (PAC-LAND's ghosts, Wrecking Crew's...) are each stage's code | not feasible in 2.6: making the Master Core battle's enemies elsewhere needs that stage's generator code and the enemies' own set-up, which weren't looked into |

### Not confirmed in game

Run on the game's code in unicorn (the hooks, the lvd walk, the floor fills, the ladder / spring / area classes, the
gimmick module's area code and getters), not in a match. Not confirmed: that a fighter climbs the ladder, bounces off
the spring (and how high power 3.5 is), swims in the water and is hurt by the floors as set (the fighter's side of each
is the game's generic code, which the vanilla stages use); the effect field's meaning (`+0x43`, the hitbox's effect by
docs/native-notes.md; the generic hurt floor's 0x10 there is the community sheet's "Death", so effect values are
unconfirmed); the in-memory element offsets between `+0x40` and `+0xEC` other than those the game's own code reads
(only `+0x40`, `+0xEC`, `+0xF0` are used); the battle object world the test stood in for (`0x02BF1E6C`, `0x0312E850`,
the registrations); Omega forms; several lvd files.

## Gimmicks, part 3 (1.8, on Sm4shCloneTool 2.7)

1.8 makes **conveyors, wind, barrel cannons, damage shapes that hurt / take hits and breaking / falling platforms** work
on the stage clones, through Sm4shCloneTool 2.7 (`tools/sm4shclonetool/sm4shclonetool/stage_gimmicks.py`, its code
`stage_hazards_asm.py`; docs/sm4shclonetool.md "2.7: stage hazards"). Every mechanic is the game's own code (v288),
traced below and run on it in unicorn (`tests/stage_hazards_test.py`).

### Conveyors and wind: the gimmick module's third area kind

- The setter `0x03136F24(module, &data, idx)` (GconArea's `0x03128A50(area, &data, idx)` reaches it through vtable
  `+0x16C` of the module accessor) writes an area of **group 0x1A** at module `+0x2C + 32 idx` (centre = data `+0 / +4`
  plus `+0x14 / +0x18`, size `+8 / +0xC`) and its parameters at module `+0x180`: kind (short, data `+0x10`), speed
  (`+0x184` = data `+0x20`), angle (`+0x188`: **180.0 when the byte data `+0x24` is 0, else 0.0**, floats `0x10169124` /
  `0x1016911C`), `+0x18C` / `+0x190` 0.0. The getter `0x03137008` copies them out (kind, speed, angle, ...).
- **Who reads it**: `0x020014A4(area manager [0x10341658], contact, &out)`: for a contact whose battle object id has
  category 3 (a gimmick: top nibble of the id), the object's module accessor (`0x02BF3D8C` / `0x02BF2108`,
  `0x02BEF61C`, `0x02BEF5DC` -> `+0x98`, vtable `+0x16C`) -> `0x03137008`. Its callers: the area-contact processor
  `0x02BFC1C8` (vtable slot of `0x10102268`, made by `0x02BFC158`; **the fighter's** at fighter `+0x6AC4`,
  `0x02E52E80`; items' and weapons' at `0x031A4828`...), an item class `0x02ACAEF8` (group 0x1A, kinetic energies
  0xE / 0xF), and the fighter's `0x02C66254` (kinds 2-3 only: its wind effects, `0x02C66EE0` -> `0x02C663E4`, and
  `0x02D3C314`).
- **The push** (`0x02BFC1C8`): for each contact of the object's own area kinds 0x19 / 0x1A / 0x1C (a fighter has two
  areas of kind 0x19: its area template `0x10353984`, areas 9 / 10) with a third-kind area of speed > 0 and kind != 3:
  vector = speed x (cos a, sin a) (a in degrees x `0x1010225C`, wrapped to (-pi, pi]; `0x04ADF434` / `0x04ADEB48`),
  then the object's **KineticModule (accessor `+0x34`) vtable `+0x104`(energy 2, &vector)** for kinds 0x19 / 0x1C,
  (energy 0, &vector) and a flag for 0x1A.
- **The game's conveyors are kind 4**: Mario Maker's (`Conveyor` rectangles `0x0247F6F8` -> object `0x0247D374` ->
  `0x0248AA1C` -> `0x0248A630`: a GimmickControllerBase of 0x64 bytes, kind 0xA flags 0x80, its data at `+0x34`
  {0, 0, width, height, short 4, centre x / y, 0, speed = its param `[stage +0x12C]`, byte direction (50 % random,
  `0x0248A7F8`)}, `0x03136F24`, start `0x03133E4C`; its object only animates the belt model, `0x0248C2C0` -
  `0x0248C318`: the push is the generic reader's); Peach's Castle 64's (`0x023F1100` - `0x023F11C4`: kind 4, speed
  `0x10058CB4` = **0.5**), a Mario Maker course part (`0x0246C4C4`: GconArea + `0x03128A50`, kind 4, speed
  `[stage +0x1280]`) and `0x025BF9BC` -> `0x025C5CB0` (kind 4). **Kind 2** is a directional push the fighter also takes
  as wind (`0x02C66254`: kinds 2 / 3), kind 3 a radial one (`0x02C663E4`: distance to the area's centre); no stage sets
  them through the setter (weapons' and items' wind boxes come through the area manager's own list, `0x0200153C`).
- **2.7**: `_tag_CNV` rectangle -> GconArea `0x031280C0(0, 0, 0)`, `0x03128A50` {0, 0, its width / height, kind 4, its
  centre, 0, |speed|, byte speed >= 0}, its place (vtable `+0x8C`), `0x03133E4C`; `_tag_WND` the same with kind 2, then
  the angle written at module `+0x188` (the setter only gives 0 / 180; the reader takes any). Settings point x (conveyor:
  the speed, negative = left; default 0.5), y (wind: the angle).

### Barrel cannons: Kongo Jungle 64's own class

- Kongo Jungle 64 (stage class `0x023EEF1C`, 0x12B0 bytes; setup `0x023F01BC`): `0x023ED76C(0, &{"dyr_Barrel_in_set",
  "dyr_Barrel_set", "dyr_Barrel_move_set"} (0x102FB040), [stage +0xFF0] (its sound object))` -> stage `+0x1288`;
  `0x023EE9C4(barrel, &data)`; `0x03133E4C(barrel, 0)`.
- The class: a **GconArea** (`0x031280C0` with the model `dyr_Barrel_set` -> `+0x68`), 0x228 bytes, class vtable
  `0x100586DC` (overrides `+0x14` update `0x023EE6AC`, `+0x9C` messages `0x023EE720`), models `+0x1FC` (`_in_set`),
  `+0x1F8` (`_move_set`) by name (`0x03141D2C` on `[[0x102F7020]]`, the current stage), the sound object `+0x200`.
- **Its data** (`0x023EE9C4` copies 0x5C bytes to `+0xA0`, then the event area: `0x03128998` {x, y, width `+0xB8`,
  height `+0xBC`, event kind `+0xB4`...}, `0x03128808`): `+0xA0..+0xAC` 5.0, 0.075, 0.025, 0.25 (the stdat's last four),
  `+0xB0` frames after a launch (0), `+0xB4` **event 0xA** (the fighter's barrel event, as the ladder's 0x10 and the
  spring's 0xE), `+0xB8 / +0xBC` its capture area (15 x 15), `+0xCC` **auto-fire frames** (Kongo Jungle 64: random
  between its params `+0x1188` / `+0x118C` = 239 / 240: `0x023F0394` - `0x023F03E4`), `+0xDC` **damage** 4.0, `+0xE0`
  **angle** 80, `+0xE4` **growth** 100, `+0xE8` **set knockback** 0, `+0xEC` **base knockback** 100, `+0xF0..+0xF8` 0,
  1.5, 1.0 (its stdat `64Jungle_stdat.bin` values 41-48 at stage `+0x1140 + 4 i`; the barrel's own defaults in its
  constructor `0x023ED7F4..`).
- **Holding** (messages, `0x023EE720`; message `+8` the barrel's battle object id, `+0xC` the type): 0xE (the fighter
  asks) -> `+0x8C` 1 when empty (`+0x100` 0) and its model shown; **2** (the fighter entered) -> `+0x110` the fighter's
  id, `+0x10C` its slot (`[0x102F7024]`), `+0x100` = 1, `+0x108` = `+0xCC` (the auto-fire countdown), the model's
  animation (`0x0315871C`, `0x031593FC`, `0x031592B4`), a sound; **3** (the fighter's own fire) -> `+0x100` 2. Each
  frame in state 1 (`0x023EDED0`): **message 9** to the fighter with the barrel's place (`0x023ED9B4`: `+0x38..+0x40`,
  sent through `0x0313500C` / `0x03134F60`): the fighter is held there; `+0x108` -= the frame rate, at 0 -> state 2;
  `0x023EDAA0` (the fighter gone: 0x02BF2108 / status 0xC8...) -> state 0.
- **The launch** (state 2, `+0x104` past `+0xB0`: `0x023EDB68`, `0x023EDDBC`): **message 4** to the fighter carrying
  an **attack** (at message `+0x9C`: 0x68 bytes, damage `+0xDC`, angle `+0xE0`, growth `+0xE4`, set `+0xE8`, base
  `+0xEC`, the rest fixed (`+0x40` 7, `+0x42` 0xF, `+0x3E` 0x3F, `+0x5C` 30)): the fighter is launched by being hit
  with it; then the model's animation and sound, state 0. Its trail effects per fighter `0x023EE1A4`.
- **Its path** (`0x023EE39C`, each frame): the world matrix of joint 0 of `_move_set` (`+0x1F8`) times joint 0 of
  `_in_set` (`+0x1FC`) and its rotation (`+0x50..+0x58` x deg->rad) set on `_set` (`0x03159248`), its place (`+0x38..`)
  and its area's (module `+0x2D0`): **the barrel goes where `_move_set`'s animation takes it**.
- **2.7**: `_tag_BRL0001_NAME` rectangle -> when the three models `NAME_in_set`, `NAME_set`, `NAME_move_set` are on the
  stage (it reads them every frame), `0x023ED76C(0, &names, [stage +0xFF0])` and `0x023EE9C4` with Kongo Jungle 64's
  data but the rectangle's capture size, x the angle (80), y the power = base knockback (100), z the auto-fire frames
  (240; 0 -> 36000: the player's own fire), then `0x03133E4C`. The editor copies Kongo Jungle 64's three parts (their
  animations: its path; re-keyed: yours).

### Damage shapes that hurt: StageBase's own attacking gimmick

- StageBase's `0x03141D60(stage)` (called by 12 stage classes, not by the generic stage) makes, for every link with
  attacking shapes (`link +0x17C`; `+0x178` the ones that take hits, `0x03142A48`): a model's gimmick (vtable `+0x6C`)
  or `0x03129A90(0, link name)` (GimmickControllerBase kind 0xD, flags 4, vtable `0x10167C54`, its shapes
  `0x03134328(w, [link +0x17C], 0, 0)`), then vtable **`+0x37C`** = `0x0314C454(stage, w, link)`: an attack (the same
  layout as the floors' fill `0x0314C218` from `+4`: damage 1.0 at `+0x18`, angle 361, growth / set / base 0),
  **as_set_attack_data `0x031343CC(w, 0, &attack)`**, `0x03134328(w, [link +0x17C], 0, 0)`, `0x03133E4C(w, 0)`.
- **2.7**: `_tag_HRT0001_LINK` point -> the link (`0x0315CFE0([stage +0x1C8], name)`: the link manager's lookup,
  comparing a name hash at `link +0x48` (`0x020FF398`) and the name at `+0x50`), `0x03129A90(0, name)`, the attack =
  `0x0314C218`'s fill with the point's damage / angle / growth (x / y / z) and `_tag_HRK0001`'s base / set / effect,
  `0x031343CC`, `0x03134328`, `0x03133E4C`: StageBase's own, with your values.

### Damage shapes that take hits and breaking platforms

- Luigi's Mansion's pillars / Minecraft World v18's blocks: `0x03133A8C(0, 0, 2, 1)` (flags 2: damage shapes), shapes
  from a link (`0x03134014(w, 0, [link +0x178])`) or spheres (`0x03133FF0(w, 0, &shape, 0)`: 0x28 bytes, `+0` centre,
  `+0x18` radius, kind 0 at `+0x20`), `0x03133E4C`; each frame **`0x0313408C(w, 0)`** = the damage taken this frame;
  at 0 `0x03133DFC` (no more hits), the link's grounds off `0x0315EDD8([link +0xEC], 1)` (each handle's ground:
  `0x02D5D870`, its `+0x72` 0), the model hidden (setAllVisible's way for one model: flags `+0x118` bit 0x80000, the
  render scene `0x03158994` / `0x031589E0`, `0x032FF668` / `0x032FF68C`); back: `0x03133DAC`, `0x03133E4C` (which
  activates it again itself), grounds on (`0x0315EDD8(list, 0)`), model shown. Mario Maker's bricks (`0x0247D150`,
  vtable `0x1006498C`) are its own class.
- **2.7**: `_tag_BRK0001_LINK` rectangle: hurt spheres along it (radius half its height, at least 2; up to 8);
  settings x the life (damage), y hits (when x is 0), z frames to come back (0 never). `_tag_HIT0001_LINK` point: the
  link's damage shapes; x life, y frames to come back, z a trigger (kind x 10000 + number: 1 falling platform, 2
  breaking platform, 3 damage shapes taking hits) set off instead of breaking.

### Falling platforms: Mario Maker's donut blocks

- `Donut` points (`0x0247F684`) -> `0x0247D214` (vtable `0x100649BC`) -> `0x0248AF08` -> `0x0248AC4C`: its ground made at
  run time (`0x0247E618` -> `0x02D49F2C`) with **a landing callback**: the handle's `+0x48` = `0x0248AC34`, `+0x4C` =
  the donut, `+0x44` = 1 (`0x0248ADB4` - `0x0248ADD4`). The ground's contact pass **`0x02D5953C`** (from the manager,
  `0x02D487D0` / `0x02D4A868`) builds an event at handle `+0xD0` for each contact (`+0x104..+0x108`, 0x14 bytes:
  the object, `+0x2B0 / +0x2B1` its flags, its byte `+0x14C` -> event `+0xD0`; 6 without an object) and calls `+0x48`
  (event, user) when set, else the handle's delegate `+0x30` (`0x02D58C04`). `0x0248AC34`: event byte 0 -> the donut's
  `+0x38` = 1.
- Its update `0x0248B000` (state `+0x30`): 1 waiting: someone on it -> its delay `+0x34` counts down (its param
  `+0x6C`) -> 2 shaking (`+0x3C` / `+0x40` its param `+0x7C` x 0.5) -> 3 **falling**: `+0x48` += frame; y = y0 - (its
  params `+0x70` / `+0x74` / `+0x78`: accelerating to a top speed), the ground moved; **below y -200** (`0x1006451C`)
  its ground off (`0x02D5D870`) -> 4 waiting to come back. A link's grounds are the same handles (`0x0315EDD8`'s loop is
  the donut's off code): position `+4 / +8`, rotation `+0x1C`, scale `+0x28 / +0x2C`, moved with `0x02D59E40` (the
  moving-ground carry takes who stands on it along).
- **2.7**: `_tag_FAL0001_LINK` rectangle: the donut's callback on each handle of the link (`fl_cb`, position
  independent: its address taken with `bl` / `mflr`); per frame: landed -> x frames shaking the model +-0.5 in x
  (`0x031592A4`, its place `+0xD0..+0xD8`), then falling 0.1 faster a frame up to z (3), the link's handles moved
  (`0x02D59E40`, rotation and scale kept) and the model with them, gone at y -200 (grounds off, model hidden), back
  after y frames (300; 0 never). Approximated: the donut's own fall curve and shake (its params are Mario Maker's).

### Each frame, and the state

- The hook: StageBaseCafe's update `0x02D1CF9C`, its epilogue `0x02D1D0E8` (`mr r3, r31`, every path's; r30 the stage,
  r31 the result, f31 the frame rate; r11 written at `0x02D1D0EC` before it is read, ctr not read: FunctionPatcher's
  stubs are safe there, proven by the meta's liveness check) -> TICK: for the stage clones, every element of the
  stage's lvd files with 2.7's state, by its tag (`_tag_FAL`, `_tag_BRK`, `_tag_HIT`).
- **The state** of each hazard lives in its own lvd element: `+0x28..+0x3F` (the element constructor `0x0316EE04`
  makes `+0x08` a 0x20-byte name and zeroes the 0x18 bytes after it (`0x04AE0B14(+0x28, 6)`); nothing reads them for a
  general shape): `+0x28` 'S4H' + its state, `+0x2C` its gimmick / ground list, `+0x30` a timer / speed, `+0x34` its
  life / how far it fell, `+0x38` its settings point, `+0x3C` its landed / triggered flag. A falling platform's
  rectangle values (`+0xF0..+0xFC`, read at the setup) then hold its rest (the first ground's y, the model's place). No
  data in the code space (a console's patched rpx has it in read-only code).

### Not done, and why

| | why |
|---|---|
| **radial wind** (Hyrule Castle 64's tornado, kind 3) | the reader skips kind 3 in the push (`0x02BFC338`); the fighter's own pull for it (`0x02C663E4`) wasn't followed to the fighter's motion |
| **the Great Cave Offensive's wind** | its class makes no GconArea (its `_tag_AIR` rectangles are its own per-frame code, not traced); 2.7's wind is the game's generic push instead |
| **a barrel's path drawn in the editor** | the path is the `_move_set` part's animation (Kongo Jungle 64's, or keys) |
| **enemies** | as 1.7 |

### Not confirmed in game

Run on the game's code in unicorn, not in a match: a fighter carried by a belt / blown by wind (the KineticModule's
energy 2 taking the vector each frame: how fast a speed is), the contact pairing of the conveyor's group 0x1A area with
a fighter's kind-0x19 areas (Mario Maker's conveyors rely on it; the pairing table wasn't read), a fighter caught by the
barrel's event 0xA (the fighter's event code), held (message 9) and launched (message 4's attack), the player's fire
(message 3: the fighter's barrel status, not read), the barrel's path from its part (`0x023EE39C` with the models'
joints: not run, the models' drawing stood in for), the hurt / hit gimmicks' hit detection (the gimmick module's
virtuals and the battle object system stood in for), the landing event byte 0 being a fighter's (`+0x14C`), a
platform's model place `+0xD0` (`0x031592A4`) moving a copied part as expected.


## Motion, part 3 (1.9, on Sm4shCloneTool 2.8)

Animations that play once or start on an event, and material colour / visibility keys (`keyframes.py`, `events.py`,
`Editor.set_start / add_trigger_area / make_platform('trigger')`, `gui/keys.py`), played in game by Sm4shCloneTool 2.8
(`stage_anim_asm.py`, docs/sm4shclonetool.md "2.8"). All of it read in the game's code (v288) and run on it in unicorn.

### The game's model calls (one-shot, held, started)

- The model's loop: `0x03158A2C` turns it on for every stage model (1.5's trace); `0x03159458(model)` off (player
  `+0x36` 0 via `0x033091C4`, model `+0xFC` 0). The materials' (the draw model at `+0xDC`): `0x03159364` (`+0xFD` 0,
  `0x032FFD90` / `0x032FFD80` / `0x032FFD60` on every material animation).
- The stop at the end: `0x0315949C` sets `+0x118` 0x04000000; the model's update `0x03158E24` (from `0x031591DC`, the
  stage's per-model update) advances the bones (`0x03308ED0`: without the loop the frame isn't wrapped), poses them
  (`0x03158D40`) and, with 0x04000000 and the loop off, sets `+0x118` 0x80000000 when `0x03158D94` says it ended (the
  frame `0x0330A84C` >= the count - 1 `0x0330A858`); 0x80000000 set, the update skips the model (its first test). The
  materials: `0x031593D8(model, index)` sets 0x08000000 and `+0x110`; their update `0x03159094` stops them
  (`0x03159060`: 0x40000000, speed 0) when `0x03158FB0` says the animation index ended (`0x032FFD50` / `0x032FFD68`).
- Frame and play: `0x031593FC(model, pose, f1)` sets the bones' frame (`0x0330A5F8`) and poses them (r4 1:
  `0x033091B0`, `0x03309C64`); `0x0315871C(model, 1, f1)` sets every material animation's frame (`0x032FFDD4`,
  `0x032FFD58`); `0x031592B4` clears 0x40000000 (the materials play).
- Kongo Jungle 64's barrel does exactly this with its one-shot model (`+0x1FC`): set-up `0x023EEA78` - `0x023EEABC`
  (`0x031593D8(m, 0)`, `0x0315949C`, `0x03159364`, `0x03159458`, `0x03159060`, `+0x118 |= 0x80000000`), firing
  `0x023EE8B0` - `0x023EE950` (`0x0315871C(m, 1, 0.0)`, `0x031593FC(m, 1, 0.0)`, `0x031592B4`, bit 31 cleared).
  Sm4shCloneTool 2.8 makes the same calls (the barrel's 0x031595F8 / 0x03159628 pair, its material "frozen" flag, isn't
  needed).

### Events

| event | in game (2.8) | the editor's preview |
|---|---|---|
| the match's start | the part as every part plays (no point; once: the point with z 1) | frame 0 at the timeline's 0 |
| after a time | counted with the frame rate in the point's state (+0x30) | seconds x 60 |
| a fighter touches area n | `_tag_AREnnnn` rectangle: a GconArea with water data whose "on" short is 0, as Port Town Aero Dive's machines (`0x02560BE4` - `0x02560C24`; they then read who touches them, `0x02560914`); its gimmick module's contact list (`+0x1FC` count, `+0x208` 0x18-byte entries, filled by `0x031369A0`) through `0x03128B08` and `0x03128C0C` (a fighter's entry through the fighter manager `0x02E4F668`, -1 for an item) | the preview frame typed |
| a fighter lands on platform n | `_tag_STPnnnn_<link>` point: the donut block's landing callback on the link's grounds (1.8's `fl_cb`), its flag | the preview frame |
| a 1.8 hazard is set off (code kind x 10000 + n) | that hazard's state non-0 (a falling platform landed on: shaking; a breaking platform / damage shape broken) or its trigger flag; a damage shape's trigger 4 x 10000 + n starts animation n directly | the preview frame |
| another animation ends | its state 3 (ended: a once animation stopped by the game) | its start + its length (a looping one never ends) |

Each animation starts once a match. Its point (`_tag_ANMnnnn_<folder>`, written by the editor from the keys: `start`
`{event, value, preview}`, `mode`, `number`) holds its state as 2.7's hazards': `+0x28` the magic and state (1 waiting,
2 playing, 3 ended), `+0x2C` the model, `+0x30` the time waited, `+0x3C` its trigger flag.

### Material and visibility keys

Written as the part's `model.mta` (`KF.bake_mta`, the vendored MTA4 writer): the frames of its `.omo` (L + 1; ping-pong
2L + 1), the second header word 9 (Battlefield's colour animations: `stc_moon__set`, `dyr_n1_sunset_set`, 7201 frames
as its `.omo`s), a material entry per keyed material (its NU_materialHash; the props NU_finalColorGain /
NU_effColorGain, every frame's value), a visibility entry per keyed mesh (its state's changes). The game plays a model's
MTA with its draw model (`0x03159094`: its speed set each frame, `0x032FF670`), on its own clock from the model's load,
as the bones'; 2.8 sets both clocks together. Materials are matched by NU_materialHash: Animate with keys gives every
material whose hash is 0 or shared its own (an import's are all 0; `KF.unique_material_hashes`, a CRC of the folder
and the material's place, as a float's bits). As with bone keys, the first material key replaces the part's own
model.mta (and removing the last removes the keys' model.mta). Which shaders read NU_finalColorGain is the game view's
rule (unlit and glowing materials; effect models NU_effColorGain): a colour key on a lit material changes nothing in
game, as it shows in the game view.

### Once in the .omo

The game stops a once animation at frame count - 1: an animation of length L is written as L + 1 frames whose last is
the keys' value at L (a looping one's last is a copy of its first). The preview holds it there.

### The editor's preview (events.py)

`schedule(doc)` gives every keyed part's start on the timeline; `part_frame(doc, name, frame, loop)` its clock (0 before
its start, the timeline's frame less the start after, not looped when once). gl.py, glgame.py, the viewport's bound
collision and the key editor's cursor take each part's clock; the lighting, the effects and unkeyed parts keep the
timeline's.

### Falling platforms: the donut block's own values (2.8)

`gimmicks.SETTINGS['falling platform']`'s defaults (delay 60, top speed 1.0), `DONUT_ACCEL` (0.05) and `DONUT_SHAKE`
(20) are Mario Maker's donut block's, as Sm4shCloneTool 2.8's falling platform now uses them (read from
`param/stage/MarioMaker_f_stdat.bin`, values 27-33, by the stage's deserializer: docs/sm4shclonetool.md "2.8").
`falling_drop` / `falling_timeline` are its curve (stood on from frame 1: the delay, a pause of half the shake, then
`a t^2 / 2` to the top speed and the top speed a frame, gone at y -200); the tests hold the executable to it frame by
frame.

### Tests

`tests/motion19_checks.py` (S, U), `tests/motion19_gui_test.py` (S, T in the window), `tests/master_gui_test.py` (T
with the project's build): see their docstrings. In game: the project's stage clone (a part once after 2 s with a
colour key, one waiting for area 1, one for the first's end, a trigger platform, a falling platform) in Sm4shCloneTool's
`stage_anim_test.py` / `stage_hazards_test.py` machines on the build's cross_f.rpx.

### Not confirmed in game

Run on the game's code in unicorn, not in a match: the model held and started (the bones' frame setter and pose and
the draw model's material calls were stood in for: paired-single maths), the MTA's clock beside the bones' (its loop
length: count or count - 1 frames), a fighter touching the area (the contact pass filling the gimmick module's list was
stood in for; the pairing of a water area with a fighter's areas is Port Town Aero Dive's, read, not run), a fighter
landing on the platform, the material hash matching an MTA entry (Smash Forge's rule; the game's own reader of model.mta
wasn't traced to the material), the donut's shake as drawn.

## Master & packs (1.9)

`gui/masterpacks.py`: a tab of the bottom panel, beside Checks, Log and Timeline (File > Master & packs; a scroll area,
so the window keeps its size on a small screen). It calls Sm4shCloneTool's own core
(the package's `clonetool/`): `masterscan.scan / text / summary` (any executable with an Aroma `.patch`, an SD folder
or a Cemu pack over it; the vanilla rpx for another tool's), `pack.export / read / text` (the open project), `merge.plan
/ merge` (packs in priority order, "higher pack wins" on an edit clash), as Sm4shCloneTool 2.2's "Master & packs" tab;
the runs on a worker thread, their reports through a signal; after a merge the project is opened again. "Use the
project's executable" takes its build (`INSTALL_TO_code/cross_f.rpx`) when there is one. Tested by
`tests/motion19_gui_test.py` (a scan, a check with no pack) and `tests/master_gui_test.py` (run_all's project: its
build scanned, exported, refused into itself, merged into a new project).

## Rigged meshes (1.9)

A NUD polygon with bone data (vertex size's high nibble: 1 u32 ids + f32 weights, 2 u16 + f16, 4 u8 + u8 / 255; its
positions and normals in the "add" buffer, model space at the skeleton's rest; the mesh bind 4, bone -1) is skinned
(`formats.nud_skin`, `render.PartModel.skinned`): each vertex at sum_k w_k (W_k(frame) x inverse W_k(rest)) p, normals
by the same 3 x 3, on the CPU, the vertex buffer written when the part's frame changes (gl.py and glgame.py, so both
views). Gaur Plain's `dys_*` parts (the stage's rings and spring: 1-3 polygons, up to 12187 vertices, u8 weights) are
the vanilla stages' rigged meshes the tests use.

## Parts the stage's own code places (1.9)

The user's report: on Smashville (stage/melee/XVillage) "all of the guests stack on the fighter layer at the origin".
`placement.py`: a part is drawn where its files put it (its vertices, its model.vbn's rest and its own animation folder,
its model.xmb's layer); a **skinned** part (meshes weighted to several bones) with **no animation of its own** has none
of that: its stage's code shows, places and poses it. Smashville's guests (`dys_GUEST_..._set`) are posed from an
animation folder no model has, `stage/melee/XVillage/animation/dys_common_set` (v288: the stage's table at
`0x102FC65C`: that path, `dys_common_set`, the motions `_wait`, `_hear`, `_clap`, `_komari`, `_musu`, `_niko`, `_walk`,
`_run`, `_sleep`, `_sit`, `_pose_wait`, `_Monban_wait`; the name joined with the guest's folder by `%s%s` at
`0x025CFE68`, function `0x025CFDF4`; the balloons `dyr_BalloonA..C_set` and the joint name `ItemPoint_O_OBJ_O_HIR`
are in its table at `0x102FC624`, not traced further). Where it puts each guest wasn't traced (the guest code's places come from its code and tables, not
its files). The editor: such parts are hidden by default when a stage opens without a saved tree (both views draw the
scene tree's visible parts), "stage code only" in the scene tree with the reason, a warning in the checks (a stage clone
runs the generic stage, which draws every model folder: they would stand there in game; delete or key them). The
stages at hand (Battlefield, Kongo Jungle 64, Yoshi's Island, Gaur Plain) have no such part; the test (V) builds one as
Smashville's are. Not checked on Smashville's own files (not in the test data).

(1.10) Smashville's guests are now drawn where its code puts them: "Smashville's guests (1.10)" below.

## Ready-made hazards (1.10, on Sm4shCloneTool 2.9)

Hazards taken from other stages with what makes them work (the roadmap's "ready-made hazards"): Hyrule Castle 64's
tornado (shipped), the Great Cave Offensive's wind (there is none: proven below), the other candidates (the table).
Every mechanic read in the game's code (v288) and run on it in unicorn (Sm4shCloneTool's `tests/stage_extras_test.py`).

### Hyrule Castle 64's tornado (the trace)

- **The stage**: kind 0x74 (`Hyrule64_f`), class `0x023E7F20` (0x11F0 bytes; vtable `0x100581E8`: setup `+0x1C`
  `0x023E812C`, update `+0x2C` `0x023EAAD8`, `+0x74` `0x023E95C0` its objects, destructor `+0xC` `0x023E80B8`). Its
  survey row ("area 1, gimmick 1") was in fact Kongo Jungle 64's barrel's area (attributed to the nearest constructor):
  the tornado makes no GconArea.
- **Its values**: stage `+0x1144`, a 0xA4-byte block (`0x023E7DFC`) read from `<folder>/param/<name>_stdat.bin` (the
  name made with "%s/param/%s_stdat.bin", `0x100CEC30`, by `0x02A84048` at the setup `0x023EBCF8`) by its deserializer
  `0x023E7DA4`: a list of 6-value segments at `+0x00` (count `+0x08`, data `+0x0C`; element format `0x10057FE0`), a
  list of 2-value points at `+0x14` (count `+0x1C`, data `+0x20`; `0x10057FE3`), 22 words at `+0x28` (`0x10057FE8`).
  In the file: a type byte per value (7 a float, 0x20 a list and its count), after an 8-byte head (as every stdat).
- **The manager** (`0x023E9170(0, stage, params, [stage +0xFF0])`, 0x64 bytes, at stage `+0x1140`): `+0` its state,
  `+4` / `+8` its time, `+0x10` the params, `+0x14` / `+0x18` its sound, `+0x2C` / `+0x30` its segments (up to 4, 0x38
  bytes: x0 y0 x1 y1, `+0x10` speed (params `+0x38`), `+0x14` still (`+0x3C`), `+0x18` the first value x 0x1006818C,
  `+0x1C` the second, `+0x20` its length / speed, `+0x24` held, `+0x28` / `+0x2C` its own state and clock, `+0x30`
  its current point), `+0x38` its models (0x023E8180: `dyr_twister_set`, `stc_twister_p_set`, `stc_twister_stone_set`,
  names at `0x102FB028`; hidden and stopped until it comes), `+0x3C` its twister, `+0x40` a camera range
  (`0x02AB867C`).
- **Each frame** (`0x023EA54C`, from the stage's update after the generic one): every segment runs its own clock
  (`0x023E9614`: to its end in its length / speed frames, still `still` frames, back, still...) unless held; state 0
  waits a random time in [wait_min, wait_max] (`0x02AB9A60`), then, when no Final Smash plays (`0x023E9A64`: fighter
  manager `+0x78` -1, no fighter in statuses 0x67 / 0x6C), picks a segment at random (`0x02AB9AA8`) and shows its
  models there (state 1, their animation to `appear_end`); state 2 (`0x023EA4BC`: the twister on at the segment's
  point) for a random time in [active_min, active_max], the segment held its first and last `still` frames, the models
  looping between `loop_start` and `loop_end`, the twister following the point (`0x023EA210`); state 3 the models
  leaving (to `leave_end`, `0x023EA540`), the twister off (`0x023E90A4`), then state 0.
- **The twister** (`0x023E8C94`, 0x84 bytes): a GimmickControllerBase (kind 0xA, flags 0x80, vtable `0x10058598`), its
  area an **event area of kind 0x1F** (`0x03136E3C`: group 0x15, the event data `+0x1B0`; the catch area its three
  points round its place, moved with it each frame), its messages (`0x023EB05C`, registered with `0x02A88654`): **0x35**
  (the held fighter asks, each frame): added to its list (`0x023EAED8`, its time `hold`) and answered its place: x the
  tornado's + sin(2 pi t / `period`) x `radius`, y the tornado's + `offset_y` + `height` x min(t / `hold`, 1), its
  speed (the tornado's), a spin angle (`spin` x t); **0x37** (its launch): 0.0, 1.0, then the five launch words (params
  `+0x58..+0x68`); **0x38** (it left): off its list. It sends **0x36** (let go) after `hold` frames and to everyone when
  it leaves (`0x023E90A4`, then `0x03133DFC`). No damage is in its code.
- **The fighter's side** (generic code, every fighter): its tornado status `0x02E59F40` sends 0x35 each frame and puts
  itself at the answer, on 0x36 asks 0x37 and is thrown up at a speed made from the first two launch values and its
  damage (`0x04ADE848`) for a time from the next two (`0x02C5474C`, a work value), then status 0x2E. **It does the
  Hyrule way only when the stage's kind is 0x74** (`0x02E5A054`, `0x02E5A6EC`: 0x2E there, 0xD3 elsewhere, `0x02E5A878`);
  the only event-0x1F area of the game is this twister's (`0x03136E3C` has no other caller).
- **On a stage clone (2.9)**: `_tag_TWV0001..0010` points (the 22 words, then the catch area's 6 values) and
  `_tag_TWA / TWB000k` (a segment's start / end, x, y and its value): the params block built as `0x023E7DFC` lays it out
  (operator new), Hyrule's manager made with it at the setup's end, run each frame, deleted at StageBaseCafe's
  destructor (`0x02D1A72C`); the fighter's three reads of the stage's kind give 0x74 on the stage clones.
- **The editor**: Stage > Add gimmick > Hazards > **Tornado (from Hyrule Castle 64)** copies its three parts by their
  own names (`gimmicks.TORNADO_PARTS`: the manager finds them so; one tornado a stage), reads the values from the same
  folder's `param/Hyrule64_f_stdat.bin` (`gimmicks.hyrule_tornado`, the deserializer's layout) and makes one segment
  across the view's middle (Hyrule's own first segment's two values); **Tornado path segment** adds more (up to 4).
  The path points are drawn (an arrow start -> end, the catch triangle at the start), their Properties show the
  tornado's 28 values (`TORNADO_FIELDS`, `TORNADO_AREA`); the values points aren't drawn. Checks: no path, a lone end,
  missing parts, a time's most below its least, speed 0, an info line.

### The Great Cave Offensive's wind: there is none

- Its class (kind 0xA, `0x02CA3850`, vtable `0x10110CDC`: setup `0x02CA3C90`, update `0x02CA4948`) makes no area (the
  survey's "no area" holds), and its update calls the generic update and three objects of its own: `+0x13E4`
  (`0x023FBF90`: its trucks, two gimmicks `0x023F97DC` with their attack), `+0x13E8` (`0x023FBA24`: a scheduler that
  picks among its events: treasure chests, barrel cannons, `0x023F8C0C`) and `+0x13F4` (`0x023F6ACC`: sounds). None
  pushes a fighter (no KineticModule call, no area of the third kind).
- Its four `_tag_AIR000n_00_WindNN` rectangles (`GeneralRect__tag_AIR0001_00_Win`...) are read by tag id `0x014C8001`
  + n, which the game loads in two places only, `0x02DB0D10` (in `0x02DB0C6C`) and `0x02DB131C` (in `0x02DB11EC`, from
  the entry code `0x02D98944`): the generic **entry** selection, a random point in the area (`0x02DB017C`, the
  xorshift at `0x105759C0`) for a fighter whose entry is in the air (its fighter table's `+0xC`), "GND" `0x07710001` +
  n the ground ones. So "Wind" is the areas' name, not what they do; 1.8's wind (the generic push) needs no other.

### Other stages' hazards (what was looked at)

| hazard | stage | what drives it (traced) | shipped | why not |
|---|---|---|---|---|
| tornado | Hyrule Castle 64 | its manager / twister classes, the fighter's tornado status | **yes (1.10)** | |
| wind | the Great Cave Offensive | none: its `_tag_AIR` areas are air entries | (nothing to make) | proven above |
| barrel cannon | Kongo Jungle 64 | its class | yes (1.8) | |
| moving platforms | Mushroom Kingdom U, many | the part's animation + bound collision | yes (1.4: Take parts) | |
| Kamek / the stage's changes | Mushroom Kingdom U | its class swaps whole stage layouts (survey: `MarioU`, model 1; its sets are the stage) | no | the whole stage is the hazard: not a part to place |
| fire hydrant | PAC-LAND | its class (spring 1, linkmove 8, newground 6: its scrolling stage) | no | tied to PAC-LAND's scrolling and its grounds made at run time; its spring is GconEventSpring, which 1.7 already gives |
| bombs | Wrecking Crew | its class (attack 2, link 1, linkonoff 1: floors broken by its bombs) | no | its bombs break its own floors (their links by name) and chain: a class of its own to port, as the tornado's; next candidate |
| lava waves | Norfair | its class (gimmick 6, attack 2, link 2: the waves, the capsule) | no | the waves are its stage's own state machine with its models and warnings; a large class; later |
| cannon / claw | Halberd | its class (gimmick 2, linkmove 6, linkonoff 20: the flight sequence) | no | bound to the ship's flight sequence (its whole stage); not self-contained |
| Ridley | Pyrosphere | its class (an enemy with its own AI and fighter-like states) | no | too big (an enemy) |
| day / night | Gaur Plain | its lighting and models by time | no | the editor's game view already plays a stage's light sets; making it a part needs its lighting, not a hazard |

The order to take the next ones: Wrecking Crew's bombs, Norfair's lava waves (each its own class, as the tornado was).

### Animations that restart; the item event (2.9)

- **Restarts** (the Timeline's Starts row, a check box): the `_tag_ANM` point's z bit 1 (z = 2 + once). In game
  (`t_anim2`): started again from frame 0 when its event comes again: the condition turning true again (a fighter /
  an item in the area, on the platform, the other animation ended, the hazard's state), a hazard's trigger, or every y
  seconds for a time (from its last start); while the condition holds it plays on. The editor's preview restarts a
  time event every y seconds (`events.part_frame`); the others are something it can't see (their first time).
- **An item touches area n** (event 6): the area's contacts (`0x03128B08`, `0x03128B84`: a contact entry's `+4` the
  other object's id) with an id of category 4 (items: `id >> 28`, docs/native-notes.md). The checks name a missing area.

### Smashville's guests (1.10)

- **Where**: Smashville (kind 0x26, class `0x025CC17C`) reads `param/XVillage_stdat.bin` with `0x025CBF60` (words at
  `+0`, lists at `+0x48` / `+0x5C` / `+0x70`, words at `+0x84`, a list at `+0xA0`, words at `+0xB4`): `+0x48` 39 guests
  (0x24 bytes: an index, the folder's name, `+0x18` its motion rate (written to model `+0xF8`, `0x025D0C9C`), `+0x1C` a
  height offset, `+0x20` a third value), `+0x5C` which of the 12 motions each may play, `+0x70` 25 sets of 8 (-1 none:
  a match shows one set; Brewster with his café, `stc_Hatonosu_set`, is one of them), `+0xA0` the 8 places (x, y, z:
  behind the stage, z -42 to -74), then two values. A guest (`0x025CFFF4(guest, slot, index)`) stands at its place
  with y + its offset, turned about y by `0x025CFD0C` (0 at rest; toward `0x104FA998` when it looks), its animation
  `stage/melee/XVillage/animation/dys_common_set` + the motion's suffix (`0x025CFDF4`, `%s%s` at `0x025CFE68`; loaded by
  `0x025CFEE0`, played with `0x0330A314`; Brewster's own folder is kept: `0x025CFF28` compares the name).
- **The editor** (`placement.village`, `guest_poses`, `apply`): the first set's guests drawn at their places (a place
  matrix on their bones: `render.PartModel.place`; still meshes moved by it), posed with their first allowed motion's
  `.omo` (`Part.stage_pose`, `Part.animation()`); the other guests hidden by default ("stage code only": not in that
  match). The set shown isn't chosen in the window yet (`placement.VILLAGE_SET`).
- **The layer / draw range**: the guests' model.xmb have draw range 0 (the stage) and light set 1: they are stage parts
  the game draws as any other, behind the fighters by their z (-42 to -74), not a background layer; the 1.9 report
  (stacked on the fighters' layer at the origin) was their rest pose at the skeleton's place, now replaced by their
  places.
- **Smashville's other parts**: the balloons (`dyr_BalloonA..C_set`) are hidden and stopped at the start and placed by
  its code when they fly (`0x025CDDB4`: an identity matrix, `+0x118 |= 0x80020000`, visibility off; their own
  animation is their bobbing); the skies, the taxis (day / night), the window, stage and platform lights are shown by
  the clock in five periods (the lists at `0x102FC598`..`0x102FC5EC`, `light_set_param_01`..`05`); the UFO and Mr.
  Resetti (`dyr_UFO_set`, `dyr_perio_set`, `0x102FC6DC` / `0x102FC6E8`) are event objects. Each has its own animation
  folder, which the editor plays: none stands at the origin (checked by `tests/smashville_checks.py`). The editor shows
  them all at once (the clock's periods and the events are its code's).
- **Tests**: `tests/smashville_checks.py` (X; run with `python -I` on the user's own XVillage folder,
  `$SM4SHEASYSTAGEEDITOR_SMASHVILLE`), and the game view draws the guests (Q, `render_gl_test.py`'s Smashville picture).

### The Take parts preview, labels, hide by group (1.10)

- **Preview** (`gui/preview.py`): a part's name clicked in Take parts from another stage draws it alone (`mini_doc`)
  with the viewport's renderer (gl.Renderer or glgame.GameRenderer, as the window's view) offscreen on a worker thread
  with its own OpenGL context (moderngl's standalone; the list stays usable), at its place / pose in game (its files',
  or its stage's code's: Smashville's guests), framed to fit (`framing`, `fit`: the part's drawn bounds and the
  picture's aspect), turned with a drag, zoomed with the wheel; Play plays its animation (15 pictures a second), its
  bound collision drawn over it where the game puts it (`scene.game_points`). The last 6 parts' models stay uploaded
  (`CACHE`). The dialog puts it beside the lists with a splitter.
- **Labels**: View > Show > Labels (Ctrl+L) and, under it, by kind: camera and blast zone, item spawners, collision
  and ledges, gimmicks and hazards (settings `show.labels_*`, saved); the selected and the hovered object keep theirs
  (`Viewport.hover`, the object under the mouse).
- **Hide by group** (`groups.py`, View > Hide by group): spawns, respawns, item spawners, Final Smash points, other
  general points, camera box, blast zone, collision floors / walls / ceilings / drop-through, ledges, gimmicks, each
  hazard kind the stage has, models by layer (draw range) and by prefix (`stc_` / `dyr_` / `dys_`); Show all. Hidden
  groups aren't drawn or picked (both views: the overlay and `Viewport.hit`, and `visible_parts` for the models); kept
  in the scene tree's data (`hidden_groups`, saved with the project); the stage's files never change.
- **Tests**: `tests/v110_gui_test.py` (Y, in the window), `tests/v110_checks.py` (W: the tornado, restarts, the item
  event on Battlefield's folder with a test Hyrule Castle 64 folder; in game on the project's build).

### Not confirmed in game

The tornado on a stage clone was run on the game's code in an emulator (its manager's states and path, its twister's
area and messages, the destructor, the fighter's three reads), with the camera range, sounds, the models' matrices and
random numbers stood in for; not seen in a match: a fighter caught, spun and launched; its models' look (their
animation frames are Hyrule's values); Hyrule's 22 values in a match (they come from the user's own
`Hyrule64_f_stdat.bin`: the test's file is made in its format, not the game's). Restarts and the item event: run in an
emulator, not seen; an item's areas pairing with the area event's water-off area isn't confirmed. Smashville's guests:
their places and poses are its code's and its file's, not set beside the game's own picture.


## Codable hazards (1.11, on Sm4shCloneTool 2.10)

The stage's own logic: "when ... do ..." rules made in the **Logic tab** (`logic.py`, `gui/logictab.py`,
`Editor.logic / set_logic / add_logic_preset`), run in game on the stage clones by one interpreter in Sm4shCloneTool
2.10's executable patch (`stage_logic_asm.py`; docs/sm4shclonetool.md "2.10"). Every call it makes was read in the
game's code (v288) and the whole interpreter run on it in unicorn (`tests/stage_logic_test.py`).

### The rule system

- **A rule**: a name, a mode (each time it becomes true, every frame while true, once a match), its conditions (all of
  them; each can be NOT), its actions. **Variables** (1-16, a first value) and **timers** (1-8, optionally running from
  the start) are declared beside the rules.
- **Conditions**: the match time (at least y s; every y s), a timer (reached 0 this frame; running), an area (a fighter
  / an item / anything in trigger area y), a platform (a fighter landed on trigger platform y), a hazard (1.8's codes
  1-3 set off / broken), an animation (ended; playing), a variable (= != < <= > >= a value), a random chance (y %: the
  battle's random numbers `0x02AB9AA8`, RNG instance 0, so a rule draws the same numbers on every machine of a match),
  the match (sudden death: the battle settings' bit `0x02FFFF4C()` +0x14 `0x00100000`, which Mario Maker's course
  setup reads, `0x0247F248`).
- **Actions**: an animation (start, stop, restart), a part (hide, show, collision off / on, both), a hazard on / off
  (conveyors, wind, hurting damage shapes, springs, water: `0x03133DAC` / `0x03133DFC`, Delfino Plaza's water's own
  pair `0x02D0A814` - `0x02D0A828`), a hazard's value (a conveyor's speed and direction, the wind's strength and angle,
  hurting shapes' damage, a spring's power), a variable (set, add, a random whole number), a timer (start at y s,
  stop), set off (1.8's trigger codes, an animation's 4 x 10000 + n).
- **Not done**: stage sounds and effects (the stage sound call indexes each stage class's own table: a stage clone's
  sound object and bank weren't traced, an index past its table isn't safe).

### Where it is stored

In the stage's collision file, as general points `_tag_LGC0001`.. one after another at the end of its general points
(`logic.write`): the header (x 1, y the count), the variables, the timers, then each rule and its conditions and
actions (x op x 1000 + its variant, y / z its values, the text after the tag a rule's / variable's / part's name). The
lvd file is the truth: `logic.read` reads the rules back from the points, so undo / redo (the lvd snapshot), the
project, Save as clone and the build need nothing new. Why the lvd (and not a file of its own): the game keeps a
stage's lvd files loaded for the whole match (stage `+0x1D4`), 2.6 - 2.9's setup already walks their points, each
element carries 0x18 bytes the game doesn't use (the interpreter's state, `+0x28..+0x3F`), and the stage file goes out
by every build route (SD, Aroma, Cemu); a file of its own would need a loader in the game's file system. Animations are
named by part: a keyed part keeps its `_tag_ANM` number, another animated part named by a rule gets a `_tag_ANM` point
(x 0: it plays as before, the rules start / stop it); a keyed part's Starts can be **When the Logic tab's rules start
it** (x 7: it waits).

### Safety

- **Validated at load**: the interpreter's setup checks every point's tag and number, the header's count (at most 128),
  the grammar and every instruction before it runs anything; a rule naming something the stage hasn't is switched off
  (the others run). The editor's checks (F7, and the Logic tab's problems line) name the same: a missing area,
  platform, animation, hazard, variable, timer or part, a value a hazard hasn't, too many points (refused).
- **Bounded**: one forward pass a frame over at most 128 instructions (no jump backwards), conditions short-circuited,
  an area's contacts looked at up to 32: a 128-point program costs about 19,400 instructions a frame in the emulator
  (the tick's walk over the stage's elements included).
- **Gated** to the tool's stage clones (the setup and tick hooks' kind test), **deterministic**: only the battle's frame
  (the stage update's rate) and the battle's random numbers are read, never the host's time; the state lives in the
  stage's own memory (the lvd elements), which a rollback snapshot of the battle heap holds.

### Presets (Logic tab > Add a preset)

| preset | what it needs | its rules |
|---|---|---|
| A platform that falls every 10 seconds | a falling platform | every 10 s: set off falling platform 1 (it drops at once: g_trig's flag 2) |
| A lava floor that switches on when someone enters an area | hurting damage shapes (a trigger area is made) | once at the start: the hurting shapes off and their part hidden; when a fighter enters area 1: on and shown |
| A switch: stand in an area 2 seconds to play an animation 3 seconds | an animated part (a trigger area is made) | while a fighter stands in area 1: variable 1 + 1; when it reaches 120: timer 1 for 3 s, the animation restarted, the variable 0; when the timer ends: the animation stopped |

### The preview

`logic.Sim` runs the rules frame by frame as the interpreter does, with what the editor can see: the time, timers,
variables, random numbers (a fixed seed: in game they are the battle's), animations' ends (a once animation's length);
areas, platforms, hazards and sudden death are false (no fighter in the preview). Its clocks drive the parts the rules
start / stop / restart (`events.part_frame`), and the parts it hides aren't drawn (`Viewport.visible_parts`), while
the timeline plays.

### Tests

`tests/v111_checks.py` (Z: the presets, the points as the interpreter reads them, read back, the checks, the 128 limit,
the preview, undo; in game on the project's build in Sm4shCloneTool's `stage_logic_test.py` machine: the rules
validated, the conveyor's speed and the spring's power at 3 s, a counter, the falling platform set off at frame 600,
the water off in sudden death), `tests/v111_gui_test.py` (the Logic tab in the window).

### Not confirmed in game

The interpreter was run on the game's code in an emulator, not in a match: a sudden death match setting the settings'
bit the rules read (Mario Maker's course reads it at its set-up; read in the code); a conveyor, wind, spring or hurting
shape switched off and on during a match (Delfino Plaza does it with its water); hurting shapes' attack set again
while active; random rules in an online match (the battle RNG is the one the rollback work keeps in step).

## One layout at a time, the hazards' shapes and paths, the window (1.11)

### Layouts (`layouts.py`, View > Layout)

- **Collision files**: StageBase's loader (`0x03147470`) counts the param folder's `.lvd` files (`*/param/*`,
  `*.lvd`: `0x1016BBDC` / `0x1016BBCC`) and, with more than one, loads `*%02u.lvd` for 0 .. count - 1 (`0x1016BBE8`,
  the first file each pattern matches): record 0 is the first `..00.lvd` (Mario Maker's `MarioMaker_00.lvd`, its course
  pieces, which its course setup reads: `0x0314C5F0(stage, 0)` at `0x02482480`). The editor opens that one (as 1.0
  did) and lists the others in View > Layout (`Editor.set_layout_file`: the one edited goes back into the folder as it
  is; the undo history starts again).
- **Mario Maker's course pieces**: its `MarioMaker_00.lvd` holds every course's pieces (`Land_<Island|Ground>_<nn>_
  <A|B|C>_<Static|Rail|Grip|...>`: 7 Island and 8 Ground courses of three sections) and the templates its code places
  at run time (`Misc_Brick` / `_Hatena` / `_Donut`, `Float_*`, `FloatMisc_*`, `LandMisc_*`: its string pool
  `0x100642E4` - `0x100643F4`, parsed by its course setup `0x0247F1A8`). Drawn together they overlapped (the user's
  report). The editor shows one course (View > Layout > Course: Island 00 by default) and hides the others and the
  templates (`layouts.hidden`: not drawn, not picked); which course a match gets is its code's (not traced further: the
  editor takes one number for the three sections). A view only: kept in the scene data (`view`), never written.
- **Smashville's guests**: View > Layout > Smashville's guests: one of its 25 sets (`Editor.set_village_set`: that
  set's guests shown and posed at their places, the others hidden; one undo step; kept with the project).

### Background layers behind the stage

Both renderers draw the parts of draw range 2 and up first, then clear the depth buffer (the colours kept, `gl.
clear_depth`), then the stage's layers: a background layer never covers the stage, however near its model is (Hyrule
Castle 64's `stc_BG_set` reaches z 115, in front of the castle at z 69: drawn over it before; the user's Mario Maker
screenshot showed the same), as the game draws its far layers behind the stage. Checked on Hyrule Castle 64's own
folder (H: the castle's pixels as drawn alone).

### Labels

The viewport's labels are queued while it draws and laid out last (`Viewport._flush_labels`): the selected / hovered
object's first, then in drawing order; a label that would overlap one already placed tries below / left of its point
and is otherwise left out; off-screen ones aren't drawn; the same text at most 3 times (ledge L / R ...); at most 40.
`label_stats` keeps the numbers for the tests (G2: no overlap and at most 40 on Battlefield, Kongo Jungle 64, Mario
Maker's lvd folder, Smashville, Hyrule Castle 64).

### The hazards' shapes and paths (`hazardview.py`, groups "Hazards: hit / hurt shapes", "Hazards: paths")

| what | from | drawn |
|---|---|---|
| Smashville's balloons | their own animation is their flight (their world matrix the identity: `0x025CDDB4`, `0x03159248`); each takes hits with a gimmick `0x025CDBE8` (`0x03133A8C(0, 0, 2, 1)`, one shape `0x03133FF0`): a sphere of radius params +0x90 (3.0) at params +0x8C (10.0) above the balloon (`XVillage_stdat.bin`'s words after the guest sets; a capsule instead with a battle setting, `0x025CDB68`) | the flight path (the root bone over the animation), the sphere at the frame |
| Kongo Jungle 64's barrels (copied ones too) | the barrel goes where `NAME_move_set`'s joint 0 goes (`0x023EE39C`); its capture area its data's 15 x 15 (`+0xB8` / `+0xBC`) | the path, the capture square at the frame |
| Hyrule Castle 64's tornado (on its own stage) | its stdat (the deserializer's layout) | its 4 segments and the catch triangle at each start |
| moving platforms | their bound joint over their animation (the stage motion) | the path |
| Mario Maker's conveyors | its `Conveyor` rectangles (direction picked at random a match, `0x0248A7F8`) | a two-way arrow |

### The window

- **Select and move models** (Stage > Select and move models, T): click a model; its gizmo: the X / Y / Z arrows (a
  move along that axis only), the XY square (both), the ring (a turn about z through its middle, 5 degree steps when
  snapping), the corner box (a uniform scale, 0.05 steps); snapping as set; one undo step; what is under it in the scene
  tree (its bound collision) follows with Move collision too (`Editor.transform_part`).
- **Click to place**: Import a model and Take parts ask for a click in the view first (snapped when snapping is on),
  then open their picker; the import's position is the spot, the parts taken go there (`copyparts.place_copied`: their
  middle at the spot, their collision with them) unless "Keep them where they are on their stage" is ticked; parts
  whose collision follows their animation (moving platforms) always keep their place (their animation is it).
- **The Take parts preview's textures**: a stage can keep a part's textures in another part's `.nut` (Battlefield
  does; very likely Mario Maker's tiles too): the viewport finds them (it looks a missing id up in every part's
  textures) but the preview's one-part stage didn't, and drew those parts with its missing texture. `preview.mini_doc`
  now adds the parts holding them as textures only. **Mario Maker's own files are needed to confirm its tiles**: its
  `model/*/model.nud`, `model.nut`, `model.vbn`, `model.xmb`, `model.mta`, `animation/*/*.omo`, `render/
  light_set_param.bin`, `render/area_light.xmb` (and `refection_cubemap.nut`), its `effect/` folder.

### Hyrule Castle 64's own folder (H, `tests/hyrule_checks.py`, python -I)

Its `param/Hyrule64_f_stdat.bin` (278 bytes) read with the executable's own formats (`0x10057FE0` / E3 / E8: a nibble a
run of values, low nibble first, size 2 words, count high 2 bits + 1, 0xF the end: 6, 2, 22 words) and with the
editor's reader: **4 segments** ((-148.7, 6.4) -> (-94.3, 19.5) values 14 / 0; (-89, 34) -> (60, 34) 0 / 1; (14.8, 95)
-> (36.7, 95) 0 / 1; (64, 0.2) -> (153.2, 0.2) 0 / 1), the **catch area** (0, 0), (6, 25), (-6, 25), and the **22
values**: wait 1500 - 2700 frames, active 600 - 1200, speed 0.25, still 120, hold 60, offset y 10, spin 30, period 15,
radius 5, height 8, launch 4.5 / 0.4 / 15 / 15 / 14, 60 (unused), its models' frames 29 / 30 / 59 / 89. 1.10's test
values were made in its format; these are the game's. Add Tornado from the folder copies its three parts (their
pictures as they are, ids renumbered where the stage has them) with the twister's animation and these values; its own
stage draws its path and catch area; the preview and the game view draw its parts. Sm4shCloneTool's
`stage_extras_test.py` runs the tornado with these values (`$S4CT_HYRULE64`).

### Wrecking Crew's bombs: not in this release

1.10 named them the next candidate; the user's 1.11 requests (the layouts, shapes and paths, the window) came first.
What is known: the survey's Wrecking Crew class makes 2 areas, 2 attacks, 1 link and 1 link off / on (its floors are
its own general-shape paths, one a floor); its code wasn't isolated in this release (no string or table names it near
its ladder `0x02558CD4`). A bomb that breaks a floor can now be built with the 1.8 hazards and rules (a hurting damage
shape, a breaking platform set off by a rule).

### Not confirmed in game (1.11)

The rules in a match (above); a course of Mario Maker as the game assembles it (the editor's one number for its three
sections is a view); the balloons' hurt sphere's place on the balloon (their gimmick's place isn't traced: drawn at
the balloon's root bone + 10 up); the background order against the game's own picture (the game's far layers may use
their own projection; the editor's order is the stage over them).


## Paired gimmicks (1.12, `pairs.py`)

Take parts' **Also add its gimmick**: a model part that its stage's own code pairs with a gimmick brings the clone-side
equivalent (Sm4shCloneTool 2.6 - 2.10's tagged elements), placed with the part. Every row read in the v288 code;
`tests/v112_checks.py` (P2) reads the words back from the executable and runs 75m's records in unicorn.

| stage | model folder(s) | gimmick | place and size from | read at |
|---|---|---|---|---|
| 75m (XDonkey) | `stc_HASIGO_01_set` .. `_10_set` | ladder (`_tag_LDR`) | constants: its 10 ladder records (x, y, z, width, height, folder) built by the switch at `0x0256A630` (cases `0x0256A65C` - `0x0256ADB4`), copied by `0x0256FCA4` to its object `+0x54..+0x7B`; GconEventLadder `0x02A878D4(0, +0x68 the folder, 0)` at `0x0256FD58`, data `{0, 0, +0x60, +0x64}` (`0x0256FDE0`), place `+0x54` (`0x0256FDF4`). Values (bottom centre, width x height): 01 (-126.5, 16) 10 x 40, 02 (-116.5, 56) 10 x 48, 03 (-56.5, 40) 10 x 64, 04 (-36.5, 40) 10 x 64, 05 (33.5, 80) 10 x 32, 06 (123.5, 40) 10 x 15.8, 07 (93, 64) 10 x 32, 08 (123.5, 96) 10 x 40, 09 (63.5, 120) 10 x 32, 10 (23.5, 152) 10 x 24 | the code (run in unicorn) |
| Palutena's Temple (Angeland) | `stc_Ladder_set` | ladder | its stdat: params block at stage `+0x1234` (`0x02C90520`), deserializer `0x02C94A34`: `+0xC0` 3 words (format `0x1010F992`) the place, `+0xCC` 2 words (`0x1010F994`) width / height, the 21 values after its seventh list: **(279.5, 233), 9 x 86**; `0x02C91788`, data `0x02C917A0` - `0x02C91810` | `Angeland_stdat.bin` |
| Palutena's Temple | `dys_Spring_set` | spring (`_tag_SPR` + power) | its stdat: the first list (spring places (x, y, z)), `+0x14` its size, the list at `+0x28` (threshold, power): the first spring **(-211.5, 141.3), 10 x 10, power 6.2**; GconEventSpring `0x0312B814` at `0x02C90AC8`, power `-> +0xAC` at `0x02C90B84`; its data function `0x0312BB48` (the area centred on the place) | `Angeland_stdat.bin` |
| Wrecking Crew | `stc_hashigo_set`, `dys_hashigo_break_set` | ladder, one tile's | a pool of `[params +0x19C]` (50) ladders (`0x02559434` -> `0x02558B90`: GconEventLadder with no model at `0x02558CD4`, width `[params +0x40]` = **2.0**, Wrecking_stdat.bin value 16, its first run 17 words `0x1006D4C0`); each frame (`0x025590DC`) a ladder spans its column of ladder tiles: the lowest tile's (x, y) to the highest's y + **35.0** (`0x1006D184`), at most **175.0** (`0x1006D178`, the building's top), set with `0x02A87ED8`. The tiles are its stdat's layouts (one at random a match): one tile = a ladder 2 x 35 from its foot | the code + stdat |
| Delfino Plaza (XDolpic) | `stc_XDolpic_Suimen_set` (its sea) | water (`_tag_WTR`) | constants: GconArea `0x02D06E80`, water data `0x0312893C` at `0x02D06EDC`: x 0 (`0x10119E70`), y -25 (`0x10119EA4`), **500 x 50** (`0x10119EA8` / `AC`), at the area's own place (0, 0) | the code |
| Kongo Jungle 64 | `dyr_Barrel_in_set` / `_set` / `_move_set` | barrel cannon (1.8's flow: its three parts, `_tag_BRL`) | its class's data (1.8) | `0x023ED76C`, `0x023EE9C4` |
| Hyrule Castle 64 | `dyr_twister_set` / `stc_twister_p_set` / `stc_twister_stone_set` | the tornado (1.10's flow) | its stdat (1.10) | `0x023E9170`, `0x023E7DA4` |
| the Great Cave Offensive | `dyr_truck01_set`, `dyr_truck02_set` | hurting damage shapes (`_tag_HRT`) | its collision file: the DamagerSphere linked to the part (`DamagerSphere_00_Truck0nFront`) | its gimmick `0x023F97DC` |
| Castle Siege (XEmblem) | `dyr_S01_Zou1_set`, `dyr_S01_Zou2_set` | damage shapes taking hits (`_tag_HIT`) | its collision files: the DamageeCapsule linked to the part (`XEmblem01`) | `0x02D0E610` / `0x02D0E6B0` -> `0x03142A48` |
| Mario Maker | `stc_Land_<Island|Ground>_nn_<A|B|C>_<M1|M3|MU|MW>_Conveyor_set` | conveyor (`_tag_CNV`) | its collision file: that course piece's `Conveyor` rectangle (place, size); the speed is the editor's default 0.5 (Mario Maker's own param not mapped) | `0x0247F6F8` - `0x0247F7F0` -> `0x0248A630` (kind 4 `0x03136F24`) |

Not paired, and why: Windy Hill's, PAC-LAND's and Flat Zone X's springs (GconEventSpring made with no model, `0x02CE86F4`,
`0x02CBBEE0`, `0x0244E0B8`: no part carries them); Wuhu Island's area (`0x02CEB1C0`: an event area of kind 0, not the
water data); Peach's Castle 64's triangles (a 2 x 2 kind-4 area on each rotating triangle, `0x023F1100` - `0x023F11C4`,
2.0 at `0x10058CB8`, speed 0.5; placed by its code); Mario Maker's donut blocks (their ground made at run time by its
course code `0x0247E618` -> `0x02D49F2C`, drawn from its common models); Luigi's Mansion's pillars (their damage shapes
link to collision links, not model folders).

**Placed with the part**: a model its stage's code draws at the gimmick's place (75m's ladders, Palutena's Temple's
ladder and spring: their model.nud at its origin) is moved there first (`copyparts.move_part`); then click to place
moves the part's middle to the spot and the gimmick by the same offset (`place_copied`'s `offset`). One undo step
(`Editor.copy_parts(..., gimmicks=)`). The dialog shows the check box only for a paired part, with what comes and
where it was read (`pairs.describe`); the list marks paired parts "gimmick: ...".

## The Miiverse template (1.12, `templates.py`, File > New from template)

A recipe on the user's own `stage/melee/Miiverse` (nothing of the game ships): the posts its code places left out
(`stc_frame_set`, `stc_messageboard_set` and the `dyr_*Motion_set` joints they follow: a stage clone would draw them at
the origin); the top platform's triangles split out of `stc_platform_set` into `stc_platform_top_set`
(`formats.nud_keep_triangles`: the other triangles made degenerate in each copy; triangle lists only), animated with
keys (`dyr_platform_top_set`, one bone at its middle) with `COL_00_PlatformC_through` bound to it; the keys Kalos's own
motion baked every 4 frames (linear between: the curve within a few hundredths), played **once** (2068 frames) and
**started by the logic**: timer 1 runs from the start for 10 s, and when it reaches 0 the animation restarts and timer
1 starts for 44.4667 s (2668 frames); the neutral light set written into its `render/light_set_param.bin` (the sets its
models use: set 0: light 1 white (h 0, s 0, v 1) at angles (-45, 0, 0), travelling (0, -0.707, -0.707): from the front
and above; lights 2, 3 off; light 4 the ambient, v 0.5; the set's fog colour black; values written in place with their
own types). The undo history starts after it; it is saved as a new stage clone.

**Kalos (traced, v288)**: its params block at stage `+0x1140` (`0x0245BAC8`), read by its deserializer `0x0245AD80`
(the hall platforms' values a 16-word run, format `0x10062240`). The update `0x0245DA00` is a phase machine (`+0x1978`,
the phase's time `+0x1968`): **phase 1** stays in the room for its time (the params list `+0x1140`, read at
`0x0245DA90`: the hall **600 frames**, each room **1500**), then picks the next room (a random room after the hall, the
hall after a room: `0x0245DAC0` - `0x0245DC18`); **phase 2** ends the room (the hall: at once, `0x0245C3B0` returns 1 at
`0x0245C514`: **no warning**); **phase 3** leaves it (`0x0245C78C`): the hall's two side platforms
(`stc_B00_YAKUMONO_bighall_surinuke_set`, its link at `+0x29D4`) **rise**: `0x0245C794`, speed **0.1** (`+0x1168`) the
first frame, then **+0.015** a frame (`+0x116C`), at most **5.0** (`+0x1170`), until **200** up (`+0x1158`): 158 frames,
accelerating (it never reaches 5.0); the model's matrix and the link moved together (`0x0245C5A8`: `0x03159248` and the
link mover `0x0315EF88`); **phase 4** rides to the next room (**150 frames**, `0x10062790`); **phase 5** arrives: back
in the hall the platforms **come down**, `0x0245D4D8`: from 200 at **4.0** a frame (`+0x115C`), **-0.041** a frame
(`+0x1160`), at least **0.2** (`+0x1164`), until 0: 110 frames, slowing (ease out); phase 6 settles. Kalos_stdat.bin's
values 1 - 13 hold them (the template reads the user's file when the data folder has Kalos; the traced values
otherwise). **Approximated**: the time the platforms stay up is the two rides and a room's time (150 + 1500 + 150 = 1800
frames); a room's own arrival, ending and leaving frames (each room's code: the fire room's platforms sink and rise, the
dragon's rise, the steel swords fall) are not added; the 200 rise takes the top platform out of Miiverse's view, as
Kalos's platforms leave theirs.

**Tests** (T2, `tests/v112_checks.py`): Kalos's code words and stdat values, the cycle (600 / 158 / 1800 / 110 / 2668),
the template on Miiverse's own folder (the parts, the split's triangles above / below the cut, the keys against the
curve frame by frame, the bound collision, the rule, the logic's preview restarting it at frame 600 and 600 + 2668, the
light set as the game builds it, no check errors, saved and read back); the window (`tests/v112_gui_test.py`: the
dialog, the template applied, screenshots 50 - 52).

## The 1.11 audit's fixes (1.12, `variants.py`)

The read-only audit opened every vanilla stage folder (138) in 1.11; 1.12 fixes, in its order:

1. **Town and City drew nothing**: its guests are skinned to a rest bone scaled to 0, whose inverse raised in
   `PartModel.skinned` and blanked `paintGL`. A singular / non-finite rest bone now takes its pseudo-inverse or the
   identity (`render.safe_inv`), bounds leave non-finite vertices out, and each part is drawn inside its own try (a
   failing part is left out and logged once: `gl._part_error`), in both renderers.
2. **Draw ranges** (traced): model.xmb's `draw_range` is read by `0x0315840C` (the string at `0x1016C130`), its digit
   mapped by the table `0x1016C11C` to the render layer the model is made in (`0x03305068` at `0x0315863C`, the layer at
   model `+0xEC`): ranges 0 - 6 -> layers **1, 2, 7, 12, 13, 14, 15**. The layers' pass settings (projection, depth,
   blending) are the renderer's, not traced further: the editor's far layer (drawn first, the depth cleared after it)
   is now **draw ranges 2 and 5 that are far by their geometry** (larger than 600 or wholly behind z -60:
   `variants.far_parts`); ranges 3 / 4 (layers 12 / 13: Battlefield's ring neon and grass, glows, effects) and near
   range-2 parts are drawn in the stage's pass, depth-tested, blended as their materials say. Test H keeps (Hyrule's
   `stc_BG_set` is far by its size), and a Battlefield neon / grass check is added.
3. **States drawn at once**: `variants.groups` finds parts drawn on top of each other (the same drawn bounds, or the
   same name but for a state word or a number, with overlapping bounds); one of each is shown, **View > Layout >
   States** picks which (`Editor.set_state`, the editor's view), and the checks warn that a stage clone draws every
   state at once. Each stage class's own first state was not read from its code (the first by name is shown).
4. **Bound collision**: drawn with its bone's transform at every frame, frame 0 too (`Viewport.game_xform` /
   `col_offset`); `scene.bound_part` resolves the stages' own links (`NAME__TAG__`, `NAME__BoneNN__`, with or without
   `dyr_`, `stage.link_name`), the joint from `__BoneNN__` when the lvd gives none (`scene.game_joint`).
5. **Render helpers** (draw range 6 = layer 15, BlendBufferMerge / BB_MERGE / shadow models): never drawn or picked,
   "stage code only" in the scene tree with the reason.
6. **Event overlays** (FX_fadein, colorplane, Whiteout, REVIVAL_WHITE, Look, Hikou): hidden by default (stage code
   only).
7. **Framing**: F frames the shown collisions where they are drawn and the spawns, inside the stage's camera range.
8. **Parts at the origin**: animated dys_ / dyr_ parts at the origin with nothing bound to them are hidden by default
   (`variants.at_origin`, through `placement.code_placed`).
9. A folder's .omo named after it is preferred; a texture id no part has is drawn neutral grey; a folder with no
   models says so when it opens.

Not done in 1.12 (1.13): the "texture id names 2 pictures" warnings on vanilla Omega folders, the simple view's
darkness against the game view (not confirmed), general-shape labels under their own toggle, other/StageEdit's
s01 - s05 subfolders, each stage class's first state from its code. Needs the game's own picture: Battlefield's night
neon, Omega skies, how dark Boxing Ring is, the stages' starting states.

## Editing (1.12): imports always seen, W / A / S / D, Q / E, points hidden by default

- **The import bug** ("a model doesn't appear unless it's Battlefield's size"): the import put the model's **own origin**
  at the spot (its translate), so a model whose geometry sits far from its origin (or one 100 x the stage, around the
  camera) landed out of view; the camera's planes (near dist / 200, far 40 x dist) and 1.12's far / state / helper
  rules were not the cause (imported, copied and split parts are never classed by them: `variants._own`). Now
  `Editor.import_model(..., at=)` puts the model's middle at the spot, the window frames and selects it
  (`MainWindow.after_import`, `frame_part`), and a model whose width is under 5 % or over 20 x the stage's gets a
  question with **Fit to stage** (`Editor.fit_to_stage`: 80 % of the stage's width, about its middle).
- **W / A / S / D** (`Editor.nudge_selection`; the viewport's keys, only while it has the focus): a part, a collision, a
  vertex, a spawn, a gimmick moved by Settings > Nudge distance (0: the snapping grid's step); nothing selected: the
  camera by Settings > Camera step. **Q / E** (`Editor.rotate_selection`, Stage > Rotate the selection): a part (what is
  under it in the scene tree with it), a collision, a gimmick turned about z through its middle by Settings > Rotate
  step (Shift: 90). The mode keys S / D / Shift+D became 1 / 2 / 3.
- **Hide by group's defaults**: a stage opened without a saved view (`hidden_groups` None) hides spawns, respawns, item
  spawners and Final Smash points (`groups.DEFAULT_HIDDEN`); Settings > View > Hide spawns and points
  (off: shown); a selected one is still drawn. Tests: `tests/v112b_gui_test.py` (G4).
- **Not in 1.12**: imported skeletons and animation clips as the part's .omo (Sm4shCloneTool 2.0's converter for stage
  parts): asked during 1.12, left for 1.13.


## 1.13: animated imports, the selection, attaching, the rotation sphere, picking, 75m (on Sm4shCloneTool 2.10)

No executable change (Sm4shCloneTool stays 2.10). Tests: `tests/v113_checks.py` (AN / LY / XD / MG / MS / RT / SE, python
-I) and `tests/v113_gui_test.py` (G5, the window).

### Which .omo the game plays (the generic stage)

`0x0315A678` turns a model's path into `animation/<folder>` and gives it to `0x0315A46C`, which builds the folder's
animation set (`0x031671C0` -> `0x031670CC`; the files: `0x03326EF4` walks the folder and hands every `.omo` (the string
at `0x1019347C`) and `.pac` (`0x10193484`) file to `0x03326740`). Each file is keyed by the CRC-32 of its name up to the
first `.` (`0x03326C90` cuts at the string `0x10193470`; the loop at `0x03326CD4`: start 0, the table `0x101992C0`, the
result inverted, i.e. `zlib.crc32(stem, 0xFFFFFFFF)`) in an ordered tree (`0x03329720`: `cmplw`, unsigned). The model's
player (`0x03158A70`) then plays motion **0** (`li r4, 0` at `0x03158AC4`, `bl 0x0330A590`), the tree's first entry
(`0x033277E4`: begin(), then n successors). So a stage clone plays the .omo with the smallest key: of the 148 vanilla
folders with several .omo, 101 play another one than 1.12 showed (Halberd's background: `dyr_Background_Loop`, not
`dyr_Background_set`). `stage.Part.animation` and `animimport.game_choice` follow the game; the editor writes one .omo a
part it animates (keys or clips), named after the folder.

### Animated imports (`animimport.py`)

- Reading: FBX and COLLADA through Sm4shCloneTool's converter's readers (`anim_import.load`: takes / clips, curves,
  pivots, pre / post rotations, spans), glTF by `animimport.GltfScene` (TRS nodes, LINEAR / STEP / CUBICSPLINE samplers,
  slerp) with the same node interface; `meshio` adds each mesh's node and its skin (FBX clusters: Indexes / Weights /
  Transform / TransformLink; COLLADA `<skin>`: bind shape matrix, joints, inverse bind matrices, vertex weights; glTF
  JOINTS_0 / WEIGHTS_0 and the skins' inverse bind matrices), the 4 heaviest weights a vertex.
- The skeleton: bone 0 the part's root (rest: the import's turn and move with the file's up axis), then every node that
  moves (animated in a clip, a skin's joint, a mesh on an animated node) and their parents, in the file's order; rest
  locals from the file (a joint's bind pose where the file has one), positions times the import's scale (the bones' own
  scale stays the file's: G = Imp x W x S(1 / s)).
- A clip: sampled at 60 frames a second from its start to its end (the converter's convention), each bone's local from the
  file, positions times the scale; the bones that leave their rest are written (the converter's "moved" rule) with the
  converter's `.omo` writer (`anim_import._omo`, the editor's head: version 1 / 3, the game's node kinds:
  `keyframes.game_readable` passes). The converter's matching step (a file onto a fighter's skeleton: 3 bones at least,
  a fitted convention) has nothing to match: the skeleton is the file's. The test runs `anim_import.convert` on the same
  file and skeleton: the same frames (worst 0.00013).
- Loop / Once: the game loops every count - 1 frames; a clip whose last frame differs from its first gets its first frame
  again (Loop); Once writes the clip as it is and the `_tag_ANM` point (z 1: Sm4shCloneTool 2.8 stops it at its end).
- Meshes: skinned -> bind 4 (u8 ids and weights summing to 255, tangents for the rigged vertex layout), at the bind pose
  in the model's space; on a moving node -> bind 8 on its bone (vertices in its space); others bind 0. The NUD header's
  bone range is the whole skeleton.
- Moving the part (`transform_rig`): a turn / move into the root bone's rest; an even scale k: every bone's position and
  the clips' position constants times k (`scale_omo`: the 16-bit keys untouched, nothing re-quantized), the vertices on
  bones times k, the still and skinned ones by the transform; an uneven scale refused. Its bound collisions are bound
  again where the move puts them.
- Collision from it (`Editor._rig_collision`): cut at rest bone by bone (a skinned triangle with its first corner's
  heaviest bone), each outline bound to its bone and put under the part. `scene.bind` (1.13) stores the points un-turned by
  a bone's rest turn / scale (the game applies it: `game_transform`), so they stay where they are drawn.
- Kept with the project: `parts`' `clips` in sm4sheasystageeditor.json (each clip's Loop / Once .omo, base64).

### The drawing settings (the user's report: "the layer doesn't move and isn't saved")

The cause: Properties' Layer combo always showed "(keep its own)" after a change (the panel reset it), the light set /
draw range / order / shadows fields waited for "Apply drawing settings", and 1.12's far-layer rule (`variants.far_parts`:
draw range 2 / 5 and far by geometry) kept a stage's own near part on the stage's pass after it was moved to a background
layer, so nothing changed on screen. The model.xmb was written and saved all along. 1.13: every field applies as it
changes (one undo step each), the Layer shows the part's own, a part whose layer was set (`Part.layer_set`, kept with the
project's notes as `layered`) is drawn on it.

### The selection's outline, box selection, several selected, attaching

- Outline (`gl.Renderer.outline`): the selected parts drawn into a mask (their whole silhouette), then a ring of the
  outline colour within 3 pixels of it (4.5 in high contrast) and a dark rim 1.5 pixels beyond, over the picture, in both
  views; selected collision lines, points, shapes and boxes in the same colour (`Theme.outline`).
- Box selection (`Viewport.box_nodes`): screen-space; left to right wholly inside (every point of a collision / shape,
  a model's 8 bounds corners), right to left touching (a point inside, an edge crossing; a model: any of its pixels in the
  box, from the ID picture); collisions, spawns / respawns, item spawners, shapes and points shown, models not on a
  background layer (draw range 0, 1, 3, 4) and not locked; Hide by group and the layout respected.
- Several selected (`Editor.transform_nodes`): the top ones (what is under a selected one moves with it) moved by one
  matrix; a drag of one of them previews the models and moves the 2D ones live, then is one undo step.
- Attaching (`Editor.attach / detach`): the scene tree's parenting (1.3) under a model: "baked" on a still model,
  "bound" on a part with a skeleton (a collision follows its bone in game, 1.4). Gimmick sections (damage shapes,
  general shapes and points: ladders, springs, water, hazards' rectangles) attach the same way: moved / turned with the
  model (`_carry`), deleted with it on request (`Editor.delete_part(with_attached=True)`: a spring's power point too),
  written where they are (the build takes the collision file as it is). Take parts' paired gimmicks are put under their
  copied model (`copy_parts`). Sm4shCloneTool 2.10's gimmicks are made once at the stage's start from their rectangles
  (stage_gimmicks.py: ladders, springs, water read once; no joint link): a gimmick on an animated model stays at the
  place it is written (the model's rest place in the editor), as the scene status says.

### The rotation sphere

Rings about the world axes at 1.25 x the gizmo's length (outside the arrows' tips, as 1.11's ring), sampled in 64 points; a point faces the camera when (p - c) .
(eye - c) >= 0 (front half: drawn bright, pickable). A ring's drag: the screen angle about the centre, signed by whether
the axis points at the camera (seen side on: the drag along the screen); the outer ring: about the axis toward the camera;
inside: free (axis = camera up x dx + camera right x dy, 0.5 degree a pixel). The turn is about the selection's middle,
`Rodrigues` (right-handed: +X tips the top toward the viewer, +Y turns +x away, +Z counter-clockwise), baked into the
vertices as every editor turn (the stage's files hold no part transform: model.xmb has none). Attached 2D things take the
turn's planar part (`scene.planar`: its even scale, its twist about z, where the middle goes): a tip about x / y leaves
their shape (collision is 2D in game).

### Picking (the user's report: "a model on a farther layer can't be clicked")

The cause: `Renderer.pick` drew every part in one depth pass while the view draws the far layer first and clears the
depth before the stage, and alpha-tested see-through materials at 0.02: where a far layer's geometry is nearer the camera
than the stage's (Battlefield's sky dome under its platform) or a nearly transparent glow covers a model, the click took
it. 1.13's pick draws an ID picture the way the view draws (`Renderer.id_image`: the far layer, depth cleared, the stage;
blended materials only where alpha >= 0.1, additive glows and hidden / faded meshes never). Alt+click: the pick again
with what was found left out.

### Parts a stage's code places or moves (75m first)

75m (`placement.xdonkey`, read in v288): the ladders at their records (1.12's `pairs.XDONKEY_LADDERS`, now applied to the
stage's own models); Donkey Kong at the stage table's `+0x12A8` (-91.5, 152, -9) (filled at `0x02569104`, the object
`0x0256EDB8` for model id 7 of the table `0x102FBDF8`, placed with vtable `+0xCC` at `0x02569A30`); the six lifts
`StageXDonkeyAshibaA`-`F` (`0x02569668` -> `0x0256FF9C`, class `0x0256FE60`, vtable `0x1006F8CC`): rails `+0x12C0` /
`+0x12D8` (x -91.507 / -11.507, y 147.5 to -4), phases 1, 1/3, 2/3, -1/3, -2/3, -1 (`0x1006E7B8`-`7CC`), speed the params'
`+0x1180` (the stdat's 17th value, 0.3; the code's default 0.2 at `0x1006E6D8`); each frame (`0x0256FFFC`): placed on the
first, then climbing (phase > 0) or going down at speed x the frame rate, past its rail's end hidden and put back at the
other end for a timer of 1.0 (`0x1006F8C0`) before it shows again: a period of 506 frames, simulated in float32
(`placement.XDonkeyLifts`) and drawn as six copies of the elevator model (`render.instance_mats`). Not traced: the fire
(its waypoints at `+0x13F8`), the score digits (`+0x12F0`), the 800: hidden. A model at a stage's origin (its middle on x = 0, its
foot or its middle on y = 0, smaller than 80, no collision point inside it, no collision bound to it; an animated one
whose own animation doesn't carry its middle more than 40 away: 1.12 took any change of its bounds for a flight, so 75m's
flickering fire stayed) is placed by its stage's code: hidden by default with a note (`variants.at_origin`; still models
only on the melee forms: the Omega forms and the other modes keep their geometry there), View > Show > Show code-placed parts at their origin shows them. Only on the vanilla stage (a stage
clone runs the generic stage, which draws them where their files put them). Not done (1.14): the other stages' code-moved
parts (the plan: run each stage's update in unicorn on the v288 code with a small engine fake, recording the parts'
joints a frame).

### The audit's leftovers

The game's own folders share texture ids between different pictures (Omega forms, Halberd, Pirate Ship, Galaxy, the
online training room): each folder's models take theirs from their own model.nut, so the check now only flags a copied
or imported part's. The general shapes' and points' labels have their own toggle (View > Show > Labels: general shapes
and points). other/StageEdit (the stage builder): its sets `s01`-`s05` (each `sNN/model/`, with the shared `common/`)
are parts one set at a time (View > Layout), every file of every set written back.


## 1.14: parts moved by a stage's code (emulated), enemies, gimmick looks (on Sm4shCloneTool 2.11)

Tests: `tests/v114_checks.py` (EM / KA / XD / AN / TR / PR / EN, python -I on the user's executable and stage folders)
and `tests/v114_gui_test.py` (G6, the window); Sm4shCloneTool's `tests/stage_enemies_test.py` (run_all's build 4).

### The stage's own code in an emulator (`ppcemu.py`, `stagesim.py`)

The user's question: "Can you make it so parts moved by code act the same in the viewport?" 1.13 did 75m by hand and hid
the other stages' code-moved parts. 1.14 runs each stage's own class (v288 `cross_f.rpx`, the user's file, read when a
stage opens) in unicorn for 3600 frames (60 s) against a small fake of the engine, records what its code does to its
models and grounds a frame at a time, and keeps that as the stage's **preview track** (the timeline plays and loops it).

**The machine** (`ppcemu.Machine`): the executable's sections mapped where the loader puts them (its `.bss` too), a
PowerPC 750CL (no AltiVec: the Espresso's paired singles, opcode 4 and 56 - 61, trap instead of running as AltiVec
instructions); unicorn reports a program exception at the instruction after the one that trapped, so the trap's
instruction is `pc - 4`; each paired single is done in Python on the floating-point registers (ps0) and a shadow of
their second halves (ps1): psq_l / psq_st (float pairs: GQR 0) and their indexed / update forms, ps_add / sub / mul /
div / madd / msub / nmadd / nmsub / sum0 / sum1 / muls0 / muls1 / madds0 / madds1 / sel / res / rsqrte / neg / mr /
abs / nabs / merge00-11 / cmpu / cmpo, dcbz_l (a register an instruction unicorn ran wrote since, lfs / fmuls / fadds
..., has ps1 = ps0, as the Espresso's single-precision instructions leave it); the prologues' self-merges (ps_merge10 fX, fX, fX) are nopped as the clone
tool's tests do. The heap allocators (`0x03374578`, `0x03374530`, `0x03376098`, `0x036C9350`) allocate from the
emulator's heap, the frees (`0x0337460C`, `0x03376198`, `0x033760C4`: the sized free, (heap, pointer, size)) do nothing;
the imports (found from the code's `R_PPC_REL24` relocations to import symbols) return 0 but memcpy / memset /
OSBlockMove / OSBlockSet; `std::terminate` and `abort` (`0x04AD396C`, `0x04AD3904`, `0x04ADC364`) stop the run with
the calls that led there. An engine object the fake doesn't make: low memory (0 - 0xFFFF) and the page below 0 are
mapped read-only, so a null object's fields read 0 and a write to one is skipped (the instruction after it runs; an
update form's base register still moves); a call through a null pointer returns 0; another unmapped read or write maps
a page of zeros (at most 4000 a call).

**The lifecycle** (traced): the stage manager makes the stage by its kind (`0x03163B3C`: the switch `0x03163BFC`, each
kind's class allocated with `0x03374578` and constructed; the battle's random numbers seeded there, `0x105759C0`
+0x20..+0x2C), then calls its vtable (at stage `+0x111C`, 8-byte entries) `+0x14` (load: the stage descriptor, its kind
at +0, its folder path at +0x38, and the resource slot; `0x031649F0`) and `+0x1C` (set-up, again until it answers 0;
`0x03164A58`); its first frame (`0x03165510`) `0x031420F0`, `+0x74`, `+0x7C`, the frame's slots, `+0x94`; every frame
`+0x2C` (update, f1 the frame rate), `+0x4C`, `+0x34`, `+0x54`, `+0x3C` (`0x03165574` - `0x031655D8`). `stagesim.Sim`
does exactly that, with the seed fixed (`SEED`).

**The fake engine**: the game's identity matrix (`0x10575910`, a `.bss` global its start-up fills; the models' and the
stages' code copy it) written in; the models list (`0x03140FC8` returns `0x10492EE8`; its guard `0x10492F18` set, so its own
constructor doesn't run): one model object per model folder, laid out as the game's model code reads it (its folder's
name at +0x90, which `0x03159238` returns and the stages' lookups `0x03141D2C` / `0x0315A380` compare; "model/<folder>"
at +8; the flags at +0x118, bits 12 / 13 shown; the matrix holder at +0xDC, its +8 the drawn instance, the world
matrix 3 x 4 at its +0x350 (`0x03159248` -> `0x032FF744`); no animation player at +0xF4: the editor plays the part's own
.omo). Copies a stage's code makes of a folder (`0x03142B48` -> `0x0315A380` -> `0x03158C0C`: a new model and drawn
instance, 0x860 bytes from `0x03305174`) are the game's own objects in the same list: 75m's six lifts, its twelve score
digits. Recorded each frame: every model of the list (its folder, its place among that folder's models), the drawn
instance's matrix (`0x032FF744(holder, matrix)` stood in: the 3 x 4 copied to +0x350) and whether it is shown
(`0x032FF68C(holder, on)` / `0x032FF668(holder)` stood in, per instance). The stage's files: the resource lookups
(`0x032D6F6C` the root, `0x032D7140(dir, out, path, flag)` and `0x032D7220(out, path, flag)` by path, `0x032D7880`
copy, `0x032D8B9C` data, `0x032D9060` size, `0x032D9A30` / `0x032D8E08` lock / unlock, `0x032D4200` / `0x032D4600`
release) answer with the stage folder's own files (its stdat, lvd, render params, model.xmb ...); the resource
registry (`0x102F70C0`) has a stage resource whose folder handle (+0x114) is the root. The lvd documents as the generic
set-up keeps them (`0x03147410`: stage `+0x1D0` a vector of 0x9C-byte records, `0x03151184` a record's constructor, its
+0 the holder (0x134 bytes, `0x03161670`) whose +8 is the document, parsed by the game's own `0x03161614(holder,
&resource)` from the file): `*NN.lvd` in order. The generic set-up's model loading (`0x03159BD0`, the shared
resource) and its per-frame light / colour setter (`0x02D1FFAC`, a thousand words a frame into render objects) return
at once; the base update `0x031415C8` (the models' animations and effects) returns 0. The ground manager is made as the
battle's load makes it (`0x02D47328`, its sizes, `0x02D48068`; its job object `0x033264FC` stood in), its handle pass
`0x02D4A758` runs after each frame, and every ground a stage's code makes (the maker `0x02D49F2C`'s return at
`0x02D4A068`) is recorded: its points each frame. Everything else runs as the game's code.

**The track** (`stagesim.Track`): the models the code moved, hid or copied (keys (folder, copy)), float32 world
matrices and shown flags a frame, the code's grounds' points a frame (NaN: off), the status (ok, or where and why the
run stopped: the frames before stay), the missing files the code asked for. **Cached** per stage in
`.sm4sheasystageeditor_tracks/` beside the settings file, keyed by the fake engine's version, the seed, the frames, the
executable's SHA-1 and every stage file's (a changed file or another executable makes a new one); never shipped.
**In the editor**: a game stage opened (not a stage clone: its game runs the generic stage) with Settings > Playback >
**Run the stages' own code** on (default), the unicorn module and a cross_f.rpx (the project's, else Settings > Paths):
from the cache at once, or made on a worker thread with its progress (Cancel keeps nothing). `placement.track_poses`
gives each moved / hidden / copied part `stage_pose['instances']` (a frame -> its copies' matrices, None hidden): both
views draw it so, every copy; the parts 1.13 hid as code-placed or at the origin that the track now moves are shown
(`Editor.attach_track`), the rest stay hidden. The timeline gets "Stage code (emulated): N part(s), M collision(s)" as
long as the track; the hazards' view gets the group "Collision the stage's code makes (emulated)" (solid lines, labelled).
Properties (the scene tree's reason) says: moved by the stage's own code, run in an emulator for N frames, fixed random
seed, no fighters, no items.

**Fixed and left out**: the battle's random numbers start from a fixed seed (a stage that rolls dice picks as it would
with that seed); there are no fighters, items or enemies (a stage whose code follows fighters, waits for one to stand
somewhere or reacts to hits does what it does with nobody there); the stage's lvd collisions aren't made into grounds
and links (a link its code moves, Kalos's platforms' collision, isn't moved in the preview: the model is); model
animation players, effects, sounds and the camera aren't made (the editor plays the part's own .omo; a stage whose
code picks which animation plays, or a material frame (75m's digits), shows its files' first).

### Checked against the hand-traced numbers (v114_checks KA / XD / AN)

- **Kalos** (1.12's trace of `0x0245C794` / `0x0245D4D8`): the hall platforms start up at track frame 603 (the hall's
  600 frames from the set-up's first frame), rise exactly as `templates.kalos_rise()` (158 frames, worst 0.00011), come
  down exactly as `kalos_return()` (110 frames, worst 0.00029), and stay up **2257 frames** with the fixed seed: 1.12
  approximated 1800 (two rides and a room's 1500); the difference is the room's own arrival / ending / leaving frames.
- **75m** (1.13's simulation of `0x0256FFFC`): the six lifts are where `placement.XDonkeyLifts` puts them on every frame
  8 - 3592 (frame offset 0, total difference 0.0000); their six floors (the grounds its code makes) move with them, 4.0
  above each lift's model; the ten ladders at their records (1.12), Donkey Kong at x -91.5, y 152 (1.13) but z **-36**
  (1.13 read -9 from the stage table: its code adds its own depth).
- **Palutena's Temple** (1.12's stdat reading): its spring at (-211.5, 141.3) and its ladder at (279.5, 233), z -3.

### Coverage (every vanilla stage folder: 138)

Each folder's track made from v288 and the user's own files (3600 frames, the fixed seed), then the read-only audit of
1.11 - 1.13 run again on all 138 (the window's own load, the track applied). **86** folders' own code runs to the end
(their parts drawn as it moves them), **50** have no code of their own to run (the generic stage, or a folder that is no
stage kind: drawn as their files say), **2** not yet (each with its blocker). "Left" is what the audit still finds at
the origin (hidden by default, 1.13's rule: a model whose every recorded matrix is flat, placed from something the
stand-in engine doesn't make, a joint or a fighter, is left to that rule too). "Checked" are the three stages compared
with the hand-traced numbers frame by frame; the others ran to the end but weren't compared with the game.

| stage | preview | what its code moves / makes | left hidden or at the origin (1.13 rule) |
|---|---|---|---|
| end/64Jungle | as its code moves it | 2 part(s), 1 collision(s) | - |
| end/Angeland | files only | the generic stage: nothing its code moves | - |
| end/Assault | as its code moves it | 8 part(s), 1 collision(s) | dyr_arwin_jet01_const_set, dyr_arwin_jet02_const_set, dyr_arwin_jet03_const_set |
| end/BattleField_f | as its code moves it | 0 part(s), 1 collision(s) | stc_a_surinuke_set |
| end/Cave | files only | the generic stage: nothing its code moves | - |
| end/Colloseum_f | files only | the generic stage: nothing its code moves | - |
| end/DKReturns | files only | the generic stage: nothing its code moves | dyr_Bird_L_set |
| end/DuckHunt | files only | the generic stage: nothing its code moves | - |
| end/DxOnett | files only | the generic stage: nothing its code moves | - |
| end/DxShrine | files only | the generic stage: nothing its code moves | - |
| end/DxYorster | as its code moves it | 0 part(s), 1 collision(s) | - |
| end/Galaxy | as its code moves it | 3 part(s), 1 collision(s) | - |
| end/Gamer | files only | the generic stage: nothing its code moves | - |
| end/Gw3 | files only | the generic stage: nothing its code moves | - |
| end/Hyrule64_f | files only | the generic stage: nothing its code moves | - |
| end/Kalos | files only | the generic stage: nothing its code moves | - |
| end/MarioKart | files only | the generic stage: nothing its code moves | - |
| end/MarioMaker_f | as its code moves it | 32 part(s), 1 collision(s) | - |
| end/MarioU | as its code moves it | 3 part(s), 1 collision(s) | - |
| end/Metroid | files only | the generic stage: nothing its code moves | - |
| end/Midgar_f | as its code moves it | 0 part(s), 1 collision(s) | - |
| end/Miiverse | as its code moves it | 5 part(s), 1 collision(s) | - |
| end/Pacland | files only | the generic stage: nothing its code moves | - |
| end/PeachCastle64_f | files only | the generic stage: nothing its code moves | - |
| end/PikminU | as its code moves it | 0 part(s), 1 collision(s) | - |
| end/Pilotwings | as its code moves it | 15 part(s), 1 collision(s) | - |
| end/PunchOut | as its code moves it | 6 part(s), 1 collision(s) | - |
| end/PunchOut2 | as its code moves it | 6 part(s), 1 collision(s) | - |
| end/Pupupuland64_f | files only | the generic stage: nothing its code moves | stc_surinuke_set |
| end/Skyward | files only | the generic stage: nothing its code moves | - |
| end/StreetFighter_f | as its code moves it | 1 part(s), 1 collision(s) | - |
| end/Umbra_f | files only | the generic stage: nothing its code moves | dyr_fix_hari_set |
| end/Village2 | as its code moves it | 9 part(s), 1 collision(s) | - |
| end/WiiFit | as its code moves it | 4 part(s), 1 collision(s) | - |
| end/Wily | files only | the generic stage: nothing its code moves | - |
| end/Windyhill | files only | the generic stage: nothing its code moves | - |
| end/Wrecking | files only | the generic stage: nothing its code moves | - |
| end/Wufu | as its code moves it | 21 part(s), 1 collision(s) | - |
| end/XDolpic | files only | the generic stage: nothing its code moves | - |
| end/XDonkey | files only | the generic stage: nothing its code moves | - |
| end/XEmblem | as its code moves it | 0 part(s), 1 collision(s) | - |
| end/XFzero | as its code moves it | 0 part(s), 1 collision(s) | - |
| end/XHalberd | as its code moves it | 0 part(s), 1 collision(s) | - |
| end/XKart | as its code moves it | 8 part(s), 1 collision(s) | - |
| end/XMansion | files only | the generic stage: nothing its code moves | - |
| end/XMarioPast | files only | not a stage kind (an unused / parameters folder) | - |
| end/XNorfair | files only | the generic stage: nothing its code moves | - |
| end/XOldin | files only | the generic stage: nothing its code moves | - |
| end/XPalutena | files only | the generic stage: nothing its code moves | - |
| end/XPirates_f | as its code moves it | 2 part(s), 1 collision(s) | dyr_eff_ShipShibuki_set |
| end/XStadium | as its code moves it | 0 part(s), 1 collision(s) | - |
| end/XStarfox | as its code moves it | 0 part(s), 1 collision(s) | - |
| end/XVillage | as its code moves it | 4 part(s), 1 collision(s) | - |
| end/XenoBlade | as its code moves it | 0 part(s), 1 collision(s) | - |
| end/YoshiU | as its code moves it | 0 part(s), 1 collision(s) | - |
| final/bayonetta | files only | not a stage kind (an unused / parameters folder) | - |
| final/captain | files only | not a stage kind (an unused / parameters folder) | - |
| final/duckhunt | files only | not a stage kind (an unused / parameters folder) | - |
| final/gekkouga | files only | not a stage kind (an unused / parameters folder) | - |
| final/kamui | files only | not a stage kind (an unused / parameters folder) | - |
| final/rockman | files only | not a stage kind (an unused / parameters folder) | - |
| final/shulk | files only | not a stage kind (an unused / parameters folder) | - |
| melee/3DLand | files only | not a stage kind (an unused / parameters folder) | - |
| melee/64Jungle | as its code moves it | 5 part(s), 2 collision(s) | - |
| melee/Angeland | as its code moves it (checked: 1.12 stdat) | 8 part(s), 22 collision(s) | - |
| melee/Assault | as its code moves it | 40 part(s), 18 collision(s) | - |
| melee/BattleFieldL_f | as its code moves it | 0 part(s), 0 collision(s) | - |
| melee/BattleField_f | as its code moves it | 0 part(s), 0 collision(s) | - |
| melee/Cave | as its code moves it | 7 part(s), 6 collision(s) | - |
| melee/Colloseum_f | as its code moves it | 15 part(s), 5 collision(s) | - |
| melee/DKReturns | as its code moves it | 24 part(s), 12 collision(s) | - |
| melee/Default | files only | not a stage kind (an unused / parameters folder) | - |
| melee/DuckHunt | as its code moves it | 13 part(s), 1 collision(s) | - |
| melee/DxOnett | as its code moves it | 5 part(s), 4 collision(s) | - |
| melee/DxShrine | as its code moves it | 0 part(s), 0 collision(s) | - |
| melee/DxYorster | as its code moves it | 1 part(s), 9 collision(s) | - |
| melee/End_f | as its code moves it | 60 part(s), 30 collision(s) | dyr_hajimari_core_set |
| melee/Galaxy | as its code moves it | 3 part(s), 0 collision(s) | - |
| melee/Gamer | as its code moves it | 109 part(s), 8 collision(s) | - |
| melee/Gw3 | as its code moves it | 60 part(s), 19 collision(s) | - |
| melee/Hyrule64_f | as its code moves it | 3 part(s), 0 collision(s) | - |
| melee/Kalos | as its code moves it (checked: 1.12 trace) | 69 part(s), 20 collision(s) | - |
| melee/MarioKart | as its code moves it | 32 part(s), 40 collision(s) | - |
| melee/MarioMaker_f | as its code moves it | 0 part(s), 11 collision(s) | - |
| melee/MarioU | as its code moves it | 41 part(s), 59 collision(s) | dyr_S01_plants_set |
| melee/Metroid | as its code moves it | 4 part(s), 4 collision(s) | - |
| melee/Midgar_f | as its code moves it | 39 part(s), 10 collision(s) | - |
| melee/Miiverse | as its code moves it | 5 part(s), 0 collision(s) | - |
| melee/Pacland | as its code moves it | 27 part(s), 70 collision(s) | dyr_Y_S03_fairy_set |
| melee/PeachCastle64_f | as its code moves it | 1 part(s), 4 collision(s) | - |
| melee/PikminU | as its code moves it | 10 part(s), 13 collision(s) | - |
| melee/Pilotwings | as its code moves it | 30 part(s), 10 collision(s) | - |
| melee/PunchOut | as its code moves it | 11 part(s), 1 collision(s) | - |
| melee/PunchOut2 | as its code moves it | 11 part(s), 1 collision(s) | - |
| melee/Pupupuland64_f | files only | the generic stage: nothing its code moves | - |
| melee/Skyward | as its code moves it | 27 part(s), 55 collision(s) | - |
| melee/StreetFighter_f | as its code moves it | 1 part(s), 0 collision(s) | - |
| melee/Umbra_f | files only | the generic stage: nothing its code moves | dyr_fix_cam_RZ_dammy_set, dyr_fix_hari_set |
| melee/Village2 | as its code moves it | 70 part(s), 5 collision(s) | - |
| melee/WiiFit | as its code moves it | 5 part(s), 3 collision(s) | - |
| melee/Wily | as its code moves it | 22 part(s), 10 collision(s) | - |
| melee/Windyhill | as its code moves it | 3 part(s), 8 collision(s) | - |
| melee/Wrecking | as its code moves it | 11 part(s), 40 collision(s) | - |
| melee/Wufu | as its code moves it | 34 part(s), 35 collision(s) | - |
| melee/XDolpic | as its code moves it | 16 part(s), 31 collision(s) | - |
| melee/XDonkey | as its code moves it (checked: 1.13 simulation) | 19 part(s), 6 collision(s) | - |
| melee/XEmblem | as its code moves it | 17 part(s), 14 collision(s) | - |
| melee/XFzero | as its code moves it | 38 part(s), 26 collision(s) | - |
| melee/XHalberd | as its code moves it | 7 part(s), 6 collision(s) | - |
| melee/XKart | as its code moves it | 9 part(s), 0 collision(s) | - |
| melee/XMansion | as its code moves it | 7 part(s), 10 collision(s) | - |
| melee/XMarioPast | files only | not a stage kind (an unused / parameters folder) | - |
| melee/XNorfair | as its code moves it | 8 part(s), 8 collision(s) | - |
| melee/XOldin | as its code moves it | 6 part(s), 3 collision(s) | - |
| melee/XPalutena | as its code moves it | 38 part(s), 21 collision(s) | - |
| melee/XPirates_f | as its code moves it | 16 part(s), 13 collision(s) | dyr_StgPirates00K_shadowOnly_set, dyr_StgPirates00S_set, dyr_StgPirates00_set |
| melee/XStadium | as its code moves it | 25 part(s), 20 collision(s) | - |
| melee/XStarfox | as its code moves it | 9 part(s), 4 collision(s) | - |
| melee/XVillage | as its code moves it | 51 part(s), 1 collision(s) | - |
| melee/XenoBlade | as its code moves it | 9 part(s), 8 collision(s) | - |
| melee/YoshiU | as its code moves it | 36 part(s), 13 collision(s) | dys_m2_obj |
| other/Allstar_f | as its code moves it | 7 part(s), 0 collision(s) | - |
| other/Allstar_f_append | files only | not a stage kind (an unused / parameters folder) | - |
| other/Battlefieldk_f | as its code moves it | 1 part(s), 2 collision(s) | - |
| other/Bomb_f | not yet | a call ran longer than 30 s (a loop on what the fake engine left out; calls 03118C20 < 03118BF4 < 02A89EC8 < 02A8B71C < 02A8C5A8 < 01000000) | - |
| other/Homerun_f | as its code moves it | 4 part(s), 2 collision(s) | dyr_NUMBER_O_OBJ_set |
| other/OnlineTraining_f | files only | the generic stage: nothing its code moves | - |
| other/Playable_roll_f | as its code moves it | 1 part(s), 0 collision(s) | - |
| other/PrePlay_f | files only | the generic stage: nothing its code moves | - |
| other/RushL_f | files only | the generic stage: nothing its code moves | - |
| other/Rush_f | as its code moves it | 28 part(s), 1 collision(s) | - |
| other/StageEdit | as its code moves it (1.15: its lvd under common/param, its module's tables; an empty built stage) | 0 part(s), 0 collision(s) | - |
| other/fig_disp_f | files only | the generic stage: nothing its code moves | - |
| other/fig_get | files only | the generic stage: nothing its code moves | - |
| other/fig_photo1 | files only | the generic stage: nothing its code moves | - |
| other/fig_photo2 | files only | the generic stage: nothing its code moves | - |
| other/fig_photo3 | files only | the generic stage: nothing its code moves | - |
| other/fig_photo4 | files only | the generic stage: nothing its code moves | - |

The audit, 1.13 -> 1.14: stages with parts at the origin **33 -> 13** (parts **122 -> 18**); stages with state / variant
parts drawn at once (stacked) **30 -> 19** (parts 256 -> 153: a stage's code shows one state at a time); no new part at
the origin, no folder failing to load. The blockers: Bomb_f (Target Blast) loops on its own state machine's wait for
what the stand-in leaves out (30 s a call, `0x03118C20` < `0x02A89EC8`); StageEdit (the stage builder) reads its
stage's lvd records, which a stage made of sets (`s01` - `s05`) has under its sets, not under `param/`.

### Enemies (Stage > Add gimmick > Enemies; Sm4shCloneTool 2.11)

The user's request: "please add the enemies option". What spawning enemies on a stage clone takes (traced; the clone
tool's notes, "2.11: stage enemies", have the words):

| kind of enemy | what makes them in the game | on a stage clone (1.14 / 2.11) |
|---|---|---|
| the Master Fortress minions: Plasma Wisp 0x57, Darios 0x58, Stalfos 0x59, Zima 0x5A | the EnemyManager in category sm / ml (Classic's Master Fortress), their behaviours `0x026CF4DC`, `0x026CBA64`, `0x026D1DFC`, `0x026D6834` | **yes**: the manager made for the clone (category sm: the sm accessor has their params), their resources requested, spawned by the stage file's spawns |
| the stage bosses: Yellow Devil 0x5B, Ridley 0x5E, Metal Face 0x5F, Nabbit 0x60 | the manager in category ml on their stages (0x1C, 8, 0x13, 3), each stage's code spawning its boss (Pyrosphere `0x024B4248`) | **yes**: category ml, the boss's resources requested, spawned as Pyrosphere spawns Ridley; their behaviours away from their own stages are unconfirmed |
| Master Hand, Crazy Hand, the Master Core forms (0x50 - 0x56) | Classic's boss round and the Master Core battle (End_f's enemy generators, its arena), their own sequences | no: they need their battles' own set-up and end (life bars, the battle's end on their defeat), not the enemy manager alone |
| Smash Run's enemies (3DS kinds below 0x50) | none on Wii U (the behaviour factory `0x02DB94CC` has 17 cases, kinds 0x50 - 0x60) | no: their 3DS behaviours would have to be ported (an executable part per enemy) |
| a stage's own enemies (PAC-LAND's ghosts, Wrecking Crew's Eggplant Men, Find Mii's) | their stage classes' code | no: a stage clone runs the generic stage, not those classes |

The editor's side: an enemy spawn is two general points (`_tag_ENMnnnn_<Kind>` the place, z below 0 facing left;
`_tag_ENSnnnn` its values: x the interval in frames, y at most this many of the kind alive (1 - 8), z the first delay),
made by `Editor.add_enemy`, edited in Properties (Interval, At most, First after, Facing; the kind by its name),
attachable like the other gimmicks, read back by Sm4shCloneTool 2.11 (`stage_enemies.spawns_of_lvd`). The checks: a
spawn naming no such enemy, the minions mixed with a boss (a battle's manager has one category), more than 32 spawns
(errors), and on a game stage a note that only stage clones make them.

### Gimmick looks (`presets.py`, Stage > Add gimmick > Ladder / Spring / Water, Hazards > Conveyor)

The user's request: "make 'add gimmick' have several options from stages that use it to display a model / textures /
animations with a preview from that gimmick ... and make the option to not have a model / texture / animation attached
readily and easily accessible". A dialog lists **No model (gimmick only)** first (chosen: the gimmick alone, as before),
then the looks of the stages that have one (greyed when the stage isn't in the game data folder), each previewed (the
Take parts preview's renderer) fitted to the gimmick's rectangle, the rectangle drawn over it (Box):

| gimmick | look | the stage's model | fitted |
|---|---|---|---|
| ladder | 75m | `stc_HASIGO_03_set` (1.12's pair: its records) | stretched to the rectangle |
| ladder | Palutena's Temple | `stc_Ladder_set` (1.12's pair: its stdat) | stretched |
| ladder | Wrecking Crew | `stc_hashigo_set` (one ladder tile) | stretched |
| spring | Palutena's Temple | `dys_Spring_set` (1.12's pair) | its foot on the bottom, scaled evenly to the width |
| spring | Windy Hill | `dys_spring_skin_set` (its code makes the spring with no model) | as above |
| spring | PAC-LAND | `dyr_Y_S02_jumpBoard_set` (its jump board; its code makes the spring with no model) | as above |
| water | Delfino Plaza | `stc_XDolpic_Suimen_set` (1.12's pair: its water area) | its width to the water's, its top on the water's top |
| conveyor | Mario Maker | `stc_Land_Ground_07_A_M1_Conveyor_set` (1.12's pair) | its width to the belt's, its top on the floor line |

Adding one (`Editor.add_gimmick_preset`, one undo step): the gimmick as before, the look's model copied from the game
data folder (Take parts' copy: its textures, materials and animation, texture ids made unique), its vertices fitted
(`presets.fit_matrix`, baked as every editor move: a skinned model is fitted in its model space, its bones aren't
scaled), the gimmick attached to it (1.13: moved, turned, deleted with it). Pirate Ship's waves were left out (an
animated model on its bones: a fit of its drawn bounds doesn't carry to its bone-space vertices).

## 1.15: Stage Builder parts, as the game's own Stage Builder makes them (on Sm4shCloneTool 2.11, unchanged)

The user's request: "please add stage builder parts to work with as they work in the game's stage builder". Tests:
`tests/v115_checks.py` (GR / BL / SE / ED / MK / SV, python -I on the user's executable and stage folders) and
`tests/v115_gui_test.py` (G7, the window, screenshots 67 - 76). Code: `builder.py` (the game's facts, the items, strokes
-> outlines -> the game's collision, the block format, the looks' meshes), `buildmake.py` (what the items make in the
stage), `editor.py` (`builder_*`), `stagesim.py` (`builder_run`: StageEdit's own code with a built stage),
`gui/builderpanel.py` (the palette, the viewport's side, Properties).

### What the game's Stage Builder is (v288, read in its code)

- **The stage**: StageEdit, stage kind 0x64 (class ctor `0x0264A8BC`, 0x1148 bytes). Its set-up `0x0264ACA4` loads
  `stage/other/StageEdit/common/param/StageEdit_stdat.bin` (`0x0264A438`, its deserializer `0x0264A270`), the size's
  collision file (`common/param/StageEdit00/01/02.lvd`: small / medium / large; their camera, blast zone, respawns and
  Final Smash points; no collision: it is made from the drawing), and makes the **builder object** at stage `+0x1140`
  (`0x0260C75C(0, stdat, stage)`, 0x670 bytes): the 26 shader models the stdat names (`shader/model/stc_shader_*`), the
  set's textures (`s%02d/textures/s%02d_top%02d_type%d%d.nut`, `_side..`, `_sideBar..`, `damageFloor.nut`: the
  format strings at `0x1008283C` ..), the part models of `common/model` (`0x0260D72C`: `dyr_Cannon_set`,
  `dyr_Cannon_s_set`, `dys_SpringSmall_set`, `dys_SpringBig_set`, `stc_MovingFloorSmall_set`, `stc_MovingFloorBig_set`,
  `stc_CannonWheel_set`, `stc_CameraSpace_set`, `stc_DeadSpace_set`, `stc_sampleRing_set`: the pointer table
  `0x102FC810`) and its sub-objects (`+0x62C` .. `+0x644`; `+0x63C` the document, `0x02635878`).
- **Sets** s01 - s05 (Sky islands, Mountains, Sky and city, Space, Walls: each its background models, lights and the
  looks' textures), **sizes** small / medium / large (camera -150..150 / -180..180 / -230..230; the canvas the stdat's
  values 71 - 83 give: x -230..230, y -130..80 / -260..260, -150..110 / -310..310, -180..160), the **music** (below).
- **The built stage** comes from the holder at `[0x102F7A74]` (`0x0264FA78` fills it: a 0x240-byte header whose
  `+0x1F0` is the block's size, copied to `+0x80`; `'SEDB'` at `+0x40`; `+0x26A` the size, `+0x26B` the set (`0x0264F9B0`
  / `0x0264F9E0`), `+0x26C` the music (`0x0264F9E8`; 0x5D1 without one), **the block** (at most 0x2800 bytes,
  `0x0264FAC4`) at `+0x440`, `+0x2C40` loaded). After the stage's set-up the stage manager (`0x03164908`, for kind 0x64)
  asks the stage for its builder (vtable `+0x154`), loads the block into it (`0x0260F20C` -> `0x026386E8`) and builds
  (`0x0260EB78(b, 1)`: the grounds' and the lava's collision, `0x026378E0`; the collision pools are fixed: 60 grounds,
  510 lines, 570 vertices, 120 ledges, `0x0264B228`). At the match's start (`0x0264AF60`) `0x0260EB78(b, 2)` makes the
  gimmicks (`0x026379C0`: moving floors, cannons, springs) and `0x0260EE38` the ledges (`0x02637CAC`).
- **The block** (`0x026386E8`): u32 version (0: a ground has no last word), u32 n and n x (u32 id, f32 x, f32 y) (kept
  at the document's `+0x51C`; what reads it was not found), u32 m, m u32 offsets (from the block's start) to the
  objects; each object a 12-byte head (u32 category, u32 id, u32 type: `0x026133FC`) and its own words (the classes'
  vtable `+0x2C` reads, `+0x24` writes). The factory `0x02638360` (13 types, at most 300 objects):

| type | what | class (vtable) | its words | made in game |
|---|---|---|---|---|
| 0 - 4 | ground, looks 1 - 5 | `0x02616D14` (`0x100835CC`) | u32 count, the outline's points (at most 500, closed), u32 count of attachments (each u32 a lava's id, u32 k, k x 6 words), version 1: one more word | its collision (`0x02619C48`, below); the 5 types draw with the look's textures, their collision is the same (run in the emulator for all 5) |
| 5 / 6 | moving floor small / big | `0x0263D4B8` (`0x10083C8C`) | u32 its size (0 / 1), start x, y, end x, y | `0x0263DEB4`: a 2-point floor line from the table `0x104FABD0` (filled by the static constructor `0x0263EFCC`): -15 .. 15 (30 wide) / -50 .. 50 (100 wide), attribute 0x2000 (with the floor's 0x800: 0x2800), normal up; `0x0263E0C8` makes it a ground (`0x02D49F2C`) and its mover (`0x025F9CB8`, its speed from the builder's table `+0x158`: **0.2 / 0.15 a frame**, the stdat's list); a copy of `stc_MovingFloorSmall_set` / `Big` (`0x0260FB54` -> `0x03142B48`) |
| 7 / 8 | lava | `0x02632C98` (`0x1008397C`) | u32 count, its outline (closed) | a ground carries the lava covering it in its attachment list (the editor writes none: alone, a lava object changes nothing in the emulated build); its texture `damageFloor.nut`. 8: the same class and words, what differs wasn't found |
| 9 / 10 | cannon small / big | `0x02611AF0` (`0x1008309C`) | x, y, its angle (radians) | `dyr_Cannon_s_set` / `dyr_Cannon_set` copied, turned about z by its angle (emulated); its runtime (`0x025F8ED0` ..) sends the fighter gimmick events 5 / 0xD |
| 11 / 12 | spring small / big | `0x0263F494` (`0x10083E5C`) | x, y | `0x0263FCF0`: its runtime `0x025FA254` (0xD0 bytes; an area 12 x 12, its middle 6 above the point), on contact `0x025FA474` sends event **0x1B** (GconEventSpring's) with the power `+0xC` of its stdat block: **5.0 / 6.5** |

- **The stdat** (`StageEdit_stdat.bin`, 431 values): the 26 shader models, 3 size blocks, the canvases, 9 colours, 5 x 4
  and 5 x 3 integer lists, the sizes' camera / blast boxes, the **lava attack** (damage 10, angle 361, growth 70, set 0,
  base 70: values 291 - 295; where the game applies it was not traced), **two cannon attacks** (damage 4 / 8, angle 363,
  growth 80, set 0, base 70: values 307 - 336), **two spring blocks** (12, 12, 120, 5.0 / 6.5, 0.075, 0.025, 0.025, 0, 6,
  100, 124, 121, 60), the moving floors' speeds (0.2, 0.15), and blocks not identified.
- **The grounds' collision** (`0x02619C48`, run in the emulator; v115_checks GR compares on 19 outlines of 17 shapes): the outline
  closed; a line is a floor less than 50 degrees from up (48.4 is, 50 isn't), a ceiling within 20 degrees of down (16.6 is,
  22.2 isn't), else a wall; a floor run's end where the outline turns by 40 degrees or more is a **corner**: the run's 5
  units there and the wall's 4 units under it split off and marked (+0x1000), a ceiling meeting it given a 1-unit wall;
  then lines shorter than 1 go (the game walks its list clockwise from its start and drops a short line's end; at the
  list's start it drops the other end); attributes 0x800 floor, 0x400 ceiling, 0x100 / 0x200 right / left wall.
  **Ledge places**: a corner over a wall going down to something not a floor (the document's `+0x510`, 0x18 bytes: the
  ground, the place, the side, the line, a flag); `0x02637CAC` makes a ledge (`0x02D4A42C`) only where the flag `+0x14`
  is 1, which nothing set in the emulated build: whether the game's builder stages have these ledges in a match is
  **unconfirmed** (the editor writes them; Properties: Ledges). A round pen's ends are no corners (the game's lists
  have none there either).
- **The pens** (their widths and shape in the game's edit scene, StageMakeEditScene) were not found: the editor's pens
  are its own (2 / 5 / 10 radius, round or square ends). Overlapping objects: the game's reader refuses a block whose
  grounds overlap (load 0 in the emulator).
- **The user's own saves**: the block's format is read and written (`from_block` / `to_block`; the holder as the game
  keeps it in memory, `read_holder`), and the game's own reader loads the editor's blocks (BL). The save file's
  container on the Wii U (where the stage blocks sit in the save folder, its header) wasn't traced and no save was at
  hand: **Stage Builder > Open block...** reads a bare block or a holder dump; a save file itself would need that
  container read first.

### The emulated StageEdit (`stagesim.builder_run`, and its coverage)

1.14 stopped on StageEdit (its lvd under `common/param`, not `param/`). 1.15: `Sim.lvd_records` also takes a set
stage's `*/param/*.lvd`; for kind 0x64 the static constructors of the builder's code (`0x025F0000` .. `0x02652000`, the
executable's table `0x102F37E4` .. `0x102F66F4`) are run first (its tables: the moving floors' offsets are zeros without
them, and the outline code's results differ); with a block, the holder is filled, the builder loaded and built as the
stage manager does (its readiness check `0x02636FF8`, start spots in the camera range the stand-in engine leaves empty,
passed by its own flag `+0x47B`), and the match's start run before the first frame. StageEdit's preview (an empty built
stage) now runs ("as its code moves it": nothing moves).

### In the editor

- **The palette** (Stage > Stage Builder parts, B; View > Panels > Stage Builder; a panel on the right under
  Properties, hidden until asked for): the set, the size (and "Use its boxes": the size's StageEdit0N.lvd camera box,
  blast zone and respawns), the tools (Select, Ground, Lava, Erase, Floor /
  Big floor (moving floors: press at the start, drag to the end), Spring / Big spring, Cannon / Big cannon (drag the way
  it shoots)), the 5 looks (their textures' swatches), the pen (width, round / square ends), the builder's grid snap (5),
  the items, Delete, Make again, Open block..., Save block..., the counts against the game's limits.
- **The viewport**: drawing with the pen (a press, a drag, a release: a stroke; it joins the ground of its look it
  touches, else a new ground; the eraser cuts every ground and lava it touches), the items' outlines and places, a
  moving floor's path (its start, its end square: drag it), a spring's area and power, a cannon's way; in Select, an
  item is dragged (one undo step). Esc puts the tool down.
- **The items** (`scene.data['builder']`: in undo and the project's notes): ground (its strokes, its look, Ledges), lava
  (its strokes), moving floor (size, start, end), spring (size, place), cannon (size, place, angle); an item read from a
  block keeps its outline (`poly`), drawn on / erased like strokes. Strokes become outlines as the game's are: joined on
  a 0.5-unit raster in order (an erase after a draw, a draw after an erase), the outer loops (marching squares), holes
  filled (a ground is one outline: an info check), simplified to at most 500 points.
- **What they make** (every edit makes them again, one undo step; named `COL_SB_*`, `*_sb_*`):
  - a ground: a closed collision per outline as the game's code makes it (`game_outline`), its ledges, its look's model
    (`stc_sb_lookN_set`: the front with the side texture, the floor lines' top band with the top texture through a depth
    of 30, the other sides' sides, the set's rim strip under the floors where the set has one; the textures from the
    user's `stage/other/StageEdit/sNN/textures`, a repeat every 40 units: **approximated**, the game draws its own mesh
    with its shader models);
  - lava: the ground lines it covers lava floors (kind 0x13) and the stage clones' lava attack set to the builder's
    (Stage > Damage floors: 1.7's), its model (`stc_sb_lava_set`, `damageFloor.nut`);
  - a moving floor: `stc_MovingFloorSmall/Big_set` copied (`dyr_sb_floorNNN_set` once keyed), its 30 / 100 drop-through
    floor line bound to it, keys back and forth (ping-pong) to where the game turns back: it steps its speed a frame and
    turns on the first step at or past the end (K = ceil(distance / speed) frames, a step past the end at most: BL
    compares 600 frames, worst 0.0000); on a stage clone the clone tool's stage motion moves it (1.4 / 1.5);
  - a spring: GconEventSpring (1.7) 12 x 12 over its place with the power 5.0 / 6.5 (the same event 0x1B as the
    builder's spring), under `dys_SpringSmall/Big_set`;
  - a cannon: Kongo Jungle 64's barrel cannon (1.8, the clone tool's: its three parts from `stage/melee/64Jungle`, its
    path made still at the cannon's place), launching the way the cannon points (angle 90 + its turn), base knockback 70,
    fired by the player (auto 0), the barrel's models swapped for `dyr_Cannon_s_set` / `dyr_Cannon_set` turned by its
    angle. **Approximated**: the barrel's damage stays Kongo Jungle 64's 4 (the builder's big cannon: 8) and growth 100
    (the builder's 80); the builder's cannon's own runtime (events 5 / 0xD) isn't the barrel's.
- **Route**: every part is the "b" route (the clone tool's gimmicks, models and collision): the builder's own classes
  need the StageEdit stage itself, its holder and its fixed paths (`stage/other/StageEdit/...`), not a stage clone's
  generic stage. Sm4shCloneTool is unchanged (2.11): a project without builder items saves and builds exactly as before
  (nothing new is written: the scene's `builder` is empty and not in the stage's files).
- **Properties**: an item's size, look, Ledges, place, end, angle; **the Scene tree**: a "Stage Builder" group (its rows
  select the items; right-click: edit in the palette, delete, make again); **the viewport's right-click menu** on an
  item: delete, make again, the palette; **Delete** on an item deletes it and what it made.
- **The checks**: more than 300 objects (an error: the game's builder holds 300), more grounds / lines / vertices /
  ledges than StageEdit's pools (a warning: fine on a clone), no StageEdit folder (a warning: plain colours, no part
  models), a cannon without Kongo Jungle 64 (an error), a shape over 500 points (an error), holes filled, a shape outside
  the size's canvas, a moving floor that doesn't move (info).

### Not confirmed in game (1.15)

- The ledges at a ground's corners (the game lists them; its flag wasn't seen set). The moving floor's line attribute
  0x2000 read as drop-through (the editor writes a drop-through line). The lava attack's use and type 8. The looks'
  meshes (depth, texture scale, the rim strip). The cannon's own launch (the barrel's is used). The canvas values. The
  pens. Everything was run in the emulator (the game's own code for the collision, the floors, the parts' places), not
  in a match.

### For 1.18 (each look's own textures)

The looks' textures come from one place, `builder.textures_of(look, set, folder)` (top / side / bar), and every look is
its own model (`stc_sb_lookN_set`) with its own materials (`top_N`, `side_N`, `bar_N`): 1.18 can give each look a
texture of the user's (the builder's data already has `textures`: {look: {'top' / 'side' / 'bar': path}}, empty in
1.15) and make the look's model again; the strokes are kept, so the ground is redrawn with it.

## 1.16: transforming / travelling stages, one form at a time (on Sm4shCloneTool 2.12)

The user's four requests: scrolling / transforming stages (Mushroom Kingdom U, Castle Siege) shown and played as they
scroll, with their forms / points switchable; Mushroom Kingdom U's parts at the origin; the "its place in game can't be
resolved from the files" warnings fixed; parts shown / hidden on the game's timings (Kalos). Then a bug: copied animated
parts stretched (Take parts of Kalos's Pokemon into Smashville).

### What 1.14's emulation missed (all read in v288's code, run in unicorn)

| missed | what the game does | 1.16 (`stagesim.Sim(fixes=True)`, `stagesim._fixes`) |
|---|---|---|
| the stages' random numbers | every stage's `rand` (`0x02AB9A60` raw, `0x02AB9AA8` `% n`) reads generator 0, the xorshift128 at `0x105759C0 +0x00..+0x0C`, seeded by the battle through `0x02D87E00` -> `0x0337413C(0x105759C0, seed)`; 1.14 seeded only `+0x20..+0x2C` (the stage maker's copy, `0x03164834`): xorshift on zeros answers 0 for ever (every deck's first, every random time's shortest) | `0x0337413C(0x105759C0, 0x12345678)` before the stage is made (`SEED0`, kept in the cache key) |
| the battle's GO | the match sequence calls the stage's vtable `+0x19C` (`0x02FB9C94` / `0x02FBA698` / `0x02FF3860` through `[0x102F7020]`); Mushroom Kingdom U's (`0x02CB4428`) sets `+0x151C`, without which its area timer never runs | `Sim.go()` at frame 1 (`GO_FRAME`) |
| the models' animation players | the stages poll their models' frames and ends: `0x03158D78` frame, `0x03158D94` ended, `0x031593FC` set, `0x03159458` / `0x03158A2C` loop off / on; Kamek waits for his frame 75, Kalos's Dragon room for its statue's end; the material-stop flags need `+0x118` 0x00200000 (`0x031586F4` sets it when a model.mta loads) | a frame per model, + the frame rate a frame, looping on its .omo's count - 1, held at the end with the loop off; 0x00200000 on models with a model.mta; the draw model's material clocks `0x032FFD70` / `0x032FFA58` / `0x032FFA64` stubbed |
| what is drawn | a model is drawn with `+0x118` bits 0x000C0000 (`0x031597DC`), in the scene 0x00400000 (`0x03158994` adds, `0x031589E0` removes: 925 call sites) and its instance's flag (`0x032FF68C`); 1.14 recorded the last only, so parts taken out of the scene (Kalos's Pokemon, its rooms' props) were drawn all at once | models made with 0x00400000; the scene's own add / remove (`0x033534A4`, `0x03353500`) stood in for; shown = the three |
| the forms' lvd records | `0x0314AF98(stage, n)` (blast zone `+0xE8..+0xF4`, camera range `+0xF8..+0x104` from record n), `0x0314BC84(stage, n)` -> `0x0314B9D4(stage, 1 << n)` (only record n's collisions), `0x0314B054(stage, n)` (the area index `+0x10D0`) | code hooks (nothing stood in for): the track keeps `record`, `mask`, `area` as changes |
| the length | Castle Siege's cycle is ~8,300 frames, Kalos / Mushroom Kingdom U / Pokemon Stadium 2's whole order 20,000 - 36,000 | `FRAMES_OF` (Castle Siege 11,000; Kalos, Mushroom Kingdom U, Pokemon Stadium 2, Skyloft 36,000; Port Town 16,000; Pilotwings, Mario Circuit 24,000; the others 7,200); the budget 900 s |

The track (`stagesim.Track`, format version 5: old caches are made again) keeps changes, not frames: per model the
frames its matrix / shown changes and the value from then (`mf` / `mv`, `sf` / `sv`), the grounds' points when they
change (a ground's first point and count compared every frame, all of it read every 30), the lvd state and the stages'
state words (`STATE_FIELDS`: Castle Siege `+0x11D8`, Kalos `+0x196C` / `+0x1AD5` / `+0x1978`, Mushroom Kingdom U
`+0x1148` / `+0x114C`, Pokemon Stadium 2 `+0x1CD0`). 1.14's arrays are read from them (`tr.mats[f, k, c]`,
`tr.shown[f, k]`). Castle Siege's 11,000 frames run in 27 s, Kalos's 36,000 in 93 s, Mushroom Kingdom U's in 190 s.

**Forcing** (`record(..., pokes=[(frame, offset, word)])`: a word written into the stage object before that frame's
update) brings any form or event in a few hundred frames: Castle Siege `+0x11E0 = 1.0` (its form timer: the transition
starts on the next frame; form 1 at 303, form 2 at 842 with a second write at 600); Kalos the deck `+0x1AEC..+0x1AF8`
(the room - 1 first), the hall's counter `+0x1968 = 600.0`, `+0x1154 = -1.0` (never the legendary) or the byte
`+0x1AD6 = 1` (the legendary): the Dragon room at 330, Rayquaza at 771; Mushroom Kingdom U its area deck
`+0x14CC..+0x14D8` and the timer `+0x1140 = 1.0` (S03 at 373), an event by the event deck's `+0x1504` (event - 1) and
`+0x1144 = 1.0` (at 10); Pokemon Stadium 2 its type deck's first byte `+0x2058` (read here: Electric 0, Flying 3, Ice 2,
Ground 1) and the Normal timer `+0x1B88 = 1.0` (the type at 554). `executable words` (`record(words=...)`) runs a patch
the same way.

### The forms (`forms.py`) and the Forms panel

`forms.entries(doc, track)`: Castle Siege, Kalos, Mushroom Kingdom U and Pokemon Stadium 2 by hand (their forms by
their state word or lvd record, their events by their parts, each with its force); any other stage whose track
switches lvd records gets one entry per record, its parts the timed parts shown at least 80 % inside it. A form switched
off in the panel (`forms_off`, the editor's view kept with the project, one undo step) hides its parts and leaves its
frames out of the playback (`Track.set_skip`: `real(played)` / `played(real)`); an event switched off only hides its
parts. The timeline draws two rows of labelled spans (forms; events and transitions). The viewport names the lvd record
live at the frame (`Editor.live_layout`) and draws its camera range, blast zone and collisions dashed when it isn't the
file edited. Preview alone records a short forced track (cached like the others); Full cycle goes back.

### Baking into a stage clone (`bake.py`) and Sm4shCloneTool 2.12

A clone runs the generic stage: no class code, every model drawn, every .omo looped from the match's start, every lvd
record's collisions on at once (read in the emulator on a clone of Castle Siege's folder: 11 grounds) with record 0's
camera range and blast zone. The bake (one undo step) takes one cycle of the track (`forms.bake_window`: from the first
change of form to the next change into the same form after all were seen: Castle Siege 2651 - 10959, 8,308 frames; a
random stage: the window the seed gives), leaves out the forms switched off, and writes:
- a part with no animation of its own: keys on its skeleton's root(s) (a one-bone skeleton at the origin for a still
  model; stc_ -> dyr_): world = the track's matrix x its rest, decomposed (translation, Rz Ry Rx degrees, a scale
  per axis: one may be 0, a model the code flattens), a key where the matrix changes and one on the frame before; a
  frame flat on two axes or more (Kalos's Pokemon appearing from a scale of 0) is hidden there, the nearest matrix held;
- a part with an animation (or a material animation) of its own: one .omo of L + 1 frames merging the two (every bone
  its own animation at the match's frame, the root(s) placed by the track) and its model.mta's curves repeated over the
  cycle with the visibility added (a part whose model.mta swaps textures keeps it, on its own clock, and is hidden by
  its root's scale 0 in the .omo: the vendored MTA writer has no texture patterns);
- visibility keys on every mesh where the part is hidden (the model.mta's frames are 16-bit signed: at most 32,766);
- the copies the code makes: the folder duplicated per copy (`<name>_c2_set`, ...), each baked;
- the lvd record schedule: `_tag_FRS0000` (x the cycle, y the count), `_tag_FRSnnnn` (x the frame, y the record) in the
  collision file, which Sm4shCloneTool 2.12's `stage_forms` reads at the build and switches in game (`0x0314AF98`,
  `0x0314BC84`, `0x0314B054` from the generic update, then `0x03141FCC`, which hands the record's camera range and blast
  zone to the camera manager as the game's own swaps do; docs/sm4shclonetool.md "2.12"). Checked in the emulator: the
  generic stage on Castle Siege's folder with the part in switches each record's blast zone and grounds alone on its
  schedule, twice round, and a stand-in camera manager (the game's own setters and getters) then holds each record's
  camera range and blast zone.

Not baked: the order beyond the recorded one, a part's reactions (Castle Siege's breakable statues, Kalos's flames),
effects and sounds, Kamek's attack, items. Size: a merged .omo stores every frame (Castle Siege's breaking statues: 2.8 MB
each over 8,308 frames).

### The "can't be resolved" warnings, before and after (every melee and end folder: `v116` audit)

Counted with the editor's own checks (`placement.unresolved`) on every vanilla folder (114 with models): "1.15: clone" /
"1.15: vanilla" are the research's counts of 1.14 / 1.15 (no track: a clone's view; the 3,600-frame track of 1.14);
"1.16: vanilla" is the stage with its 1.16 track; "1.16: clone (baked)" the same folder after Bake into the clone and
read as a clone (no track). Smashville's guests of the other sets and the render helpers are notes now (not counted); a
stage the game draws with its generic stage (no class of its own) has none (the game draws its parts where its files
put them too). Folders with no warning before or after are left out.

| folder | 1.15: clone | 1.15: vanilla (track) | 1.16: vanilla (track) | 1.16: clone (baked) | left, and why |
|---|---|---|---|---|---|
| end/64Jungle | 2 | 2 | 2 | 2 | vanilla left: dyr_PakEDerm_set; dyr_randall_set. dyr_PakEDerm_set: the run never moves or hides it; dyr_randall_set: the run never moves or hides it |
| end/Angeland | 3 | 3 | 0 | 0 |  |
| end/DKReturns | 3 | 3 | 0 | 2 | stc_DxGardenBG_set: the game draws this stage with its generic stage: where its files put it on the vanilla stage too; stc_DxGardenSunRays_set: the game draws this stage with its generic stage: where its files put it on the vanilla stage too |
| end/Kalos | 2 | 2 | 0 | 0 |  |
| end/MarioU | 1 | 1 | 0 | 0 |  |
| end/Miiverse | 4 | 2 | 2 | 2 | vanilla left: dys_trainerM_set; dys_trainer_set. dys_trainerM_set: the run never moves or hides it; dys_trainer_set: the run never moves or hides it |
| end/Pupupuland64_f | 1 | 1 | 0 | 1 | stc_platform_set: the game draws this stage with its generic stage: where its files put it on the vanilla stage too |
| end/StreetFighter_f | 1 | 0 | 0 | 0 |  |
| end/Umbra_f | 2 | 2 | 0 | 2 | dyr_fix_cam_RZ_dammy_set: the game draws this stage with its generic stage: where its files put it on the vanilla stage too; dys_Affinity_set: the game draws this stage with its generic stage: where its files put it on the vanilla stage too |
| end/WiiFit | 2 | 0 | 0 | 1 | dys_trainer_set: scaled along axes its root is turned from (frame 900: a shear in the root's frame, keys can't hold it) |
| end/Wufu | 2 | 0 | 0 | 0 |  |
| end/XHalberd | 1 | 1 | 1 | 1 | vanilla left: dys_HL_MainWing_set. dys_HL_MainWing_set: the run never moves or hides it (skinned, 9 bones, no animation of its own) |
| end/XKart | 4 | 0 | 0 | 0 |  |
| end/YoshiU | 1 | 1 | 1 | 1 | vanilla left: dys_S00_ring. dys_S00_ring: the run never moves or hides it (skinned, 32 bones, no animation of its own) |
| melee/Angeland | 2 | 1 | 0 | 0 |  |
| melee/Cave | 2 | 0 | 0 | 0 |  |
| melee/Colloseum_f | 2 | 2 | 0 | 0 |  |
| melee/DKReturns | 14 | 0 | 0 | 0 |  |
| melee/DuckHunt | 5 | 0 | 0 | 0 |  |
| melee/DxOnett | 3 | 0 | 0 | 0 |  |
| melee/DxYorster | 1 | 0 | 0 | 0 |  |
| melee/End_f | 9 | 9 | 0 | 2 | dyr_ft2_FX_colorplane_set: scaled along axes its root is turned from (frame 0: a shear in the root's frame, keys can't hold it); dyr_ft2_FX_fadein_set: scaled along axes its root is turned from (frame 109: a shear in the root's frame, keys can't hold it) |
| melee/Gw3 | 5 | 0 | 0 | 0 |  |
| melee/Hyrule64_f | 2 | 0 | 0 | 0 |  |
| melee/Kalos | 8 | 7 | 0 | 0 |  |
| melee/MarioKart | 4 | 0 | 0 | 1 | dyr_Warning_set: scaled along axes its root is turned from (frame 0: a shear in the root's frame, keys can't hold it) |
| melee/MarioU | 13 | 4 | 0 | 0 |  |
| melee/Metroid | 2 | 0 | 0 | 0 |  |
| melee/Miiverse | 2 | 0 | 0 | 0 |  |
| melee/Pacland | 4 | 1 | 1 | 2 | vanilla left: dyr_Y_S03_tripNumber_set. dyr_Y_S03_tripNumber_set: the run never moves or hides it; dyr_Y_waterJet_set: its animation has no skeleton to play on |
| melee/PeachCastle64_f | 2 | 1 | 0 | 0 |  |
| melee/Skyward | 1 | 1 | 0 | 0 |  |
| melee/StreetFighter_f | 1 | 0 | 0 | 0 |  |
| melee/Umbra_f | 2 | 2 | 0 | 2 | dys_Affinity_set: the game draws this stage with its generic stage: where its files put it on the vanilla stage too; stc_fix_ring_fakeShadow_set: the game draws this stage with its generic stage: where its files put it on the vanilla stage too |
| melee/Village2 | 6 | 0 | 0 | 0 |  |
| melee/WiiFit | 2 | 0 | 0 | 2 | dys_trainerM_set: scaled along axes its root is turned from (frame 0: a shear in the root's frame, keys can't hold it); dys_trainer_set: scaled along axes its root is turned from (frame 0: a shear in the root's frame, keys can't hold it) |
| melee/Windyhill | 8 | 7 | 7 | 7 | vanilla left: dys_cookie_set; dys_flicky_set; dys_pecky_set; dys_picky_set; dys_pocky_set; dys_ricky_set; dys_rocky_set. dys_cookie_set: the run never moves or hides it (skinned, 8 bones, no animation of its own); dys_flicky_set: the run never moves or hides it (skinned, 8 bones, no animation of its own); dys_pecky_set: the run never moves or hides it (skinned, 8 bones, no animation of its own); dys_picky_set: the run never moves or hides it (skinned, 8 bones, no animation of its own); dys_pocky_set: the run never moves or hides it (skinned, 8 bones, no animation of its own); dys_ricky_set: the run never moves or hides it (skinned, 8 bones, no animation of its own); dys_rocky_set: the run never moves or hides it (skinned, 6 bones, no animation of its own) |
| melee/Wrecking | 8 | 0 | 0 | 0 |  |
| melee/Wufu | 2 | 0 | 0 | 0 |  |
| melee/XDolpic | 3 | 3 | 3 | 3 | vanilla left: dyr_XDolpic_Bell1_set; dyr_XDolpic_Bell2_set; dyr_XDolpic_Shine_set. dyr_XDolpic_Bell1_set: the run never moves or hides it; dyr_XDolpic_Bell2_set: the run never moves or hides it; dyr_XDolpic_Shine_set: the run never moves or hides it |
| melee/XDonkey | 3 | 0 | 0 | 0 |  |
| melee/XFzero | 1 | 1 | 1 | 1 | vanilla left: dyr_XFzero_Dplate_e_ring_set. dyr_XFzero_Dplate_e_ring_set: the run never moves or hides it |
| melee/XKart | 4 | 0 | 0 | 0 |  |
| melee/XOldin | 1 | 0 | 0 | 0 |  |
| melee/XStadium | 11 | 6 | 1 | 2 | vanilla left: stc_Hikou_gr_set. dyr_Hikou_anim_set: scaled along axes its root is turned from (frame 10421: a shear in the root's frame, keys can't hold it); stc_Hikou_gr_set: the run never moves or hides it (an event overlay) |
| melee/XVillage | 32 | 32 | 0 | 0 |  |
| melee/XenoBlade | 3 | 2 | 0 | 0 |  |
| melee/YoshiU | 2 | 0 | 0 | 0 |  |
| **total** | 199 | 97 | 19 | 34 | (1.16 clone without a bake: 140) |

Why each one is left:
- **the run never moves or hides it**: the seeded run (7,200 - 36,000 frames, no fighters, no items) never reaches the
  code that places it: Windy Hill's animals and the Halberd's wing (their code reacts to fighters / an event not
  reached), Delfino Plaza's bells and shine (they follow another model's joint: the stand-in doesn't pose skeletons,
  `0x0330A380`), Port Town's ring, PAC-LAND's trip number, the Omega Kongo Jungle 64's and Miiverse's trainers, Pokemon
  Stadium 2's Flying ground plane (an overlay its run never shows);
- **scaled along axes its root is turned from**: the code flattens the part (Wii Fit Studio's trainers on their screen,
  End_f's colour planes, Mario Circuit's warning sign, Pokemon Stadium 2's Flying animation) along an axis its
  skeleton's root is rotated from: a shear in the root's frame, which a bone's keys (turn, move, scale per axis) can't
  hold; the vanilla stage shows it right (the track), a clone would need a bone above the root (not made);
- **its animation has no skeleton to play on**: PAC-LAND's water jet has an .omo but no model.vbn;
- **the game draws this stage with its generic stage**: the Omega forms of DK Returns, Umbra, Dream Land 64: a clone
  can only draw them as the vanilla stage does (no warning on the vanilla stage).

### Coverage (1.16): the stages whose code switches forms

81 folders' own code ran to the end of their cycle (the frames above), 29 are drawn by the game's generic stage (no
class: their files only), 4 hold no models. The ones with forms or events in the Forms panel (entry (spans in the run)):

| folder | run | forms / events (spans) |
|---|---|---|
| melee/Kalos | 36000 frames, 114 s | The hall (Big Hall) (12); Fire room (Malva) (2); Fire room: the trainer's team (1); Fire room: Ho-Oh (1); Water room (Siebold) (3); Water room: the trainer's team (2); Water room: Manaphy (the flood, Kalos_01.lvd) (1); Steel room (Wikstrom) (3); Steel room: the trainer's team (2); Steel room: Registeel (1); Dragon room (Drasna) (3); Dragon room: the trainer's team (2); Dragon room: Rayquaza (3); The way between the hall and a room (22) |
| melee/MarioKart | 24000 frames, 186 s | Layout 0 (MarioKart_00.lvd) (10); Layout 1 (MarioKart_01.lvd) (1); Layout 3 (MarioKart_03.lvd) (2); Layout 4 (MarioKart_04.lvd) (1); Layout 5 (MarioKart_05.lvd) (1); Layout 6 (MarioKart_06.lvd) (2); Layout 7 (MarioKart_07.lvd) (1); Layout 8 (MarioKart_08.lvd) (2) |
| melee/MarioU | 36000 frames, 230 s | Rock tower (S00) (3); Acorn Plains (S01, the start) (3); Meringue Clouds (S02) (4); Peach's Castle gears (S03) (3); Kamek (each area change) (24); Event 1: Airships (3); Event 2: Blocks (2); Event 3: Icicles (2); Event 4: Rising water (3); Event 5: Beanstalk (3) |
| melee/Pilotwings | 24000 frames, 230 s | Layout 0 (Pilotwings_00.lvd) (4); Layout 1 (Pilotwings_01.lvd) (3) |
| melee/Skyward | 36000 frames, 463 s | Layout 0 (Skyward00.lvd) (5); Layout 1 (Skyward01.lvd) (2); Layout 2 (Skyward02.lvd) (3); Layout 4 (Skyward04.lvd) (1); Layout 5 (Skyward05.lvd) (2); Layout 6 (Skyward06.lvd) (1); Layout 7 (Skyward07.lvd) (2); Layout 8 (Skyward08.lvd) (1); Layout 9 (Skyward09.lvd) (1); Layout 10 (Skyward10.lvd) (2); Layout 11 (Skyward11.lvd) (2); Layout 12 (Skyward12.lvd) (5); Layout 13 (Skyward13.lvd) (4); Layout 14 (Skyward14.lvd) (4) |
| melee/Wufu | 7200 frames, 135 s | Layout 0 (Wufu_00.lvd) (1); Layout 1 (Wufu_01.lvd) (1); Layout 4 (Wufu_04.lvd) (1); Layout 6 (Wufu_06.lvd) (1); Layout 8 (Wufu_08.lvd) (1); Layout 10 (Wufu_10.lvd) (1); Layout 11 (Wufu_11.lvd) (1); Layout 12 (Wufu_12.lvd) (1) |
| melee/XEmblem | 11000 frames, 32 s | Castle exterior (2); Throne room (the statues) (2); Lava room (1); The connecting platform (each change) (4) |
| melee/XFzero | 16000 frames, 105 s | Layout 0 (XFzero_00.lvd) (4); Layout 4 (XFzero_04.lvd) (3) |
| melee/XStadium | 36000 frames, 178 s | Normal (6); Electric (1); Flying (2); Ice (2); Ground (1); The big screen's announcement (each change) (77) |

Delfino Plaza, Super Mario Maker, Midgar, Gaur Plain, Wrecking Crew, Miiverse, Galaxy, Coliseum, Street Fighter,
Hyrule Castle 64 and the Shrine show no form switch in their runs (Delfino: its code follows its own animated models'
joints, not stood in for; the others: none was traced).

### Researched, not built: the stage's own class on a clone

The transforming stages' classes read some files by fixed paths (`stage/melee/XEmblem/render/render_param_1.bin`,
`.../param/XEmblem_stdat.bin`: the strings at `0x1011A96C` ...) and their models by the stage's folder, so a clone kind
constructed with the original class (the factory's switch `0x03163BFC`) would read the vanilla stage's parameters with
the clone's models. Its forms could then be switched by patching the class (Castle Siege: `0x02D0D02C` `cmplwi r0, 3` ->
`2` keeps exterior <-> throne room; `0x02D0D024` `addi r0, r4, 1` -> `2` exterior <-> lava room) behind a kind test. Not
built: every class would need its kind checks found, and nothing of it can be tried outside a match.

### Delfino Plaza and Super Mario Maker

Delfino's class follows its own animated models' joints (`0x0330A380(player, joint)`, the player's `+0x24` matrices)
and their frame counts (`0x0330A858`); the stand-in only counts frames, so nothing travels in the emulator: a stand-in
posing each skeleton from its .omo would be needed (not in 1.16). Super Mario Maker shows no form switch (its course
manager `0x102FB800..` wasn't traced). Both show their first state.

### Copied animated parts stretched (the user's report)

Take parts with a click (1.11's `copyparts.place_copied`) moved a part to the click by moving its model.nud's vertices.
A rigged part's skinned vertex is drawn (by the game and the viewport alike) as Σ w (bone's posed world x its rest
world's inverse) x vertex: with the vertices moved and the skeleton not, each bone's turn swung them about the old
joints (Kalos's Pokemon stretched by tens of units, a spike from the floor). `copyparts.move_model` now moves the
skinned / loose meshes, the skeleton's root bones' rest and, in every .omo of the part, the root bones' position track
(an .omo's position is the bone's whole local position, so a rest moved alone is undone by the animation); meshes bound
to one bone follow it. The .omo the game plays was not the cause (the viewport and the game pick the same: 1.13's
smallest CRC-32). Checked (v116_checks CP): two Kalos Pokemon and another stage's rigged animated part, every posed
vertex at every 12th frame = the source's + the move, from the files written too.

### Tests

`tests/v116_checks.py` (python -I; SC / KA / MU / TR / FO / ED / BK / GE / CP / WA) and `tests/v116_gui_test.py` (G8,
screenshots 77 - 83), both in run_all (837 checks, 0 failed; Sm4shCloneTool's run_all: 281 checks, 0 failed, with
build 5 and `stage_forms_test.py`). `tests/v114_checks.py` now expects each stage's 1.16 length (`stagesim.frames_for`)
and reads the lifts' arrays once (the track keeps changes).

### Not confirmed in game (1.16)

The frames between a stage's set-up and GO in game (the runs call GO at frame 1); stages that switch a model to another
of its animations (the stand-in keeps the first's count); Mushroom Kingdom U's water, urchin and beanstalk staying
shown after their event (their end is their own animation's); everything baked and Sm4shCloneTool 2.12's schedule were
run in the emulator only.

## 1.17: placing parts the Super Mario Maker way, templates where you start, layers (on Sm4shCloneTool 2.12, unchanged)

The user's requests: "make it so the taking parts button brings up a menu of recently used parts with previews and it
displays the model or preview along with the movement of the mouse until its position is selected via left click ...
a readily accessible button to select a new part from something else ... have adding models work the same way ...
Think of how Super Mario Maker's tile/enemy placement works"; "when selecting a stage to clone, there's also a button
to select a template. A new template "Blank Stage A" should just be Miiverse's layout and collision/spawn/item points
with neutral lighting, and no decorative elements"; then "a button at the top to scroll through layers to render only
things on that layer (All layers default)" and "make it easy to drag an object from one layer to another"; and, above
all, that the editor be easy to use for someone who has never made a stage. Sm4shCloneTool is unchanged (2.12): every
edit is one the editor already made; nothing new is written to a stage clone.

### Placing (`placing.py`, `gui/partspalette.py`, the viewport's Place mode)

- **Entries** (plain JSON, the setting `recent_parts`): `parts` (Take parts' choice: the stage (vanilla / clone), the
  form, the part names, their collision, other collisions by index, the paired gimmicks, "where they are"), `import`
  (the model file's path, its import options, collision from it), `look` (a ladder / spring / water and its 1.14 look,
  or none). `placing.key` is an entry's identity (not its pin or picture). The list: the most recent first, pinned
  ones first of all and never pushed out, at most `RECENT_MAX` = 24 (`add`, `pin`, `remove`, `clear`, `trim`).
- **The ghost** (`placing.Ghost`): the parts as a click makes them (`plain_part`: the files, not the source stage's
  code-placed pose, exactly what `copyparts.copy_parts` copies), each with its matrix before the move (a paired part's
  `code_place`), whether it moves (the parts whose rigged collision follows their animation keep their place:
  `place_copied`'s rule), the texture-only parts lending their textures (`lenders`, as the Take parts preview's
  `mini_doc`), the collisions it brings (world points, drop-through, moves), a look's gimmick rectangle, and the middle
  that goes on the spot: `place_copied`'s (the moving parts' drawn bounds at frame 0, else the collisions'), the built
  import's (`Editor.import_model(at=)`'s), the rectangle's spot (`add_gimmick_preset`'s: the fit follows the rectangle
  as it moves, `presets.fit_matrix` being affine in it). `matrices(at)` / `collisions(at)` / `rectangles(at)` are where
  a click at `at` puts them.
- **The click** (`placing.place`): `Editor.copy_parts(src, names, with_cols, cols, at=, gimmicks=)` (1.11 - 1.16's
  click: `place_copied`, 1.16's rigged move, pairs, gimmicks, bound collisions, the logs), `Editor.import_model(at=)`
  (and `collision_from_part` in the same `compound`: one undo step), `Editor.add_gimmick_preset(what, x, y, key)`.
- **The view**: Place mode with `Viewport.ghost`; a mouse move puts the ghost at the plane point under the mouse,
  snapped as 1.11's click was (`Editor.snapped`: the grid and points nearby); a left click places one and placing goes
  on; Esc, a right click without a drag, Stop placing, another mode or another stage end it. `gl.Renderer.draw_ghost`
  draws the ghost's parts at frame 0 into a picture of their own (its own depth: whole, never hidden by the stage) and
  lays it over the view at 62 %, tinted 25 % with the theme's `ghost` colour and rimmed with it; its models are uploaded
  under the `GHOST` prefix (the stage's `sync` leaves them) and let go when placing ends. The overlay draws its
  collision dashed, its gimmick rectangles and a cross on the spot, and the hint along the bottom.
- **The window**: Take parts (Ctrl+Shift+C) shows the palette (the browser at once while the list is empty); More
  parts... (`copy_parts()` with no spot) and Import model (`import_model()` with no spot) end in `start_placement`;
  `copy_parts(at)` / `import_model(path, at)` with a spot keep 1.16's at-once behaviour for scripts. The size question
  of 1.12 ("much larger than the stage: fit it?") is asked once, before placing (the import scale changed), not after
  each click. The stages parts come from are kept open (the last 4), model files read once.
- **Pictures** (`thumbs.py`): drawn once (96 x 96, the simple renderer's `draw_ghost` on a standalone context, from 25
  degrees to the side and 15 above, framed to fit) and kept as PNG named by the entry's identity and its models' bytes
  in `.sm4sheasystageeditor_thumbs` beside the settings file; a look with no model gets its rectangle drawn.

### Templates where you start

`gui/dialogs.StagePicker` (File > Open stage, and the picker after opening a project: the one place a stage to start
from is chosen; Save as new stage clone names the clone of the stage already open) says what each choice does, lists
the templates first, and has **Start from a template...** (`TemplateDialog`; its choice `('template', key)` runs
`new_from_template`). The Take parts browser's words: "More parts", "Pick them up", "Put them where they are on their
stage (no placing with the mouse)".

### Blank Stage A (`templates.apply_blank`, key `blank_a`, listed first)

On the user's `stage/melee/Miiverse`: **kept** `stc_ring_set` (the ground) and `stc_platform_set` (the three
platforms: one model), unchanged; **left out** `stc_background_set` (the backdrop, draw range 2), `stc_mark_set` (the
Miiverse marks behind it, 2), `stc_messageboard_set`, `stc_frame_set` (the posts and their frames, 2, placed by its code)
and `dyr_FighterCallMotion_set`, `dyr_dummyMotion_set`, `dyr_shootDownMotion_set` (the joints the posts follow). The
collision file is Miiverse's as it is (`param/Miiverse_00.lvd`: `COL_00_Floor01`, the three `COL_00_Platform*_through`,
8 spawns, 8 respawns, the item spawner, the three Final Smash points, camera -170..170 x -80..130, blast -250..250 x
-138..192). The light set its models use (0) made neutral with 1.12's `neutral_light_set`. Miiverse's ground and
platform models are one mesh each with nothing else in them (looked at: a green checked side, a white top), so they
are kept whole. The other files (render params, the reflection cube map, the sound bank, the stage params) are
Miiverse's. Checked (BA): the parts, the collision file's sections against Miiverse's, the light set as the game builds
it, no check errors, saved as a stage clone and read back (its folder holds only the two model folders).

### Layers (`layerview.py`; the toolbar's Layer, the Scene tree's Layers rows)

- **Names**: draw range 0 Stage, 1 Near background, 2 Far background, 3 Glow / effects layer, 4 Detail layer, 5 Sky
  objects, 6 Render helpers (1.12's trace: ranges 0 - 6 are the game's render layers 1, 2, 7, 12, 13, 14, 15; 6 never
  drawn on its own, so no model can be moved there).
- **The layer shown** (`Viewport.layer_filter`, not kept: every window and every stage opened starts on All layers):
  `visible_parts` keeps that layer's models only, so drawing, picking (`pick_part`) and box selection follow; on a
  background layer alone the collision, points, gimmicks and boxes are drawn at 35 % and can't be picked
  (`overlay_live`): they are on the fighters' plane, the stage's layer. A banner over the view says which layer and how
  many of the models are shown, and that the others are hidden, not deleted. [ / ] (and Previous / Next) step through
  All layers and the stage's layers.
- **Moving** (`Editor.move_to_layer`): the model.xmb's draw range, and the light set and drawing order of a model
  already on that layer (`modelbuild.template_xmb`, as 1.13's Layer preset; else the editor's preset; else its own),
  `Part.layer_set` (drawn on it at once); one undo step. `layerview.side_effects` says: a model with collision moved
  to a far layer (fighters still stand on it, drawn behind the whole stage), a far layer is drawn behind everything, the
  glow / detail layers (not confirmed for other models), shadows, the light set changing. Properties > Layer
  (the layers by name now), the Scene tree's drop on a Layers row (`SceneTree.dropped`), and right-click > Move to
  layer (the view's and the Scene tree's menus) all go through it. Checked (LY): saved as a stage clone, the built
  model.xmb read back with the xmb reader.

### Ease of use

New words are plain (Parts, More parts, Pick them up, Start from a template, Layer, Move to layer, Showing: ... only);
every new control has a tooltip; the view says what to do while placing and which layer is shown; the empty palette
says how to fill it and opens the browser by itself; an entry whose stage or file is gone is greyed with the reason;
each placement and each layer move is one undo step; the picker says "(none yet)" when the project has no stage yet.

### Tests

`tests/v117_checks.py` (python -I; RL / PG / IM / LK / BA / LY) and `tests/v117_gui_test.py` (G9, screenshots 84 - 91),
both in run_all. The 1.11 / 1.12 window tests now stop placing after their click (placing goes on), the 1.14 test places
its gimmick looks with a click, the 1.12 template test picks the Miiverse template by its key (Blank Stage A is first).

### Not confirmed in game (1.17)

What the game shows behind Blank Stage A (no background model: its clear colour is expected); models moved to draw
ranges 3 / 4 (their passes not traced). Placing writes what 1.16 wrote, so nothing else is new in game.
