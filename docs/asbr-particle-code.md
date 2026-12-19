# ASBR's particle effects, read from the game's code

How ASBR's engine reads and draws an effect's particle emitters (`nuccChunkParticle`) and their billboards
(`nuccChunkBillboard`), read from its code as data so Yuya's effects can be ported by value instead of by eye. The
Stand on / off flashes and the common hit effects are decoded record by record at the end, with the numbers the Smash
build (`tools/yuya_fx.py`) should use. Companion to docs/asbr-stand-effects.md (the effect files, the aura, which
effect plays when) and docs/asbr-stand-code.md (how the Switch `main` is read).

- **Switch**: the decompressed `main` (text 0x0-0xAAEE20, rodata 0xAAF000, data 0x13B1000); addresses are image
  offsets, read with `tools/asbr_switch_re.py`. The source file the loader names is
  `nucc/source/render/nuccChunkParticle.cpp` (string 0xEE588B).
- **PC**: the DRM-free `ASBR.exe` (same build, linked 2024-01-09), read as data only with capstone (x86-64); addresses
  are RVAs (image base 0x140000000). The PC build has no source-path strings, so its particle code was not located;
  it was used for the blend tables (below), which are byte-identical to the Switch's.
- **Clips**: flash_asbr.mp4 (the user's ASBR Stand on / off, 1908x1080, 60 fps) and 4744c405.mp4 (hits of each
  strength), measured frame by frame.
- Confidence: **read** = the instructions were followed; **inferred** = as far as the evidence goes, the meaning taken
  from names, call order or data; **measured** = from the clips; **open** = not traced.
- Nothing here is game data; the binaries, the effect files and any dumps stay out of the repository.
- Tool: `python3 -I tools/asbr_eff_info.py ecmn.xfbin --only ecmn_stand_start00` prints every record decoded as
  below (`--group-scale` for the drawn sizes); `tools/asbr_eff_info_test.py` checks the decoder on made-up records
  (and on ecmn.xfbin with `--ecmn`).

## 1. The chunk: nuccChunkParticle

