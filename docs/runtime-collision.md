# Cementoss: runtime cement collision (research)

Read-only research for Cementoss's specials (alpha pillar, beta wall, gamma slab: `fighters/cementoss/design.md`).
Executable: `$S/vanilla_exe/cross_f_v288.rpx` (same addresses as the repo's docs and Cemu).
How each item was checked: **[read]** = read in the disassembly (my helper is `$S/cementoss/col/pd.py`: `python3 pd.py d ADDR N`
disassembles, `python3 pd.py x ADDR` lists direct `b` / `bl` callers; `find_imm.py IMM` finds immediates);
**[repo]** = the repo's earlier research or the user's in-game results; **[guess]** = not verified. I didn't emulate anything
for this note. The repo's unicorn harness can run every function named here (see "Tests").

Short answer: **yes, it can be done on every stage, with vanilla machinery.** Smash 4 makes stage collision at run time
in four places: Mario Maker's course blocks (solid 4-sided boxes), Pac-Land, the Home-Run Contest barrier, and fighter
articles (Pac-Man's hydrant, Fox / Falco's Landmaster). The repo already uses the article route in game (Greninja's
skeleton box and the Parabeetle, which carries riders). The ground manager can create, move, reshape (each vertex, or
a per-ground position / rotation / x-y scale) and remove collision during a match. The one hard limit is its fixed
pools: by default about **22 spare grounds and 184 spare lines a match**, shared with everything else, and **running
out is a null-pointer write, not a clean failure**. Raising the pools is 4 + 3 immediate patches.

---

## 1. The runtime collision structures

### The ground manager `[0x102F7DB4]` (0x208 bytes)

- Made once, in the battle set-up, if the global is still 0: `0x0290FD58` - `0x0290FD80` (`new(0x208)`, ctor `0x02D47328`)
  **[read]**. So it exists on every stage and in every mode that runs a battle.
- Sized for each stage by `0x02D47B28(mgr, layers - 1, grounds, lines, vertices, cliffs, n_0x2C0, handles)` **[read]**.
  The call is in the stage's `setup_collision` `0x03142CC8`. There are two paths:
  - **Computed (every stage but one):** `0x03142DE4` - `0x03142E28` totals each loaded `.lvd` with `0x02D47AA8`: 1 layer
    per lvd, its collisions, the vertices (`col +0xEC`), the lines (`col +0xF4`, one normal per line), the cliffs
    (`col +0xFC`), and the rigged collisions (flag word `+0xE8` bit 16). `0x02D48068` then adds the stage's extras and
    a **fixed slack**, and calls the init at `0x02D48100`:

    | pool | element | count (mgr) | storage | used counter | slack added (word) | per element |
    |---|---|---|---|---|---|---|
    | grounds (one per collision / polyline) | 0x88 | `+0xC` | `+0x14` | `+0x10` | **+0x16 = 22** (`0x02D480B0` `38A50016`) + stage extra A | 0x88 |
    | lines (`0x84`) | 0x84 | `+0x28` | `+0x3C` | `+0x2C` | **+0xB8 = 184** (`0x02D480D0` `38C600B8`) + extra B | 0x84 |
    | vertices | 0x38 | `+0x40` | `+0x48` | `+0x44` | **+0xCE = 206** (`0x02D480DC` `38E700CE`) + A + B | 0x38 |
    | cliffs (ledges) | 0x20 | `+0x94` | `+0x9C` | `+0x98` | **+0xE = 14** (`0x02D480E4` `3908000E`) + 2A | 0x20 |
    | handles (the movable wrapper, see below) | 0x170 | `+0x78` | `+0x80` | `+0x7C` | **+0x16 = 22** (`0x02D480B8` `394A0016`) + A | 0x170 |
    | layers | 0x2C | `+0` | `+4` | | lvds + stage extra + 1 | |

    "Stage extras" come from the stage's virtual `+0x36C` (default `0x03153860`: `blr`, none). Eight stage classes
    override it to reserve room for their own runtime grounds **[read]**: for example `0x024825E4` (Mario Maker: A 30,
    B 240), `0x0255F36C`, `0x02569648` (6 / 6), `0x025E76D4`, `0x02CE09C8` (2 / 2), `0x02D0EAD0` (3 / 3), `0x02CB43BC`.
  - **Explicit (one stage):** vtable `0x10084784`'s `0x0264B228` sets the settings byte `+0xD`, so `0x03142DBC` calls the
    init with fixed sizes: 60 grounds (`0x0264B22C` `li r0,0x3c`, also the handle count), 510 lines (`0x0264B234`
    `li r9,0x1fe`), 570 vertices (`0x0264B23C` `li r10,0x23a`), 120 cliffs (`0x0264B244` `li r12,0x78`), with no lvd slack.
    By address it is the Stage Builder class (`StageEdit`, ctor `0x0264A8BC`) **[guess: address proximity]**. There, the
    free room is 60 minus what the drawn stage uses.
- Pools are searched linearly for a free element (`+0x70` / `+0x7A` / `+0x30` / `+0x160` == 0xFFFF): grounds `0x02D54430`,
  lines `0x02D544F4`, vertices `0x02D545B8`, handles `0x02D49E68`, cliffs `0x02D4A368`. When a pool is full they
  **return 0, and the callers don't check it** **[read]**:
  - `0x02D49FEC` `stw r31, 0(r3)` writes into the null handle;
  - `0x02D5C74C` `stw r10, 8(r22)` writes into a null vertex;
  - `0x02D5C880` `stw r26, 8(r19)` writes into a null line;
  - the article maker's `0x02AC2DB4` `stb r31, 0x7C(r11)` writes into a null ground.

  So **anything that makes collision must check the free counts first**: cap minus used for grounds, lines,
  vertices and handles.

### Ground (0x88), line (0x84), vertex (0x38), handle (0x170)

- **Ground** (one polyline): `+0` layer bit, `+0x14` - `+0x20` bbox, `+0x34` vertex count, `+0x38` line count, `+0x3C`
  first vertex, `+0x40` first line, `+0x68` / `+0x6C` collision masks (-1 = collides with everything), `+0x72` on
  (the collision passes skip lines whose ground has `+0x72` 0), `+0x74`, `+0x76` dirty, `+0x7C` / `+0x82` (set by the
  article maker, meaning unknown), `+0xC` its handle. Built by `0x02D5C6B4`. **n vertices make n - 1 lines, in order. There
  is no closing line**, so a closed box repeats its first vertex: 5 vertices, 4 lines. This is the lvd convention
  (`tools/minecraft_world.py grid_collisions`: `pts + [pts[0]]`) and what Mario Maker does **[read]**.
- **Vertex** (linked by `+4`): `+8/+0xC` current, `+0x10/+0x14` **previous**, `+0x18/+0x1C` rest / base, `+0x20/+0x24`
  normal, `+0x28/+0x2C` its offset from the pivot (scaling), `+0x33` "has a pivot", `+0x35` ledge mark.
- **Line** (linked by `+4`): `+8` ground, `+0xC` - `+0x18` bbox, `+0x40` / `+0x44` its two vertices (re-ordered so `+0x40`
  is the left one), `+0x58` length, `+0x5C` attribute word, `+0x72` on, `+0x7A`, `+0x80` cliff.
- **Handle** (`0x02D49E68`; `+0` the ground, `+0x160` id / 0xFFFF free, `+0x163` on, `+4/+8` position, `+0xC/+0x10`
  previous position, `+0x1C` rotation, `+0x20/+0x24` pivot, `+0x28/+0x2C` scale x / y, `+0x164` / `+0x165` / `+0x166` dirty
  flags). Every handle is in the manager's list `+0x84` (`0x02477210(mgr+0x84, &h)` at creation), which the manager
  applies each frame (below).

### Create, move, reshape, remove (all callable from a cave)

- **Create:** `handle = 0x02D49F2C(mgr, layer, verts, n, normals, pos2, attrs, materials, bool reg)` **[read]**. Its
  arguments:
  - `verts`: an array of `float[2]`.
  - `normals`: one `float[2]` per line.
  - `pos2`: a 2-float stored at handle `+0x14`. Every caller passes (0, 0).
  - `attrs` and `materials`: one u32 per line.
  - `reg` (the 9th argument, on the stack at sp + 8): registers the ground in `mgr+0x14C`. That object is only made
    by `0x02D4811C`, which `0x028487A4` alone calls, so it is irrelevant almost everywhere; Mario Maker passes 0.
  - `layer`: -1 means the last layer (`mgr[0] - 1`).

  It locks `mgr+0xA0`, builds the ground in the layer (`0x02D58F90` -> `0x02D58EC0` -> `0x02D5C6B4`), makes the handle,
  and **turns it on**: handle `+0x163` = 1, ground masks = -1, `0x02D5D6E0(ground, 1, 1)`.
- **Move single vertices:** `0x02D5D668(ground, i, &xy)`, the vertex move. It walks the list to vertex i, copies
  previous = current, then sets current = rest = xy, and marks the ground dirty. `0x02D5D5F0` is the same but teleports
  (previous = current = xy: no carry). After the moves, recompute the lines' lengths and bboxes with `0x02D5C3F4(ground)`,
  plus `0x02D5DB98` / `0x02D3E62C` for the `+0x14C` node if there is one. The article wrappers do the same:
  `GC_SETV` `0x02AC30C0`, `GC_MOVEV` `0x02AC312C`, `GC_COMMIT` `0x02AC3204`. Normals are **not** recomputed by this
  path; axis-aligned boxes keep theirs **[read]**.
- **Move / rotate / scale the whole ground:** set the handle's transform and let the manager apply it.
  - `0x02D59E40(h, &pos, rot, sx, sy)` sets the position, rotation and scale x / y, and marks `+0x164` / `+0x166`.
  - `0x02D59F6C(h, &pivot)` sets the pivot (`+0x20`) and `+0x165`.
  - Each frame the manager update `0x02D48510` -> `0x02D4AB9C` -> `0x02D4A758` walks the handle list:
    - with `+0x165` set, `0x02D5D964` stores each vertex's offset from the pivot (`+0x28/+0x2C`, `+0x33` = 1);
    - with `+0x164` set, `0x02D5CE2C(ground, &pos, &pivot, rot, sx, sy)` places every vertex at
      pos + R(rot) x (offset x scale), after first copying current to previous (`0x02D5CF10` - `0x02D5CF34`);
    - with only `+0x166` set, `0x02D5D41C` translates.

  This is how every stage platform moves (the minecraft moving-platform test went through it and carried riders in
  game) **[read + repo]**. Vertices without a pivot ignore the scale (the `+0x33 == 0` path at `0x02D5CF94`
  **[read]**). Animated scaling isn't seen in a vanilla caller **[guess: unused path]**.
- **Remove:** `0x02D4A27C(mgr, &handle)` turns the ground off at once (masks 0, `0x02D5D870(ground, 1)`) and queues it
  (`0x02D4A238` -> list `mgr+0x18`). The next manager update (`0x02D48510`, its loop at `0x02D48694` - `0x02D486B8`)
  frees it with `0x02D48438`: off the handle list, the handle freed, and the used counts decremented (grounds `+0x10`,
  lines `+0x2C`, vertices `+0x44`). Then `0x02D5ADBC` takes it out of its layer and frees its lines and vertices
  **[read]**. So create / remove can repeat all match without leaking. Vanilla does this too: Mario Maker's blocks and
  every Landmaster / hydrant use.
- **Off / on without freeing:** `0x02D5D870(ground, 1)` (off) and `0x02D5D6E0(ground, ...)` (on), as Luigi's Mansion's
  floors do through `0x0315EDD8` **[repo]**.

### A grounded fighter keeps its floor line (v3.3.1, cem11) **[read + run]**

A fighter's ground state is its GroundCollisionObject (GroundModule `acc +0x2C`, its `+0x18`; made by `0x02D60E90`,
0x2C0 bytes, put in the manager's object list `+0x68`):
- `+0x00` - `+0x7F`: 8 touch slots of 0x10, slot k for touch bit `1 << k` (`0x02D64CB8` is_touch, `0x02D64ABC`
  get_ground_normal); slot 3 (`+0x30`, mask 8) is the **floor contact: `+0x30` the line, `+0x34` / `+0x38` the contact
  point**; `+0x80` - `+0xFF` the previous frame's slots.
- `+0x238`: 1 grounded (3 the cliff-stop variant), 2 airborne (written by set_correct `0x02C3645C` and by the step).
- `+0x1D0` / `+0x1D4` its position (the feet), `+0x1D8` / `+0x1DC` the previous one, `+0x1E0` / `+0x1E4` the target
  the GroundModule's pre-step (`0x02C35C9C` -> `0x02C350E0`) sets from the posture each frame; `+0x160` - `+0x17C` the
  rhombus (set_rhombus `0x02D644A8`); `+0x244` the layer mask (ANDed with a ground's `+0` layer bit); `+0x248` bit 4:
  the full collision step.
- The manager's object pass `0x02D4996C` (from `0x02FF4FB0`) runs the step `0x02D62E84(gco, mgr)` on each object.

On the game's own step (unicorn, `tools/cementoss_cave_test.py` "grounded"): a grounded object stays on its contact
line, whatever its posture / target says: a box made or grown at its feet, or a ramp from its feet, is never stepped
onto (cem10: under a pillar rising 1 a frame he stayed at y 0.01 on the floor line every frame, the posture the cave
wrote undone). **With slot 3's line set to the new line (and the contact point / its y onto it), the step keeps it on
that line from then on and the line's vertex moves carry it** (the same carry as anyone who landed there). cem11's
`cem_ground` does that for every grounded fighter on / in a new surface (solid boxes every frame, slabs as made, ramps
every frame).

### How the queries find lines

The line tests (e.g. the ray test `0x02D4CD68`) loop over the manager's layers (`mgr+4`, 0x2C each) selected by the
caller's layer mask. In each, they walk the layer's whole line list (`layer+0`: count, `+4`: head), skipping lines with
`+0x72` 0 or `+0x7A` set **[read: `0x02D4CFCC` - `0x02D4D0AC`]**. There is no spatial index: a new line is found the frame
it is added. A layer-bbox cull exists (`0x02D4D018`, `layer +0x1C..+0x28`), but it is gated by `mgr+0x1A0`, and the only
writes to that byte in the ground code (`0x02D47514`, `0x02D4793C`, `0x02D4840C`) store 0 **[read; no other writer
proved]**. The link manager at `stage+0x1C8` (`0x0315CF34`, `0x03142954`, docs/minecraft-world.md) is only a name ->
ground-list index for rigged lvd collisions; the queries don't use it, so runtime grounds don't need a link.

**Layer:** the article maker picks it as follows **[read: `0x02AC2BFC` - `0x02AC2CA8`]**:
- `[mgr+0x19C]` == 0 (most stages): -1, the last layer;
- otherwise a table at `0x1049636C` indexed by a hash of the object's area (GroundModule `+0x18` object `+0x244`).

Mario Maker and Home-Run pass 0. A cave should copy the article maker's logic.

### Line attribute word (`line +0x5C`)

- `0x2000` = passable (drop-through). Evidence: the article maker ORs it in for lvd flag4 (`0x02AC2D18` - `0x02AC2D30`),
  the "all = 0" line test leaves out mask `0x102000`, and Mario Maker's 2-vertex platforms pass `0x2000` **[read]**.
- `0x4000` / `0x8000` = left / right ledge end. The cliff finder `0x02D4A42C` tests them (`0x02D4A4AC`, `0x02D4A514`)
  **[read]**. They match lvd.py's material byte-10 flags 0x40 / 0x80, and `0x1000` = 0x10, no wall jump (Home-Run's
  barrier lines `0x00801200` / `0x00801100`) **[inferred]**.
- Mario Maker's solid block gives each side its own bit **[read: `0x024ADA54` - `0x024ADB10`]**: left side `0x200`
  (normal (-1, 0)), bottom `0x400` (0, -1), right side `0x100` (1, 0), top `0x800` (0, 1). The vertices are
  (-w, top) -> (-w, -3) -> (w, -3) -> (w, top) -> (-w, top). **Copy this box.** That the bits mean "left wall /
  ceiling / right wall / floor" is my reading from the normals **[guess]**.
- The `materials` array (one word per line) carries the surface (sounds, dust). Mario Maker passes one word per block
  type. The cement's word isn't chosen yet: copy a stone floor's from a stage **[guess]**.

---

## 2. Existing runtime collision to clone

Callers of the ground maker `0x02D49F2C` **[read]**, attributed by the nearest stage constructor in the factory
`0x03163B3C` (so the class is a guess for the ones not named in the repo):

| who | where | what |
|---|---|---|
| **Mario Maker** | `0x0247E4F4`, `0x02481DD4`, `0x024AD8E0` (block: 2 passable lines and a 5-vertex solid box), `0x024AEF28` | course blocks appearing during the match, with ledges (`0x02482938` -> cliff maker `0x02D4A5F4`) and removal (`0x0248xxxx` -> `0x02D4A27C`). **The closest vanilla analogue of a cement block.** |
| Home-Run Contest barrier | `0x02A8E9C0` (docs/native-notes.md) | 2-vertex wall lines made in code |
| Pac-Land | `0x02CC1D44`, `0x02CC52A4`, `0x02CC6110`, `0x02CC74E0` | stage structures |
| Wuhu, Pilotwings, Mute City, Wrecking Crew / Wii Fit / Kongo / Duck Hunt-range classes, End (Omega) | `0x02CECA60`, `0x02D0BAC4`, `0x02D11D7C`, `0x02543A80`, `0x02557AD0`, `0x02569668`, `0x02419C30`, `0x0250AA34`, `0x025E7528`, `0x025E7EBC`, `0x0263E0C8`, `0x02882DFC`, `0x02CAC008`, `0x02CACEA8`, `0x02CE059C` | stage gimmicks |
| **Articles**: `0x02AC2B84` (GroundModule class of Pac-Man's hydrant 0x12D and the Landmaster 0x102 / 0x13E) | callers `0x02AE8E50`, `0x02AEFD28`, `0x02B3450C` | grounds from an `.lvd` in the article's model folder, **at most 2 collisions** (`0x02AC2BF4` `cmplwi r29,2`) |

**Proven in this repo, in game:** the article route on a new weapon kind (`tools/gekkouga_clone_cave.py`: `sk_col_make`,
`pb_col_make`, `pb_col_place`; the GC_* constants, docs/native-notes.md "Article collision from an .lvd") **[repo]**:
- Greninja's skeleton: v1.3 had a top the user could stand on; v1.4 shipped the box (walls + top); the user's v1.5 ask
  ("closer to the skeleton's body") implies the walls were felt.
- The Parabeetle: a rising platform that carries riders; the user's v1 / v2 / beetle-safety feedback is about riding it.
- Lesson from the skeleton: `GC_ON(gm, 0)` turns article grounds **off**. Making them doesn't turn them on; that needs
  `GC_ON(gm, 1)` + `GC_ENABLE` (skeleton v1.2), plus the GroundModule's frame update `GC_FRAME` `0x02C34258` (v1.3:
  "made the top work"). The programmatic maker `0x02D49F2C` turns grounds on by itself, so this trap doesn't apply to it.

Stage rigs (lvd flag2 + link + `0x0315EF88`) only move collision that is already in the stage's lvd, so they are no use
for a fighter. Gimmick controllers (`0x03133A8C`, docs/minecraft-world.md v18) give blocks **health** (hurt shapes, the
damage they took, the attacker), not collision: optional, for breakable cement.

---

## 3. Collision shape

- **A closed box is supported:** 5 vertices, 4 lines (floor top, walls on both sides, ceiling under), exactly Mario
  Maker's block (`0x024ADA90` `li r6,5`) **[read]**. You stand on top, and the sides block from either side.
- **Drop-through is optional, per line** (`0x2000`). A soft slab is best as **one 2-vertex passable line** (normal
  (0, 1), attr `0x2000`), as Mario Maker's and Battlefield's platforms are. A box with a passable top would let fighters
  drop into its inside: don't.
- **Ledges are optional and separate objects.** The lines need the ledge bits, and a cliff is made with `0x02D4A42C(mgr,
  layer, &pt, &off, angle)` (Mario Maker: `0x02482938`; the stage set-up: `0x03142CC8` -> `0x02D4A5F4`). The cliff
  stores its vertex (`+8`) and line (`+0xC`), so it should follow a growing box **[guess]**. Only 14 cliffs of slack.
  The article route makes no cliffs.
- Slanted blocks: the handle transform has a rotation (`0x02D59E40` f1), but whether it rotates the normals is not read
  (`0x02D5D01C` onward) **[guess]**. Keep blocks axis-aligned for v1.

---

## 4. Collision that follows a weapon / article, resized every frame (the user's hard requirement)

The collision **must grow with the block**: a pillar rises, a wall extends, a slab spreads, never one fixed size. Two ways
to reshape it each frame, both already in the game:

1. **Per vertex** (recommended for v1): each frame, compute the box's corners from the block's state and move each
   vertex once, with `0x02D5D668` (on a programmatic ground) or `GC_MOVEV` (on an article GroundModule). Move both copies
   of the closing vertex (0 and 4) the same way, then call `0x02D5C3F4` (or `GC_COMMIT`). This is the Parabeetle's code
   path, which carried riders in game.
2. **Per ground transform**: make the box once at its full size, with the pivot at its growth base (`0x02D59F6C`). Then
   each frame `0x02D59E40(h, &pos, 0, sx, sy)` (sx / sy from about 0.05 to 1: never 0, see below). The manager applies it
   once per frame with the same previous / current bookkeeping. It is elegant, but the scaled branch of `0x02D5CE2C` has
   no vanilla animated-scale user that I found **[read, untested]**.

**Driving it from the model:** the article's MSC holds the growth progress (a WorkModule var, as the Parabeetle's path).
It sets both the model's grow motion frame (the motion's root / growth bone scaled from about 0.05 to 1; the Minecraft
grow-in used a 0.05 floor because 0 makes a singular matrix) and the collision box from the same number. This is the
same frame, with no lag between them. Reading the bone's world matrix (`0x02C64588`, docs/native-notes.md "A weapon's
MotionModule") is possible but adds a frame of lag and more code.

