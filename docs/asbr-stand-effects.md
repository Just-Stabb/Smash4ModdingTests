# ASBR Stand effects: Stand on, Stand off and the Stand aura

This doc covers how JoJo's All-Star Battle R draws the three Stand effects the user asked for (the flash when a Stand
comes out, the flash when it goes away, and the aura that plays around a Stand while it is out), and how to rebuild
them for Yuya Fungami's Highway Star in Smash 4. It sits next to `docs/asbr-stand-code.md` (Stand states and
mechanics) and `docs/yuya-build-plan.md` (phase 8 is effects).

Every claim has a label:
- **read**: taken straight from the file or the code at the address given;
- **inferred**: deduced from what was read, not proven;
- **open**: not known yet.

Addresses are offsets in the Switch `main` (the same image as `docs/asbr-stand-code.md`).

Sources:
- `ecmn.xfbin` from the launch data (`data_cpk/effect`): the common effects, plain NUCC.
- `4fgm01eff1.xfbin` from patch 2.2.0 (decrypted): Yuya's own effect file.
- `4fgm01mot1.xfbin` and `4hws01bod1.xfbin`: the animations that place effects, and Highway Star's skeleton.

Every file was parsed read-only with `tools/asbr_eff_info.py` (below) and `tools/xfbin.py`. No game data or images
are in the repository.

## Short answers

| Effect | Where it lives | What spawns it | Recommended Smash 4 build |
|---|---|---|---|
| **Stand on** flash | `ecmn_stand_start00` (common): a 15-frame Particle with 6 emitters | Stand slot 0x18B0 (0x6B4A4), effect id 0x33, at the Stand's `trall` / `spine1` | a one-shot ptcl emitter set |
| **Stand off** flash | `ecmn_stand_end00` (common): a 16-frame Particle with 6 emitters | Stand slot 0x18B8 (0x6B590), effect id 0x34, at the same bones | a one-shot ptcl emitter set |
| **Stand aura** (while the Stand is out) | `ecmn_stand_loop_aura00` (common): a 200-frame loop on the `ecmn_stand_aura00` rig, a flame shell around the body | Stand slot 0x1888 (0x6B22C), effect group "AURA", effect id 0x35, at the Stand's `t0` | a flame-shell mesh with a UV-scroll material animation, either as a part of Highway Star's model or as an effect model that follows his root bone |
| Stand Rush flash (bonus) | `ecmn_stand_rush00` (common) | player slot 0x1878 (0x2AA7BC), effect id 0x36, on the **user** at `trall` / `spine1` | a one-shot ptcl, if Stand Rush is ported |

The ids are confirmed by the launch data's `effectprm.bin.xfbin` (data_cpk/spc): its records are {u32 id, u32 kind,
path[0x20], name[0x20]}, and 0x33 / 0x34 / 0x35 / 0x36 are `ecmn_stand_start00` / `end00` / `loop_aura00` / `rush00`,
kind 1, all in `data/effect/ecmn.xfbin`.

Two more answers:
- Highway Star's own `4hws01_eff_aura01` in Yuya's file **adds** to the common aura and does not replace it. It is a
  blue recolour of the same flame shell, used only by some moves (see "How Highway Star's own aura relates").
- The halation pieces in Yuya's file belong to his GHA cinematic only. They are not a Stand-on glow.

## Part 1: the common Stand effects (`ecmn.xfbin`)

`ecmn.xfbin` (14.8 MB) holds every common effect. The Stand ones are in pages p451 to p459, plus their billboards
and textures. (read)

### The aura rig `ecmn_stand_aura00` (pages p451, p452)

**Bones** (read). There are 10, in clump order; all rest rotations are 0 except `l1`:

| # | Bone | Parent | Rest position |
|---|---|---|---|
| 0 | `trall` | (root) | (0, 0, 0) |
| 1 | `h1` | trall | (0, 0, 0) |
| 2 | `h2` | h1 | z +50 |
| 3 | `h3` | h2 | z +50 |
| 4 | `h3nub` | h3 | z +50 |
| 5 | `l1` | trall | (0, 0, 0), rotation (-180, 0, -180), so it points down |
| 6 | `l2` | l1 | z +45 |
| 7 | `l2nub` | l2 | z +35 |
| 8 | `skin00` | trall | z -80 (the mesh bone of the first mesh) |
| 9 | `skin01` | trall | z -80 (the mesh bone of the second mesh) |

So `h1` to `h3nub` is a 150-unit chain running up, and `l1` to `l2nub` is an 80-unit chain running down. Up is +z
(3ds Max). (read)

**Two meshes**, each 460 vertices and 704 triangles. (read)

| Mesh | Bounds | Skinned to | Material |
|---|---|---|---|
| `skin00` (inner shell) | x / y ±119.6, z -14 to 277.5 | h1, h2, h3, l1, l2 | `ecmn_stand_aura00_00` |
| `skin01` (outer shell) | x / y ±153.5, z -18 to 344 | h1, h2, h3, h3nub, l1, l2, l2nub | `ecmn_stand_aura00_01` |

