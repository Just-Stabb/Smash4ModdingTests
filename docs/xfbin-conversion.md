# ASBR .xfbin -> FBX (models and animations for the Moveset Mapper)

```
python3 -I tools/xfbin_to_fbx.py SRC_DIR CODE OUT_DIR [--only ANM ...] [--no-anims] [--no-models] [--anim-file F ...]
                                 [--prm PRM.xfbin ...]
python3 -I tools/xfbin_info.py FILE.xfbin ... [--json] [--chunks] [--bones] [--anim NAME ...]
python3 -I tools/asbr_prm.py CODEprm.bin.xfbin ... [--json] [--commands] [--anm NAME ...] [--all]
python3 -I tools/fbx_preview.py MODEL.fbx OUT.png [--anim ANIM.fbx --frames 0,6,12] [--yaw 0,90] [--size 360]
                                [--hitboxes ANIM.json [--rate-set N]] [--focus eye_,face --zoom F]
python3 -I tools/xfbin_to_fbx_test.py [--real SRC_DIR] [--code CODE ...]
```

These tools convert CyberConnect2 .xfbin files (JoJo's Bizarre Adventure: All-Star Battle R, PC; the unpacked
`data/spc/` files that start with `NUCC`) into binary FBX 7.4 files. The Moveset Mapper and `tools/fbx_anim.py` read
the result. Blender is not used anywhere.

The xfbin files are untrusted game data. They are only parsed (with `python3 -I`); nothing in them is executed. Never
commit them, or anything converted from them, to this repository.

- `tools/xfbin.py` reads the files. It is written for this repository. Two MIT-licensed projects by
  SutandoTsukai181 / mosamadeeb served as a reference for the layouts, but no code was taken from them:
  - xfbin_lib, also in maxcabd's `cc2_xfbin_blender_anm` fork;
  - `cc2_xfbin_blender`.

  Nothing is vendored.
- `tools/fbx_write.py` is a minimal binary FBX writer. It uses the node layout that `tools/fbx_bin.py` reads, with
  Blender's footer.
- `tools/xfbin_to_fbx.py` is the converter.
- `tools/xfbin_info.py` dumps a file: its chunks, clump bones, models and meshes, materials and textures, and its
  animations with their frame counts and key formats.
- `tools/fbx_preview.py` renders any skinned FBX that these tools wrote, at rest or posed by an animation FBX. It uses
  `nud_preview`'s rasteriser and draws a contact sheet. With `--hitboxes ANM.json` it draws the sidecar's live hitboxes
  as red wire boxes, with a green cross at the bone each follows. `--focus NAME,..` frames only the meshes whose names
  contain one of those (every mesh is still drawn), and `--zoom F` moves the view F times closer (below 1: farther).
  Textures with alpha are alpha-tested as the Mapper does; `--no-alpha-test` draws every texel.
- `tools/asbr_prm.py` reads the move parameter files (`CODEprm.bin.xfbin`, `CODEprm_gha.bin.xfbin`): each `PL_ANM_*`
  entry's anm, playback speed changes, hitboxes, cancel frames and Stand Rush (see "Rate sets and hitboxes" and
  "Stand Rush").

## Output (OUT_DIR)