**Who gets carried or pushed while it grows:**
- **Standing on top, or on the spot where a pillar starts** (alpha "ride it up"): carried. A vertex move first copies
  current to previous (`0x02D5D68C` - `0x02D5D6B8`), and the fighter's ground correction follows that motion. This is
  what carries Parabeetle riders (0.4 - 0.7 units a frame up, in game) **[repo]**. Pillar rise speeds above about 1 unit a
  frame are untested **[guess: keep the top's speed per frame well under a fighter's ECB height; test 1 - 3]**.
- **Beside a growing side** (wall extending, pillar widening, a solid slab spreading): the side line sweeps toward the
  fighter.
  - Vanilla moving walls push fighters: Pac-Land's structures are runtime grounds, and moving stage parts push in
    general. That a moving *wall* line pushes rather than tunnels is **[guess]** (the fighter's wall correction wasn't
    traced).
  - Two guards: grow sides at most a few units a frame, and run a safety pass in the cave. The pass checks every live
    fighter (fighter table entry `+0xC` -> `+0x18` PostureModule `+0x10/+0x14`: docs/minecraft-world.md v18g "Nobody
    inside") against the next box. If a fighter would end up inside, it either holds that side's growth that frame or
    puts the fighter on the nearer outside face.
- **Growing up into a fighter overhead:** the rising top reaches his feet and lands / carries him (as above). A fighter
  between a rising top and a stage ceiling would be crushed. Stop the growth when the top is within a fighter height of
  a ceiling over a rider: line-test up from the top, with the repo's `Line_Test` / `0x02C39FB4`.
- **A fighter inside when it appears:** the box starts as a sliver (about 0.1 thick) on the surface the ball hit, so
  nobody can be inside a new box, only on or beside it. If a fighter somehow ends up inside a box, nothing pushes him
  out (the lines' normals face outward, so the engine sees no contact) **[guess]**. The safety pass is the fix.
- **Never zero-length lines:** the recompute takes each line's length (`0x02D5C470` sqrt) and stores it. A zero length
  in later line maths (projection) is untested, so keep a minimum size.
- **Blast zone:** a rider on a pillar is carried up. A KO by riding is possible near the top, because the fighters' KO
  check doesn't look at the status (`0x02E1C084`, Greninja "beetle safety"). Cap the pillar top at `StageData(2)` - 50
  **[repo]**.

---

## 5. Edge cases

- **Budget (the number of lines).** One solid box = 1 ground + 1 handle + 5 vertices + 4 lines. One passable slab line =
  1 + 1 + 2 + 1.
  - Default slack: 22 grounds / 22 handles / 184 lines / 206 vertices / 14 cliffs a match, plus the stage's own extras
    (which the stage uses itself). It is shared with every runtime user: Pac-Man's hydrant (1), the Landmaster (up to 2
    each), another Cementoss.
  - A Cementoss can have, for example, 7 pillars + 3 walls x 2 in-plane runs + 2 slabs = 15 grounds. Two Cementoss in one
    match = 30, over the slack.
  - The design also lets pillars pile up: 30 s lifetime, a 7-shot magazine reloading every 2.5 s, so about 19 at once.
    **Cap alive pillars** (e.g. 7: the oldest crumbles), and **raise the slack**. Either patch the computed path's four
    immediates (`0x02D480B0` grounds, `0x02D480B8` handles, `0x02D480D0` lines, `0x02D480DC` vertices; `0x02D480E4` cliffs
    if ledges are added), plus the Stage Builder's (`0x0264B22C`, `0x0264B234`, `0x0264B23C`). Or put one cave stub on the
    two init calls (`0x03142DBC`, `0x02D48100`: `bl 0x02D47B28`) that adds the reserve to r5 / r6 / r7 / r10.
  - Cost: about 0x88 + 0x170 + 4 x 0x84 + 5 x 0x38 = 1.0 KB a box. +64 boxes is about 65 KB, from the heap
    `0x03374A1C(size, 8)` uses (which heap, and its free room, is **[guess]**; `tools/extended_memory.py` if it's short).
  - The cave must still check cap - used for each pool before every create, because a full pool crashes.
- **Ledges:** recommend none for v1: MHUR pillars have none, and it avoids planking and the 14-cliff slack. If wanted:
  the Mario Maker route (ledge bits on the top line's ends, then `0x02D4A42C`).
- **Items and projectiles:** anything with ground collision tests the same layer lines, so items land on and bounce off
  cement, and projectiles that stop at walls stop **[read: the queries scan every active line]**. Projectiles without
  stage collision pass through, as with stage walls. Attacks don't hit cement unless it gets a hurt shape (gimmick
  controller, or a hurtbox on the article): only needed if blocks have health.
- **The camera:** grounds don't enter it. It follows fighters (and the stage's fixed camera box), so a pillar's rider
  pulls it up. Cap the height (blast zone above).
- **Moving stage floors** (Delfino, Wuhu tour, Pilotwings, Mute City, Pac-Land): a block made on a moving platform stays
  where it was made. Either carry it with the supporting ground's handle motion (handle `+4/+8` minus `+0xC/+0x10`, as
  `0x02D4A7F8` / `0x02D4A820` use), or crumble it when its support moves. The line test gives the line, so `line +8` ->
  ground -> `+0xC` handle.