- Both are flame-shaped shells around a vertical axis, open at the ends.
- Vertex colour is white. Vertex alpha runs 0 to 1 (mean 0.913), fading the top and bottom edges.
- Draw settings: NUD shader 0x3F008, source blend 5, destination blend 146 (skin00) or 177 (skin01), no culling,
  `NU_blendType` 2.

These are CC2's raw blend values. They draw as an additive-style glow (inferred from the textures, which are bright
on black or alpha-masked). The exact blend equation is open.

**Materials** (read). Both have glare 0.2 and three textures: `ecmn_stand_aura04`, `ecmn_stand_aura01` and
`ecmn_falloff05`.

The static float block:
- `_00`: [0, 0, 2, 0.5, 0, 0, 2, 1, 1, 1, 0.2, 1]
- `_01`: [0, 0, 3, 0.5, 0, 0, 3, 1, 1, 1, 0.2, 1]

What the floats mean (inferred): [0, 1] is the UV offset of texture 0, [2, 3] its UV scale (2 x 0.5, or 3 x 0.5),
[4, 5] the UV offset of texture 1, and [6, 7] its UV scale. The meaning of [8] to [11] is open.

**Textures** (read; colours are alpha-weighted means of the decoded first mip):

| Texture | Size and format | Colour | Role (inferred) |
|---|---|---|---|
| `ecmn_stand_aura04` | 256 x 256, DXT5 | **orange #FCB317**, brightest #FFE6B4; alpha mean 0.09 | the flame colour layer: wispy flame strands |
| `ecmn_stand_aura01` | 128 x 128, DXT5 | white (grey-only) | a scrolling mask |
| `ecmn_falloff05` | 64 x 64, DXT5 | grey ramp, mean #232323 | a rim / falloff ramp |

**Dynamics** (page p451, 58 bytes; layout inferred, values read): the rig has a `nuccChunkDynamics` with two spring
groups.
- One starts at clump bone 2 (`h2`) and covers 3 bones: h2, h3, h3nub. Its parameters are (0, 1.0, 0.8, 1.0).
- One starts at bone 6 (`l2`) and covers 2 bones: l2, l2nub. Its parameters are (0, 1.0, 0.4, 1.0).

So the flame's upper and lower tips **sway with the Stand's movement through spring physics**. That explains why no
animation keys the `h` / `l` bones: none in ecmn or in Yuya's files moves them (read). The meaning of each spring
parameter is open.

### `ecmn_stand_loop_aura00`: the aura while the Stand is out (page p455)

This is an animation of the rig above: 200 frames, looping (read). One instance, `ecmn_stand_aura00_skin00`.

**`trall` is constant** (read):
- position (0, 0, -50)
- rotation 0
- **scale 0.6** on every axis
- **opacity 0.5**: the FLOAT1 visibility channel. The mesh bones stay at 1.

**Material curves.** There are 18 per material. Curves 0 to 2 change linearly over the 200 frames; the rest are
constant. (read)

| Material | curve 0 | curve 1 | curve 2 |
|---|---|---|---|
| `_00` (inner shell) | 0 → 1 | 0 → 6 | 0 → -4 |
| `_01` (outer shell) | 0 → 1 | 0 → 7 | 0 → +4 |

- The constants are: 5 = 0.2; 8, 9, 10, 11 = the float block's [2], [3], [6], [7]; 12, 13 = 1, 1; 14 = 0.2;
  15 = 0.2 (glare); 17 = 1.
- What the curves mean (inferred):
  - curve 0 is texture 0's U offset: the flame texture goes once around the body every 200 frames;
  - curve 1 is texture 0's V offset: the flames rise 6 or 7 tiles per 200 frames, about 1 tile every 30 frames;
  - curve 2 is texture 1's U offset: the mask turns around the body, one way on the inner shell and the other way
    on the outer one.

**Placement**: the code attaches it to the Stand's bone `t0` (below). On Highway Star, `4hws01t0` is the
hip-level root bone, at (0, 1, 102.5) under `trall` (read from `4hws01bod1`).