**Loader** 0x70C8C8 (the chunk class's load slot, vtable 0x14F6A10) (read).

- **Header**, 0x28 bytes: five `{u32, u16 count, u16 bytes}` groups.
  1. the emitter records: count n, n x 0xD0 bytes;
  2. the piece table: 0x20 bytes each;
  3. the node table: 0x38 bytes each (it can hold more entries than there are records: 4hws01_eff_division01 has 7
     for 5 records);
  4. unused here (0 in every file read);
  5. the emission keys.
- **Records start at file +0x28** (right after the header). The earlier reading ("records from +0x2C") put every
  offset 4 bytes low; docs/asbr-stand-effects.md's offsets are old-offset = record offset - 4.
- In memory each record is 0xE0 bytes (count x 0xE0 allocated); its body **S = file record + 0x10** (memory record
  + 0x20). File record +0 is a page reference (0 = the effect's own anm), +4 the record's index (1-based).
- **Piece table** (read): `{u32 page ref, u32 record, 0, 0, u32 hash, 0, 0xD000EF70, u32 piece type}`; the type is
  the particle's draw path (particle +0x58; jump table 0x119259C): **5 = billboard** (0x7541A0), **2 = anm** (a model
  piece played from its anm, +0x4C its rate), **1 = model** (0x75400C, calls 0x715758).
- **Node table** (read): `{coord ref, record, ..., clump ref at +0x30}`: the emitter's node (ecmn_dmy001).
- **Emission keys** (read; built at 0x70D7A4-0x70D800 into chunk+0x58 as 16-byte `{count, pointer}`, fetched by
  0x70DA54): per record `{u32 n, n x u32 key}`, **padded to 8 bytes** (the loader steps 2 words when n = 0, else
  `((4n + 11) >> 2) & ~1`). A key's bit 31 = start emitting, bit 30 = a second flag (not seen set), neither = stop;
  the low 28 bits are the time in ms from the effect's start.
- **Byte swap** of S, 0x70DA68 (read): bytes 0-5, u16 +6, u32 +8, u16 +0xC, words +0x10-+0x18, u16 +0x1C, floats
  +0x20-+0x48, vec3 +0x4C / +0x58 / +0x64 / +0x70, float +0x7C, vec4 +0x80 / +0x90 / +0xA0, float +0xB0. S+0xB4 -
  +0xBF are not swapped and not read (leftovers).
- The layout fills every chunk read exactly: the 58 Particle chunks of ecmn.xfbin and the 15 of Yuya's 4fgm01eff1,
  and the billboard layout below the 132 Billboard chunks of both (`tools/asbr_eff_info_test.py --ecmn`).
- After loading, if `!(S+6 & 2)` the RGB of all three colour keys is set to 1 (read): flag bit 1 = "colour keys used".

### The record (S), field by field

The emitter object is `nuccParticleElm` (0x3C0 bytes, constructor 0x7550A0, vtable 0x14FAF78); it holds S at +0xD0
(0x75580C) and its piece chunk at +0xD8 (0x755824).

| S | Type | Meaning | Where | |
|---|---|---|---|---|
| +0 | u8 | **emission**: 1 = a burst of S+0x10 particles, once (Elm+0xAC cleared after); 0 = continuous, S+0x10 particles a second (Elm+0x8C += S+0x10 x speed / game fps) | 0x7554C8-0x755538 | read |
| +1 | s8 | **placement shape**: 0 point (radius 0.01); 1 flat ring of radius S+0x14; 2 sphere of radius S+0x14 (1 if 0); 3-5 0x756494 modes 0 / 1 / 2 | switch 0x755BC8 (table 0x11925AB) | read (3-5's shapes open) |
| +2 | s8 | **velocity direction**: 0 outward from the centre (position - centre); 1 inward; 2 random; 3 a cone about +Y | 0x756EE0 (table 0x11925B1) | read |
| +3 | s8 | particle +0x19C, attach mode (1 / 2 take 0x75863C) | | read; meaning inferred |
| +4 | s8 | **rotation**: 0 none; 1 random in [-pi, pi] on each axis; 2 none, oriented along its motion (+0x198 = 1); 3 random about y, along its motion | 0x756AC4 | read |
| +5 | u8 | particle fps (& 0x3F): 30 in every record | Elm+0x9C -> particle +0x1B4 | read |
| +6 | u16 | flags: bit 0 per-axis random scale; bit 1 colour keys used; bit 4 line emission between two points | | read |
| +8 | u32 | force-field mask (bits 0 / 8 / 16 pick field lists) -> particle +0x20C | 0x758034 | read |
| +0xC | s16 | emitter duration in emitter updates; -1 = unlimited | 0x755540 | read |
| +0x10 | f32 | count (burst) or rate (a second) | | read |
| +0x14 | f32 | shape radius (cm, x the emitter's scale) | | read |
| +0x18 | f32 | radial random q: distance uniform in [r (1 - rand q), r] | 0x7561A8-0x7561DC | read |
| +0x1C | u16 | **life** L in particle frames (30 fps) | | read |
| +0x20 | f32 | life random: life = int(L x (1 + rand[0, S+0x20))) | 0x755AF4 | read |
| +0x24 / +0x28 | f32 | speed and its random: S+0x24 x (1 + rand(S+0x28)) x the emitter's scale; velocity at particle +0x1DC | 0x757168 | read |
| +0x2C / +0x30 | f32 | cone angles about +Y (radians), x (1 + S+0x34) / (1 + S+0x38) | velocity mode 3, 0x757008 | read |
| +0x3C / +0x40 | f32 | **fade in / fade out**, fractions of the life | 0x754794 sets +0x60 = 1 / (life x in), +0x64 = 1 / (life x out), +0x78 = the fade-out start; 0x753F58 multiplies the alpha by the factor +0x68 | read (linear ramps: inferred from the rates) |
| +0x44 + rand(+0x48) | f32 | force-field response -> particle +0x214 | 0x75838C | read |
| +0x4C | vec3 | **scale key 0** (x, y, z) | | read |
| +0x58 | vec3 | **random scale** R: flag bit 0 set: each axis x (1 + rand(R.axis)); else one r = rand(1) per particle and each axis x (1 + r R.axis). Applied to all three keys | 0x756C00 | read |
| +0x64 / +0x70 | vec3 | **scale keys 1 / 2** | | read |
| +0x7C | f32 | **the scale curve's middle time** (fraction of the life) | 0x754898 -> particle +0x104 | read |
| +0x80 / +0x90 / +0xA0 | vec4 | **colour keys 0 / 1 / 2** (RGBA) | 0x7548D0 -> +0x120 / +0x130 / +0x140 | read |
| +0xB0 | f32 | **the colour curve's middle time** | -> particle +0x150 | read |

Corrections to the earlier reading (docs/asbr-stand-effects.md "Rebuilt"): the scale middle time is S+0x7C (old
+0x88), not old +0x6C (that is the random scale's z); old +0xBC, "the /255-looking values", is the colour middle
time S+0xB0. Neither middle time is 0.5 in general (0.477, 0.545, 0.408, 0.218, 0 ...).

### Spawning and updating a particle (read)

- The emitter update 0x755254 calls the spawner 0x75596C. Per particle: placement 0x755D68, rotation 0x756AC4, scale
  and colour keys 0x756C00 (stores through 0x754898 / 0x7548D0), the current scale 0x754868 (+0x88).
- **The emitter matrix** is the node's world matrix (0x755ED0-0x755F00). Unless Elm+0xC4 is set (0x758FE0 /
  0x759078; cleared at spawn, 0x755948), its axes are normalised (0x756E18), and their length (the emitter's scale)
  is kept at particle +0x108 (0x756414). The placement radius and the speed are multiplied by it, and so is the
  particle's drawn matrix: 0x757EC0-0x757F68 builds it with scale = (+0x88, +0x8C, +0x90) x +0x108 x (+0x200 ..
  +0x208).
- **Curves** (0x754290): t = age / life (clamped to 1). For t < m: lerp(k0, k1, t / m); after: lerp(k1, k2,
  (t - m) / (1 - m)); k0 at age 0. Piecewise linear (0x75A020 / 0x75A070: a f + b (1 - f)). A middle time of 0 makes
  the curve k1 -> k2 over the whole life, k0 showing only on the spawn frame.
- **Alpha** = colour.w x the fade factor.
- **Time**: particle +0x1B8 = particle fps (30) / the game's fps byte [obj+0x9FA] (0x7577DC); each update adds
  +0x1B8 x the speed +0x1BC to the age (0x753F10). The byte defaults to 30 and is set from the config (0x6EB21C,
  called at 0x8021AC). **Measured: one particle frame = 2 frames at 60 fps** (the on-flash ring grows 1.068x over 8
  frames, the record gives 1.070x at 2 frames a particle frame, 1.14x at 1). So **life x 2 = Smash frames**.

## 2. The billboard: nuccChunkBillboard

**Loader** 0x6FF4C0 (version >= 0x64 path); instance class constructors 0x6FFAA4 / 0x6FFBFC, vtable 0x14F5CA8 (GOT
0x15288D8) (read).

- **Header** (0x10 bytes): u32 page ref -> the billboard's own `nuccChunkModel`; u32 flags (low 27 bits -> +0x18; bit
  0 set on the looping flame billboards); u16 sample count (+0x1C); u16 0; u32 **ticks a sample** (+0x20) = 50 in
  every billboard of ecmn. **This 50 is a time step, not a half size in cm** (the earlier reading).
- **Tracks**: 13, each with a 2-bit field in the flags (bits 1, 3, ..., 25) giving its sample count from the table
  [0, 1, count, count] (the first two entries from rodata 0xF11D60, read as 0 and 1). In data order:

| | Flag bit | Floats | Meaning (where it goes) | |
|---|---|---|---|---|
| A | 1 | 3 | position offset | read |
| B | 3 | 1 | angle | read |
| C | 5 | 2 | size | read |
| D | 7 | 1 | alpha (+0xA0) | read |
| E | 9 | 2 | **texture 0 UV offset** (+0x2B4) | read |
| F | 11 | 2 | **texture 0 UV scale** (+0x2BC) | read |
| G | 19 | 1 | material value +0x2D4 | read; meaning open |
| H | 21 | 1 | material value +0x2D8 | read; meaning open |
| I | 13 | 1 | material value +0x2DC | read; meaning open (G / H / I's letters inferred) |
| J | 15 | 2 | texture 1 UV offset (+0x2C4) | read |
| K | 17 | 2 | texture 1 UV scale (+0x2CC) | read |
| L | 23 | 1 | material value / 255 (+0x2E4) | read; meaning open |
| M | 25 | 1 | material value (+0x2E8) | read; meaning open |

- **Playback** (read): the particle steps its billboard once per whole unit of its +0x1C0 accumulator, i.e. once per
  particle frame; each step (0x6FFFD0, at 0x7000E4) adds 3000 / 60 = 50 ticks (the tick rate is the constant 3000 at
  0x1192674, GOT 0x151CCD8). With 50 ticks a sample, **one sample per particle frame = one every 2 Smash frames**.
  A non-looping billboard holds its last sample (index clamped, 0x700128). (The first build took a sample every 4
  game frames: its UV scrolls run at half speed.)
- **Draw values** written each step (read): size +0x2AC = the scale key's (x, y) x the size multiplier +0x1C8
  (default (1, 1); 0x755918 from 0x7535A8 / 0x753638); position +0x29C <- particle +0x7C; angle +0x2A8 = rot.y x
  10430.38 (65536 / 2 pi); alpha +0x2E0 = colour.w x fade.
- **World matrix** 0x700438 (read): translation = the node's position + the billboard's offset; a camera-facing
  rotation, then the angle about the view axis; scale = (size.x x the node's x-axis length, size.y x its y-axis
  length, its z length). So the drawn size = **the billboard mesh x the scale key x the emitter's scale**.
- **A billboard draws its own NUD mesh, not a unit quad** (read: the header's model ref). Its vertices are in cm, so a
  piece's half size in Smash units = mesh half extent (cm) / 10 x scale key x the effect's scale. The meshes:

| Billboard | Mesh (cm) | UV / texture | Material |
|---|---|---|---|
| bd_hitsimblering10f / 20f / 40f_00 | a ring, radius 63.75-64.28 at z 20 (a 0.53 cm band) | v 0.958-1.0 of hitring00 (wrap repeat / clamp) | shader 0x1F80E, src 2, dst 0 |
| bd_add_ring00 | the same ring | hitring00 | src 5, dst 146 |
| bd_add_particle00 | +-15 quad | particle01 (a quarter glow, its centre at the (1, 1) corner), mirror wrap: UV scale 2 makes one soft disc | src 5, dst 146 |
| bd_shock00 | a disc, x -42.5..53.1, y -52.8..61.5 (radius 10.2-62.5) | shock00 | src 5, dst 177 |
| bd_stand_aura00 / 01 | a fan above the origin, x +-79.1, y 2.6..91.3 | stand_aura04 (strands, repeat; tex0) + stand_aura02 (mask; tex1) | shader 0x3F007, src 5, dst 146 |
| bd_blackline00 | 12 vertices, x -35.6..30.0, y -28.7..38.2, z -20..-12 | line00 | src 5, dst 177 |
| bd_hitsimble05 / bd_splash00 / bd_ink03 / ink04 | +-15 quad | hit_effect00 / splash00 / ink00 / ink01 | 177 / 0 / 177 / 177 |
| bd_ink06 | x +-15, y +-50.3 | ink03 + wave01 | src 2, dst 0 |
| bd_splash04 | x +-11.4, y +-21.5 | splash04 | src 2, dst 0 |
| bd_hitsimble06 | a spike fan, x +-25.0, y +-84.3 | spark06 | src 5, dst 177 |
| bd_hitsimble07 | +-59.2 | smoke_line00 | src 5, dst 177 |
| bd_hitsimble08 | +-59.4 | wave01 | src 5, dst 177 |

## 3. Blend and depth: the NUD material

**Switch** 0x6BE224 -> 0x6C522C (read): the NUD material's src (u16 +8), texture count (+0xA), dst (u16 +0xC) and
cull (u16 +0x12, a GL enum converted by 0x6BFDA0).

- **dst's low nibble picks the colour blend preset, its high nibble the alpha preset**, from the tables at 0x1190D74
  (colour) and 0x1190E10 (alpha) of `{src factor, op, dst factor}`. The generic factors: 0 ZERO, 1 ONE, 2 SRC_COLOR, 3
  INV_SRC_COLOR, 4 SRC_ALPHA, 5 INV_SRC_ALPHA, 6 DST_COLOR, 7 INV_DST_COLOR, 8 DST_ALPHA, 9 INV_DST_ALPHA, 10
  SRC_ALPHA_SAT; ops 0 ADD, 1 SUB, 2 REV_SUB (NVN mapping 0x11AEF40 / 0x11AEF8C, wrapper 0xA60440).

| Preset | Colour | | Preset | Colour |
|---|---|---|---|---|
| 0 | ONE ADD ZERO (opaque) | | 7 | DST_ALPHA ADD ONE |
| 1 | SRC_ALPHA ADD INV_SRC_ALPHA (alpha blend) | | 8 | DST_ALPHA REV_SUB ONE |
| 2 | SRC_ALPHA ADD ONE (additive) | | 9 | DST_ALPHA ADD ZERO |
| 3 | SRC_ALPHA REV_SUB ONE (subtractive) | | 10 | DST_COLOR ADD ZERO (multiply) |
| 4 | ZERO ADD SRC_ALPHA | | 11 | ONE ADD INV_SRC_ALPHA (premultiplied) |
| 5 | SRC_ALPHA REV_SUB SRC_ALPHA | | 12 | ONE ADD ONE |
| 6 | DST_ALPHA ADD INV_DST_ALPHA | | | |

  The alpha table is the same but for 9 = ZERO ADD ONE and 10 = all zero.
- So **dst 146 (0x92) = additive colour (SRC_ALPHA, ONE), the destination alpha kept**; **dst 177 (0xB1) = alpha
  blend (SRC_ALPHA, INV_SRC_ALPHA), alpha ONE / INV_SRC_ALPHA**; **dst 0 = no blending (ONE, ZERO)**. The dst-0 pieces
  (the rings, splash00 / 04, ink06) have no NUD alpha test, yet ASBR draws the ring as a thin line with no quad or
  band around it (clip): their shaders (0x1F80E / 0x1F81B) cut by the texture's alpha (inferred).
- **src**: bits 5-7 go to 0x6C577C (a jump table at 0x14F2CC8; open). Bit 2, inverted, goes to the state's +0x20 bit
  1, most likely depth write: src 5 (the blended pieces) off, src 2 (the cut-out pieces) on (inferred).
- **PC** (read): the same two preset tables, byte for byte, at RVA 0xE9F700 / 0xE9F7A0 (file 0xE9EB00 / 0xE9EBA0),
  used by the function at 0x6BB53E-0x6BB645: it applies, to each render target whose bit is set in the mask at state
  +0x13C, the colour preset (u16 at +0x13E + 4i) and the alpha preset (+0x140 + 4i). The table at RVA 0xE225F4
  ([1, 2, 3, 4, 5, 6, 9, 10, 7, 8, 11]) maps the generic factors to D3D11_BLEND, as the Switch's NVN table does. Its
  user, the D3D11 depth-stencil states and the particle shaders' constants were not found (open).

## 4. How an effect is spawned and scaled

- **The flashes** (read; docs/asbr-stand-effects.md): the on-flash slot 0x18B0 = 0x6B4A4 spawns effect 0x33
  (ecmn_stand_start00) through 0x44D18 in group "DEF" at the Stand's bones `trall` / `spine1` (or at a given position,
  0x451A8), then calls **0x48994("DEF", &standAuraScale)** (the Stand's +0x26090; Highway Star's
  4hws01_constParam: 0.8; the common 0cmn01_constParam: 1). The off-flash 0x6B590 is the same with 0x34.
- **0x48994** (read): finds the group by its name's hash. If the group is still pending (map at +0x70) it stores the
  scale at its +0x22C and points +0x238 at it; if live (map at +0x40, handle at +0x2C) it calls 0x723DCC(the effect
  manager 0x721C80(), handle, scale), which, when the effect's entry has flag bit 4 (+0x20), calls **the effect
  object's virtual slot +0x58** with the scale. What that slot scales (the effect's root, so the emitter node and
  through +0x108 the particles, or less) is **open**.
- **Measured: the flashes are drawn at about their unscaled size.** The ring's radius against Yuya (his model is
  186 cm to the top of the hair; standing, 480 px = about 183 cm, 2.62 px / cm in both shots):
  - on-flash: 325 -> 347 px over its first 8 frames = 124 -> 132 cm. The record at scale 1: 128.6 -> 137.5 cm; at
    0.8: 102.9 -> 110.0 cm. **Effective scale 0.965**.
  - off-flash: it shrinks 13.4 px (5.15 cm) a frame after its middle key; the record: 5.43 cm x scale. **0.95**.
  - The ring's centre sits 105 cm (on, the Stand crouched) and 131 cm (off, the Stand upright) above Yuya's feet:
    Highway Star's spine1, consistent with that px / cm.
  So the reading reproduces the clip at a scale of 0.95-1.0, not 0.8 (20 % too small). Either slot +0x58 does not
  reach the particles' size, or the call misses (the entry's flag not yet set the frame the effect is spawned):
  open. **Use 1.0 for the flashes' sizes.**