- **Layers / areas:** use the article maker's layer pick (above). A wrong layer is collision nobody sees.
- **Lifetime and match end:** free grounds when the block dies, however it dies (KO of the owner, reset, blast zone,
  timeout). The ground manager is reset per stage (`0x02D4817C` frees the pools), so every handle the cave keeps is stale
  after a match. Clear the cave's table at the manager init (the same stub as the budget), and validate a handle (`+0x160`
  != 0xFFFF and `+0` == our ground) before each use.
- **CPU AI:** whether the AI sees runtime grounds (recovery, standing on platforms) is unknown **[guess: it probably plans
  on the lvd]**.
- **Kirby:** his copy of Cementoss's neutral special would need the pillar article and collision too (CLAUDE.md trait
  rule; the copy-article route).
- **Article instances:** 64 a fighter (docs/native-notes.md "Article instance cap"). Size each block's article `max` for
  the most alive at once; past `max`, the article is silently not made.

---

## 6. Recommendation

**Hard requirement:** every block's collision is reshaped every frame from its growth state (pillar top rising, wall run
extending, slab spreading), with one vertex move per vertex per frame so riders are carried.

**Route: a cement article per block (model, hitboxes, lifetime in MSC + ACMD), with its collision owned by a cave
"cement collision table" that uses the programmatic maker (Mario Maker's box).** I prefer it to the hydrant
GroundModule route because:
- the hydrant route allows at most 2 collisions an article, from a fixed `.lvd`, with the ON / OFF / frame-update traps
  that took the skeleton four versions;
- a wall needs one box per in-plane run;
- the attributes are set in code (no lvd file per block).

The hydrant route stays a fallback for pillars / slabs: it is proven, and the GC_* wrappers exist.

Steps:
1. **Executable, budget + table reset:** a stub on the two `bl 0x02D47B28` calls (`0x03142DBC`, `0x02D48100`) adds a
   reserve (e.g. +48 grounds and handles, +240 lines and vertices) and clears the cement table. Assert the vanilla words
   as the repo's caves do (`38A50016`, ...).
2. **Executable, the table** (e.g. 32 entries: owner article's object id, handle, ground, kind solid / passable, current
   box, a heartbeat counter):
   - **create**: check the free pools, then `0x02D49F2C` with Mario Maker's 5 vertices / normals / attrs (or a
     2-vertex `0x2000` line), the layer as the article maker picks it, at a sliver size;
   - **update**: the 4 corners -> `0x02D5D668` x 5, then `0x02D5C3F4`;
   - **remove**: `0x02D4A27C`;
   - a safety pass for fighters inside;
   - every entry whose heartbeat stopped (its article gone, by any route) removed in a per-frame hook. The ground
     manager's own update `0x02D48510` runs on every stage, from `0x02FF4F18`.