So the aura is the rig at 60% size, with its base 50 units below the hips. Its rough extent (inferred from the
bounds x 0.6):
- inner shell: ±72 wide, about 170 tall;
- outer shell: ±92 wide, about 210 tall;
- from around knee height to well above the head (Highway Star's head is about 170 up).

On top of that, the code scales the whole group by `standAuraScale` (below).

### `ecmn_stand_start00`: the Stand-on flash (pages p458, p459)

**The animation** (read):
- 15 frames, no loop.
- It places three locators, `ecmn_dmy001` to `003`, all at the origin and visible.
- The Particle chunk (1872 bytes) does the drawing. Its page lists its pieces in this order: the animation itself,
  then `ecmn_bd_hitsimblering20f_00`, `ecmn_bd_add_particle00`, `ecmn_bd_shock00`, `ecmn_bd_stand_aura00`,
  `ecmn_ptcl_hitsimble07` (an animation) and `ecmn_bd_blackline00`.

**The emitter records.** The Particle body holds six emitter records of 0xD0 bytes, numbered 1 to 6. Record N uses
the page's piece N. A table at +0x508 gives the type of each record's piece: 5 for a billboard, 2 for an animation.
(The layout is inferred; the values are read.)

Each record has three RGBA colour keys at +0x8C, +0x9C and +0xAC (inferred from the values: the "blackline" record
is black, the fading records end at alpha 0).

| # | Piece | Texture (colour) | Colour keys (start → middle → end) | Notes (inferred) |
|---|---|---|---|---|
| 1 | `bd_hitsimblering20f_00` (a ring billboard) | `ecmn_hitring00` (grey) | white (1, 1, 1, 1) → cream (0.918, 0.875, 0.705, 1) → gold (0.749, 0.728, 0.162, 1) | an expanding ring, scale keys 2 → 2.2 → 2.4 |
| 2 | `bd_add_particle00` (sparks) | `ecmn_particle01` (grey) | white (1, 1, 1, 1) → pale blue (0.851, 0.911, 1, 0.52) → (0.839, 0.902, 1, 0) | small sparks; scale 6 → 8 → 10 |
| 3 | `bd_shock00` (a shock wave) | `ecmn_shock00` (grey) | light grey (0.79, 0.79, 0.79, 1) → (0.8, 0.8, 0.8, 1) → (0.8, 0.8, 0.8, 1) | a burst |
| 4 | `bd_stand_aura00` (the flame burst) | `ecmn_stand_aura04` (orange) x `ecmn_stand_aura02` (mask) | white tint at alpha 0.43 → 0.42 → 0 | the main orange flame flash; a different record type (flags 0x01000001); the count field is probably 4 |
| 5 | `ptcl_hitsimble07` (a distortion disc) | `ecmn_normal01` (a normal map) | (1, 1, 1, 0.73) → (0.698, 0.757, 0.918, 0.6) → (0.161, 0.259, 0.749, 0) | heat-haze refraction: a 196-vertex disc, shader 0x3F009, a 16-frame looping normal scroll |
| 6 | `bd_blackline00` (speed lines) | `ecmn_line00` (grey) | black (0, 0, 0, 1) all through | black radial lines; the count field is probably 40 to 60 |

**The flame billboard `ecmn_bd_stand_aura00`** (read):
- Material: glare 0.2; floats [0, 0.44, 3, 0.25, ...]; textures `ecmn_stand_aura04` and `ecmn_stand_aura02`
  (128 x 128 DXT5, grey).
- Body: 201 samples of 14 floats. The tracks are inferred:
  - a UV offset going (0, 0.44) → (1, 7.44): the flame scrolls upward;
  - a UV scale of (3, 0.25);
  - a value of 0.2 that drops to 0 halfway through: probably glare.

Every texture except `ecmn_stand_aura04` is grey (read). So the flash's colour comes from three places: the orange
flame texture, the colour keys above (a gold ring, pale-blue sparks, black lines), and the blue tint on the
distortion.

### `ecmn_stand_end00`: the Stand-off flash (pages p453, p454)

The layout is the same as the start: 16 frames, no loop, the same six-record Particle. Only these differ (read):

| # | Piece | Change from the start flash |
|---|---|---|
| 1 | `bd_hitsimblering10f_00` (a shorter ring) | white → light grey (0.918) → white; scale 2.5 → 1.5 → 0.5: **it shrinks**, where the start ring grows |
| 2 | `bd_add_particle00` | yellow-to-white sparks: (1, 0.949, 0.369, 0.06) → (0.949, 1, 0.404, 0.26) → (0.973, 1, 0.847, 0.07); scale 10 → 8 → 1 |
| 3 | `bd_shock00` | the same colours; smaller (0.8 → 1 → 1.2) |
| 4 | `bd_stand_aura01` | alpha 0.49 → 0.49 → 0; count field 5; this billboard has 101 samples, and its UV offset runs (0, 0.44) → (-1, -5): **the flames scroll downward**, into the body |
| 5 | `ptcl_hitsimble07` | the same distortion |
| 6 | `bd_blackline00` | the same black lines |

### `ecmn_stand_rush00`: the Stand Rush flash (pages p456, p457)

- 15 frames, one locator. (read)
- Four records (read):
  - `ecmn_particle04` streaks: (0.96, 0.96, 0.96, 1) → white → white, alpha 0 at the end;
  - `bd_shock00`: white;
  - `bd_hitsimble08` (`ecmn_wave01`): white, alpha 0.82 → 0.8 → 0;
  - `bd_add_ring00`: white → (0.918) → (0.749 grey).
- So it is white and grey, with no gold or blue.

### The other pieces the coordinator listed

- `ecmn_bd_stand_aura00` / `01` are the flame billboards inside the start and end flashes (above). (read)
- `ecmn_bd_stand_smoke00` and `_32f` are smoke billboards (`ecmn_smoke00` x `ecmn_gradation01`, glare 0.01).
  - Neither the Stand effects nor any of Yuya's files use them, so they belong to something else.
  - Nothing in `ecmn.xfbin` references them (read). Their user is open and probably not needed.
- `ecmn_stand_aura00` (the texture) is 256 x 256 DXT5 and grey. No Stand effect references it (read).
- `ecmn_stand_aura04` is also used by `ecmn_bd_hit_gogogocore00`, the "gogogo" hit core (read).
- The `rippleaura` / `bd_aura` family is not referenced by any Stand effect or by Yuya's files (read). It is not
  part of the Stand on / off / aura.

## Part 2: Yuya's own file (`4fgm01eff1.xfbin`)

### Contents

2.88 MB. (read)

| Chunk type | Count |
|---|---|
| Anm | 51 |
| Billboard | 7 |
| Clump | 30 |
| Coord | 96 |
| Material | 38 |
| Model | 38 |
| Particle | 15 |
| Texture | 23 |

The groups that matter here:

**Clump `4hws01_eff_aura01`** (its bones are named `4hws01_eff_aura02_*`): Highway Star's flame aura. See the next
section.

**`4hws01_eff_aura02` / `aura02b`**: small foot flames (read).
- Mesh: one bone, rigid, 84 vertices / 120 triangles, about 36 x 39 x 18.
- Material: glare 0.01. Textures `4hws01_eff_aura03` (64 x 64, DXT5, #7566E0) and `4hws01_eff_aura04`
  (256 x 256, DXT5, #4947BC, brightest #4ACAFF).
- Vertex alpha mean: 0.48 for aura02, 0.24 for aura02b.
- Used on the legs in `spa_bullet00_*` (instances `aura02_r000` / `l000` on `leg1_r` / `l`), `ptcl_flight01` and
  `02`, and `ptc_l/r_leg03`. `aura02b` is used in the throws (`4nage_hit`, five instances).

**`4hws01_eff_aura03`**: a sphere about 100 across (read).
- Mesh: 234 vertices / 360 triangles.
- Textures: aura03, aura04 and `ecmn_falloff02` (a rim).
- Draw settings: shader 0x3F008, `NU_blendType` 3.
- Used hundreds of times in the GHA (`ghh1`), `hha_01` and the `leg04` moves.

**`4fgm01_eff_halation01` to `03`**: a cone of light (read).
- Mesh: 539 vertices / 960 triangles, skinned to `top00` (y +50, scaled 0.15 in x / z) and `low00` (y -150, scaled
  1.1).
- Textures: `halation0N` (1024 x 64, DXT5, grey) and `ecmn_wave00` (for 03, `ecmn_gradation01`).
- Animation `ptcl_halation0N`: 1024 frames, a slow UV scroll.
- Only `4fgm01ghh1_atk` (the GHA cinematic) uses it. There is no AURA or halation code in Yuya's class (0xDA000 to
  0xDD9FF). So halation is a GHA light, not a Stand-on glow on Yuya (inferred).

**Also in the file**: the footmark, leg, arm and sole models, `legline`, `ptc_leg04_*`, `spa09`, the bullets, and
the billboards `bd_line00` to `02` (line00 uses `ecmn_line00`; line01 / 02 use their own white textures with
glare 1.0). They are move effects. (read)

### How Highway Star's own aura relates to the common one

`4hws01_eff_aura01` is **the common rig with recoloured textures**. Compared with `ecmn_stand_aura00` (read):

| Part | Common rig | Highway Star's copy | Same? |
|---|---|---|---|
| Bones | 10, same layout and rest pose | 10, renamed | the same |
| Meshes | 460 v / 704 t each | 460 v / 704 t each | the same: positions within 3e-5, UVs, vertex colours, weights and faces identical |
| Materials | float blocks, glare | | the same, byte for byte (80 of 80 bytes) |
| Colour texture | `ecmn_stand_aura04`, 256, DXT5, orange #FCB317 | `4hws01_eff_aura01`, 256, DXT3, **blue #2E1AC8**, brightest #BDBEFF | the same strands (alpha correlation 0.993, brightness correlation 0.969), hue changed |
| Mask texture | `ecmn_stand_aura01`, 128 | `4hws01_eff_aura02`, 128, white | a related pattern (alpha correlation 0.65) |
| Falloff texture | `ecmn_falloff05` | `4hws01_eff_falloff01` | the same pixels |
| Dynamics chunk | yes | **none** | Highway Star's copy does not sway |

Its animation `4hws01_eff_ptcl_aura01` (200 frames, loop) has the same material curves as the common loop (0→1, 0→6,
0→-4 and 0→1, 0→7, 0→+4). Only `trall` differs (read):
- position (0, 100, 0);
- a constant rotation quaternion (0.3265, -0.6272, 0.6272, -0.3265);
- scale 1, opacity 1.

So it is a full-size, full-opacity, re-oriented blue flame.

**Who uses it** (read): only move effects.
- The Particle chunks of `4fgm01ghh1_atk`, `4fgm01_atk_6nage_hit` and `4hws01_spa_08_hit`;
- `ptcl_flight03`;
- `ghh1_s_bullet01`: 15 copies at once on a 30-frame loop, scrolling 0.15 / 0.9 / -0.6 per 30 frames.

The Stand code never names it: the aura table uses id 0x35 (below).

**Answer**: the character file **adds** a blue variant for moves and **does not override** the common aura. While
Highway Star is out, the aura is the common `ecmn_stand_loop_aura00` (inferred).

The reasoning:
- `effectprm` is one global table keyed by id. The loader at 0x34D8C reads `count`, then `count` entries of 0x48
  bytes: { int id, int kind, char[0x20], char[0x20] }, stored by id. There is no per-character table and no colour
  field (read).
- Highway Star uses the generic table, id 0x35.
- No string in `main` points to a texture swap or an aura colour. The only aura parameters are `standAuraScale` and
  `styleAuraScale` (read).

**Settled by the user:** Highway Star's aura while he is out is golden yellow in game, which is the common aura
(`ecmn_stand_aura04`, #FCB317, brightest #FFE6B4), not his blue copy.

### Where Yuya's animations place the common Stand effects

These are Particle pages in `4fgm01mot1.xfbin` (read):

| Animation | Common effects it plays | Bones |
|---|---|---|
| `4fgm01_dem_start_01_st` (intro) | `ecmn_stand_start00` and `ecmn_stand_loop_aura00` | `ecmn_dmy001` and `4hws01t0` |
| `4fgm01_dem_start_01_lp` | `ecmn_stand_loop_aura00` | `4hws01t0` |
| `atk_4nage_hit`, `atk_6nage_hit`, `spa_03_01` to `03` | `ecmn_stand_end00` (the Stand leaves at the end of those moves) | |

## Part 3: what spawns the effects (Switch code)

### The effect plumbing (read)

Each character has an effect-group manager at `+0x918`. It talks to the `nuccEffectManager` singleton (0x721C80;
the source path in the binary is `nuccEffectManager.cpp`).

| Address | What it does |
|---|---|
| 0x44A1C | creates a named group |
| 0x44BC8 | adds a member to a group |
| 0x44D18 | **spawns an effect**: (manager, effect id, group name, bone 1, bone 2, follow flag, ...). 0x451A8 is the same with a position instead of bones |
| 0x46D0C | spawns a whole table. Each 0x68-byte entry is { name +0, bone +0x30, effect id +0x60 }. It kills the group first (0x46B0C), then calls 0x44D18 for each entry |
| 0x46B0C | kills a group |
| 0x470DC | shows or hides a group (two flags, through 0x7236F0 / 0x7222B8). 0x47218 = show (1, 1); 0x47224 = hide (0, 0) |
| 0x47248, 0x48994 | set a group's scale |

### The aura (group "AURA", effect id 0x35)

**Setup**: generic Stand init, 0x65D78 (read).
- Creates group "AURA" and adds "T0_01" to it.
- Turns the aura on: Stand `+0x260D8` = 1 and `+0x2608C` = 1.
- Reads `standAuraScale` (the name is at 0xEEFEA6) from the Stand's parameter store at `+0x7588` (0x6F88C, default
  1.0) and stores (s, s, s) at `+0x26090`.

**The table**: global 0x15406C0, built at static init 0x641E4 to 0x64214 (read).
- It has one entry: name "T0_01", bone **"t0"**, effect id **0x35**.
- Highway Star's vtable 0x13FBDF0 uses the generic slots, so it uses this table. So do KKK and 5GAC.
- Some other Stands have their own tables and ids: Horse 0x7E, PSP 0x10B, RHC 0x6D, YKK 0x104, GRN 0x54, PPP 0x126.

**Start: slot 0x1888 = 0x6B22C** (read).
1. If `+0x2608C` is set, it kills "AURA" (0x46B0C).
2. It spawns the table (0x46D0C).
3. It sets the group scale to `+0x26090`, i.e. `standAuraScale` (0x47248).
4. If slot 0x18A8 (0x6B438: the Stand and its owner are drawn) is true, it shows the group; otherwise it hides it.

**Stop: slot 0x1890 = 0x6B3CC** kills the group (read).

**Who starts it** (read):
- the Appear path 0x6A7B0 (call at 0x6A820);
- slot 0x1818 = 0x6A54C (0x6A744);
- the Stand's In state enter, 0x6E138.

**Who stops it** (read):
- the Out state exit, 0x6E2C8;
- the Out update, 0x6E300, when the Stand isn't drawn;
- Disappear, 0x6A9EC (0x6AB68).

**Hidden while not drawn** (read):
- Yuya's player slot 0xEB0 = 0x2A7CBC shows the player and the Stand's AURA. It goes through 0x2829A0, which calls
  0x47218 on "AURA".
- Slot 0xEB8 = 0x2A7D50 hides them (0x282A10 → 0x47224).
- The generic character hide 0x2728B8 also calls 0x282A10, so hiding a character hides its AURA group.

**So**:
- the aura plays the whole time the Stand is out;
- it is killed when the Stand leaves (Out, or vanishing on a hit);
- it is **hidden, not killed**, while the Stand or Yuya isn't drawn. (read)

Not traced: other callers of 0x1888 / 0x1890 in 0x5F000 to 0x60600 (SPM), in the Atk state (0x6E988, 0x6EA9C) and
in GoBack / SPM (0x6ECE0, 0x6F084, 0x6F1B4). (open)

### The on and off flashes (group "DEF", ids 0x33 / 0x34)

**On-flash: slot 0x18B0 = 0x6B4A4** (read).
- It runs only if slot 0x18A8 is true (the Stand is drawn).
- It spawns effect **0x33** in group "DEF" at the Stand's bones `trall` / `spine1`, or at a position if the caller
  gives one.
- It then sets the group scale to `standAuraScale` (0x48994).

**Off-flash: slot 0x18B8 = 0x6B590** is the same with effect **0x34**. (read)

**Callers** (read):

| Flash | Called from |
|---|---|
| on-flash | In state enter 0x6E138 (with no position, so at `trall` / `spine1`); Appear 0x6A7B0 (0x6A808); slot 0x1818 (0x6A734) |
| off-flash | Out state exit 0x6E2C8; Disappear 0x6A9EC (0x6AB58) |

**Which effects these are** (read: the launch data's `effectprm.bin.xfbin`):
- 0x33 = `ecmn_stand_start00`, 0x34 = `ecmn_stand_end00`, 0x35 = `ecmn_stand_loop_aura00`.
- Yuya's intro pairs start00 with loop_aura00 on `4hws01t0`, which is the code's "t0".
- His exits play end00.
- 0x33 to 0x36 sit in a run, and 0x36 is the Stand Rush effect (next).
- `effectprm` confirms all four (id 0x33-0x36, kind 1, `data/effect/ecmn.xfbin`).

**Is the on / off flash a common effect?** Yes. It is in `ecmn.xfbin`, the file used here, from the launch data
(`data_cpk/effect`). (read)

### Stand Rush (effect id 0x36, `ecmn_stand_rush00`)

Player slot 0x1878 = 0x2AA7BC spawns effect 0x36 in group "DEF" at `trall` / `spine1` (0x2AA880). (read)
- It does this on the **player's** manager (player +0x918), so the flash is on Yuya, not on the Stand.
- 0x2AA894 does the same (0x2AA924). It is called from 0x29E340.

Correction to `docs/asbr-stand-code.md` section 6: the "DEF sphere" there is this effect spawn in the effect group
"DEF". It is not a collision sphere.

### `standAuraScale` and `styleAuraScale`

**`standAuraScale`** scales the aura group and both flashes (read; addresses above).
- It is read from the Stand's constParam store at `+0x7588`, loaded by 0x245AE0 (around 0x245CC0 to 0x245DA4):
  first `data/spc_param/0cmn01_constParam.xfbin`, then `data/spc_param/<code>_constParam.xfbin`.
- The patch has no `4fgm01` or `4hws01` constParam. So Highway Star gets the common value, or 1.0 if that is absent
  (inferred).
- The patch's copies are encrypted, so **the value is open**.

**`styleAuraScale`** (0xEF8DC8) is used only by Pet Shop's class (0xD1180 in 0xD0D94). It is not relevant to
Highway Star. (read)

### `STND_ON` / `STND_OFF`

These strings (0xF04CBC / 0xEDE463) are hashed condition tags (0x631D60). Player slot 0x1618 (0x2A8210; Yuya's
override 0xDC30C) pushes them to a list. They are AI or voice conditions, not effects (inferred). `SCM_STAND_ON`
(0x2AA598) is a message.

### Halation on Yuya

No Stand code touches it. Highway Star's NoDisp-exit override 0xDD8F4 calls 0xDBE68 for Yuya. That function clears
Yuya's effect-handle list at `+0x26484`, which is TimeSkip bookkeeping (`BeginTimeSkipped`, 0xDC1E0). (read)

So halation is the GHA's light cone only (inferred, from Part 2).

## Part 4: rebuilding them in Smash 4

Colour accuracy comes from the files: take the textures and colour keys above as they are.

Every texture except the two flame textures is grey, so most colour lives in emitter colour keys. Smash's ptcl
colour keys (`docs/ptcl-format.md`) carry those directly.

For our own textures, follow the rule in `docs/custom-effects.md`: match the template slot's format and channel
layout (BC4 with the shape in R = G = B for the grey ones). The orange flame needs a colour format (DXT5).

### The aura: a flame-shell mesh with a scrolling material

**Option A (recommended): a model part on Highway Star's model**, which is Luma's model slot.

What to build:
- Convert the two `ecmn_stand_aura00` shells with the existing xfbin → NUD path (`tools/xfbin.py` `parse_nud`,
  `tools/nud.py`).
- Bind them rigidly to RotN (ASBR's `4hws01t0`, the same bone the code attaches the aura to).
- Bake the placement into the vertices: scale 0.6 x `standAuraScale`, offset (0, 0, -50), in the model's units.
- Give them an additive material with the orange `ecmn_stand_aura04` colour, the `stand_aura01` mask and the
  `falloff05` ramp. Set alpha 0.5 (the loop's opacity) through the material's colour or alpha gain.
- Scroll it with an MTA: U 1 and V 6 (outer shell V 7) per 200 frames on the colour layer, and the mask's U -4 / +4.

Why this option:
- Visibility follows the model, which matches ASBR: hidden whenever the Stand isn't drawn.
- No effect slot.
- No bones added: rigid binding to an existing bone costs 0 against the 14-joint table and the bone budget in
  `docs/yuya-build-plan.md`.

Costs and risks:
- 920 vertices / 1408 triangles, with additive overdraw on a large shell.
- Hiding it early: ASBR kills the aura when Out starts, while the Stand stays drawn for 9 more frames, so the Out
  state needs a mesh-visibility switch to drop it at that point.
- No spring sway: Smash has no Dynamics. Bake a gentle sway into a looping bone animation, or skip it, since
  Highway Star's own copy has no Dynamics either.
- Whether a fighter shader takes an animated UV scroll on two textures has to be checked. The fighter-material
  equivalent of `NU_effTransUV`, e.g. `NU_colorSamplerUV` driven by the MTA, is unverified. If only one layer can
  scroll, split it: one shell per layer.

**Option B: an effect model** (`model/Eff…` in Yuya's own effect bank).

What to build:
- The same two meshes and textures.
- A 10-bone vbn: the rig as is, with the `l` / `h` chains static.
- `model.mta` with `NU_effTransUV` per frame (the path `tools/xv2_to_nud.py` already writes, see
  `docs/xv2-model-conversion.md`).
- Played from MSC as a following effect on RotN (EffectModule 0x2717-style) when the Stand comes out. Ended on Out
  and on vanish, and hidden while Luma is hidden.

Pros and cons:
- It keeps the effect apart from the model.
- It costs a live effect for the whole match, and every hide / show / end has to be scripted.

**Not recommended for the aura: a ptcl emitter.** The look is a continuous shell that follows the body. Particles
would only approximate it, and colour fidelity would come from approximated keys rather than the file's own texture.

**Blue or orange?** Going by the data, the always-on aura is the common orange one (Part 2). Highway Star's blue
copy belongs to the moves that use it.
- **Settled (the user):** the aura while he is out is golden yellow: the common one. The blue copy is only for the
  moves that use it.
- Either way the colours come straight from the decoded textures.

### The on and off flashes: one-shot ptcl emitter sets

Build two emitter sets in Yuya's effect bank (`docs/custom-effects.md`, `tools/ptcl.py`), one per flash. Each is
15 or 16 frames. Play them from MSC at Luma's chest bone (BustN / WaistN, the nearest to ASBR's `spine1`), scaled by
`standAuraScale`:
- the on-flash in the summon state;
- the off-flash on dismiss and on vanish.

| ASBR record | ptcl emitter |
|---|---|
| ring | a ring (BC4 ring texture); the colour keys white → cream → gold; scale 2 → 2.4 (start) or 2.5 → 0.5 (end) |
| sparks | small sparks; the colour keys as read (pale blue for the start, yellow-white for the end) |
| shock | a grey 0.8 burst |
| flame billboard | 4 (start) or 5 (end) camera-facing quads with the orange flame texture; alpha 0.43 / 0.49 → 0; a UV scroll upward (start) or downward (end) |
| distortion | Smash's refraction emitter type (the "shimmer" emitters in `docs/custom-effects.md`); tint keys as read |
| black lines | about 40 to 60 thin black streaks |

Smash's colour keys take RGBA directly, so these match the file. The particles' exact sizes, speeds, counts and
lifetimes are in the Particle record fields that are not decoded yet (open). Until then, size them by eye against
the user's clips.

### Highway Star's move auras

The blue `4hws01_eff_aura01` flame, the foot flames `aura02` / `aura02b` and the sphere `aura03` belong to specific
moves (GHA, throws, specials). `aura01` and `aura02` are now built (below); `aura02b` and `aura03` are not. Build
them when those moves are ported:
- the flame as an effect model (Option B);
- the small ones as ptcl or effect models.

### Built: Yuya's effects, first build

`tools/yuya_fx.py` (fighters/yuya/README.md "Effects (first build)") builds the on / off / rush flashes as ptcl sets
and the loop aura as an effect model (Option B), played from Highway Star's MSC. The Particle records it reads
(`nuccChunkParticle`, 0xD0-byte records from +0x2C, a u32 index from 1 at +0): the piece type at +0xC, the count at
+0x1C (2 floats), the life at +0x28 (u16, 30 fps frames), the scale block at +0x50 (15 floats: the three scale keys
among them), the three RGBA colour keys at +0x8C / +0x9C / +0xAC. Still open: the keys' times, the billboards' base
sizes, speeds and emission shapes (the build sizes and spreads them by eye, README "Approximations").

### Rebuilt (fighters/yuya/README.md "Visual fixes")

- **Aura placement.** The shells' vertices are in their mesh bone's frame: skin00 / skin01 at z -80 under trall
  (table above), so a vertex goes t0 <- trall (0, 0, -50) x 0.6 <- mesh bone (0, 0, -80) <- vertex, the whole group x
  `standAuraScale` (Highway Star's 4hws01_constParam: 0.8). t0 is Highway Star's RotN in Smash (frame change C =
  q(0.5, 0.5, 0.5, 0.5): a t0 point p is 0.1 C^T p in RotN's frame); its MSC joint id is 0x7D1 (0x7D0 + jtb entry 1),
  not 0x7D2 (HipN, the first build's: upside down). UV: aura04 at (2, 0.5) inner / (3, 0.5) outer, the mask at
  (2, 1) / (3, 1), scrolled (1, 6) / (1, 7) per 200 ASBR frames.
- **Corrected by docs/asbr-particle-code.md** (the code's reading): records start at +0x28, not +0x2C (every offset
  below is 4 low); the middle times are S+0x7C (scale) and S+0xB0 (colour, the "/255-looking" +0xBC), not 0.5; the
  billboards' 50 is ticks a sample (one sample every 2 Smash frames), not a half size: a billboard draws its own mesh
  (the ring 64.28 cm, the glow +-15 cm) x the scale key, and the flashes measure at a scale of 0.95-1.0, not 0.8.
- **Particle record fields used:** life u16 +0x28; count +0x1C / +0x20; scale keys (x, y, z) at +0x58 / +0x70 /
  +0x7C with the middle key's time at +0x6C (0.5); colour RGBA keys +0x8C / +0x9C / +0xAC. Not decoded: +0x88 and
  +0xBC (the latter holds /255-looking values, not a time), so the colour keys' middle time is taken as 50 %.
- **Billboards (`nuccChunkBillboard`):** a 16-byte header, then 14 tracks x N samples; the UV offset is the 2nd track,
  the UV scale the 3rd; taken as a sample every 2 ASBR frames (ring20f's 11 samples are its 20 frames, ring10f's 6 its
  10). ring20f: V offset 0 -> -0.75; ring10f: -0.75 -> -0.267; shock00: V offset 0 -> 0.8, V scale 1 -> 4. Every one of
  ecmn's 125 billboards has header field 50 (0x32), read as a half size in cm (a 1 m quad; the distortion disc mesh is
  +-51.5 cm): inferred, not proven. The flame billboards (bd_stand_aura00 / 01) draw `stand_aura02` (the flame mask)
  over `stand_aura04` (gold strands).

### Built: the hit effects, smears, onomatopoeia, distortion and move effects

fighters/yuya/README.md "Effects from ASBR's data":
- `ecmn_common_hit00` - `03` as hit sets chosen by ASBR's strength (the SFX level field), with QUAKE on heavy hits;
- the nuccChunkTrail windows as Sword_Glow, the textures on ids 53 - 55;
- the common ME_GION_BEGIN glyphs from `gion.xfbin` (the 4FGM ones are encrypted in patch 2.2.0);
- `ecmn_hitsimble07`'s refraction through Bayonetta's mode-5 shader;
- Highway Star's foot flames (`4hws01_eff_aura02`), his move aura (`aura01`) and the side special's arm copies (`l_arm01` / `r_arm01`).

## The helper: `tools/asbr_eff_info.py`

Usage:

```
python3 -I tools/asbr_eff_info.py FILE.xfbin [--only SUBSTR ...] [--json] [--png OUT_DIR]
```

It is read-only and reports:
- **Textures**: size, format, how much is covered, alpha-weighted colour, brightest texel, whether the texture is
  grey.
- **Clumps**: bones, models and meshes (vertices, triangles, bounds, skin bones, vertex colour / alpha, NUD shader,
  blend, cull, properties), and materials (glare, alpha byte, float block, textures).
- **Animations**: frames and loop, the bone channels that change, visibility, and every material curve.
- **Particle / Billboard / Trail chunks**: size, plus the pieces and bones their page uses.

`--png` writes the decoded textures to a directory you give, which belongs outside the repository.

## Still open

- **`standAuraScale` value.** No `constParam` file is in the launch data's data_cpk (only `effect` and `spc`;
  `duelPlayerParam.xfbin` there has no aura name). Where the Stand's parameter store (`+0x7588`) is loaded from is
  still to trace.
- **Particle and Billboard bodies.** Only the colour keys, the piece mapping and a few scale keys are decoded. Sizes,
  counts, speeds, lifetimes and emission shapes are not.
- **Dynamics parameters.** Only the groups (h2 to h3nub, l2 to l2nub) are read. What the four floats mean is open.
- **Material float block.** Entries [8] to [11], and curves 12 to 17, are open.
- **Blend modes.** The exact blend that CC2's source 5 / destination 146 and 177 stand for is open.
- **Follow mode.** Whether the aura follows `t0`'s rotation or only its position (0x44D18's flag argument, 1 here)
  is open.
- **Sound ids.** 0x53B61C ids 0x101C / 0x101D in NoDisp exit / enter are probably sounds, not effects (open).
- **Untraced callers.** The callers of 0x1888 / 0x1890 / 0x18B0 / 0x18B8 in the SPM, Atk and GoBack code are not
  traced.