- **Hit effects**: the call scale is not in the data read (open). The heavy hit's ring (bd_hitsimblering40f_00,
  radius 64.28 x 2 -> 2.5 -> 3 x (1 + rand 0.1)) measures about 161 cm at 4 frames and 184 cm at 10 frames in
  4744c405 (Yuya 603 px there): a call scale of **about 1.1-1.2** (eyeballed, +-10 %). The first build's fit of the
  same ring (27 -> 33 units across at keys 2 -> 2.5, clip e3) is a scale of 1.05. Take 1.1.

## 5. The Stand flashes, record by record

At scale 1 (section 4). Smash frames = life x 2; sizes in Smash units (cm / 10); "@" = a key's middle time (fraction
of the life). All records: fps 30, rotation random on every axis (so a billboard's angle is random) unless said.

### ecmn_stand_start00 (the on-flash, id 0x33)

| # | Piece | Emission | Life (frames) | Half size (units) | Colour RGBA | Blend, texture, UV |
|---|---|---|---|---|---|---|
| 1 | ring bd_hitsimblering20f_00 | 1 at 33 ms | 24 | radius 12.86 -> 14.14 @0.477 -> 15.43 (band 0.53 cm x key, inner radius 0.9918 of the outer) | (1, 1, 1, 1) -> (0.918, 0.875, 0.705, 1) @0.545 -> (0.749, 0.728, 0.162, 1); no fade (cut at its end) | no blend, alpha cut; hitring00 rows v 0.958-1.0, V offset -0.075 a sample (one every 2 frames): 0 -> -0.75 by frame 20, then held |
| 2 | glow bd_add_particle00 | 1 at 33 ms | 12 | 9 -> 12 @0.477 -> 15 (a soft disc, alpha 0.87 at the centre to 0 at 0.85 of the half size) | key 0 only on the spawn frame (colour middle time 0); then (0.851, 0.911, 1, 0.518) -> (0.839, 0.902, 1, 0) over the life; x fade-out over the last 30 % | additive; particle01 mirrored at UV scale 2 |
| 3 | shock bd_shock00 | 1 at 33 ms | 16 | x 10.6 / y 12.3 -> 12.8 / 14.8 @0.477 -> 14.9 / 17.2 (the disc's centre off the pivot: mesh x -42.5..53.1, y -52.8..61.5 cm) | (0.792, 0.792, 0.792, 1) -> (0.8, 0.8, 0.8, 1) @0.545 -> same; no fade | alpha blend; shock00; V offset 0 -> 0.8 and V scale 1 -> 4 over 7 samples (14 frames): 0, 0.133 / 2.17, 0.267 / 2.93, 0.4 / 3.36, 0.533 / 3.58, 0.667 / 3.75, 0.8 / 4 |
| 4 | flame bd_stand_aura00 | 4 at 33 ms, at the centre (speed 0) | 10-20 each (5 x (1 + rand 1)) | fan x +-7.91, y 0.26..9.13 above the centre, x 0.5 -> 1 @0.456 -> 1.5, each fan x (1 + rand[0, 1)) on x and y | (1, 1, 1, 0.432) -> (1, 1, 1, 0.423) @0.600 -> (1, 1, 1, 0); fade in / out 10 % | additive; strands aura04 (tex0) over the mask aura02 (tex1); tex0 offset +(0.005, 0.035) a sample from (0, 0.44), scale (3, 0.25); each fan at a random angle about the view axis |
| 5 | distortion ptcl_hitsimble07 (anm) | 1 at 33 ms, speed 0.1 up | 10 | 2 -> 2.2 -> 2.4 (scale middle time 0) of its disc (+-51.5 cm): 10.3 -> 12.4 | (1, 1, 1, 0.734) -> (0.698, 0.757, 0.918, 0.6) @0.339 -> (0.161, 0.259, 0.749, 0) | a refraction model piece |
| 6 | black lines bd_blackline00 | **40 a second from 33 to 216 ms**: 7-8 lines | 8 each | x 0.71 -> 0.89 @0.477 -> 1.07, y 3.82 -> 5.73 -> 7.65 x (1 + r), r = rand[0, 1) | black, alpha 1; no fade | alpha blend; line00; on a sphere of radius 60 cm x (0.87-1) (6 units); no rotation |

### ecmn_stand_end00 (the off-flash, id 0x34)

| # | Piece | Emission | Life | Half size (units) | Colour RGBA | Blend, UV |
|---|---|---|---|---|---|---|
| 1 | ring bd_hitsimblering10f_00 | 1 at **50 ms** (3 frames) | 20 | radius 16.07 (y 16.2) -> 9.64 @0.408 -> 3.21 | (1, 1, 1, 1) -> (0.918, 0.918, 0.918, 1) @0.545 -> (1, 1, 1, 1) | as the start's; V offset -0.75 -> -0.267 over 6 samples (12 frames: -0.75, -0.653, -0.557, -0.46, -0.364, -0.267), then held |
| 2 | glow bd_add_particle00 | 1 at 33 ms | 16 | 15 -> 12 @0.477 -> 1.5 | (1, 0.949, 0.369, 0.06) -> (0.949, 1, 0.404, 0.261) @0.755 -> (0.973, 1, 0.847, 0.074); fade in / out 10 % | additive |
| 3 | shock bd_shock00 | 1 at **233 ms** (14 frames) | 16 | x 4.25 / y 4.92 -> 5.31 / 6.15 @0.477 -> 6.38 / 7.38 | as the start's | as the start's |
| 4 | flame bd_stand_aura01 | 5 at 33 ms, velocity inward (speed 0) | 10-20 | fan x 1 -> 0.6 @0.459 -> 0.2, x (1 + rand) | (1, 1, 1, 0.494) -> (1, 1, 1, 0.486) @0.218 -> (1, 1, 1, 0); fade 10 % / 10 % | additive; tex0 offset (-0.01, -0.0544) a sample from (0, 0.44), scale (3, 0.25) |
| 5 | distortion | as the start's | | | | |
| 6 | black lines | 40 a second from **83 to 283 ms**: 8 lines | 8 | as the start's | | |

### ecmn_stand_rush00 (the Stand Rush flash, id 0x36, on the player)

1. ecmn_particle04 (a model streak): 8 at 33 ms on a sphere of radius 50, outward at 8 x (1 + rand 0.5) x the scale,
   oriented along the motion; life 20-30; scale (0.1, 1, 0.1) -> (0.1, 0.5, 0.1) @0.444 -> 0.1, x (1 + r); white,
   alpha 1 -> 0 (@0.625); fade 10 % / 10 %.
2. bd_shock00: 1, life 20-30, half 8.0 / 9.2 -> 10.6 / 12.3 @0.407 -> 13.3 / 15.4, x (1 + 0.2r); white, alpha 1
   -> 0 (@0.625); fade 10 / 10 %.
3. bd_hitsimble08 (wave01, alpha blend): 1, life 20-30, half 11.9 -> 14.8 @0.407 -> 17.8, x (1 + 0.2r); alpha 0.821
   -> 0.8 @0.625 -> 0; U scale 3, V offset 0 -> -1 over 11 samples.
4. bd_add_ring00 (hitring00, **additive**): 1, life 20, radius 12.86 -> 14.14 @0.477 -> 15.43; white -> 0.918 @0.545
   -> 0.749 grey, alpha 1; V offset 0 -> -0.75 over 11 samples.

## 6. The hit effects (ecmn_common_hit00-03, by the attack's damage block: 6 light, 7 medium, 8 heavy, 9 the rushes')

At call scale 1 (section 4: about 1.1 measured). Pieces at 33 ms unless said; "x2" = two particles.

| Piece (blend) | hit00 light | hit01 medium | hit02 heavy | hit03 rush |
|---|---|---|---|---|
| ptcl_hitsimble12 (model spike star) | 1; life 24; scale 0.7 -> (0, 1.2) @0 -> 1.4 | 1; 1 -> ... -> 1.4 | 2; as hit01 | 1; as hit00 |
| bd_add_particle00 glow (additive) | half 1.5 -> 3.75 @0.48 -> 6; life 16; (1, 0.559, 0.235, 1) -> (1, 0.749, 0.216, 0.66) @0.27 -> (1, 0.898, 0.22, 0); fade-out 30 % | 3 -> 6 -> 9; alpha middle 0.562 @0.34 | 4.5 -> 7.5 -> 10.5; 0.546 @0.26 | as hit00 |
| particle03 (model sparks) | 2 at 66 ms; life 20-40; outward at 20 x (1 + rand 0.5); scale (0.7, 4) -> (0.4, 2) @0.10 -> 0 | 2; (1.5, 4) -> (0.75, 2) | 3; (2, 2) -> (1, 5) @0.21 -> 0 | 1; as hit00 |
| bd_hitsimble06 spikes (alpha) | 2; life 12; half (0.75, 3.37) -> (1.0, 6.74) @0.47 -> (1.25, 10.1), x (1 + r) | 2; y 5.06 -> 8.43 -> 11.8; and 2 long ones, (0.5, 25.3) -> (0.75, 33.7) -> (1.0, 42.1) | 2; (1.0, 8.4) -> (1.25, 15.2) -> (1.5, 21.9); and 3 long ones as hit01's | 1; as hit00 |
| bd_splash00 (cut-out, 16-cell flipbook, one cell a sample) | 1 at 100 ms; life 30; half 3 -> 3.3 -> 3.6 | 3.75 -> 4.35 | as hit01 | 1 at 100 ms; as hit00 |
| bd_ink03 / ink04 black blots (alpha) | ink03: 1 at 100 ms; life 6-9; half 0.75 -> 0.9, x (1 + r); on a sphere r 30 cm | ink03 x2, r 50; ink04 x2, life 12-18, half 2.25 -> 1.8 -> 2.1, r 80 | ink03 x3, r 80; ink04 as hit01 | - |
| bd_ink06 / bd_splash04 (cut-out flipbooks) | 1 each at 100 ms; life 32; ink06 half (1.5, 5.0) x 1 -> 1.2 -> 1.4; splash04 (1.14, 2.15) x 1 -> 1.4, x (1 + 1.5r) | x2 ink06, larger | as hit01 | - |
| bd_hitsimble05 star (alpha, 2 x 2 atlas, one cell a sample; the hitsimble13 model next to it has count 0: never drawn) | 1 at 66 ms; life 6; half 4.5 on the spawn frame, then 1.2 -> 1.35; alpha 1 -> 0.76 | 7.5, then 3.75 -> 4.5 | 10.5, then 3.75 -> 4.5 | as hit00 |
| bd_shock00 (alpha) | - | 1 at 66 ms; life 16; x 8.5 / y 9.8 -> ... -> 10.6 / 12.3, x (1 + 0.5r); grey 0.937 -> 0.918 -> 0.8 | as hit01 | - |
| bd_hitsimble07 smoke ring (alpha) | - | 1 at 66 ms; life 16; half 17.7 -> 18.9 -> 20.1; alpha 0.383 -> 0.354, fade-out 30 % | as hit01 | - |
| bd_hitsimblering40f_00 (cut-out) | - | - | 1; life 40; radius 12.86 -> 16.07 @0.47 -> 19.29, x (1 + 0.1r); (1, 1, 1) -> (1, 0.851, 0.157) @0.18 -> (0.906, 0.467, 0); V offset -0.0378 a sample (21 samples) | - |
| ptcl_hitsimble08, ptcl_line01 (models) | - | - | a soft shell (alpha 0.03 -> 0.207 -> 0), 6 line fans | - |

Highway Star's own hit effect (4hws01eff1's `4hws01_eff_hit01`) is hit00 with its splash and ink pieces (records 5-8)
**never emitted**: their only key is a stop at 100 ms (read).

## 7. What to change in tools/yuya_fx.py

1. **Sizes**: drop `BILL` (10 x 0.8 as a half size: the header's 50 is a time step). Each piece's half size =
   its mesh half extent (section 2) / 10 x its scale key x 1.0 (flashes; section 4) or x 1.1 (hits). The glow
   (`GLOW`, now 48 -> 80 units) becomes 9 -> 12 -> 15 (on) and 15 -> 12 -> 1.5 (off): the "large wave of light" is
   this piece at 5.3x its size. The ring: radius 12.86 -> 14.14 -> 15.43 (on) / 16.07 -> 9.64 -> 3.21 (off), not 16-19
   x the band.
2. **The ring is a line, not a band**: inner radius 0.9918 of the outer (0.53 cm x the key: about 1 cm), drawn
   without blending and cut by hitring00's alpha, its texture rows v 0.958-1.0 scrolled by the V offset (the line
   breaks into arcs as it scrolls). `RING_BAND` (0.94, 0.985) is 5x too wide: that band is the "visible dial".
3. **UV tracks: one sample every 2 Smash frames**, not 4 (`UV_RING20` / `UV_RING10` / `UV_SHOCK` and the rush's).
   The start ring's V offset reaches -0.75 at frame 20; the end ring's -0.267 at frame 10; the shock's at frame 12.
   Held after the last sample.
4. **Middle times** from the records (above), not 0.5: e.g. the start ring's scale 0.477 / colour 0.545, the end
   ring's scale 0.408, the end glow's colour 0.755, the end flame's 0.218, the start flame's 0.456 / 0.600. A middle
   time of 0 (the start glow's colour, the distortion's scale, the hit star's scale) means key 0 shows on the spawn
   frame only.
5. **Fades**: only the records' own (glow 30 % out on; 10 / 10 % on the flame, the end glow); the ring, shock and
   black lines are cut at their life's end with alpha 1. `FADE_TAIL` (0.7) is not ASBR's.
6. **Spawn times**: on: all at 33 ms (frame 2); off: the ring at 50 ms (frame 3), the **shock at 233 ms (frame
   14)**, the black lines 83-283 ms.
7. **Black lines**: 7-8 lines (40 a second for 11-12 frames), not 50; each 8 frames, on a 6-unit sphere, upright (no
   rotation), half x 0.71 -> 1.07 and y 3.8 -> 7.6 x (1 + rand).
8. **Flames**: 4 / 5 fans pivoting at their base (mesh y 0.26..9.13 units above the centre) at random angles, each
   with its own life (10-20 frames) and size factor (1 + rand[0, 1)) on x and y; alpha keys as above; the strands'
   texture scrolled +(0.005, 0.035) (on) / (-0.01, -0.0544) (off) a sample at scale (3, 0.25).
9. **Blend per piece** (dst nibbles): rings and splash / ink06 flipbooks no blend with an alpha cut; glows and the
   flame additive (SRC_ALPHA, ONE); shock, lines, spikes, star, ink blots alpha blend. Except the rush's
   bd_add_ring00, which is additive.
10. **Hits** (section 6): the ±15 cm pieces (glow, star, splash00, ink03 / 04) are 1.5 units x key x 1.1; the first
    build's `HIT_BILL` 10 x `HIT_SIZE` 0.5 = 5 units x key is 3x that (its star at 40-45 cm was fitted to clip e3:
    worth re-measuring against this reading). The heavy ring: `RING_BASE` 27 x `HIT_SIZE` 0.5 makes a radius of 6.75 units at key 1,
    the reading's 6.43 x 1.05; its band as point 2. Highway Star's hit: no splash / ink.

## Still open

- What the effect object's slot +0x58 (the group scale) scales, and why the flashes measure at 0.95-1.0 rather than
  standAuraScale's 0.8.
- The hit effects' call scale (measured about 1.1, eyeballed) and where the hit code sets it.
- Placement shapes 3-5 (0x756494), attach mode S+3, key flag bit 30.
- Billboard tracks G / H / I / L / M (material values; the flame's G = H = 1, I = 0.2).
- src bits 5-7 (0x6C577C) and the depth-write reading of src bit 2; the D3D11 depth states and the particle shaders'
  constants on PC (its particle code was not located: no source-path strings).
- The anm / model pieces' (ptcl_hitsimble07 / 08 / 12, particle03 / 04, line01) own sizes: from their clumps, not
  computed by the tool.