3. **MSC / ACMD interface:** the article's MSC calls it each frame with (slot, op, x0, y0, x1, y1, flags). Use the repo's
   MSC variable route (as `Line_Test`'s `LINE_*` variables, tools/line_test_cave.py) or a new ACMD command. Per CLAUDE.md,
   a new command or variables need their GROUP / HELP / EXAMPLES in `tools/acmd_ext_help.py`, Events.cfg regenerated
   and Sm4shCommand rebuilt.
4. **Articles (weapon_expand):** ball (projectile; on contact a `Line_Test` gives the surface point and normal) -> block
   article (pillar / slab / wall) at that point.
   - Its MSC owns growth, lifetime (30 s / 50 s) and the per-frame collision box. It drives the model's grow motion
     frame from the same progress.
   - The wall article keeps its path in X / Z: one box per run where the path lies on Z ≈ 0 within the wall's
     thickness, a new box when the path comes back onto the plane, at most N runs.
   - Cap alive pillars.
5. Optional later: ledges (Mario Maker route), health (gimmick controller), following moving platforms.

Risks:
- a full pool = a crash (the cave's checks + the reserve);
- moving walls tunnelling through fighters at high growth speed (the safety pass + the speed caps);
- crush cases;
- the heap for the reserve;
- stale handles across matches (reset at init);
- the material word (the surface's sounds);
- the AI ignoring cement;
- the scaled-transform path, if route 2 is used (untested anywhere).

**Tests**:
- Unicorn, before the game (the repo's harness: `gekkouga_clone_cave_test.col_on_checks` runs the game's own functions
  on fake objects). Build a real manager with the game's `0x02D47328` + `0x02D47B28`, stubbing the allocator, then:
  - create / grow / remove a box through the game's own `0x02D49F2C`, `0x02D5D668`, `0x02D5C3F4`, `0x02D4A27C`, and the
    manager update `0x02D48510`;
  - check the vertices' previous / current, the line count, the pool counters back to start after the free, and that
    `0x02D4CD68` hits the new lines;
  - the full-pool refusal;
  - the table reset.
- In game (Cemu), on Battlefield, Final Destination, a multi-lvd stage, a moving-platform stage, and Stage Builder:
  - stand on a pillar as it grows (carried, no jitter);
  - alpha at his feet rides him up;
  - walk / dash / get launched into a growing wall (pushed or blocked, no tunnelling);
  - a wall growing into a standing fighter;
  - a slab spreading under and beside fighters;
  - a passable slab (drop through, jump up through);
  - items (thrown and spawned) and a few projectiles (Mario fireball, Link arrows / boomerang, Samus missile) against
    cement;
  - full magazines of two Cementoss for the pool reserve;
  - a match end with blocks alive, then a new match (no stale handles);
  - training reset with blocks alive;
  - pillars near the top blast zone;
  - CPU behaviour.

## 7. The executable's layout for Cementoss's cave (cem13 on)

The grown text region (`textregion` / `grow:`; 0x04C00000 at cem13, 0x04C10000 at cem15, 0x04C11000 with Mewtwo's
cave) holds, in order:

| range | what | owner |
|---|---|---|
| `0x04BF8000` - `0x04BFD000` | the cave's code, read-only data and `.data` (`CAVE` - `LIMIT`; cem13 uses 15 064 bytes, cem14 20 292: 188 free; cem15 code only, 19 848; cem16 17 588: 2 892 free, the safety pass / carry / hit test / sweep moved to region 2) | `tools/cementoss_cave.py` |
| `0x04BFD000` - `0x04BFE258` | the appended weapon kinds' data (0x1A5 - 0x1A8 and his article list, its zero terminator entry `0x04BFE248` - `0x04BFE257`) | `tools/weapon_expand_append.py --append-at 0x04BFD000` |
| `0x04BFE258` - `0x04BFE800` | free: room for a later weapon append (`--append-limit 0x04BFE800`) | |
| `0x04BFE800` - `0x04C00000` | **reserved: the cave's `.bss`** (its tables, zero in the RPX; cem13 0x04BFE800 - 0x04BFFA84, cem14 - 0x04BFFF0C) | `tools/cementoss_cave.py` `BSS` |
| `0x04C00000` - `0x04C0C000` | **the cave's second region** (cem15 on): code put in `.text.cave2` (`CAVE2` in cementoss_cave.c), then all the cave's read-only data and `.data` (cem15: 3 660 bytes; cem16: 12 492) | `tools/cementoss_cave.py` `CAVE2` / `LIMIT2` |
| `0x04C0C000` - `0x04C10000` | its tables (`.bss.cave2`, zero in the RPX; cem15 to 0x04C0CA80, cem16 to 0x04C0CF00) | `tools/cementoss_cave.py` `BSS2` |
| `0x04C10000` - `0x04C11000` | **Mewtwo's cave** (the text grown to 0x04C11000): its header (`mw_head`: 'MW2H', the panel update it chains), the Time Stacks HUD's code and tables; it hooks the damage panel's update word after `cem_panel_hook`, and this builder lays it over its own words as its last step (`fighters/mewtwo/README.md`) | `tools/mewtwo_cave.py` |

**One table** (the builder after v3.4.3): these ranges are `tools/exe_layout.py`'s `REGIONS` (with Greninja's
`0x04BEA000` - `0x04BF8000` before them), and `cementoss_cave.py` / `mewtwo_cave.py` / `gekkouga_clone_cave.py` take
their addresses from it; an import fails if two overlap. A later growth of this cave's regions changes the table: the
next region (Mewtwo's) moves there with it, its old place listed in `RETIRED` (his builder finds his old copy there and
writes it 0). The builder reads the executable without Mewtwo's cave (`mewtwo_cave.without`) and ends by laying it over
its words (`mewtwo_cave.layer`): its args grow the text to `0x04C11000` and carry his cave, his hook outermost, chaining
`cem_panel_hook` (docs/native-notes.md "The release chain's regions and the panel update chain"). `--no-mewtwo`: this
cave's words alone (cem16's args, byte for byte).

Before cem13 the `.bss` sat inside the cave right after its code (cem12: to `0x04BFCD6C`). The builder asserts every
word from `0x04BFE258` to `0x04C00000` is zero (or its own, over an older cave). Over an older cave (`--over`) it writes
0 wherever the old cave wrote a word the new one doesn't (rpx_patch arguments only carry the words given).

cem14 (v3.3.4) filled the cave: its new code (the blocks' hit pass, the balls' sweep, the placement) and the HUD /
reset / cem_apply functions are compiled for size (`__attribute__((minsize))`), the per-block extension table (`cem_xt`,
20 bytes a block: damage, full size in eighths of a unit) and the hit log (`cem_hls`) are in the .bss. A later version
with more cave code needs another region (or the weapon append room above, which would then shrink).

**cem15 (v3.3.5): the second region.** The text region is grown past 0x04C00000 to **0x04C10000** (`textregion:0x2C10000
grow:0x04C10000`, the same rpx_patch mechanism every cave since the first grow uses: the RPL file info's textRegionSize,
the code section zero-filled to the new end). Nothing else in the repo uses or grows past 0x04C00000: every other cave's
`CAVE` / `LIMIT` / `grow:` is at or below 0x04C00000 (the highest: this cave's and gekkouga_clone_cave.py's `LIMIT_CART`
0x04BF8000; outline_cave.py only range-checks `CAVES_HI` 0x04C00000), the weapon append tools stop at
`--append-limit 0x04BFE800`, kind_expand.py / weapon_expand.py's own caves are below 0x04BA0000, and Sm4shCloneTool has no
executable caves (checked: no `textregion` or 0x04C0xxxx address in tools/sm4shclonetool). The builder links
`.text.cave2` and every `.rodata*` / `.sdata2*` / `.data*` input section there first (lld gives an input section to
the first rule it matches), so the first region keeps only code: cem14's 20 292 bytes became 19 848 of 20 480 (632
free) with cem15's new hooks; region 2 holds the platform code and the constants (3 660 of 49 152 bytes). `cem_acc_of`
(a .data word) is now in region 2 (the builder finds it by symbol). The word diff: `v335/exe/cem15_vs_cem14.txt`. A
later cave version puts new code in `CAVE2` functions.