| File | What |
|---|---|
| `CODE_model.fbx` | The main model, CODEbod1's clump: skeleton, every NUD mesh (positions, normals, UV sets, vertex colours, skin weights), materials and textures. `CODE_model.json` lists bones, meshes (vertex / triangle counts, rigid or skinned, NUD shader flags, cull), materials (every texture, which are missing, and a second colour `layer`: see "Eyes: two-layer materials") |
| `CODE_model_f.fbx` | `CODEbod1_f` (Yuya's second copy of the body), as its own file |
| `CODE_accN_<clump>.fbx` | Each clump of `CODEaccN.xfbin`, as its own file (one skeleton per file). For Highway Star these are `bod2` (the alternate body), `disk1` / `disk3`, `leg1_l` / `leg1_r` (the flying feet), `leg2` and `line1` |
| `tex/NAME.png` | Every texture with data: the own bod / acc files plus `col0`. `tex/colN/` holds the other colour sets. `tex/LAYER_on_RRGGBB.png`: a baked eye (iris over eye white), also in each `tex/colN/` |
| `anims/ANM.fbx` | One FBX per `nuccChunkAnm` (from `CODEmot*` and `CODEghh*`) that moves the main skeleton |
| `anims/ANM@CLUMP.fbx` | The same animation for another skeleton whose file is in SRC_DIR: Highway Star's body, his disks, every instance of his feet (`leg1_l001` ...) |
| `anims/ANM.json` | The sidecar (see below) |
| `CODE_anims.csv` | Every animation: name, source file, frames, keys, ticks per key, fps, the clumps it moves, the FBX written, effect / camera / Particle-Trail counts, key formats, status |
| `CODE_summary.json` | Models with bone / mesh / vertex counts; animations written and skipped |

To convert another character's animations against Yuya (in `<other>mot1_4fgm01`), put that file in SRC_DIR and name it
with `--anim-file`. Each extra character's skeleton is used as long as its bod file is also in SRC_DIR.

Each animation FBX holds the skeleton at rest plus one AnimationStack named after the anm, with a BaseLayer. Every bone
that moves gets Lcl Translation, Lcl Rotation (Euler XYZ, degrees) and Lcl Scaling curves:
- one linear key per frame, at frames 0 .. `floor(frames)`;
- the stack's LocalStop is the anm header's length.

Bones that stay at rest for the whole animation (within 1e-5) get no curves; their rest Lcl values hold. One file per
animation was chosen over one file with many takes because `fbx_anim.py` reads only the first stack.

### The sidecar (`anims/ANM.json`)

- `frames`, `frame_size_ticks`, `keys`, `fps`, `loop`.
- `clumps`: every clump the animation names. For each:
  - name and instance (reference) name, and its bone count;
  - its models: for effect models, the billboard / effect model names;
  - the FBX written for it, or null;
  - `visible_frames`: the frame ranges in which its root bone's visibility curve is on.
- `effects`: the clumps that are not character skeletons (effect locators and effect models: `ecmn_dmy001`,
  `4hws01_eff_aura03`, `ecmn_concentline_bg`...). For each:
  - its bones and root bone;
  - `visible_frames`;
  - `parent`: the parent bone in another clump, when the animation's coord parents give one;
  - `nearest_bone`: the character bone closest to the locator, on average, over its visible frames;
  - `first_visible_position`, in the source rig's space.
- `others`: camera and light entries. Each has its curves with their formats, key counts and first / last key frame.
- `chunks`: the `nuccChunkParticle` / `nuccChunkTrail` / `nuccChunkBillboard` chunks with the animation's name. Each
  lists the bones and effects named by its page's references (for example a trail on `r foot` and `r calf`). The chunk
  bodies themselves are not decoded (`decoded: false`).
- `rate_sets`: written when `--prm` is given, and empty when no PRM entry plays the anm. See "Rate sets and hitboxes".
- `material_anims`: the material entries' curves whose value changes during the animation, as
  `[{material, clump, curves: {index: [[frame, value], ...]}}]` (empty for most). See "Eyes: two-layer materials".

### Rate sets and hitboxes (`--prm`)

Convert each character with every PRM file of both characters:

```
--prm 4fgm01prm.bin.xfbin 4fgm01prm_gha.bin.xfbin 4hws01prm.bin.xfbin 4hws01prm_gha.bin.xfbin
```

Rate sets are matched to an anm by its name across all the files given. Each PRM names only its own character's anms:
Yuya's plays `4fgm01_*` (including his body in the stand moves, `4fgm01_atk_s_*`) and Highway Star's plays `4hws01_*`.

An anm can be played by several entries with different speeds (`4fgm01_atk_s_5h` by `PL_ANM_ATK_S_5H` and by
`PL_ANM_STY_S_IN` at 1.3), so every one is listed. One anm can move several skeletons: the GHA `4fgm01ghh1_atk` moves
Yuya and Highway Star's body, feet and disks. They are one anm on one clock, so its rate sets hold for every FBX
written from it, all listed in `applies_to`.

Each sidecar's `rate_sets` is a list:

```
{"entry": "PL_ANM_ATK_5L",                       // the PL_ANM event name, or "(entry N)" when it has none
 "source": "4fgm01prm.bin.xfbin@4fgm01prm_mot 0x00D868",   // file @ chunk, the entry's offset in the chunk
 "rates": [{"from": 0, "rate": 2.0}, {"from": 3, "rate": 1.0}, {"from": 5, "rate": 1.5}],
 "hits": [{"hitbox": 1, "from": 4, "to": 4, "damage": "DAMAGE_ID_SMALL_UC"}],      // summary of "hitboxes"
 "hitboxes": [ ...see below... ],
 "cancels": [{"frame": "Start", "op": "set", "mask": "0x000000"},          // ME_CANCEL_OP_SET / ADD / SUB
             {"frame": 4, "op": "add", "mask": "0x59E046"}, ...],             //   and its cancel mask
 "stand_rush": null,                              // Stand-mode attacks only: see "Stand Rush"
 "applies_to": ["anims/4fgm01_atk_5l.fbx"]}       // every FBX of this anm
```

**Rates.**
- `rates` are anchored to anm frames: `from` is an anm (source) frame, and `rate` is the PRM's `ME_ANM_SPEED_SET`
  speed from that frame on.
- Rate 1 plays one anm frame per two 60 fps game frames, the clip's own 30 fps. So a speed is the Moveset Mapper's
  rate for the clip as it is.
- The list starts at frame 0, with rate 1 unless the entry sets another there; a speed at `Start` counts as frame 0.
- It is in frame order. Within one frame the file's last speed wins. Only changes are kept. Speeds at `End` (reset
  after the anm) are left out.
- `hits`, `hitboxes`, `cancels` and the frames in them are anm frames too: `Start`, `End` or a number.

**Hitboxes** come from each `ME_ATKHIT[n]_ON` command (opcodes 0x20 / 0x22 / 0x24 / 0x26 / 0x28) and its
`ME_ATKHIT[n]_OFF` (0x21 / 0x23 / ...):

```
{"id": 0,                       // index in the entry, frame order
 "group": 1,                    // n of ME_ATKHIT[n]_ON
 "on": 4, "off": 4,             // anm frames: ON, and the next OFF of the same group ("End" if none)
 "bone": "4fgm01t0 spine",      // the skeleton's bone (the PRM's name, "spine", is in "bone_raw")
 "bone_raw": "spine",
 "offset": [0.0, -25.0, 50.0],  // cm, the character's frame: [left, up, forward]
 "shape": "box",
 "half_size": [40.0, 50.0, 20.0],   // cm, half extents along the same axes: [side, up, forward]
 "radius": null, "end": null,   // no sphere / capsule seen
 "damage": "DAMAGE_ID_SMALL_UC",    // the name in the command's damage block
 "fields": {"i_0x38": 20, "i_0x3C": 50, "i_0x40": 40, "i_0x44": 50, "i_0x48": -25, "f_0x4C": 0.0,
            "command": "0x00E0D4"},  // raw values; command = its offset in the chunk
 "unsure": ["half_size: ...", "fields.f_0x4C: ...", "off: ..."]}
```