## 8. Blocks hit by attacks (cem14)

The collision manager `[0x10338CB0]` keeps one list per container type at `mgr + 0x10 t + 4` (begin) / `+ 8` (end), t
0 - 6 (0 attack, 1 hurtbox, 2 shield, 3 reflector, 4 absorber, 5 search, 6 catch), then the node pools (`+0x70 + 0x10 x
shape`, `0x02C118E4`) and the record pool (`+0xB4` - `+0xC4`). The battle step (`0x02FF4E7C`) empties every list at the
frame's start (`0x02C118C4`: end = begin), the objects' updates fill them, and the pair pass runs at `0x02FF5118` (`bl
0x02C117F4`) **[read]**. An attack container is its AttackModule + 8 (`+0xC` = AM `+0x14` the Part entries, `+0x14` type
0, `+0x18` the object id, `+0x20` the team object, `+0x26` a "hits teammates" byte); a hurt container its HitModule + 8
(`0x02C42D7C`: `addi r4, r31, 8`). A hitbox (`[AM +0x40] + id x 0x84`): `+0x18` damage, `+0x68` its collision node,
`+0x6C` out, `+0x74` its Part. A node: `+0x18` - `+0x24` its box in the world (x0 y0 x1 y1: swept from the last frame,
what the pass culls with), `+0x38` its shape kind, `+0x3C` on, `+0x40` its shape vtable **[read]**. `0x02C0F180(A, B)`
is the pass's team / owner test (1: the pair skipped: one object unless `vt +0x44` says it hits itself; else neither
`+0x26` set and one team (`vt +0x14`) or one owner (`vt +0x34`)) **[read]**. cem14 hooks 0x02FF5118 and walks list 0
before the game's pass (cementoss_cave.c `cem_hitpass`; README v3.3.4); unicorn-tested on fake containers with the
game's own team test, not seen in game yet.

## 9. Blocks carried by the line they stand on (cem15)

The user (v3.3.5): "make cement formable over platforms and follow the platform", "If the platform disappears, the
block should break as if it wasn't on the ground", "The gamma slabs should still be the exception to the ground rule".

- **Which line.** A block writes `CEM_PLAT` (0x3F0) once with the way to its surface (1 floor under, 2 / 3 wall at its
  left / right side, 4 ceiling over). On each read the cave (`pl_find`, region 2) casts the game's line query
  `0x02D4CD68(mgr, out, mask -1, from, to)` (drop-through lines included; it meets a line from its front only) from 1.5
  inside that face's middle to 4 past it, passing over the block's own lines (`cem_of_line`); a ramp (the stairs) from
  its higher end first (his feet on a platform, not the air under a descending flight's foot). It keeps the line, its
  ground, and the place along it (t, by projection: the query's point sits ~0.1 off the line along its normal)
  **[run: unicorn on the game's query]**.
- **Its move.** Each read: that place on the line's current vertices (`+0x40` / `+0x44` vertex `+8` / `+0xC`) minus
  where it was at the last read: the block's own record, not the vertices' "previous" words (which a vertex move or the
  handle pass rewrite only when they move: a platform that stops would leave a stale difference). The block's MSC moves
  itself (its start and full size) and writes its box: the cave's vertex moves then carry its riders as before. The read
  that finds the line gives the move that puts the face back on it when more than 0.1 off (to 0.02 off: the MSC's
  collision inset): a block made from a contact a frame or more old sat sunk in / over a moving platform by that much,
  and its support probes (which start 0.01 inside its bottom) missed the platform (found by the MSC test).
- **Moving stage platforms** move by the handle pass (`0x02D59F6C` pivot, `0x02D59E40` position / rotation / scale, the
  manager's `0x02D4A758` walks `mgr +0x88` - `+0x8C` and places every vertex): run in unicorn on a ground the cave made,
  the block on it read the pass's move **[run]**. Rotation: the place's own point moves with the line (a tilting
  platform carries the block's base point; the block itself stays upright).
- **Gone.** `0x02D5D870(ground, 1)` (what `G_REMOVE` and the stages' off calls use) clears the ground's byte `+0x72` (and
  `+0x73`, `+0x77`, `+0x78`) **[read]**; the line queries pass over a ground with `+0x72` 0 or `+0x7A` set
  (`0x02D4D098` - `0x02D4D0AC`; the loop's object is the ground, not the line: a live line's own `+0x72` byte reads 0
  **[run]**). The cave's test: the line still its ground's, the ground on (`+0x72`), not skipped (`+0x7A`), not freed
  (`+0x70` 0xFFFF), the line not freed (`+0x7A` 0xFFFF): else 2, sticky. A jump of more than 40 in a frame is 2 too.
- **What the articles do with 2** (tools/cementoss_articles_msc.py `cm_pl_read`): a pillar / wall section runs its
  support check at once (v2.7's rule: unsupported, it breaks; a side against a stage wall still holds it), the stairs
  crumble, a slab stays where it is (still ground).
- Not covered: a wall section off the stage plane (no collision, no entry) isn't carried; a block on a rotating platform
  keeps its own angle.

## 10. Sloped blocks (cem16)

The user (v3.3.6): "Pillars, walls, and slabs should all follow the slope of whatever it is made on" (his screenshot:
Yoshi's Island (Melee), a pillar upright on the diagonal pipe, one corner floating).

- **Variables.** `CEM_TILT` (0x3F3, degrees, + counter-clockwise) and the pivot `CEM_PIVX` / `CEM_PIVY` (0x3F4 / 0x3F5,
  world: the block's base point on its surface), per entry in region 2's `cem_tlt` (cleared with the entry; a CEM_PLAT
  write no longer clears it: `pl_reset`). The box (CEM_X0 - CEM_Y1, CEM_FINAL's full size, CEM_PLACE's box) is still
  written upright ("local": the box it would be with no tilt, about the same pivot). Tilt 0 or never written: every
  path is cem15's, word for word in behaviour (`tl_get` returns 0).
- **Collision.** At creation (`tl_make`) and each vertex move (`cem_move` -> `tl_verts`) the box's vertices are turned
  about the pivot (sin / cos by a Taylor series: no libm); the normals turned; up to 45 degrees each line keeps its
  role (top floor 0x800, sides walls 0x200 / 0x100, bottom ceiling 0x400, a slab's top + 0x2000): the YI pipe is
  45 degrees, a tie between the top and a side; past 45, from the turned normal (`tl_attr`). The game's own ground
  code takes any line slope (the ramp's, cem9): the turned box is four ordinary lines **[run: unicorn on the game's
  ground maker and line query]**.
- **Tests in its frame.** The safety pass and the carry (`cem_safety`, `cem_carry`, moved to region 2) turn each
  fighter's feet back about the pivot (`tl_loc`), decide as before, and write a push back out turned (`tl_put`: both
  words; an upright box writes only the word it wrote before). `cem_ground` (putting grounded fighters on the new top)
  gets the turned top line's X range (`tl_range`; its height test was already per line). The hit pass (`cem_hit_box`):
  the hitbox's centre turned back, its box the turned box's bounds there (a round one stays a circle). The balls'
  sweep (`cem_sweep`): the step turned back, the point and normal turned out, the kind by Line_Test's rule from the
  normal (0.6). The placement (`cem_overlap_fin` / `cem_place`): with either block tilted, the separating axis test
  on the four axes (overlap > 0.25 on each), and the move along the ball's way back (or the turned growth) to the
  first axis that parts them, flush (`tl_sat`, `tl_place_move`): the local box and the pivot move alike. The platform
  (`pl_find`): the line cast from the turned face's middle along the turned way, the snap along it.
- **Sunk snap (cem16, every block).** The read that finds the line now also moves a block sunk in it by more than
  0.005 (cem15: only past 0.1 either way; floating is still left up to 0.1): a block made a frame late on a line moving
  across itself slowly sat in it, and the support probes (0.01 over its base) started under the line **[found by the
  MSC test: a tilted pillar on a sloped platform moving (0.5, 0.2) broke at its first check]**.
- **The articles** (`tools/cementoss_articles_msc.py`, "v3.3.6"): the tilt from a line test at the base (from 2 out of
  the surface to 4 into it: the normal's angle from the surface's way out, under 1.5 degrees level, 45 at most); the
  model placed at the turned point and turned by `PostureModule(4, -tilt x facing, 0, 0)` (his wall run's call); the
  growth's free length along the turned way; the support probes in the box's frame; wall sections in a run along the
  stage stretched 1 / cos(tilt) along the slope (collision and model: ModelModule 0 on its bones' Z) so their joins
  stay closed.
- Not covered: the stairs (already a sloped line); a block's tilt is fixed when it is made (a rotating platform still
  carries its base point only).