**Where a hitbox is: the space.** The box follows its bone's **position** only, not the bone's rotation. Its offset and
axes are in the **character's frame**:
- At rest, the character's frame is the FBX scene's axes: +X the character's left, +Y up, +Z forward (in the source
  rig, -Y forward and +Z up). Units are cm, as the FBX skeleton.
- In an animation, the frame turns with the root bone (`trall`): its world rotation relative to its rest.

So, in the FBX scene at frame f (`fbx_preview.hitbox_world`):

```
R      = rootWorld(f).rotation x rootWorldRest.rotation^-1
centre = boneWorld(f).translation + R x offset
box    = centre +- R x (half_size per axis)          // corners
live   = on <= f <= off   (Start = 0, End = the anm's end)
```

The test checks this formula on the FBX against the game-space one, `A x (bone position + root-turned (0, -D, E))`, on a
made-up animation with a turning root.

**How the fields were read** (all checked against the data, not from the analyser's labels alone; the
command's i32 at +0x38 .. +0x48 and the float at +0x4C):
- +0x44 = forward and +0x48 = up, from the bone's position in the character's frame. Checked on Yuya's 5L, 5M, 5H, 2L,
  2M, 2H, 8L, 8M, 8H and Highway Star's stand normals: the centre lands next to the striking limb, within 6-30 cm.
  Reading them in the bone's own axes puts them 30-120 cm away. The test (`--real`) checks that the 5L and 5H boxes, at
  their ON frame, hold Yuya's left foot.
- +0x38 is the forward half-length. `4fgm01_spa_03_02`'s box grows from 60 to 110 while +0x44 - +0x38 stays 50, so its
  near end stays put.
- +0x3C as the up half-height and +0x40 as the side half-width are inferred. +0x40 is 40 on nearly every box, the axis
  a 3D fighter tunes least.
- The shape is a box, inferred. ME_ATK_HIT_SIZE / ME_ATK_HIT_HEIGHT opcodes exist, so the game might use vertical
  cylinders (radius +0x38) instead.
- +0x4C is a float of unknown meaning: 0 on body-anchored boxes, 10-30 on Yuya's limb ones, -30 to -50 on Highway
  Star's.
- Whether the OFF frame is still live is unknown. 5L turns its box on and off on frame 4.
- The throw `atk_nage_str` puts two boxes at the root with up 0 and half-height 60, half below the floor. Throws may test
  only the footprint.
- Damage values are not given. The analyser's damage byte reads 13 for 5L, which does not match the community's 15.
  Only the `DAMAGE_ID_*` name is certain.

**Not decoded:** hurtbox changes (`ME_DMGHIT_SET_OFFSET` / `_SIZE`), the damage block's numbers, and boxes from opcodes
other than ATKHIT (`ME_DAMAGE_SET_DIRECT`, `ME_GENERIC_TIMING`).

**PRM layout** (`tools/asbr_prm.py`, little-endian):
- A motion PRM chunk has 1001 (0x3E9) at +0x04 and its entry count at +0x28; its entries start at +0x2C.
- Each entry is a 0x9C header followed by its commands:
  - the header holds the event name at +0x00, the anm at +0x20 and the command count at +0x6C;
  - each command is 0xC8 bytes: name at +0x08, frame u16 at +0x30 (0x270E Start, 0x270F End), opcode u16 at +0x34;
  - the cancel commands (0x8B ADD / 0x8C SUB / 0x8D SET) hold their mask as a u32 at +0x00;
  - commands 0x20 / 0x22 / 0x24 / 0x26 / 0x28 / 0x30 / 0xC1 carry a 0x1F0 damage block after them, which is not
    counted. It holds a `DAMAGE_ID_*` name at +0x18 when there is one.
- Every motion chunk of 4fgm01 / 4hws01 parses to its exact end this way.

**Results with all four PRM files:**

| Character | Animations with rate sets | Hitboxes | Bones resolved |
|---|---|---|---|
| 4fgm01 | 183 of 193 (21 with several entries) | 70 | all |
| 4hws01 | 59 of 65 | 88 | all |

- 4fgm01 animations with no entry: `bas_air_recovery_lp`, `dmg_air_lp`, `dmg_ghha_foot(_lp)`, `dmg_stan_ed`,
  `spa_09`, and the four `ghh1_hws_foot*`.
- 4hws01 animations with no entry: `atk_2h`, and five `*_lp` loops.

**Yuya's and Highway Star's speeds differ in four stand moves.** Yuya's prm has a `PL_ANM_*` entry for his own body in
each move; Highway Star's prm has one for his. For the same event, 228 pairs agree and 4 differ:

| Event | Yuya (`4fgm01_*`) | Highway Star (`4hws01_*`) |
|---|---|---|
| ATK_S_5M (`atk_s_5m`) | 0: 1, 1: 2, 4: 1, 5: 2, 10: 1, 15: 2 | 0: 1, 1: 2, 4: 1, 7: 3, 13: 1 |
| ATK_S_2H (`atk_s_2h`) | 0: 1.5, 7: 1, 10: 1.5 | 0: 1.5, 7: 1, 11: 6, 17: 1 |
| SPA_S_12 (`spa_07`) | 0: 0.8, 9: 1, 14: 0.87, 23: 1 | 0: 0.8, 9: 1, 14: 0.87 |
| SPA_S_16 (`spa_09_hit`) | 0: 1, 8: 1.5, 16: 1 | 0: 1 |

Each anm keeps its own character's entry, which is what the game plays, so nothing had to be guessed.

### Stand Rush

In ASBR, pressing the Stand button during some Stand-mode attacks leaves the Stand attacking on its own while the user
moves freely (a "Stand Rush"). Each rate set of a Stand-mode attack (`PL_ANM_ATK_S_*`, `PL_ANM_SPA_S_*`) says whether
the move allows it; every other entry has `"stand_rush": null`:

```
"stand_rush": {"allowed": true,
               "windows": [{"from": 11, "to": 26}],    // anm frames where it can be pressed ("to": the frame that
                                                       //   closes it, or "End")
               "source": "4fgm01prm.bin.xfbin@4fgm01prm_mot 0x036468",   // the entry it was read from
               "note": "...", "unsure": ["..."]}
```

**Where it is in the data: cancel mask bit 0x4000.** The cancel commands (`ME_CANCEL_OP_SET / ADD / SUB`) build a
mask of what the move can be cancelled into. Walked in frame order (SET replaces, ADD ors, SUB clears), a Stand-mode
attack allows Stand Rush while the mask holds 0x4000. A SET of every bit (0xFFFFFFFF, the reset on `BAS_CANCEL_ED`,
`GRD_*`, `STY_S_OUT`) is not counted. Evidence, from 4fgm01prm (patch220):
- Of Yuya's 16 Stand-mode attacks, the bit is open on exactly two: `SPA_S_10` (ADD 0x094000 at 11, SUB 0x09C000 at 26)
  and `SPA_S_12` (ADD 0x094000 at 11, SUB at 22). These are the two moves ASBR's movelist calls Stand Rush skills:
  "Highway Star!" (236 + attack; Highway Star's `spa_05`, 18 `DAMAGE_ID_RUSH` hits) and "Sniff sniff sniff!" (22 +
  attack; `spa_07`, `DAMAGE_ID_COLLAPSE`).
- The other Stand specials do not have it: `SPA_S_11` "It still remembers your scent!" adds 0x090000 only, and the
  throw (`SPA_S_13 / 14`) and "Attack by following their scent!" (`SPA_S_15 / 16`) set 0.
- Yuya's Stand-mode normals (`ATK_S_5L` ... `2H`) carry the same masks as his Stand-off normals minus 0x4000. On the
  Stand-off normals the bit is the Stand-button cancel (into Stand mode): 5L adds 0x59E046 and SUBs 0x4000 at 7. So
  0x4000 reads as "the Stand button may act now"; in Stand mode, during an attack, that is the Rush.
- Highway Star's PRM (4hws01) has no cancel masks at all (his normals SET 0). His entries take Yuya's entry of the same
  event, named in `source`; converting him without Yuya's PRM leaves `allowed` null.

The movelist used is the JoJo wiki's ASBR page for Yuya (jojowiki.com, All-Star_Battle_R/Yuya_Fungami). Unsure: the
bit's meaning is inferred from one character; whether a window's closing frame still allows it is unknown.

## Conventions

**Source rig.**
- ASBR rigs are 3ds Max rigs: Z up, units in centimetres, the character facing -Y, the left side at +X.
- A coord's local transform is `T(pos) Rx Ry Rz S`, with Euler angles in degrees and column vectors.
- An animation's local rotation is the conjugate of its stored quaternion `(x, y, z, w)`. Checked on
  `4fgm01_bas_nut` frame 0: the median error against the clump's rest rotations was 2.5e-6.
- Translations and scales in an animation are the local values (they replace the rest values, they are not offsets).

**FBX file.**
- Y up (GlobalSettings: UpAxis 1, FrontAxis 2 / +1, CoordAxis 0 / +1, as Blender's exporter writes it).
- UnitScaleFactor 1, so the file is in centimetres, ASBR's own unit.
- TimeMode 6 (30 fps), with CustomFrameRate 30.
- `A = Rx(-90)` turns the rig Z up into Y up. After that the character faces +Z.

**Bones.**
- Bones carry Blender's bone-axis correction, the one `tools/fbx_anim.py` already undoes. With
  `C = Rz(90)` (game `(x, y, z)` = FBX `(y, -x, z)`):
  - a bone's FBX local is `C G C^-1`, where G is the xfbin local;
  - a root's FBX local is `A G C^-1`.
- Euler angles are XYZ (FBX eEulerXYZ, `M = Rz Ry Rx`). There is no Pre/PostRotation and the RotationOrder is 0.
- Euler values are unrolled from key to key: each key takes, of its two equivalent solutions plus multiples of 360,
  the one nearest the previous key, so nothing flips.

**Meshes.**
- Each NUD mesh is its own top-level Mesh model, named `group (k) [material]`, with Lcl Rotation (-90, 0, 0). Its
  vertices are in the source's rest space: the world of the model's mesh bone times the NUD vertex. Skinned meshes
  have an identity mesh bone; rigid ones, such as the teeth, are placed by it and get weight 1 on it.
- Clusters are written as Blender writes them, plus a BindPose:
  - Transform = bone bind world^-1 x mesh world;
  - TransformLink = bone bind world = `A W C^-1`.
- Normals are ByPolygonVertex. UVs are IndexToDirect with V flipped (1 - v). Vertex colours are written when the NUD
  has them.

**Materials.**
- One FBX Material per xfbin material.
- Its first texture group's first texture is DiffuseColor (`t_..._d_#0` on the body). A `_n` texture is the
  NormalMap and a `_s` texture is the SpecularColor.
- A two-layer eye material gets its baked texture as DiffuseColor instead, on the mesh's first UV layer `UV_baked`
  (see "Eyes: two-layer materials").
- The Video / Texture nodes point at `tex/NAME.png` by relative path.

### Eyes: two-layer materials

**The bug.** Yuya's eyes came out plain white in the Mapper (only a dark speck at the edge). Cause, from the files:
- His eye meshes (`4fgm01t0 eye_r` / `eye_l`, NUD shader `F130`) have **two UV sets**, and their materials
  (`4fgm01bod1_eye_r` / `_l`) two textures: `t_4fgm01_body01_d_#0` and `t_4fgm01_iris`.
- UV set 0 maps the whole eyeball into a small patch of the body texture, u 0.277 - 0.316, v 0.072 - 0.153. Every texel
  there is (255, 255, 255): the eye white.
- UV set 1 maps the iris texture: the front pole of the eyeball is at UV (0, 0), the rim at about +-0.38. The 256 x 256
  `t_4fgm01_iris` is transparent except a quarter iris in each corner (alpha 0 over 95% of it). With repeat wrap
  (wrap 1 / 1 on both NUD textures) the four corners join into one iris and pupil centred on UV (0, 0). The front
  vertex's UV is (0, -0.001), the pupil's black.
- The shader draws the iris over the eye white. The converter wrote only the first texture as DiffuseColor with UV
  set 0, the one the Mapper and Blender read, so only the white patch showed.
- Not a wrong texture, decode, colour set or skipped mesh. The iris is in `bod1` (and again in `bod1_f`), not in the
  col sets; it decodes as ARGB8 with real alpha.

**The fix (`bake_layers`).** An FBX material has one diffuse and the Mapper reads one UV layer, so the two layers are
baked into one texture:
- A material's second texture is a colour layer when it is not a map (`_n` / `_s` / `_m`, `haching*`) and the mesh
  has a second UV set.
- When the layer has transparent texels (Yuya's iris), it is composited over the base colour that UV set 0 shows. That
  colour is the median of the base texture's texels at the vertices; `base_spread` is the largest channel range of
  those texels (0 for Yuya).
- The result is rolled by half, so the iris sits in the middle of `tex/t_4fgm01_iris_on_ffffff.png`. It is saved
  again over each colour set's base into `tex/colN/` (all white on Yuya).
- It becomes the material's DiffuseColor. The mesh's first UV layer, `UV_baked`, is UV set 1 + 0.5 (the roll). Both
  repeat and clamp sampling show the iris. The original sets follow as `UV_0` and `UV_1`.
- In the game's repeat wrap, the back hemisphere's UV set 1 (values up to 12.8) also repeats irises. They are inside
  the head, as in the game.
- `CODE_model.json` notes it per material as `layer` (`kind`, `layer`, `base_texture`, `base_colour`,
  `base_spread`, `baked`, `uv_offset`, `uv_layers`).

**No UV animation; the eyes look around by bone.** The anms carry a material entry for each eye material: 18 FLOAT1
curves, one key each. Yuya's mot1 has 183 of them, mot1_4fgm01 2, and Highway Star's mot1 64. On the eyes they are all
(0 x8, 1 x4, 0 x4, 205, 0 or 1), so no UV offset ever changes. The one exception is curve 16, 136 instead of 205, in
`4fgm01_spa_03`. The eye direction is in the bones: `eye_r` / `eye_l` are keyed in 14 anms, and
`eyebone01/02_l/r` in about 140. These rotations are already in the animation FBX. The default
UV offset to write is therefore 0 (+ the bake's 0.5).

The sidecar's `material_anims` lists the material curves that do change:
- curve 15 of `4hws01_eff_aura03` (0.2 - 0.6);
- curve 0 of `4hws01line1_line`;
- curve 12 of `4hws01bod1_skin`, 0 -> 1 in `4hws01_hha_01`, `4hws01_spa_09_hit` and Yuya's `ghh1_atk` / `ghh1_cut`.

Curve 12 is probably the blend weight toward `t_4hws01_body02_d` (see below): Highway Star turning flesh-red. It is
not applied in the FBX. Material animation is not converted; these curves are only recorded.

**The other faces.**
- **Highway Star's** eyes (`4hws01bod1_eye`, shader `F802`, one UV set) are painted in `t_4hws01_body01_d`: gold
  slits, which render right. So do his teeth, tongue and mouth, and Yuya's (`bod1_skin`, one UV set; the mouth
  is closed at rest).
- **Highway Star's skin** (`4hws01bod1_skin`, `F808`) also has a second colour texture on UV set 1,
  `t_4hws01_body02_d_#0`. It is an opaque, flesh-red variant of body01, and UV set 1 equals UV set 0. The NUD gives it
  `NU_blendParam` 0, so the first texture alone shows at rest. It is recorded as a `blend` layer of weight 0, and the
  FBX keeps body01.
- `bod2` (acc1) has no second layer.
- `4hws01_eff_aura03` and `4hws01_eff_legline00` (effect meshes in `disk3` / `leg2`) have one too, but their
  textures are not in the files (shared effect textures). They are listed as `not baked`.

### Eyelashes: alpha cut-out cards

**The report.** In `fbx_preview`'s close-up, thick black patches surrounded both of Yuya's eyes, well past the lids.
The cause was the preview, not the FBX or the eye bake:
- `4fgm01t0 face (1)` (material `4fgm01bod1_skin`) includes 144 triangles of eyelash cards along the lids of the two
  eyes. The centres of the 120 cut-out ones are within 2.2 units of an eyeball's centre; the eyeball radius is 2.6.
- Their UVs lie in the body texture's lower left (u 0.129 - 0.187, v 0.513 - 0.779), on arcs whose RGB is solid black
  (100% of 13899 texels). The lash shapes are only in the alpha: 75% of those texels have alpha 0, 83% under 128,
  and the rest are opaque spikes. The rest of the face samples no texel under 128.
- The face's NUD material has no alpha test or blend (`F801`, src 2 / dst 0, alpha test 0, cull 1029). The xfbin
  material's alpha byte is 205 on every material. So the game must cut the cards by the texture's alpha in its
  shader. That is inferred from the art: drawn whole they are black patches; cut at 128 (or 205, nearly the same
  texels) they are thin lid lines with lashes, as ASBR shows Yuya.
- `fbx_preview` (`nud_preview.draw`) ignored alpha, so it drew the cards whole. The v2 conversion, from before the
  eye bake, drew the same patches, so the bake did not cause them.
- The Moveset Mapper already alpha-tests any texture with alpha (a texel under 250 anywhere: texels under 128 are
  not drawn, `Preview.cs`). There the lashes were already thin.

**Fix.**
- `fbx_preview` now alpha-tests by the Mapper's rule (`alpha_test` items in `nud_preview.draw`). `--no-alpha-test`
  draws the old way.
- `CODE_model.json` lists, per material, `alpha_cutout`: the triangles whose diffuse texel at the centre has alpha
  under 128. That is 120 of Yuya's 5862 skin triangles, all eyelash cards; the others' centres fall on a lash.
  Highway Star's only one is the `line1` effect model.
- The FBX carries no alpha-test flag. In Blender, set those materials to Alpha Clip. A
  TransparencyFactor link was not added: the body texture's alpha is 224 - 255 elsewhere, so an alpha-blending
  importer would make the whole body slightly see-through.

**Mapping back with `fbx_anim.py`.** `fbx_anim.game_locals()` returns G for every bone. For the root it returns G
relative to the root's rest. The test checks this on known keys.

**Frame rate.** `fbx_anim.py` assumes 60 fps, so it reads these 30 fps files at twice the frame count: key k lands
on its frame 2k and the frames between are interpolated. The animation keeps its real-time length (10 ASBR frames =
1/3 s = 20 Smash frames). Retime in the Mapper if the move needs another speed.

### Why 30 fps: an anm frame is 1/30 s, although ASBR runs at 60

ASBR runs at 60 fps; the original ASB ran at 30. The game's frame rate alone does not settle the anm frame length,
because animations carried over from ASB could still be keyed at 30. The evidence below comes from the data. It was
checked on 4fgm01's patch220 files.

**1. The PRM's frame numbers are anm frames, and the PRM sets the playback speed.**
- Each move's `PL_ANM_*` entry in `CODEprm.bin` (chunk `CODEprm_mot`; little-endian) starts with a 0x9C header. The
  header holds the event id, the anm name at +0x20 and the command count at +0x6C.
- The commands follow: 0xC8 bytes each, or 0x1F0 for a `DAMAGE_ID_*` block.
  - The command's frame is the u16 at +0x30 (0x270E = Start, 0x270F = End).
  - Its opcode is the bytes at +0x34 / +0x35, named as in the Love Deluxe toolbox's PRM analyser.
- `ME_ANM_SPEED_SET` holds its speed as a float at +0x4C.
- The command frames are all within the anm's length. For example, `atk_5l` (10 anm frames) turns its hitbox on at
  frame 4 and has its last cancel change at frame 8. So the PRM counts in anm frames, and the question becomes how
  many anm frames one 60 fps game frame advances at speed 1.

**2. With half an anm frame per game frame at speed 1, the moves' startups match the community's frame data.**

The table plays each move's speed changes frame by frame. Startup is the game frame on which the anm reaches its
`ME_ATKHIT_ON` frame. The wiki column is the community's 60 fps frame data (the Japanese ASBR wiki, wikiwiki.jp
jojoasbr, Yuya's page, as quoted in search results).

| Move (PRM offset in `4fgm01prm_mot`) | Anm frames | Speeds (anm frame: speed) | Hit on anm frame | Startup if 1/60 s | Startup if 1/30 s | Wiki startup |
|---|---|---|---|---|---|---|
| `atk_5l` (0x00D868) | 10 | 0: 2.0, 3: 1.0, 5: 1.5 | 4 | 2 | 5 | 5F (one quote says 7F) |
| `atk_5m` (0x00ECEC) | 20 | 0: 2.0, 6: 1.0, 8: 2.0 | 5 | 3 | 5 | 7F |
| `atk_5h` (0x010238) | 25 | 0: 1.5, 7: 1.0, 12: 4.0, 20: 0.8 | 8 | 6 | 11 | 11F |
| `atk_2l` (0x011DC4) | 10 | 0: 1.0, 4: 1.5 | 3 | 3 | 6 | 7F |
| `atk_2m` (0x013248) | 20 | 0: 2.0, 5: 1.5, 7: 2.0 | 5 | 3 | 5 | — |
| `atk_2h` (0x014B7C) | 25 | 0: 1.5, 8: 1.0, 10: 1.5 | 8 | 6 | 11 | — |

- At 1/60 s, Yuya's heavies would start in 6 frames and his lights in 2 or 3, far from the wiki's numbers.
- At 1/30 s, `atk_5h` matches exactly (11F) and the others fall within 0-2 frames.

**3. Moves with no speed changes.** The throw `atk_6nage_hit` (48 anm frames) and the GHA `4fgm01ghh1_atk` (415
frames; `4fgm01prm_gha` 0x003018) have no `ME_ANM_SPEED_SET`. They last 1.6 s and 13.8 s at 1/30 s, against 0.8 s
and 6.9 s at 1/60 s. The 1/30 s lengths are the plausible ones for a throw and a cinematic GHA.

**4. The 50-tick anms.** Three anms put a key every 50 ticks: `4fgm01_bas_jojo_02_ed`, `4fgm01_fce_weak_01` and
`4hws01_bas_s_jump`. At 1/30 s, those are 60 Hz keys, ASBR's own frame rate. At 1/60 s they would be 120 Hz keys,
which a 60 fps game never shows.

**What this means for the FBX.**
- The FBX play each anm at speed 1, 30 fps.
- In the game, the PRM's `ME_ANM_SPEED_SET` changes that speed within a move (Yuya's 5L runs its first 3 frames at
  2x). The FBX do not carry those speed changes; they are in `CODEprm.bin`.
- The FBX are a move's raw motion. A move's game timing (60 fps frames) is the anm frames divided by 0.5 x the PRM
  speed.

## The xfbin format (as read)

All values are big-endian.

**File layout.**
- A 0x1C-byte `NUCC` header.
- The chunk table:
  - 10 u32: the counts and sizes;
  - the type, path and name strings (cp932), aligned to 4;
  - the chunk maps (type, path, name indices);
  - the references (name, map);
  - the page indices.
- The pages.

**Chunks and pages.**
- Each chunk is `size u32, page-local map index u32, version u16, unk u16, data`.
- A page ends at its `nuccChunkPage`, which gives the page size (how many page indices it uses) and its reference
  count.
- A chunk names other chunks by page-local index.

**nuccChunkClump.**
- `u32 field00`, `u16 bone count`, 2 x u8, then 14 x u16 if field00 == 2.
- The `i16` parents, then the `u32` coord indices.
- `u16 model count`, 2 x u8, `u32`, then the model indices.
- Model groups `(i16 n, u8, u8, i32, n x i32)`, ending with `-1`.

**nuccChunkCoord.** 10 floats (pos, rot in degrees, scale, unk), then a u16.

**nuccChunkModel (version 0x7A).**
- Header: `u16 x3, u8 x2, u32`, then the clump, hit, mesh bone and NUD size (`u32` each).
- A bounding box (6 floats) if the attributes have bit 4.
- The NDP3 NUD, then `u16 material count` and the material indices.

**NUD.**
- Triangle strips with -1 restarts; 0x40 means a triangle list.
- Vertex types 0 / 1 / 2 / 3 / 6 / 7 use 16 / 32 / 64 / 64 / 20 / 36 bytes.
- Bone types 0x10 / 0x20 / 0x40 use 32 / 16 / 8 bytes. With bones, colours and UVs are in the vertex stream, and
  positions, normals and bones in the "add" stream.
- UV type 2 is 4 colour bytes; type 4 is 4 half-float colours.
- Bone ids index the clump's coords.

**nuccChunkMaterial.**
- `u16 group count, u8 alpha, u8, f32 glare, 3 x u8, u8 format`, then the format's floats.
- Texture groups `(i16 n, u16, i32, n x u32)`.

**nuccChunkTexture.**
- `u16 x4, u32 size`, then an NTP3 in which each texture's data follows its header (`0x10 + header size`).
- Formats: 0 / 1 / 2 are DXT1 / 3 / 5; 6 / 7 / 8 are 16-bit; 14 is XRGB8; 17 is ARGB8 (little-endian words, BGRA bytes).

**nuccChunkAnm.**
- Header: `u32 frame count` (ticks, 100 per frame), `u32 frame size` (ticks per key), then `u16` counts: entries,
  loop, clumps, others, other coords, coord parents.
- Clumps `(u32 reference, u16 bones, u16 models, indices)`. They name the page's references:
  - the clump name is its map's name;
  - the reference name is the instance (`4fgm01t0 lower teeth`, `4hws01leg1_l001`);
  - bones are reference names.

  A clump's "bone" list also holds its materials: 178 + 7 on Yuya, 152 + 3 on Highway Star. Second instances of a
  clump have renamed bones, so they are matched by position.
- The other-entry indices; the coord parents `(i16 clump, u16 bone, i16 clump, u16 bone)`, which may cross clumps.
- The entries `(i16 clump, u16 index, u16 format, u16 curve count)`, then the curve headers `(u16 index, u16 format,
  u16 keys, i16 flags)`.
- Each curve's data, padded to 4 from the chunk start.
- A bone entry's curves 0-3 are location, rotation, scale and visibility.

Key formats seen in 4fgm01 / 4hws01:

| Format | Key layout | Notes |
|---|---|---|
| FLOAT3 | 3 floats | |
| INT1_FLOAT3 | i32 tick + 3 floats | keyed |
| INT1_FLOAT4 | i32 tick + 4 floats | keyed quaternion |
| SHORT4 | 4 x i16 / 0x8000 | quaternion, not unit length: normalised |
| SHORT3 | 3 x i16 / 0x1000 | |
| SHORT1 | u16 / 0x8000 | read unsigned; 1 = visible |
| BYTE3 | 3 x u8 / 255 | |
| FLOAT1, INT1_FLOAT1, FLOAT1ALT | | |

- Keyed formats carry their tick. The other formats put one key every `frame size` ticks.
- A last key at tick -1 is dropped.
- 0x1A and 0x1B are held, with no interpolation.

## Results (this session's run, on the patch220 files)

**4fgm01 (Yuya).**
- `bod1`: 178 bones, root `4fgm01t0 trall`; 11 meshes, 9467 vertices, 15110 triangles.
- `bod1_f`: the same body again.
- 193 animations, all converted:

  | Source | Animations |
  |---|---|
  | mot1 | 183 |
  | ghh1 | 8 |
  | mot1_4fgm01 | 2 |

  - Four of the ghh1 animations (`hws_foot*`) move only Highway Star's feet.
  - 259 animation FBX in all.
  - Lengths run from 1 to 415 frames. 191 anms have 100 ticks per key; 2 have 50.
- The sidecars hold 31 cameras, 19 Particle / Trail chunks, and effect locators in 14 animations.

**4hws01 (Highway Star).**
- `bod1`: 152 bones, 9 meshes, 8778 vertices.
- `acc1`, one FBX each:

  | Clump | Bones |
  |---|---|
  | bod2 | 152 |
  | disk1 | 44 |
  | disk3 | 288 |
  | leg1_l | 10 |
  | leg1_r | 10 |
  | leg2 | 124 |
  | line1 | 148 |

- 65 animations, all converted: mot1 64, ghh1 1. This gives 72 FBX.

**Checks.**
- `xfbin_to_fbx_test.py --real`: every anm converts. Every FBX's bone count is its clump's, its frame count is the
  anm header's, and no key is NaN.
- Previews look right:
  - the models at rest, textured, front and side;
  - the faces close up (`fbx_preview.py --focus eye_ --zoom 0.4`): Yuya's blue irises and pupils with thin lid
    lines and lashes (the alpha-tested cards), Highway Star's gold eyes;
  - `atk_5l`, `atk_5h` and `atk_6nage_hit` (with Highway Star's feet);
  - Highway Star's `atk_s_5h`;
  - `dem_end_02` with Highway Star.

## Approximations and gaps

- **30 fps** comes from the PRM and the community frame data, not from the Blender addon (see "Why 30 fps").
- **PRM playback speeds are not in the FBX.** `ME_ANM_SPEED_SET` changes within a move are not applied to the keys.
  With `--prm`, the sidecar gives them as `rate_sets` for the Mapper to apply.
- **Hitbox fields are partly inferred:** the box shape, the up / side half sizes, +0x4C and the OFF frame (see "Rate
  sets and hitboxes").
- **Integer frames only.** Keys are sampled at integer frames, so anms with 50 ticks per key lose their half-frame keys
  (the motion between integer frames is interpolated).
- **Euler interpolation.** Every key is exact at its frame, but in between the FBX interpolates Euler values linearly.
  Near gimbal lock (Y about +-90 degrees) this differs from the game's slerp: 1596 curves step more than 45 degrees
  between frames, mostly at Y about +-90 degrees or in genuinely fast turns. The largest step is 180.
- **No visibility in the FBX.** The visibility curves (toggled / SHORT1) are only in the sidecar (`visible_frames`).
- **Material animations are not converted.** Entries of format 4 (18 FLOAT1 curves each) are not in the FBX. Curves
  that change are listed in the sidecar's `material_anims`; their meaning is unknown except as inferred above. None
  is on an eye.
- **Alpha cut-outs are not flagged in the FBX.** The eyelash cards need the diffuse alpha as a cut-out (the Mapper
  and `fbx_preview` do this; other viewers may need Alpha Clip). `alpha_cutout` in the model JSON lists them.
- **Two-layer materials are baked** (the eyes): the base is taken as one flat colour (exact for Yuya, whose eye white
  is flat). An opaque blend layer (Highway Star's body02) is not mixed in; its weight is 0 at rest.
- **Scale** is taken as the local value, with no segment-scale compensation.
- **Particle / Trail / Billboard bodies** are not decoded. Only the bones and effects their pages reference are
  listed, and their frames are unknown.
- **`nearest_bone` is inferred** from distances. Where the animation names the parent itself, it is given as `parent`.
- **Material slots are a heuristic:** first texture = diffuse (or the baked eye), `_n` = normal map,
  `_s` = specular. The NUD shader
  flags and the other textures are listed in `CODE_model.json`.
- **Missing textures.** Textures from other files are missing: the `0cmn` hatching textures and the effect / aura
  textures. Their materials have no image, and the JSON lists them as `missing`.
- **Unused chunks.** `Dynamics` (Yuya's physics bones), `eff1`, `prm*`, `anmofs` and `skill` are not read by the
  converter. `xfbin_info.py` lists their chunks.
