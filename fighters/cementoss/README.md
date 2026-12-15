# Cementoss (`cementoss`)

My Hero Ultra Rumble's Cementoss (MHUR character Ch101; the user's rip `Cementoss_Ch101_effects_missing.zip`: UE4
psk / psa / png, game data, never committed) as a new Smash 4 fighter on **Mario's base**. New fighter kind **`0x48`**,
character id **66**, UI name `Cementoss` (subtitle "Pro Hero": my pick, MHUR has no Smash-style subtitle), texture-id
block `0x40C80000`. Trait: **Shooter** (the user's; `docs/character-traits.md`, `kirby_copy_trait()`). Roll-off: the
default 2.2 / 1.0 with Hero's momentum. The design (every later part too): `design.md`. Not an Ultimate port: the
Ultimate-port rules apply only where they make sense (below).

## Executable line_guard v1 (`scratchpad/line_guard_v1`): the netplay crash with Donkey Kong (exe step, no fighter file)

The user: "There was a crash in this extended set with Cementoss and DK." The host crashed (session 29 frame 8566) in
the game's ray check, called from the stage line test for a new cement block's base check (`cm_start` ->
`cm_tilt_of(0, 1)`: a world-space LINE_TEST, every line). The block's LINE_TEST took a dead weapon's accessor from
acmd_ext's accessor cache (a stale entry under the same WorkModule address) whose GroundModule was the 0x10-byte
placeholder; the guest read other bytes there and went on, desynced from frame 8560 ('wp' / 'ground'). Fixed in the
executable only (`tools/line_guard_cave.py`, docs/native-notes.md "Stage line test"): stale entries are cleared when an
object is set up, and the line test only calls the ray check on a GroundModule that has one. No MSC change: a block's
first-frame LINE_TEST reads 0 (as it did whenever no stale entry was there), and `cm_start` already handles that.

## Kirby's copy (`Kirby_Cementoss_copy_v1`; fighters/kirby/specials.md "Added: Cementoss copy")

Kirby takes Cementoss's alpha (Pillar Split) as Mario's copy with the marker `0x48` (`tools/kirby_cem_copy_cave.py`).
His ball and pillar articles accept a Kirby owner now: `tools/cementoss_articles_msc.py` `cm_owner_ok` (owner kind
`0x48`, or kind 8 with the bit 8388608 in the owner's VAR_31, which Kirby's `cemk_frame` sets while he has the copy and
clears when he loses it, so `cm_owner_gone` removes his cement). All four article mscsb are rebuilt with it.

## Executable builds: Mewtwo's cave laid over (builder change, no new package)

The user: "Can you make it so Mewtwo's hud is along with their executables". From now on every executable
`tools/cementoss_cave.py` builds carries Mewtwo's cave (`tools/mewtwo_cave.py`: the Time Stacks HUD and the shadow ball
count, fighters/mewtwo/README.md). How it works:

- **The input.** The builder reads its input executable through `mewtwo_cave.without()`: the damage panel's update word
  reads as the update Mewtwo's header chains, the count as 8, his region as 0.
- **Its own words.** It builds its words against that, chaining the update it reads, as before.
- **The last step.** It ends with `mewtwo_cave.layer()`: his hook becomes the update word again, now chaining
  `cem_panel_hook`.
- **The args.** They carry his words and grow the text to 0x04C11000 (`textregion:0x2C11000 grow:0x04C11000`).
- **`--over`.** A previous build's args that carry his words have them set aside (`OverImage`).

Run it again, over its own output or after `mewtwo_cave.py`, in any order: the same file, with his hook in the chain
once. The addresses come from one table, `tools/exe_layout.py` `REGIONS`, which `CAVE` / `LIMIT` / `BSS` / `CAVE2` /
`LIMIT2` / `BSS2` / `GROW` now read. If this cave's regions grow, edit the table: Mewtwo's region moves past them, and
his builder clears his old place (docs/runtime-collision.md section 7).

- **Byte for byte.** `cementoss_cave.py --rpx cem15 --over cave15_args.txt` + `rpx_patch.py` = Mewtwo v1's
  `cross_f.rpx` (cem16 + his cave, sha1 bc9394ef). `--no-mewtwo` gives cem16's `cave16_args.txt` byte for byte.
- **Tests.**
  - `cementoss_cave_test.py cem15 BUILT --over cave15_args.txt`: 210 / 0. The 4 new checks: the panel chain (Mewtwo ->
    `cem_panel_hook` -> `gk_panel` -> the trait badge -> the game's), the hook being `cem_panel_hook`, the builder over
    its own output giving the same words, and Mewtwo's builder over it changing nothing.
  - The old pair, cem15 -> cem16 without his cave: 208 / 0 (the chain checks: no Mewtwo).
  - `mewtwo_chain_test.py`: the orders, re-runs and the moved region (fighters/mewtwo/README.md "Tests").

## v3.4.5 (`scratchpad/cementoss_v3_4_5.zip`, sha1 511e2d55, over v3.4.4): the wall run, down air's sourspot, acting out of the bounce, blocks made where they're thrown, Cement Wall's hitbox (executable cem18)

The user's v3.4.4 reports, in the order of the fixes below. The package carries:

- the executable **cem18**: cem17 + CEM_HITID reading each hit record's own id, with Mewtwo's HUD layer and the Greninja
  path still in it;
- his MSC and the four articles' MSC.

game.bin and the motion files are unchanged (v3.4.4's). There is no new script, motion slot or ACMD command, so
ModAnimNames is unchanged. Sm4shCommand: CEM_HITID's help says what cem18 changed and has a new example; Events.cfg is
regenerated and the alias comment updated. Both are in the package's `OPTIONAL_Sm4shCommand/`, with no Sm4shCommand exe
change.

### Wall run (`cementoss.c` `cem_wr_start`, `cem_wr_fits`, `cem_wr_lta`)

The user: "running up walls is still broken and doesn't work". His clip shows a dash into his own pillar on Pokemon
Stadium 2: he stops at its face and never goes up it.

**Bisect.** `tools/cementoss_wallrun_test.py`, with its line test now acting as the game's (below), run on each
version's own source:

| Version | Commit | Failed |
|---|---|---|
| v3.3.6 | 19d5b65 (its wall run is v3.4.1's line for line) | 4 (v3.4.2's room checks, which it predates) |
| v3.4.2 | 6f045d5 | 210 |
| v3.4.3 | 773a13c | 210 |
| v3.4.4 | (shipped) | 210 |
| v3.4.5 | | 0 of 226 |

It broke in v3.4.2, which added the room check `cem_wr_fits` (the wall run only where his body fits). Three causes,
all from that change:

1. **The surface point was read after the room check.** `cem_wr_start` read LINE_HIT_X / LINE_NX / LINE_NY after
   `cem_wr_fits`, whose own line tests had overwritten them. When those rays meet nothing (there is room), the game's
   Line_Test writes the last ray's end into HIT_X (19.4 back from the face) and 0 into NX / NY (the cave's `ltc_none`).
   So every start put his feet 19.4 back from the wall, unturned, with no surface. The run's first frame met nothing
   and dropped him (Fall, speed 0); holding on, he dashed back into the face and was put back again, over and over.
   The point and normal are now taken before the check. The test harnesses left a miss's variables alone, which hid
   this; `cementoss_wallrun_test.py` now writes a miss as the game does.
2. **The room check's lowest ray met the floor behind him.** On a floor that rises even a hair away from the wall
   (Pokemon Stadium 2's floor in the game's floats), that ray met the floor. A line whose normal faces along his run
   (within 60 degrees) is now treated as behind him, and the test goes on past it.
3. **The run's own probes were solid lines only.** v3.4.2 changed them to solid only (Line_Test mode 3). They are
   every line again (mode 1, `cem_wr_lta`), as through v3.4.1, the last version the user ran up walls with. A
   drop-through platform met first is a floor, so there is no run, as then.

**New test group 8 (144 checks).** On Pokemon Stadium 2's own lvd, and on floors rising 0.002 and 0.5 over 100 away
from a pillar, he starts from a dash, run, dash turn and run turn, 0, 3 or 6 from the face, facing either way, entered
through `func_641` and through `cem_wr_frame`. The wall run must start and his feet must rise more than 1 every frame
for 30 frames. All pass on v3.4.5; all fail on v3.4.4 (2 frames on it, feet 0 -> 0).

### Down air's sourspot (executable cem18: `tools/cementoss_cave.c` `cem_hit_ids`)

The user: "the down air bounce happens even when hitting the sourspot".

**Cause.** CEM_HITID (cem11 - cem17) read the attack's hit-log entry n as hitbox id n. The game keeps one log per hitbox
**Part**, not per id, and all of down air's hitboxes are Part 0. So every down air hit read 1 (id 0), the sourspot
alone (ids 4 / 5, expected 16 / 32 / 48) was never a multiple of 16, and it bounced.

**Fix.** Each log record (a node) keeps the id of the hitbox that made it at +0x27, with its type at +0x23 (1 =
hurtbox). cem18 sums 2^(id & 15) over every Part's records of type 1 (at most 32 Parts). Remaking ids after
Remove_All clears that Part's log, so the chop reads its own ids. `cementoss.c` is unchanged here: the bounce rule
(v3.4.4) is already "any hurtbox hit bounces except the sourspot alone".

**Byte diff, cem18 against cem17 (both over cem15).** 3618 of 8558 words differ. `cem_hit_ids` grew by 12 bytes, so
everything after it moved:

- Region 1: 3605 words.
- Region 2: 7 words.
- The four hook branches 0x02C0F2E4, 0x02D47B28, 0x02FF4F18 and 0x02FF5118, plus 0x04B97920, each re-pointed 12 on.
- Mewtwo's header word 0x04C10008, the `cem_panel_hook` it chains, also 12 on.

`cem_apply`, the chain (Mewtwo -> `cem_panel_hook` -> `gk_panel` -> the trait badge -> the game's) and the Greninja
path are unchanged. Mewtwo and Greninja are kept.

### Acting out of the bounce (`cementoss.c` `func_63`, `func_495`, `cem_bounce_dair`)

The user: "down air's bounce doesn't allow Cementoss to act out of it except with a double jump. Please allow him to
use anything aside from down air out of the bounce".

v3.0 - v3.4.4 turned the aerial, special and footstool transition groups (0x1F00000A / E / F) off for the bounce.
Now nothing is turned off. The aerial transition (`func_63`) leaves out only an aerial whose stick (or C-stick) is
down (`ControlModule(0x10) == 5`), and only while he is in the bounce's own JumpAerial (`cem_v30` bit 4, status 0xC).
A double jump out of it (a new JumpAerial) clears bit 4, and so does any other status or its end into Fall. The double
jump is still not used up by the bounce.

### Blocks made where they're thrown (`tools/cementoss_articles_msc.py` COMMON `cm_place_full`)

The user: "the Cement block fix didn't seem to work for them teleporting vertically", "if there isn't room for a block,
it should still be made but not warp", "it's ok if it 'traps fighters' as long as they get pushed out of it".

**Cause.** v3.4.4 still moved a block in two cases:

- Its base's middle was inside another block's full size: CEM_PLACE moved it onto that block's top, along the ball's
  own way. That way can slant, so the move could also go sideways.
- Only its body overlapped another block: it was slid along its surface as far as it took. Under a slab bridging off a
  pillar (the clip's layout), both ways were blocked for a long way, so it went across, or wasn't made at all.

**Now a block is always made where its ball met the surface:**

- **Stacking, only on what the ball hit.** The ball's CEM_SWEEP contact was a block's face (new request flag 512:
  `cm_rblk` / `cm_blk`, request = `type + 2 + 256 * (surf + 16 * way + 512 * blk)`), and its base's middle is inside
  that block's full size (a block still growing: v3.3.4's stacking). CEM_PLACE is asked with the way straight into
  that face (`cm_place_back`), and its answer is taken only if the move is straight out along its growth, 0.5 across
  at most (`cm_place_straight`).
- **A pillar with a block straight ahead** (`cm_place_trim`): its length is limited to that block's near face, and is
  4 at the least, overlapping the block when there's less room (v3.4.4 didn't trim it then).
- **Otherwise, as asked.** It overlaps the other block if it does, with no slide and no refusal: its full size is
  registered as it is (CEM_FINAL).

The cave's safety pass (unchanged) pushes fighters out. A fighter whose feet are over a footprint goes onto its top;
one in a growing side or hanging under a body goes out of the nearer side + 4. The six new `cementoss_cave_test.py`
push-out cases pass within 1 - 4 frames.

**The rising top's corner (a choice).** A ball meeting the corner of a pillar's rising top, with its centre just past
the pillar's side, has its base's middle outside the pillar's full size. It is made there, at the rising top's
height, overlapping the pillar's side (v3.4.4 moved it across). I left the probe at the base's middle, because widening
it would also catch a slab flush on the face the ball met (the clip's bridge) and move the block out past it. v3.3.4's
check for that case (steeply down at frame 1) was changed to this rule.

### Cement Wall's hitbox (`cemwall`)

The user: "Cement Wall's hitbox is gone" (v3.4.2's worked).

The wall section's MSC hitbox code and values are identical from v3.4.2 to v3.4.4: 16.67 %, angle 40, KBG 76, BKB 34,
radius 8.073, from its base up. Every change in between is the shared placement path. A section is way 0, the same
path the balls take, and the cave is unchanged for walls. In v3.4.2 and v3.4.4 alike, a section overlapping a block
was lifted onto that block's top (its hitbox 47 higher) or refused (no hitbox at all). v3.4.4's slide left pillars
flush beside each other, so those overlaps were more common. Sections are now made where they stand.

New checks (`v345_place_tests`) take a section's hitbox values on every rising frame in five places: beside a pillar,
over one, on a stack, after a ball's pillar, and on the open floor.

- v3.4.5: all five pass.
- v3.4.4: beside, over and after a ball's pillar fail; on a stack and the open floor pass.
- v3.4.2 (an earlier run of the same cases on its build): beside, over and after a ball's pillar fail as on v3.4.4,
  and on a stack passes.

Not confirmed as the user's case (see below).

### Build

```
python3 tools/cementoss_articles_msc.py                        # fighters/cementoss/weapons/*.c
python3 tools/cementoss_articles_msc.py --compile OUT          # OUT/script/msc/<article>/<article>.mscsb
python3 tools/cementoss_build.py msc OUT                       # OUT/script/msc/cementoss.mscsb
python3 tools/cementoss_cave.py --rpx exe_v46z_gkb21_cem15.rpx --over cave15_args.txt --out a18.txt
python3 tools/rpx_patch.py exe_v46z_gkb21_cem15.rpx exe_v46z_gkb21_cem18.rpx $(cat a18.txt)
```

The package's files (sha1):

| File | sha1 |
|---|---|
| `cross_f.rpx` (cem18) | 6c41babe |
| `cementoss.mscsb` | b17afbed |
| `cemball.mscsb` | ca58740f |
| `cempillar.mscsb` | 2e981e2f |
| `cemslab.mscsb` | 4f24c04a |
| `cemwall.mscsb` | 9f0c95ee |

### Tests

All are on v3.4.4's inputs (the jab params, his model.vbn, the stage root). The v3.4.4 runs use v3.4.4's shipped
mscsb with `CEM_EXE=cem17`.

- **`tools/cementoss_msc_test.py`, full run:** v3.4.5 997 ok, 0 failures; v3.4.4 936 ok, 61 failures.
  v3.4.4's failures:
  - 18 down air as played (a sourspot hit after link hits, or alone, bounced);
  - 10 bounce act-out;
  - 32 block placement (v3.4.4's checks updated to made-in-place, and the new ones);
  - v3.3.5's beta floor probe (the harness artifact v3.4.3's README notes).

  The v3.4.4 run predates the v3.3.4 corner-case change above, which it also fails.
- **New checks in `cementoss_msc_test.py`:**
  - `v345_dair_tests` (down air as played, CEM_HITID read as cem18 does or as cem11 - cem17 did, by `CEM_EXE`). No
    bounce: link hit at 10 / 11 / 12 then the sourspot, or the sourspot alone (id 4, id 5, both). A bounce when its
    hitstop ends: link hit then the sweetspot, or the sweetspot alone (ids 0 - 3). A bounce at 17: link hit only, the
    chop missed.
  - `bounce_tests`: the bounce's JumpAerial with nothing turned off, its jump count kept. In it: neutral / forward /
    back / up air, every special, air dodge, double jump, footstool and ledge grab come out, and down air doesn't.
    Down air comes out after the bounce (in Fall), after a double jump out of it, and from a plain JumpAerial.
  - `v345_place_tests`:
    - the clip's layout: balls at the floor under the bridge and beside P, and balls thrown at P's side under the
      bridge;
    - two pillars 18 apart (pillar and slab: made, overlapping both);
    - steep balls at a pillar's top corner (-70 / -110 / -80 degrees);
    - stacking kept (10 and 140 frames grown);
    - the five wall-section cases.
  - `v344_place_tests` updated (on the floor where the ball met it, overlapping as it is).
- **`tools/cementoss_wallrun_test.py`:** 226 ok / 0 failed (v3.4.4: 210 failed; bisect above).
- **`tools/cementoss_cave_test.py`** (cem15 -> cem18 `--over cave15_args.txt`): 230 / 0. New:
  - `hitid_checks`, per-Part logs: id 4 -> 16, ids 4 + 5 -> 48, id 1 -> 2, a shield record ignored, Parts 0 / 3 / 20 ->
    549, only a shield -> 0.
  - `pushout_checks`, 6 cases.

  cem17 with v3.4.4's cave sources: 5 failures (the hitid cases: 1, 1, 1, 1, 9).
- **`tools/cementoss_kinetic_test.py`:** 68 / 0.
- **`tools/mewtwo_chain_test.py`:** 23 / 0.
- **`tools/mewtwo_cave_test.py`** (cem18): 27 / 0.
- **`tools/trait_badge_test.py`** (cem18): the same one failure as on cem16 + Mewtwo and cem17. Its vtable check
  expects the badge first, and Mewtwo's hook is first.
- **`msc_stack_check.py`:** 0 problems: 0 of 2606 scripts (his), 0 of 144 / 147 / 165 / 141 (the articles); globals 128 / 128,
  75, 64, 76, 65.
- **Sm4shCommand (NvX):** 309 ok. CEM_HITID's new example and every Float_Var_Compare / SET_FLOAT example compile and
  round-trip. Its one failure is effect.bin's 5 else-if chains, which is the body used, not the help.
- **Byte for byte:** the articles' and his MSC rebuilt from the sources, and cem18 from cem15, all equal the
  package's files.

### Not confirmed

- **Cement Wall's hitbox:** the cause above is my reading, not seen in game. Another candidate: v3.4.4's air side
  special dive body hit (4 %, BKB 96, 60 degrees) launches opponents out of a wall's reach before it rises.
- **Bounce act-out:** whether the game keeps the aerial / special / footstool groups on by default for a JumpAerial
  entered from his MSC (the model enables them; nothing is turned off now).
- **cem18's record layout:** the id at +0x27 and the type at +0x23 are read from the executable's code, not seen live.
- **The ball's block-face test:** CEM_SWEEP's contact is taken as a block's face when it is within 0.02 of a step of the
  line test's.
- **Sideways pillars:** `cp_lift` can raise one out of the floor by up to half its width.
- **The wall run:** checked on the game's kinetic code and line test and on PS2's lvd, not in Cemu.

## v3.4.4 (`scratchpad/cementoss_v3_4_4.zip`, sha1 cc67601e, over v3.4.3): down air's bounce, the jab hold, block placement, the up special's stairs, the stairs carry, the air side special's body hit (executable cem17)

The user's v3.4.3 reports, in order of the fixes below. The package carries the executable **cem17** (cem16 + the
stairs carry; Mewtwo's HUD layer and the Greninja path still in it), his MSC, the four articles' MSC and his game.bin.
No new script, motion slot or ACMD command: ModAnimNames and Sm4shCommand are unchanged.

### Down air: it bounces whenever it hits (`cementoss.c` `cem_dair_frame`)

The user: "whenever his down air hits an opponent, he bounces. The one exception is when the chop's sourspot (ids 4/5)
is what hit". v3.4.2 - v3.4.3 cleared the attack's "hit since" bits (AttackModule 0x2724) every frame before the chop
(frame 14) without reading them, so a down air whose link hits (frames 10 - 12) hit and whose chop missed never
bounced. Now (state in `cem_v30`'s count, no new global):

- **Link hits (frames 0 - 13):** 0x2727 kind 2 (a hurtbox, not a shield) is read before the clear; a hit is remembered
  (`cem_dair_linked()`, 2).
- **The chop hits a hurtbox:** as v3.4.2: bounce when its hitstop ends, unless the ids that hit (cem11's CEM_HITID) are
  the sourspot's alone (a multiple of 16, not 0). CEM_HITID 0 (no id read) still bounces.
- **Link hits, chop missed:** the bounce at the chop window's end, its frame 17 (`cem_dair_late()`: the chop is out on
  frames 14 - 15, its hit read by 16), so it never cuts the chop off.
- **Link hits, then the sourspot alone:** no bounce. Read as "the chop's sourspot is what hit" = the chop's own hit
  decides once it hits; the link hits only count when the chop missed.
- Shields never count (kind 2 only). Once a down air (count 63 after the bounce). v3.4.2's stale-bit fix kept (the clear
  each frame before the chop).

### Jab / forward tilt: only a landed hit holds (`cem_jab_hold`)

The user: "his forward tilt/jab forces opponents to stay in place even if the hit doesn't connect" (his forward tilt is
jab 1). Two causes:

1. The hold read target 2 (0x0F000050 -: "the last fighter hit"), which, when the attack has no hit record, falls back
   to any fighter whose last attacker is him (the KO credit, never cleared). A jab that hit nobody pulled in and held
   an opponent he had hit earlier with anything (a ball, a pillar, forward air) still tumbling in front of him.
2. The band (up to 18 ahead) was v3.4.1's jab sphere; v3.4.2's hitboxes reach less, so a victim held at its far edge
   sat out of jab 2's reach.

Now the held fighter is target 12 (ATKHIT_*: 0x0F0002C8 hitstun, 2D2 status, 2CD / 2CE offsets: the current attack's
own record, no fallback), only once this jab chain has landed a hit (`cem_jab_bits` 8, set by 0x2727 kind 2; let go
when a jab's hitboxes end without one: `cem_jab_live_end()` 19 / 15 / 16); the band 4 - 12 up, 6 - 13 ahead. The
hitboxes are v3.4.2's.

### Blocks thrown beside / under another (`tools/cementoss_articles_msc.py` COMMON `cm_place_full`)

The user: "blocks that are thrown under each other teleport to the top rather than growing where it's thrown"
(neutral special thrown straight at the floor under him; "the same bug applies to down special too"). The cause:
the cave's CEM_PLACE moves an overlapping block out "through the face its ball came from", taking the other block's
face whose line is nearest back along the ball's way, whether or not that way crosses the block. A ball thrown
straight down beside a pillar: back along its way is straight up, the only face met is the pillar's top, so the new
pillar was put on that top. What decides now (MSC, shared by pillar, slab and wall section; the cave unchanged):

- **The base's middle inside another block's full size** (`cm_place_in`: a 0.5 x 1 probe at the base's middle asked of
  CEM_PLACE with no way): the ball met that block (stacking on a growing pillar, v3.3.4's on purpose): CEM_PLACE as
  before, onto its full top.
- **Outside every other block's full size:** the ball met the floor / wall / ceiling, only the new body overlaps: it
  stays on that surface and is slid along it (`cm_place_slide`: both ways along the surface's tangent asked, the
  smaller move taken), flush with the other block's side. No room either way: not made.
- **A pillar with a block straight over it** (`cm_place_trim`: a 0.5 column along its growth): it grows from where its
  ball met the floor, up to that block's near face (at least 4 long; `cm_cap` keeps it there).

### Up special: the stairs follow him, every input walks him (`cementoss.c` `cem_u_loop`, cemslab `st_run` / `st_face`)

The user: "This is what happens when holding up + forward. They should both cause Cementoss to walk up the stairs",
"Holding no direction is also supposed to make Cementoss walk up the stairs", "The stairs also don't move with Cementoss
unless odd inputs are used", "When holding down, the stairs are supposed to start spawning downward", "Holding
special+up then down immediately causes the downward stairs to spawn right below the current stairs which forces
Cementoss to fall in place", "Holding up then pressing backwards seems to move the stairs down but not keep Cementoss in
the walking animation or make the stairs start spawning downwards".

- **Causes.** (1) The stairs were built at his walk speed from where he was put on them, so their head stayed ~1.5
  ahead of his feet the whole ride: he walked at their edge, and with the stick forward the native ground step walks a
  ground status off a line's end. (2) Neutral was v3.4.2's stand (direction 3). (3) A down flight that met the floor
  close under him kept cm_free's least length 4 (a pillar's) and went into the floor: he walked down into it and stood,
  walking in place until let go. (4) On a turn the old flight stopped at once with its part ahead of him left: the new
  flight's top sat inside it (he was held on the old one's steps), and new stairs that were never made (the article
  cap, his code withdrawn) left him on stopped stairs.
- **Inputs (choices):** up, forward, up + forward and neutral walk up; down, back and back + down walk down (a new
  descending flight from the head under his feet when on rising stairs). Diagonals keep v3.3.3's rule (the horizontal
  part decides: forward-down = up, back-up = down). Up on descending stairs makes a new rising flight from his feet.
- **The head kept ahead:** while building, a flight's head is at least `st_lead()` (8) along past his feet (his x from
  his slot), reached at `st_catch_up()` (3.3, three times his walk) a frame at most: built out, never popped out.
- **The turn:** the old flight's part ahead of his feet is taken back at once (`cm_len` trimmed to his feet + 0.5) and
  held (no belt, no building) while his new flight is made; it stops for good once his VAR_27 has carried the new
  generation 9 frames, so a withdrawn ask leaves him walking the old one. The new flight starts at the head, under his
  feet, the old one's foot and slope unchanged.
- **The floor:** a descending flight that meets a floor ends ON it (its length to the floor point, at least 0.5; no
  least 4).
- **The end:** walking with his feet still 12 frames (the top of a finished flight, the floor at a descending one's
  foot): the ride is over (his wait), not walking in place until let go.
- New state bits in `cem_u` (2097152 refused, 4194304 the still counter); his last feet height in `cem_aim` (unused in
  this move). His 128 globals stay 128.

### Stairs carry (executable cem17: `tools/cementoss_cave.c` `cem_ground`)

The coordinator's list: opponents on the ground (and in the air, feet inside a step) are lifted onto the stairs as they
pass, never anyone whose feet are over the line. cem16's ramp hand-over put a grounded fighter on a ramp only from 3
under its line; a step is 8.5 deep, so a fighter deeper in it stayed inside the stairs. cem17:

- **Grounded:** the ramp hand-over's lower limit is 8.5 (`RAMP_DEPTH`; boxes keep -3).
- **Airborne:** a fighter in the air (situation 2) whose feet are strictly inside a step (from 0.02 to 8.5 under the
  line, within its ends less 0.5) is put on its tread (0.05 over the line) and lands there. Feet over the line are
  never moved. Descending flights the same.
- **Byte diff, cem17 against cem16 (both over cem15): 436 words.** Region 1 0x04BFBF74 - 0x04BFC634 (`cem_ground` at
  0x04BFBF70 grown by 0x180; `cem_panel_hook` and the hook stubs after it moved); 5 hook branches re-pointed
  (0x02C0F2E4, 0x02D47B28, 0x02FF4F18, 0x02FF5118, 0x04B97920); region 2 0x04C03014 (-3.0 -> -8.5); Mewtwo's header
  0x04C10008 (04BFC3F4 -> 04BFC574: the moved `cem_panel_hook` it chains). `cem_apply` unchanged. The chain (Mewtwo ->
  `cem_panel_hook` -> `gk_panel` -> the trait badge -> the game's) and the Greninja path unchanged; region 1 still has
  2508 bytes free (`tools/exe_layout.py` REGIONS unchanged).

### Air side special: a body hit in the fall loop (`tools/cementoss_v344.py`)

The user: "add a body hit to Cementoss' air side special during the fall loop. The hitbox should be extremely weak with
good base knockback and no growth. It should also be smaller than his hurtbox inside of his core and on his arms. The
move should send up and away from him and send opponents into tumble without hitting them too hard. It should do 4%".

- The fall loop is beta's dive (`cem_b_loop` phase 11: motion 0x21E SpecialAirSDive, restarted every 15 frames). Its
  game script (empty before) makes six hitboxes at frame 0 (out from its first frame, again at each restart); the
  landing (SpecialAirSLand) and air ending (SpecialAirSEnd) scripts start with Remove_All_Hitboxes; the flip has none.
- 4 %, angle 60 (up and away), KBG 0, WKB 0, BKB 96: fixed knockback, 96 for every weight and percent, 81.6 on a
  crouching victim (x 0.85): over tumble's 80 for everyone. Hitlag x 0.5, shield damage +0, small punch SFX, normal.
- Spheres on his hurtboxes' axes (vl group 5), each radius under its capsule's: WaistN x 2 (2.0 in 2.408), each upper
  arm (0.85 in 1.074) and forearm (1.05 in 1.295). The cement mark (x 2) set with them, cleared at the removal.

### Wall run: not reproduced as a v3.4.3 change (no code change)

The user: "Running up walls is bugged now and forces Cementoss down immediately rather than running up the wall". The
coordinator's first suspect was v3.4.3's `cem_drop_launch()` (KineticModule(7, 4)) in `cem_set_speed`, which
`cem_wr_main` calls. On the game's own kinetic code (`tools/cementoss_kinetic_test.py`, new `wall_run`: his MSC up a
wall at x 30, main then loop each frame, the kinetic update after) v3.4.2, v3.4.3 and v3.4.4 run the same: 60 frames
on the wall, every energy's sum 0 (his MSC places him), gravity off, energy 4 empty, his feet up 1.74 - 1.8 a frame,
after no launch and after a (3, 2) one. v3.4.3's drop clears energy 4's speed, which the run doesn't use. The wall
run's only other change since v3.4.1 is v3.4.2's (its line test solid lines only; the room check `cem_wr_fits`, which
drops him off, pushed from the surface, when his body doesn't fit). `tools/cementoss_wallrun_test.py` (Battlefield,
Yoshi's Island pipe, cement pillars) passes on v3.4.3 and v3.4.4. (An earlier reading of this work, that gravity stays
on through the run, came from a harness with no wall: the run had already ended there.) Needed to go further: the
stage and the wall (stage wall, pillar, wall section, a sloped one), or a clip.

### Build

```
python3 tools/cementoss_articles_msc.py                        # fighters/cementoss/weapons/*.c
python3 tools/cementoss_articles_msc.py --compile OUT          # OUT/script/msc/<article>/<article>.mscsb
python3 tools/cementoss_build.py msc OUT                       # OUT/script/msc/cementoss.mscsb
python3 -I tools/cementoss_v344.py scripts V342_GAME OUT/script/animcmd/body/game.bin
python3 -I tools/cementoss_v344.py check OUT/script/animcmd/body/game.bin VL
python3 tools/cementoss_cave.py --rpx exe_v46z_gkb21_cem15.rpx --over cave15_args.txt --out a17.txt
python3 tools/rpx_patch.py exe_v46z_gkb21_cem15.rpx exe_v46z_gkb21_cem17.rpx $(cat a17.txt)
```

V342_GAME: v3.4.2's `script/animcmd/body/game.bin` (the last package that changed it). The executable is the same
file over v3.4.3's shipped one (cem16 + Mewtwo, sha1 bc9394ef) with `--rpx cross_f.rpx --over a16.txt`.

### Tests

All on the v3.4.3 package's inputs (v3.4.2's install with v3.4.3's mscsb; the jab params 33.4 / 28.0, his model.vbn,
the stage root): no optional input missing, so no failures of that kind.

- **`tools/cementoss_msc_test.py`, full run: v3.4.4 914 ok, 0 failures; v3.4.3's build (`CEM_SRC` / `CEM_WEAPONS_SRC`:
  its sources' names, `CEM_EXE=cem16`) 805 ok, 109 failures.** v3.4.3's failures: 41 up special as played, 33 older up
  special / stairs checks updated to v3.4.4's design (neutral walks up, a turn back up makes rising stairs, the lead), 17
  block placement, 11 jab hold, 6 down air, and v3.3.5's beta floor probe (a harness artifact: that check takes its
  names from the repo's source, as v3.4.3's README notes).
- New checks:
  - `v30_tests`: link hit with the chop missing at 10 / 11 / 12 (with and without link hitstop): bounces at its frame 17,
    once; link hits on a shield, the chop on a shield, nothing: no bounce; each sweetspot id alone; each sourspot id
    alone (no bounce); sweet + sour together; CEM_HITID 0.
  - `jab_hold_tests`: the v3.3.6 cases on the attack's record with the band 6 - 13; a jab that hit nobody moves no one,
    neither its record nor target 2 (an earlier victim); a hit on the first frame holds to the jab's end; jab 1 landed,
    jab 2 missed: held through jab 2's hitboxes, let go at its frame 15.
  - `v344_place_tests` (the articles' MSC with the cave's CEM_PLACE modelled): balls straight down 8 / 14 left and right
    of a grown and a growing pillar grow on the floor, flush; the slab the same; a ball onto a block stacks; a pillar
    under a hanging block is trimmed to it.
  - `u344_tests` (`UpSim`: his MSC, every stairs article's MSC, a floor, the ramps with their belts, the cave's hand-over
    with cem17's 8.5 (`CEM_EXE=cem16`: 3)): up / forward / up + forward / neutral, ground and air: on the stairs every
    frame, Y only rising, the head at least 4 ahead (8.7 seen; v3.4.3: 1.8), his walk motion; down / back / back + down
    at his first walk frame, after 1 / 2 / 3 steps and mid-flight, ground and air: new stairs from the head under his
    feet (within 1.6 / 1.0), the old foot kept, walking down (Y falling, X forward), never over a step, in the air or
    inside the old stairs, his walk, the move over on the floor; up, down, up again. v3.4.4 47 / 0, v3.4.3 6 / 41.
  - `stairs_tests` updated for the lead (`built()`: 8 ahead at 3.3 a frame), the turn (taken back to his feet + 0.5,
    held, stopped after 9 frames).
  - `run_u` feeds his feet a rising height while he rides (`feet_y`: the still-ride end needs moving feet).
- **`tools/cementoss_cave_test.py`** (cem15 -> cem17 `--over cave15_args.txt`): 220 / 0. New `ramp_carry_checks`:
  grounded fighters 2 / 5 / 8 ahead put on the line as the head passes and kept on it, 11 ahead left; airborne ones with
  feet inside a step (5 / 2.0, 8 / 0.5, 5 / 4.1 under) put on the tread and landed; ones over the line never moved;
  one just past the head left. On cem16: 4 failures (the 2 deeper grounded and the 2 deeper airborne cases).
- **`tools/mewtwo_chain_test.py`** 29 / 0, **`tools/mewtwo_cave_test.py`** (cem17) 27 / 0, **`tools/trait_badge_test.py`**:
  the same one failure on cem16 + Mewtwo and on cem17 (its vtable check expects the badge first; Mewtwo's hook is first
  since his layer).
- **`tools/cementoss_kinetic_test.py`** (the shipped executable): v3.4.4 68 / 0, v3.4.3 68 / 0 (the wall run checks pass on
  both: not reproduced). **`tools/cementoss_wallrun_test.py`** 82 ok / 0 failed.
- **`tools/cementoss_v344.py check`** 0 failures (frame 0, the removals, the values, every sphere inside its hurtbox,
  knockback 96 / 81.6 for weights 62 - 135 at 0 / 150 / 999 %).
- **`tools/msc_stack_check.py`**: 0 of 2604 scripts (his), 0 of 144 / 147 / 165 / 141 (the articles) with stack problems; globals
  128 / 128, 73, 63, 75, 64.
- **Byte for byte:** the MSC and articles rebuilt from the sources, game.bin from v3.4.2's, and cem17 from cem15 all
  equal the packaged files.

### Not confirmed in game

- Down air: the link-only bounce's frame (17) against the chop's last hit read in game.
- Up special: the native ground step walking him off a line's end with the stick forward (the cause read, not run);
  the head lead of 8 and the 12-frame still end; the turn's hand-over to the new flight on cem17's ramp test.
- The stairs carry: an airborne fighter put on the tread lands as the harness models it.
- Air side special: whether the hit log survives the dive's 15-frame script restarts (an opponent hit once by a dive,
  or again at a restart).
- The wall run report: not reproduced.

## v3.4.3 (`scratchpad/cementoss_v3_4_3.zip`, sha1 75984362, over v3.4.2): speeds after a hit, the air tech once per airtime

The user's v3.4.2 report: "Cementoss' air tech doesn't move him", "Most speed types out of hitstun don't work", and
"make Cementoss' tech once per airtime, reset on landing or grabbing ledge". The package is his MSC only
(`cementoss.mscsb`). No executable change (cem16 stays), and no article, script, motion, effect or vl change. No new
script, motion slot or ACMD command, so ModAnimNames and Sm4shCommand are unchanged.

### Cause (the game's code: vanilla `cross_f.rpx` v288, run in unicorn by `tools/cementoss_kinetic_test.py`)

A launch's speed is kinetic **energy 4's**, the damage energy. It is a stop-class energy (vtable `0x1012C4D0`, at
module `+0x430`). The damage statuses' kinetic types reset it from the DamageModule's launch speed: 0x22 DamageFlyHi /
Lw (`0x02E7C2A0`, type 2), 0x20 Damage (`0x02E7BF2C`, type 1, flattened), 0x25 (`0x02E7C748`, reflected).

- **Every kinetic type change turns it back on without clearing it.** The set-type (`0x02C4FA00` -> setter vt `+0x4C`
  `0x02C5414C`) runs the common step `0x02E7F8D4`. That step disables every energy (vt `+0x9C`, except for type 0x32),
  then **always enables 4 and 6**. Then the per-type switch (`0x02E7A4DC`) runs. Types 0 / 6 / 0x32 / 0x5A etc. never
  touch 4's speed, and the energies left off are cleared (`0x02C540E4`), but 4 is on.
- **Nothing of his reached it.** `cem_set_speed` (op 0xE on 3 / 2 / 1) and op 0x11 on energies 1 - 3 reset other
  energies. Ops 0xB / 0xC (v2.2 - v2.4) only switched it on or off until the next type change.
- **It fades slowly after hitstun.** The stop-class update `0x02E84348`, damage types 1 - 3, cuts it by
  fighter_param_common 0x2000122 (`launch_speed_decay_per_frame`, 0.051) a frame, whatever status he is in.

On the game's code, 20 frames after a (3, 2) launch and a new status (kinetic 0), energy 4 still holds (2.16, 1.48).
`cem_set_speed(0, 0)` then left him moving at (2.16, 1.48), and `cem_set_speed(1.5, 0.5)` at (3.66, 1.98). Every
speed he set after a hit had the leftover added: the forward air's homing and hold, gamma's push and stall, beta's
air flip / dive, the wall run, the stairs, the jab's step and the slab ride / lift.

The game's own statuses that set their own speed drop the launch with its clear-speed, **op 0x7 on energy 4**
(the energy's vt `+0x24`; MSC handler `0x02C510C4`, case `0x02C516F4`). They are Mario's tech (`func_811`), the jump
out of tumble (`func_861`: statuses 0xC / 0xD / 0x154) and the landing (`func_385`). Op 7 asserts unless the object
id's category is 0, a fighter (`0x02C5174C`). Fighters pass; articles must never use it.

**The air tech.** On the same code, v3.4.2's tech does move him in every direction: it already cleared energy 4 at
its start (v2.5) and on its first 8 frames. Its one exposure was a launch coming back on energy 4 after frame 8. The
v3.4.2 shape, all 8 directions after four launches (`tools/cementoss_kinetic_test.py`):

- across, a 15 - 21 unit shift past the neutral tech's path;
- up, 17 - 21;
- straight down, 9.9 after a (3, 2) launch: his fall speed caps it, gravity only slows a faster fall to it, while
  the neutral path speeds up;
- after a big launch the x0.3 of his speed that the user's design keeps can carry him the launch's way more than the
  shift moves him back (a (5, 5) launch, stick left: 11 units right). That is the design, unchanged.

**Not explained by the code run here:** the in-game report. The run does not model:

- energies 5 - 7 (their update needs modules faked here);
- the post-update speed caps `0x0275FF54`;
- the object's movement from the sum (vt `+0x284`).

Mario's own setter overrides vt `+0x1C` for kinetic types > 0x63 only (`0x02F65678`), so the types used here are the
common set-up's.

### Fix (MSC only: `fighters/cementoss/cementoss.c`)

- **`cem_drop_launch()`** = `KineticModule(0x7, 0x4)`.
  - `cem_set_speed` calls it first, which covers all of its callers: the wall run (`cem_wr_frame` / `cem_wr_main` /
    `cem_wr_off`), the forward air (`cem_fair_aim` / `cem_fair_update`), gamma (`cem_g_loop`), the tech
    (`cem_tech_main` / `cem_tech_loop`) and up special (`cem_u_spawn_first`, `cem_u_main`, `cem_u_attach`).
  - Every direct speed write (op 0x11 / 0xE on energies 1 - 3) calls it too: `cem_jab_move`, `cem_ride_land`,
    `cem_lift`, `cem_fair_stay` (hover and ground brake), `cem_fair_hold_front` (both), `cem_fair_aim`,
    `cem_fair_update`, `cem_g_loop` (ground push), `cem_g_stall`, `cem_b_loop` (flip, dive), `cem_u_main`,
    `cem_u_ride_speed`, `cem_u_finish`.
  - `cem_situation` (his specials' set-up, and their landing) calls it as well.
  - Left alone:
    - `rolloff_*`: the universal roll-off, kept as Hero's reference version;
    - Mario's own statuses: an aerial or a fall with no speed of its own still drifts with the launch, as in Smash;
    - ops 0xB / 0xC (an energy on / off, no speed): `cem_wr_*`, `cem_u_*`;
    - the articles' MSC: `cm_still`'s op 0x11 / 0xF on energy 0. They are weapons, with no launch, and op 7 would
      assert.
- **The tech** drops the launch on every frame of the tech (`cem_tech_loop`), not just its first 8. The main still
  clears 4 and 5 and keeps the user's x0.3 of his speed (taken before the clear) and MHUR's push.
- **Once per airtime** (the user). `cem_tech_reset` (the per-frame hook) gives the tech back only through
  `cem_tech_back()`: situation not air (`StatusModule(1) != 2`), or a ledge status 0x72 CliffCatchMove - 0x7A
  CliffJumpQuick2 (the cave's `CLIFF_KINDS` range). The damage-status reset (0x45 - 0x4B) of v2 - v3.4.2 is gone, and
  `cem_tech_try` is the only other writer (sets it). What this gives:
  - landing, a ground tech and a hit taken standing: grounded, so it is back;
  - a ledge grab, situation 1 or a ledge status while still in the air: back;
  - a hit in the air, any of 0x45 - 0x4B: not back;
  - a meteor bounce that stays in the air (DamageFlyReflect 0x4B): not back;
  - a meteor that puts him on the floor (situation ground for a frame): back.

### Tests

- **`tools/cementoss_kinetic_test.py RPX MSCSB [--src C]`** (new): the game's KineticModule from the RPX, his MSC
  bridged.
  - The cause: energy 4 on with the leftover after a new status.
  - `cem_set_speed` after 3 launches x 3 kinetic types (0, 0x5A, 0x32) x 3 speeds: exactly the speed asked, and
    energy 4 stays empty.
  - `cem_g_stall` after a downward launch, and `cem_situation`.
  - A source check: every `cem_*` function with op 0x11 / 0xE on energies 1 - 3 calls `cem_drop_launch()`.
  - The air tech in 8 directions after 4 launches. Energy 4 must be empty on every frame, he must be at least 9.4
    along the stick past the neutral tech's path at frame 9, and still 5 past it at the end.
  - A launch put back on energy 4 at tech frame 5 / 12 / 20 is dropped.
  - Not modelled: energies 5 - 7 (it updates energies 0 - 4), the post-update speed caps, the fighter object's
    movement.
  - Results: v3.4.2's mscsb (`--src` its source) **32 failures**. They are the 27 set-speed cases, the stall,
    `cem_situation`, the source check, and the launch put back at tech frames 12 / 20. Its 32 tech direction checks, and
    the frame-5 case, pass. v3.4.3: **0 failures** (66 ok).
- **`tools/cementoss_msc_test.py`**: new v3.4.3 tech checks:
  - tech, then hit again in the air (0x47): no second tech;
  - each damage status 0x45 - 0x4B in the air: not back;
  - landing (0x16, ground): back;
  - ledge (0x73, situation 1): back;
  - CliffCatchMove 0x72 still in the air: back;
  - a hit taken standing, then launched: back;
  - a meteor bounce in the air (0x48 -> 0x4B): not back;
  - a meteor onto the floor: back.

  Results: v3.4.2's mscsb **10 failures** (the 8 "not back after a hit" / bounce cases and the in-air ledge status),
  v3.4.3 **0 failures** (820 ok, the full run: jab params 33.4 / 28.0, his model.vbn, the stage root). One more check
  fails on v3.4.2's mscsb in that run: v3.3.5's beta floor probe. It comes from the harness, whose line 1780 takes
  function names from the repo's source rather than `SRC`.
- `tools/cementoss_wallrun_test.py` 0 failed. `tools/msc_stack_check.py` 0 of 2601 scripts, globals 128 / 128.

### Build

    python3 tools/cementoss_build.py msc OUT          (OUT/script/msc/cementoss.mscsb: the package's only file)

The other v3.4.2 files stay; their build is in v3.4.2's section below.

### Not confirmed in game

- That energy 4's leftover is what the user saw as "speed types out of hitstun don't work". It is the cause shown on
  the game's own kinetic code, not watched in game.
- The air tech's in-game failure: not reproduced on the game's kinetic code (above). v3.4.3 rules out a launch coming
  back during the tech. Next would be a diag log of his energies during the tech in game.
- The ledge statuses as "grabbing the ledge": a tether hang (0xF3 / 0xF4) isn't counted; Mario has no tether.

## v3.4.2 (`scratchpad/cementoss_v3_4_2.zip`, sha1 715037e4, over v3.4.1): the cement balls, squished pillars, the wall run's room, the stairs, the jab / forward air / down air hitboxes, down air's bounce

The user's list (v3.4.1 playtest): the cement balls "spawning cement away from its center", smaller, easy to aim; "the
cement pillars sometimes end up squished even with no objects in the way"; the wall run reaching tops / gaps he
doesn't fit; up special's walking "an animation that he's forced into based on input, not a state he transitions
into", the stairs "attaching him to the start where he walks up/down on command"; forward air and forward tilt / jab
hitboxes "much larger than the visual" ("large and match the effect ... but not so large that it extends as far as it
used to"; "Hitboxes are fine reaching into the depth axis, just not missing opponents who may not be on the axis
Cementoss is standing in"); down air "still doesn't cause a bounce when hitting the opponent with the sweetspot",
larger legs and hitboxes; neutral special's ball to "lob sooner". The pillar / block / stairs hitboxes are as v3.4.1
(the user: "The pillars and block hitboxes are fine"). The package: his five MSC files, game.bin and
motion/body/main.pac. No executable (cem16 stays), effect, model or vl change; no new script, motion slot or ACMD
command (ModAnimNames / Sm4shCommand unchanged).

### Squished pillars: the line test's modes were the wrong way round (since v2.4)

`LINE_TEST`'s mode is Space + 2 x Floors, and Floors 1 **leaves out** passable lines (`tools/line_test_cave.py`): 1 =
every line, 3 = solid lines only. Every Cementoss caller since v2.4 used them the other way round (and the harnesses
modelled the same inversion, so the tests agreed). So: a block's support probe ("passable lines count") looked at
solid lines only: a pillar / wall section standing on a drop-through platform or on a slab's top (a slab's top is
passable) found nothing under it and crumbled as soon as its growth ended (the squash the user saw: its
shrink-and-crumble); a block's growth room ("solid only") stopped at drop-through platforms over it, so a pillar
grown under a platform came out short; falling balls went through platforms and slab tops. Now
`cm_lt_all()` (1) / `cm_lt_solid()` (3) in the articles (`tools/cementoss_articles_msc.py`): support probe and a
fighter hit's floor search every line, growth room solid only, the ball every line falling / solid rising. In his
MSC: the wall run's probe solid only (was every line), beta's first floor probe solid, its platform probe every
line (cem_ride_land / cem_lift were already right). The harness's line-test models now read the mode as the game does
(`< 2.5`: platforms counted). Before / after (v3.4.1's build on the fixed model): support tests 12 failures -> 0
(Battlefield's platform, a slab's top / side, a wall section on a slab, a slab over a platform), v3.3.5's platform
tests 5 -> 0 (pillar / wall section riding a moving platform broke at 61 / 10).

### The cement balls: centred, smaller, alpha's lob (`tools/cementoss_articles_msc.py` BALL)

- **Off centre (the cause):** v2.6.1 - v3.4.1 met a surface by its centre point only (one line test per step, the
  centre's path). A ball coming in at a shallow angle was drawn half sunk into the floor, and its block was asked for
  where the centre crossed: far past where the drawn ball first touched (r / tan(angle) further on). Now `cb_meet`
  casts the step from the centre and from its rim (below / above by its way, ahead, the diagonal: line test +
  CEM_SWEEP for the live blocks), takes the earliest, stops the ball there touching the surface (drawn at that
  centre) and asks for its block at the foot of its centre on that surface (`cb_take`: the point met moved along the
  surface by the offset's tangential part, at most a radius). A fighter hit while touching keeps that foot.
- **Smaller:** `cem_ball_size()` 0.75 on `cb_scale` (the model and the hitbox together): alpha's hit radius 8.35 ->
  6.26, gamma's capsule 12.5 / 6.3 -> 9.38 / 4.73, drawn radius 7.2 -> 5.4 (`cem_ball_draw_r` 7.2 x size).
- **Alpha's lob (neutral special):** launch 15 degrees over the stick (was 6), gravity 0.12 a frame (was 0.03), both
  from its first step (its frame 2) as before; speed kept (4.35 a frame, MHUR 17.4 x 0.25) so the aim reads as before
  at short range. Gamma's (down special) path is v3.4.1's.

| alpha from standing on flat ground, aimed straight ahead (palm (-2.98, 19.69)) | v3.4.1 | v3.4.2 |
|---|---|---|
| launch speed (x, y) a frame | 4.326, 0.455 (6 degrees) | 4.202, 1.126 (15 degrees) |
| gravity / starts | 0.03 / its frame 2 (the first step) | 0.12 / its frame 2 |
| top of its arc | frame 17, 66.2 ahead, 23.4 up | frame 11, 39.0 ahead, 25.5 up |
| meets the ground | its frame 58 (frame 1 = drawn in his palm, the frame after the release), 235.5 ahead of his feet (its centre) | its frame 31, 115.5 ahead (its centre over that point, the ball drawn touching the floor), the pillar under its centre |

(`tools/cementoss_msc_test.py` ball_tests: the path frame by frame against the lob model, both types, six aims, both
facings; the floor met with the drawn ball touching it, the block under its centre; the cemball VM with an endless
floor for the table.)

### The wall run's room (`cementoss.c` `cem_wr_fits`)

Nothing checked room for his body. Each new place on the surface is now taken only when the stage's solid lines
(cement blocks too) leave his body's room: three line tests along the surface's normal from 0.5 off it to
`cem_wr_body_h()` 19.4 (his run / dash ECB top), at his feet and `cem_wr_body_w()` 4.5 either side along it. No room
(a ceiling closer than his height over a structure's top, a gap between blocks narrower than him, a wall closer than
his height behind him): he drops off where he is (his last place, pushed off: Fall) and never reaches it; checked at
the start too (`cem_wr_try`). `tools/cementoss_wallrun_test.py` group 7: a block 12 / 18 / 21 / 30 over a pillar's top
(onto the top at 21 and 30 only), a block 12 / 19 / 20 / 30 behind him (the run at 20 and 30 only): 4 failures on
v3.4.1's MSC, 0 now.

### Up special: on the stairs at once, walking by the stick (`cem_u_attach`, `cem_u_ride_motion`)

- **Away from him (the cause):** in the air the stairs started 4 behind him and his fall / drift stayed on for the
  24 frames to the ride (`cem_u_ride_at` 38): he fell or drifted off their start before they took him. Now their
  start is at his feet (in the air 0.5 under them), he hangs still from the move's start (energies 1 / 3 off, no
  speed; on the ground his speed 0), and he is put on them 2 frames after the first step (`cem_u_attach_after`, when
  the article has taken its code; 8 at most): his feet 1.5 along them from their start (`cem_u_attach_d`;
  descending from the ground: their top, where he stands), StatusModule(2, 0) in the air (the game puts him back in the
  air if no ground is found: Fall), his fall back on, speed 0.
- **Walking = input:** on the stairs the stick alone moves him (v3.3.3's mapping: forward / up = up, back / down =
  down, a diagonal by its horizontal part): held, his walk (0xC) and the belt carries him (VAR_27 103 / 105); let go,
  he stands in his wait (the start's strip played out to its frame 24 first), the belt still (VAR_27 107: a new
  "held, no belt" state the article reads as speed 0 without stopping). v3.3.1's new descending stairs on down from
  rising ones are kept. Released on the stairs: the move ends as a ride's release (stopped, Wait after 5).

`tools/cementoss_msc_test.py` u333_tests: 21 failures on v3.4.1's MSC, 0 now.

### Jabs (his forward tilt is jab 1) and forward air (`tools/cementoss_v342.py`)

**Off the plane (the cause of the misses):** his MHUR-sourced motions turn TransN 20 degrees toward the camera (the
facing rule, "Facing fix" below), and every v3.4.1 jab / forward air hitbox was on TransN with its offset straight
ahead: its centre sin 20 x Z into the depth. v3.4.1's forward air's far sphere (Z 29.36, radius 10.44) sat 10.04 off
his plane: drawn to 39.8 ahead, only a 2.86-radius circle of it on the plane opponents stand on. Now every hitbox is on
TransN with its centre on his plane at that frame (the plane point taken into TransN's frame: X = -sin 20 x forward),
its place following what is drawn (the hand's glow and the attack light from v3.4.1's effect.bin / ptcl, visible
extents per frame), the same ID made again frame by frame where it moves (Hitbox_Hold given again after each, as its
help says). Damage, angles, knockback, hitlag and the Extra fields are v3.4.1's.

| move | v3.4.1 | v3.4.2 (on his plane, at the hitbox's frames) |
|---|---|---|
| jab 1 (14 - 17) | TransN (0, 13.05, 10.44) r 11.74: depth -3.57; on the plane forward to 21.0, up to 24.2 | the hand's glow: (14, 9.0) r 6 -> (8, 8.2) r 6.5 -> (4.5, 6) r 7 (up, forward); the light (2.5, 15) r 4; forward to 19.0, up to 20.0 |
| jab 2 (11 - 13) | as jab 1 | the glow (15, 6) r 5.5 -> (9.5, 6.8) r 5.5 -> (4.5, 3) r 6; the light from 13; forward to 19.0 |
| jab 3 (12 - 14, 18 - 19, 23 - 25) | as jab 1, the last hit r 13.05; forward to 22.4, up to 25.6 | the burst's dense part (13.4, 12) r 7.5 / 7.5 / 8; its floor light (2.5, 12.5) r 4.5 from 18; forward to 20.0, up to 21.4 |
| forward air (13 - 24) | (0, 10.44, 12.4) and (0, 10.44, 29.36) r 10.44: depth -4.24 / -10.04; forward to 30.4 on the plane (39.8 drawn) | the swinging hand's glow (15, 6.5) r 7.5 -> (19.5, 6) r 8 -> (22.5, 2) r 8.5; the light from 15; forward to 19.0, up to 31.0 |

The attack light (PtcCementossAtkLight, low, 18 ahead at its middle) is covered from its near edge to its middle (to
19.0 ahead): its far half isn't, so the reach stays short of v3.4.1's. Jab 3's burst ring that fades out growing to
37 ahead isn't covered. Forward air's chase aims at its new first hitbox (`cem_fair_aim_x` 10.25 / `_y` -7.0: its
centre + half its size; was 17.6 / -2.44).

### Down air: the bounce, larger legs and hitboxes

- **The bounce (the cause):** `AttackModule(0x2727, 2)` reads the attack's "hit since" bits (+0xC8), which only
  `AttackModule(0x2724)` clears (`docs/native-notes.md`); ACMD's Hit_Reset at the chop doesn't. The link hits (frames
  10 - 12) hit the opponent first in every down air that connects normally, so on the chop's first frame the bit was
  already set: v3.3.1 - v3.4.1 checked then, found no sweetspot id (the Hit_Reset had emptied the hit logs; v3.3: the
  link hits' short hitstop), marked the down air done and never looked at the chop's own hit. The v3.3.1 tests set the
  bit only at the chop. Now `cem_dair_frame` clears it every frame up to the chop (frames 0 - 13: no hitbox is out on
  13), so the bit is the chop's alone; and only the sourspot alone (CEM_HITID a multiple of 16: ids 4 / 5) doesn't
  bounce: a sweetspot id, or no id read (CEM_HITID 0, if cem11's read fails in game), bounces.
- **Legs x 1.5:** `C05AttackAirLw`'s LLegJ / RLegJ scale (each whole leg: thigh, shin, foot) eases 1 -> 1.5 over frames
  3 - 7, holds over the link hits and the chop to 20, back to 1 by 26 (`DAIR_LEG_KEYS`; as up air's BustN / HeadN).
- **Hitboxes:** on TransN at the scaled legs' own places each frame (depth dropped), radii v3.4.1's x 1.5: link hits
  (IDs 0 - 5, 365) thighs 5.4, shins 3.9, ankles 4.5; the chop's sweetspot IDs 0 - 3 (85) thighs 7.56, shins 5.46,
  sourspot 4 / 5 (280) ankles 4.5. v3.4.1: on the leg bones (depth up to 1.34), forward / back 12.3 / 12.5, down to
  0.3 over his feet; now forward / back 17.8 / 18.6, down to 5.7 under his feet, up to 16.8.

`tools/cementoss_msc_test.py`: v30_tests "down air as played" (a link hit at 10 / 11 / 12 with and without its
hitstop, then the chop's sweetspot id 0 / 1 / 2 / 3: a bounce when its hitstop ends; the sourspot alone, the chop
missing: none; ids from the built game.bin) 13 failures on v3.4.1's MSC, 0 now; v342_hitbox_tests (every hitbox
centre on his plane at every active frame, the reach on the plane short of v3.4.1's, the hand inside a hitbox every
frame, down air's on the scaled legs) 11 failures on v3.4.1's game.bin / motions, 0 now.
`tools/cementoss_motion_test.py`: the leg scale curve (2 failures on v3.4.1's main.pac, 0 now).

### Build

    python3 tools/cementoss_articles_msc.py --compile OUT               (fighters/cementoss/weapons/*.c, OUT/script/msc/<article>)
    python3 tools/cementoss_build.py msc OUT
    python3 -I tools/cementoss_v342.py motions BODY_v341 OUT/motion/body/main.pac model.vbn
    python3 -I tools/cementoss_v342.py scripts GAME_v341 OUT/script/animcmd/body/game.bin OUT/motion/body/main.pac model.vbn
    python3 -I tools/cementoss_v342.py report GAME BODY model.vbn [GAME_v341 BODY_v341]    (depth / reach per frame)

### Tests

`tools/cementoss_msc_test.py` (full run, the jab params 33.4 / 28.0: 806 ok, 0 failures), `tools/cementoss_wallrun_test.py` (0 failed),
`tools/cementoss_motion_test.py` (0 failed), `tools/msc_stack_check.py` (0 of 2599 scripts; globals 128 / 68 / 58 / 69 / 59), the
game.bin's ACMD round trip (byte for byte, 171 scripts).

### Not confirmed in game

- The bounce: the cause above is read from the executable's notes (0x2727 / 0x2724), not watched; that clearing the
  bit on frames 0 - 13 doesn't lose a link hit registered late; cem11's CEM_HITID in game (a 0 now bounces anyway).
- Bone-0 hitboxes turning with TransN's animated yaw in game as in the model (the depth correction assumes it; the
  user's description of the misses matches it).
- The legs' scale carrying the knees / feet in game (as up air's BustN carries the head).
- Up special: StatusModule(2, 0) putting him on the stairs 2 frames after the first step in the air (their first
  step must be built under him by then); his wait / walk switching with the stick on the stairs.
- The ball's rim casts against live blocks (CEM_SWEEP from the rim points) and its contact on slopes (the normal's Y
  approximated from the line kind for the sweep).
- The wall run's room checks on every structure shape (tested on blocks over / behind a pillar).

## v3.4.1 (`scratchpad/cementoss_v3_4_1.zip`, over v3.4): trail touch-ups, the first part of his MHUR effects

No executable, MSC, motion or game-script change (cem16 and v3.3.6 / v3.4's other files stay). The package holds his
ptcl / efc (the v3.4 slash set + 13 new sets) and his effect.bin.

### Trails (`tools/cementoss_fx.py` `limb_fit`, `band_lead`; the v3.4 preview's bars)

- **Edge-on swings turned into the camera plane.** A borrowed trail whose swing plane is seen within ~53 degrees of
  edge-on from the side camera (`EDGE_ON`: |normal . TransN X| < 0.6) is fitted in TransN's YZ plane instead: the
  limb's path flattened onto it, cut where it turns back more than 100 degrees from its fastest step (a slap's return:
  `TURN_DEG`). A straight one (minor / major spread under 0.25, `FLAT`) gets a circle tangent to it at its end, radius
  its length / 2.6 (4 - 10). In camera-plane fits the band's front (111.7 degrees ahead of its light-weighted mean,
  10 % of its light still ahead: `band_lead`) never runs past the limb's last point: the arc is turned back about its
  axis until it stops there, and called that much later (at the band's mean speed, 20.2 degrees a frame).
- **Bars dropped.** A camera-plane swing that is a straight, near-level line (within 35 degrees of horizontal) longer
  than 15 units would draw as a bar across the screen: no trail (`BAR_DEG`, `BAR_LEN`). A level straight swing outside
  the camera-plane case whose fitted circle is wider than the band gets the thrust circle (4 - 10 units) instead.
- **The get-up attacks (downattacku / d) have no trail now** (`NO_TRAIL`): the toes / hands spin flat about him (rings
  in the floor plane, 39 - 49 units across); from the side camera every fit read as a long bar at floor level or an
  arc dipping under the floor.
- 3D fits of a limb's own arc (up tilt, up air, back air, down tilt, down air, the ledge attack) keep v3.4's calls
  byte for byte (checked against v3.4's effect.bin).

| move | v3.4 | v3.4.1 |
|---|---|---|
| forward smash s / hi / lw | 3D fit, size 1.30 / 0.84 / 1.12 (the band ran ~20 units past the hand) | camera plane (normal . X 0.34 / -0.26 / -0.13), the thrust's end circle, size 0.59 / 0.53 / 0.57, called at 7 (was 3) |
| pummel 1 / 2 | horizontal ellipse, size 0.54 / 0.5 | camera plane, the slap's stroke only, size 0.61 / 0.5 |
| get-up attacks u / d | 4 arcs, two of them long floor-level bars | none |
| slip attack 1 / 2 | size 0.85 / 1.6 (2: a 25-unit level arc) | 0.62 (camera plane, called 11) / 0.68 (thrust circle) |
| Mario's unused forward tilts | 0.5 - 0.56 | 0.5 - 0.53 (camera plane) |

Preview: `previews/arcs.png` (as v3.4's, with the slip attack, ledge attack, forward smash hi / lw and pummel 2 added).

### His MHUR effects (`tools/cementoss_cascade.py`; calls: `tools/cementoss_fx.py` `MHUR_FX`)

Each MHUR ParticleSystem (Cascade; the asset library's props, every module's baked lookup table) becomes one emitter
set of his bank, each Cascade emitter (LOD 0, every detail mode: all 7) one eft emitter cloned from a Smash template:

- sprites (and GPU sprites) -> a billboard (Mario's PtcMarioPumpMax `flare1` additive, PtcMarioFireball's smoke
  normal); velocity-aligned additive sprites -> a type-3 streak (PtcMarioSupermant2 `line1`); meshes -> a type-2 plate
  mesh (common PtcCommonBombE `ring5` additive / `impact3` normal), MHUR's mesh stored so the plate's (x, y, z) ->
  (x, z, -y) draws it in place, its start size and mean start rotation baked in, MeshRotationRate as the particle's spin.
- the texture: the material instance chain's texture (`texture` / `tex`), alpha (`alpha` / `aplha` / `opacity`) and
  mask (`mask_texture` / `maskTex`) textures multiplied, each through its texR / G / B / A (alphaR..., mask_Tex...)
  channel weights (default R), to the power PT_Alpha_Power; a SubUV sheet's brightest cell its index curve shows in the
  first half of the life; 128 x 128 BC4, R R R R.
- colour / alpha over life (ColorOverLife x Color x ColorScaleOverLife), HDR as the slash (v3.2): a colour over 1 is
  drawn additively as its hue with alpha x its brightest channel (at most 1); translucent colours <= 1 stay normal blend.
- life (+ random), spawn (rate per second / bursts at Time x the duration, the duration x loops, delay), size over
  life (3-key fit), start velocity (directional with its spread as the cone, or all directions), radial velocity,
  start location (box / sphere / cylinder volumes), sprite rotation and rate, acceleration (gravity), drag, camera
  offset. Units 0.13048 per cm; UE X Y Z -> the effect's X Z Y (UE's forward = the call's X, up = Y).
- emitters MHUR plays through an ANS_PlayEffect notify state (looping emitters ended by the notify's end) stop
  emitting that long after the call: the hand glow 14 frames, the dive's loop 16, gamma's hold 32; beta's slam glow
  (skill01Activate_00: an AN_PlayEffect, its glow emitter loops with no end in MHUR's data) 14, as the jab's same
  emitter. Smash 4 never ends a following effect at a motion or status change (port_check E12).

| id | set | MHUR system | emitters (skipped) | called from (frame: MHUR notify time -> his motion's frame, `cementoss_mhur_timing`) |
|---|---|---|---|---|
| 0x03480017 | PtcCementossHandGlow | PS_Ch101_attack01_01 (hand glow, MI_ef_glow_002) | 1 | jab 1 (11, RHandN), jab 2 (10, LHandN), forward air (12, RHandN); following the hand |
| 0x03480018 | PtcCementossAtkLight | PS_Ch101_attack01_Light | 1 flash | jab 1 (12), jab 2 (13), forward air (15): effectroot (150, 0, 5), not following |
| 0x03480019 | PtcCementossJab3 | PS_Ch101_attack03_00 | 5 (dist_LOD refraction, 1_windline_white colour 0.01) | jab 3 at 13 and 18, effectjointroot (90, 10 / 0, 60), following TransN |
| 0x0348001A | PtcCementossJab3End | PS_Ch101_attack03_01 | 6 (the same two) | jab 3 at 23 |
| 0x0348001B | PtcCementossJab3Light | PS_Ch101_attack03_Light | 1 flash | jab 3 at 15, effectroot (100, 0, 0) |
| 0x0348001C | PtcCementossBetaHand | PS_Ch101_skill01Activate_00 | 1 (ribbon_P_red: ribbon) | beta's slam (specials 17, both hands), the dive's landing (specialairsland 19) |
| 0x0348001D | PtcCementossBetaHandLoop | PS_Ch101_skill01ActivateLoop_00 | 1 (the ribbon) | the dive (specialairsdive 0, both hands), its landing (0 and 11) |
| 0x0348001E | PtcCementossBetaLight | PS_Ch101_skill01_Light | 1 flash | specials 20, specialairsland 23: effectroot (25, 0, 0) |
| 0x0348001F | PtcCementossBetaSlam | PS_Ch101_skill01Activate_L3_01 (MAX level) | 8 | specials 21, specialairsland 23: effectroot (60, 0, 0), not following |
| 0x03480020 | PtcCementossGammaHold | PS_Ch101_skill03Fire_L4_02 (MAX level) | 7 | gamma's hold (speciallwhold / specialairlwhold at 0): effectjointroot (50, 0, 85) (30, 0, 0), not following (MHUR's follows; its particles last 92 frames, which a hit would carry along: E12); its emission off at the shot |
| 0x03480021 | PtcCementossGammaFire | PS_Ch101_skill03Fire_L4_00 (MAX level) | 14 (dist refraction, wind_ring_loop a scrolling band) | gamma's shot (speciallw / specialairlw light / heavy at 0): effectjointroot (70, 0, 120) (30, 0, 0), not following |
| 0x03480022 | PtcCementossGammaJump | PS_ef_Set_Jump02 (DT_Set_jump02) | 6 (dust_FL colour 0) | ground gamma's shot (speciallwlight / heavy 0), at his feet |
| 0x03480023 | PtcCementossJumpLand | PS_ef_Set_Dmg00_Dowm_concrete (DT_Set_Jump00_Land00's concrete row) | 8 (smoke_LOD a scrolling band) | jumpsquat, landinglight, landingheavy at 1, at his feet; Smash's own landing smoke stays |

- MAX-level looks: gamma's L4 (HIGH), beta's L3_01 (HIGH; MHUR's air landing plays L1 + L2 + L3 together: L3 holds L1's
  dust and rocks). Placement: `Placer` (melee_calls' math, now general): the socket (a bone, or SK_Ch000's effectroot /
  effectjointroot sockets, root / jointroot turned (90, 90, 0)), offset and rotator composed in UE on the built
  motion's pose at that frame, relative to the bone the call follows (RHandN / LHandN for the hands, else TransN).
  The jabs' calls get LAST_EFFECT_SET_RATE 1.15 as their slash (the game script's x1.15).
- Gamma's motions are aim strips (his MSC sets their frames), so its calls are at frame 0 (MHUR: the hold effect 0.08 s
  into the hold, the shot 0.06 s into the shot: 5 and 4 frames early). Jump / landing motions keep Smash's frame
  counts: frame 1.
- Previews: `previews/moves.png` (each move with its calls on his posed model, the side camera, eft's fields simulated:
  `cementoss_cascade.py moves`), `previews/sets.png` (each set alone, effect frame X right / Y up). No MHUR footage
  is among the inputs, so there is no MHUR reference frame beside them. The simulation draws particles as plain
  quads (streaks unturned, normal-blend meshes summed: the rocks show white there; in game they are cement grey).

Approximations (each listed in the build log, `cascade.log`):
- No custom shaders: MHUR's flow / scroll / dissolve / fresnel / waterDust materials become their textures' still mask
  (no UV scroll, flowmap, noise wipe or erosion); refraction emitters (stealth / distortion) are skipped; a mask solid
  to its border (a band MHUR scrolls) is skipped.
- Lights (Light_High: dynamic lights of radius 525 - 550 cm) are a soft additive flash sprite in the light's colour,
  0.3 of its radius wide (at most 20 units), alpha at most 0.25.
- Ribbons (beta's red hand ribbons) not built; vector fields, collision, PivotOffset, SizeScale not converted; an
  axis-locked sprite is a billboard (from the side camera a locked plate would be edge-on).
- Lit cement debris (rock meshes) is unlit, in a fixed cement grey (0.56, 0.54, 0.5): MHUR's packed _RGBA textures hold
  masks, not colour.
- Mesh size over life scales the plate in X / Y only; a mesh's random start rotation is its mean; GPU emitters capped
  at 200 particles alive (`xv2_to_ptcl.sanitize`).
- The jump / landing dust is MHUR's concrete row (MHUR picks by the floor's material).

### Rebuild (inputs under `scratchpad/v341`: regenerate them as below if they go missing)

```
S=scratchpad; KF=$S/v31/kf/fighter/cementoss; COM=$S/vfxdl/x/effect/common/common.010d0000.ptcl; A=$S/cem2/assets
python3 -I tools/cementoss_fx.py build $A $COM $S/v34/v1fx $S/v341/base/fx           # v3.4's ptcl / efc (byte for byte)
python3 -I tools/cementoss_cascade.py build $A $COM $S/v341/base/fx $S/v341/fx $S/v341/fx_ids.json > cascade.log
CEM_MARIO_C00=$S/cem/mario_src/mario/model/body/c00 python3 -I tools/cementoss_fx.py scripts \
    $KF/script/animcmd/body/effect.bin $S/v341/effect.bin $S/v333/out/body_main.pac $S/v32/mdl/c00 \
    $S/cementoss/src/Ch101 $KF/script/animcmd/body/game.bin $COM $A --id 0x03480016 --fx $S/v341/fx_ids.json
python3 -I tools/cementoss_fx.py preview $S/v341/effect.bin $S/v333/out/body_main.pac $S/v32/mdl/c00 \
    $KF/script/animcmd/body/game.bin $A arcs.png
python3 -I tools/cementoss_cascade.py moves $S/v341/effect.bin $S/v341/fx $S/v341/fx_ids.json \
    $S/v333/out/body_main.pac $S/v32/mdl/c00 $KF/script/animcmd/body/game.bin moves.png
python3 -I tools/cementoss_cascade.py preview $S/v341/fx $S/v341/fx_ids.json sets.png
```
`$S/v34/v1fx` is Mario's vanilla bank (his v1 effect folder); `$KF` the v3.3.6 working fighter folder (its effect.bin
the pre-v3.2 one the scripts subcommand rewrites).

### Tests

- effect.bin round-trips through `tools/acmd.py` (saved = loaded bytes); the ptcl validates and rebuilds byte for byte;
  the efc round-trips (36 entries).
- v3.4's slash: `melee_calls` now runs through `Placer`: the same effect.bin as before for the MHUR melee (checked
  byte for byte before the new calls were added).
- `port_check.py cementoss` over v3.3.2 ... v3.4 + v3.4.1: the errors as before (R1, R2, S33) and E12 for Mario's own
  0x03480001 / 0x03480012 (known since v1; it shows now because this is the first package with his efc); WARN E1 (12
  scripts turn his own effects on a bone, was 6), the rest as before.
- `cementoss_msc_test.py`, wall-run, motion: not run (no MSC, motion or game-script change).

### Not confirmed in game

- The bank is 3.4 MB (v3.4: 1.8 MB; Sephiroth's working bank 4.1 MB).
- Type-2 plate meshes from MHUR's meshes (their axes: the build's (x, y, z) -> (x, z, -y) reading of the vertex
  program), the type-3 streaks' look, the BC4 R R R R masks on the cloned templates' combiners.
- Effect scripts in looping motions (the dive) running again each loop: the loop glow ends after 16 frames if not.
- Gamma's frame-0 calls in its strip motions; Terminate_Graphic_Effect ending the hold effect at the shot.
- The new `jumpsquat` effect script (Mario's file had none) being run for the jump squat.

### Not in v3.4.1 (next)

- The taunts' effects (P_ef_EmotionAct002 / 003 / 007_01, PS_Ch101_EmotionAct008): MHUR draws them with its
  procedural manga-image shaders (M_ef_image_00 / 01: gradient ramps, dot screens, polar patterns; M_ef_shockWave_tr
  without a texture of its own), so there is no texture to take: they need hand-made textures.
- The balls' trails (skill02Bullet / skill03Bullet) and the blocks' appear / break / environment-hit effects
  (skill02ConcreteAppear, spWallBreak_00, skill03EnvHit_00): article / MSC calls.
- Beta's hand ribbons (ribbon emitters).
- Leftovers: a hit spark and sound on a block when it is hit, animation blending into his aerials and the animations
  added since v1, the pummel tests on a small and a big held victim.

## v3.4 (`scratchpad/cementoss_v3_4.zip`, sha1 f0c98478, over v3.3.6): the trail fix

The user: "The trails for every attack are timed incorrectly and placed on the wrong axis". In their clip, his
aerials show the arc as big rings around him and long horizontal green streaks away from his body. No executable,
MSC, motion or game-script change. The package holds his ptcl (the slash set rebuilt; the efc is v3.2's, byte for
byte) and his effect.bin. `tools/cementoss_fx.py` (build / scripts / preview).

**Why** (three causes):
- **The look and the timing.** MHUR draws each slash emitter through `M_ef_uvscrollparam_tr`. The dynamic parameter
  `texV_sp` (-1 -> 2.5 over the particle's life, clamped) slides the alpha texture along the mesh's V (the arc's
  length), so one band crosses the arc while the mesh spins (MeshRotationRate). v3.2 kept Smash's arc texture with its
  UV animation (made for a 7-frame life; U scale +0.05 a frame) for MHUR's 24 - 30 frames, and no sweep. So all 240
  degrees of the mesh lit up as a ring from the call frame on, and stayed half a second.
- **The axis.** The game draws a type-4 (polygon-XZ) mesh emitter turned 180 degrees about its Y from the call's frame
  (G). The vanilla arc's lit band (`vanilla_models` / `sweep_stats`: PtcCommonAttackArc's mesh, texture, UV animation,
  keyed emitter turn and alpha, simulated) was turned by 8 vanilla calls with known look (`G_CHECK`: Mario's / Ness's up
  tilt and up air, the forward tilts, Mario's down tilt). It lands over the head / ahead / low ahead in all 8 only with
  G: cosines 0.62 - 1.0, without G -0.62 - -1.0, a mirror in X or Z mixed. v3.2 placed MHUR's mesh without G, so every
  band sat on the far side of its arc.
- **The streaks.** v3.2 had replaced the impact streaks (sys_attack_impact, the flat flash at the hit) with the arc.
  Laid flat, they drew as long horizontal bars (the down tilt's at 11.7 ahead).

**v3.4:**
- **The set** (`build`, `arc_models`): each of the three emitters (slash01, trail_sub_orange, slash_glow_green) draws
  MHUR's own alpha texture: `T_ef_mistMask_00` squared for slash01 / glow (their material's colour texture is the same
  mask); `T_ef_wind_02_RGBA`'s A for the orange (alphaA 1, colour white). Size 128, RGB = the mask. Slot 0 scrolls V
  by texV_sp (+ texV_sp_start): initial -1.0 / -1.0 / -1.49, +0.117 / +0.146 / +0.146 a frame. The game's own uniform
  fill (eft_static on cem16) gives shtAnim0 = (0, 0.117, 0, -1.0), scale 1. The spin is the emitter's Y turn keyed over
  the particle's life (targets 5 / 6 / 7 together, as line1_b keys them): 54 + 3.0, 72, 54 + 1.2 deg a frame. The
  template's vertex program reads no particle rotation (eft_vertex `rot` False), so v3.2's particle spin never showed.
  The mesh is stored turned by G (x, z negated), so the game draws it where the calls and previews put it. MHUR's
  colours / alpha / lives / delay / sizes as v3.2.
- **His MHUR melee** (`melee_calls`, unchanged: MHUR's notify, socket, offset, rotator): checked against his hand
  (`blob` along the built motion). The band runs the way the hand swings and ends where it ends (jab 1: 3.2 - 4.8
  units at frames 26 - 28; jab 2: 1.7; forward air: 2.6). As in MHUR it trails the punch: brightest 6 - 9 frames after
  the hit starts. The jabs' game script speeds their motion by x1.15 (Set_Frame_Duration 0.8696), so their slash gets
  LAST_EFFECT_SET_RATE 1.15. Their frames: jab 1 / 2 at 11, forward air at 12 (MHUR 0.300 / 0.275 / 0.286 s).
- **Borrowed / Mario's trails** (`scripts`, `swing`, `limb_fit`): each sys_attack_arc / arc_b / line / line_b call
  in the KF's effect.bin (before v3.2's rewrite) becomes the slash, laid along the swing it marked:
  - the limb that moves most from 2 frames before the call to 8 after, over the frames it moves at least a third of
    its fastest. `LIMB_PICK`: the head in up air (Ness's headbutt), the toes in back air and down tilt;
  - the circle through that path. A near-straight thrust gets a circle half its length (4 - 10) with its centre to
    the side, so the band stays near the thrust;
  - the band turning the swing's way (right-handed about the circle's normal), its mean place (MHUR's band, frame 9.47)
    on the swing's speed-weighted middle, size = the swing's radius over the band's (15.35), 0.5 - 1.6;
  - called 9.47 game frames before the middle (the game script's Set_Frame_Duration counted). A call that would come
    before frame 0 is put at 0 and sped up by LAST_EFFECT_SET_RATE (up to 3);
  - following TransN (EFFECT_FOLLOW_FLIP, FlipType 1; Ness's Graphic_Effect6 too);
  - the moved trail's own rate block (Ganondorf's down tilt: LAST_EFFECT_SET_RATE 1.2 under a test) goes with it;
  - Terminate_Graphic_Effect of the replaced ids dropped.
  The down air's two arcs: one along each leg's chop (toes, frames 11 - 13, `DAIR_LEGS`). Sonic's own were a model
  effect, not simulated. Impact streaks are the game's own again.
  Script -> motion for the renamed ones: `MOTION_OF` (catchattack2 -> C01AttackS3Lw, attacks3 / attacks4).

| move | trail | old frame -> v3.4 | limb, swing (middle) | size | rate |
|---|---|---|---|---|---|
| jab 1 / 2 | MHUR notify | 11 | socket | 1.0 | 1.15 |
| forward air | MHUR notify | 12 | socket | 1.0 | 1 |
| up air | arc | 9 -> 2 | HeadN 7 - 9 (7.9) | 0.5 | 1 |
| down air | Sonic's x 2 | 12 -> 3 | LToeN / RToeN 11 - 13 | 0.5 / 0.64 | 1 |
| down tilt | line | 7 -> 0 | RToeN 5 - 7 (5.85) | 0.5 | 1.62 |
| up tilt | arc | 5 -> 0 | RHandN 3 - 6 (4.47) | 0.85 | 2.12 |
| forward smash s / hi / lw | line | 14 -> 3 | LHandN 12 - 14 | 1.30 / 0.84 / 1.12 | 1 |
| back air | line | 6 -> 0 | LToeN 4 - 6 (4.59) | 0.5 | 2.07 |
| pummel 1 / 2 | arc_b | 2 -> 0 | LHandN 0 - 3 / 0 - 2 | 0.54 / 0.5 | 3 |
| get-up attacks (u) | arc x 2 | 20, 26 -> 11, 16 | RToeN 18 - 23, LToeN 24 - 27 | 1.27, 0.61 | 1 |
| get-up attacks (d) | line x 2 | 15, 21 -> 9, 10 | RHandN 16 - 20, 19 - 21 | 1.6 | 1 |
| trip attack | line x 2 | 18, 30 -> 8, 20 | RToeN 16 - 18, 28 - 30 | 0.85, 1.6 | 1 |
| ledge attack (0xFC753CE8) | line | 23 -> 13 | RToeN 21 - 24 | 0.5 | 1 |
| forward tilts (Mario's, unused) | arc | 3 / 4 / 4 -> 0 | hands | 0.5 - 0.56 | 3 |

Tests:
- Every effect.bin script round-trips through acmd (saved = loaded bytes).
- The ptcl validates and round-trips; the efc equals v3.2's.
- eft_static (the game's uniform fill) on the new emitter: the scroll as above.
- Preview `v34/prev/arcs.png` (`cementoss_fx.py preview`, in the package): jabs 1 / 2, forward air, up air, down air,
  down tilt, up tilt, forward smash, back air, pummel, get-up attack. Each at 4 frames of its sweep (the band's light
  simulated, added over his posed model), with the limb's path as dots.
- `cementoss_msc_test.py` / wall-run / motion: not run (no MSC, motion or game-script change).

Not confirmed in game:
- G is inferred from vanilla calls, not traced in the eft code.
- The scroll running on the particle's age at 60 fps (as the vanilla arc's does).
- LAST_EFFECT_SET_RATE on an EFFECT_FOLLOW_FLIP effect (vanilla uses it after Graphic_Effect2).
- MHUR's material: no distortion, normal map or camera fade (Smash's arc shader with MHUR's masks). The blob reading
  of texV_sp (the mask's centre at V = 0.5 + texV_sp) is inferred: the cooked material has no graph. The band ending
  on the hand in all three melee moves supports it.

**Not in v3.4** (next, v3.4.1): the rest of MHUR's effects (jab 3, the hand glow, beta, gamma, the balls / blocks,
taunts, jump / land), the block hit effect / sound, animation blending, the pummel tests.

## v3.3.6 (`scratchpad/cementoss_v3_3_6.zip`, sha1 1f2a4ece, over v3.3.5): sloped cement, the jab hold, back throw's hit

Executable: **cem16** (`exe_v46z_gkb21_cem16`, sha1 0fe76825, over cem15 with `tools/cementoss_cave.py --rpx cem15 --over
cave15_args.txt`; scratch `v336/exe/`, word diff `v336/exe/cem16_vs_cem15.txt`: 7 479 words, the cave's two regions and
the six hook words re-pointed as every rebuild does, nothing else). MSC: the four articles and his cementoss.mscsb (the
jab hold, the back throw's hit); game.bin (the back throw's Throw_Specifier: Ultimate's own).

**Sloped cement** (the user: "Pillars, walls, and slabs should all follow the slope of whatever it is made on"; his
screenshot: Yoshi's Island (Melee), a pillar upright on the diagonal pipe, one corner floating). docs/runtime-collision.md
section 10.
- **A block's tilt** (articles, `cm_tilt_of`): a line test at its base, from 2 out of its surface to 4 into it, gives
  the surface's normal; the tilt is its angle from the surface's way out (under 1.5 degrees: level, cem15's paths word
  for word; 45 at most: the YI pipe is exactly 45). Pillars (any surface: floor, ceiling, wall, a block's face) grow
  along the normal, their base flush; wall sections stand square to the slope under their base; slabs lie along a
  floor / ceiling (a shelf out of a sloped wall square to it). The stairs are already sloped (unchanged).
- **The executable** turns the box (CEM_TILT / CEM_PIVX / CEM_PIVY 0x3F3 - 0x3F5, cem16): the articles still work out
  their boxes upright about the base ("local"), the cave turns the collision's vertices and normals about the base
  (each line keeps its role up to 45 degrees: top a floor, sides walls, bottom a ceiling, a slab's top drop-through),
  and runs every test in the box's own frame: the safety pass and the carry (riders lifted along the normal, pushes
  out of the turned sides), putting grounded fighters on the new top, the hit pass, the balls' sweep (a turned top a
  floor, a side a wall, its normal), the full-size placement (separating axes; moved back along the ball's way, the box
  and its base alike) and the platform's line (found down the turned way, carried, snapped along it).
- **The model**: placed at the turned point and turned by the posture's rotation, `PostureModule(4, -tilt x facing, 0,
  0)` (his wall run's call, proven in game on articles: Squirtle's water, Greninja's clones). The support probes go
  along the turned faces; a pillar's free length along its turned way.
- **Wall sections' joins**: a section in a run along the stage is stretched 1 / cos(tilt) along the slope (its
  collision and its model: ModelModule 0 on its bones' Z, the run's way): the sections are 14.43 apart across X, so
  14.43 / cos apart along the slope, and their 1.71 overlap is kept (x 1 / cos). Sections in a run into the screen are
  turned, not stretched. Its model reaches 1 into the slope (flush; v3.1.1's sink to the lower end's ground is for level
  sections on uneven ground).
- **The v3.3.4 quirk** (a sideways pillar out of another block's side sat partly in the floor and broke when its growth
  ended): an upright sideways pillar is lifted out of the floor under it (line tests down through its lower half near
  its base, mid-length and near its tip: its bottom 0.05 over the highest floor met), and the face on the surface it
  grew from counts as support whatever is there (`cm_base`: a block too; it is older, so no cycle). A pillar with nothing
  under it or at its base still breaks.
- **Sunk snap** (every block, the cave's CEM_PLAT): the read that finds its line now also moves a block sunk in it by
  more than 0.005 (cem15: only past 0.1). Found by the tests: a block made a frame late on a line moving across itself
  slowly (a sloped platform, or a flat one rising under 0.1 a frame) sat in it, its support probes (0.01 over its
  base) started under the line and it broke at its first check.

**The jab holds airborne opponents** (the user's list: "like Supamario's sf_hold"; fighters/supamario/README.md "Soaring
Fist: the weak punches always reach the last"): `cem_jab_hold` (cementoss.c, from the jab's per-frame hook), every frame
of the jab up to jab 3's launcher (its frame 22): the fighter his attack last hit (the position variables' target 2),
in hitstun in the air (Damage 0x46, DamageFly 0x47 / 0x48, DamageFall 0x4C) in front of him, is kept in the jab's hit
sphere (MHUR's ANS_Attack on TransN: radius 11.74, 13.05 up, 10.44 ahead): its feet 4 - 12 over his, 6 - 18 ahead,
put there each frame it is out of that band (sf_hold's pull 1: a frame's fall at most), never moved inside it. Grounded
hitstun (0x45) stays the ground hold's (Hitbox_Hold mode 1, v2.9); one behind him (a cross-up) or far off is left
alone. No globals (his are 128 / 128).

**Back throw's mid-throw hit** (the user's list: "Incineroar's Ultimate ThrowB, on the held opponent only, with the
release re-fitted to Ultimate's launch"; `$S/ssbudump/smashline/gaogaen/gaogaen/ThrowB.txt`): Ultimate hits at frame 28
with a catch-only ATTACK (14 %, `set_catch_only_all`, no hitstop) and throws at 30 (ATK_HIT_ABS: 0 %, 47, KBG 340 / BKB
57). Smash 4 has no catch-only hitbox, so v3.0 - v3.3.5 folded the 14 % into the throw (KBG 43 / BKB 110). Now
`cem_throwb_hit` (his per-frame hook): in Throw (0x3E) with the back throw (0x79), on its frame 28, the fighter in
Thrown (0x44) nearest him (within 40: the one at his ThrowN) takes the 14 % (its slot's DAMAGE variable: the counter
updates); bystanders never. The throw is Ultimate's own again (game.bin's Throw_Specifier 0 %, 47, KBG 340 / BKB 57;
`cementoss_borrow.py` GAO_HIT replaces GAO_FOLD), so the release launches on a percent that holds the 14: Ultimate's
launch exactly. The hit's look and sound at 28 as before (sys_crown, the slam, rumble, quake); its own knockback (32
deg, KBG 80 / BKB 60) is left out, as the held fighter's (Ultimate's thrown fighter isn't launched by it either: the
throw takes it at 30).

Tests:
- `cementoss_cave_test.py cem15 cem16 --over cave15_args.txt`: **206 / 0** (189 + 17 `tilt_checks`, on the game's own
  ground code: a pillar tilted +20 on a 20-degree ramp: its 5 vertices the upright box turned, its lines' attributes /
  normals, read back; the game's ray meets its turned top and side; grown by vertex moves; -40: the roles kept; the
  safety pass (a rider lifted along the normal, a fighter beside a new tilted box put 4 out along its turned normal);
  the hit test (a hitbox over the turned top hits, one in the upright box's corner misses); the sweep (falling onto the
  turned top: 11 at the line, normal X -sin 20; into the turned side: 12, cos 20); the placement (an upright pillar from
  above moved up until clear and flush; a tilted one from the right moved right, its pivot with it; clear: as is); a
  tilted pillar on a moving 20-degree ramp found, carried +2 +1, one 0.6 off snapped along the normal; the sunk snap
  (0.05 under: +0.05; 0.05 over: left; a tilted one along its normal); tilt 0 as before; a tilt of 1e30 / NaN
  written: 0, upright (never a long range reduction or a NaN vertex); entries freed).
- `cementoss_msc_test.py` `v336_tests` (the articles' MSC on sloped lines, cem16 modelled: its collision the turned
  box, the platform found down its turned way): pillars on +-20 / +-40 (tilted, base corners 0.02 off the slope: the
  inset, the top's middle along the normal, `PostureModule(4, -tilt)`, standing 150 frames), 50 degrees (45), level (no
  tilt written); a slab along 20 degrees (its underside 0.02 off, drop-through top, its model turned); two wall sections
  14.43 apart on 20 degrees (square to it, 17.14 long along it, overlap 1.78: closed; model Z x 1.0642); **DxYorster's
  pipe** (its lvd's 45-degree line: the pillar tilted -45, both base corners on it; v3.3.5: a corner 15.5 off); a tilted
  pillar on a 20-degree platform moving (0.5, 0.2) a frame: carried exactly, standing; the platform taken away at 110:
  broken at 110; the quirk: a sideways pillar out of a block's side 5 over the floor lifted (its bottom 0.15) and
  standing 160 frames, one 30 up held by its block, a floating one still breaks. `jab_hold_tests`: jab 1 / 2 / 3's
  first hits keep the last fighter hit in airborne hitstun (0x46 / 0x47 / 0x4C) in the band (falling under it / pushed
  past it / above it), untouched inside it, let go from jab 3's launcher, with no hitstun, in grounded hitstun, behind
  him or far off; run by the jab's per-frame hook. `throwb_hit_tests`: frame 28 of the back throw gives the fighter in
  Thrown 9 behind him 14 % once (30 -> 44), a bystander and one in hitstun nothing, a Thrown fighter 120 away nothing,
  the forward throw / frames 27, 29, 30 / another status nothing, of two in Thrown only the nearest. The v3.1.1
  wall-on-a-slope test now expects the tilt (square to the slope, 1 into it, x 1 / cos wide). Full run: **769 ok, 0 failures** (739 + 30; log
  `v336/log/msc_d.log`). msc_stack_check 0 problems (globals cemball 68, cempillar 58, cemwall 59, cemslab 69 of 128;
  his 128 of 128: nothing added, 2591 scripts). game.bin: 171 scripts, only throwb differs from v3.3.5's (its
  Throw_Specifier 14 / 43 / 110 -> 0 / 340 / 57). `cementoss_borrow_test.py`: not run (its sources' motion pacs are gone,
  as since v3.3.2); its back throw check rewritten for Ultimate's own throw. `cementoss_wallrun_test.py` 0 failed.
  `cementoss_motion_test.py`: not run (no motion file changed).
- Preview `v336/previews/slopes.png` (`cementoss_preview.py slopes`: the blocks' own models posed as the articles place
  them, game camera): the YI pipe as v3.3.5 drew the pillar and as v3.3.6 does, pillars on 20 / 40 degrees, wall
  sections square to 20 degrees, a slab along it.
- Sm4shCommand: CEM_TILT / CEM_PIVX / CEM_PIVY in its variable aliases and in SET_FLOAT / Float_Var_Compare's help (what
  they do, the local box, the frames of every test, gotchas) with two examples (a pillar on a 40-degree slope; the
  placement's pivot read back), CEM_PLAT's change (the sunk snap) described; Events.cfg regenerated; every example
  compiles and round-trips (`new_var_test.cs` / NvX: 307 ok, its one known failure the effect.bin else-if count).
  Data files only.

In game, check first: a pillar fired onto Yoshi's Island (Melee)'s pipe (it grows along the pipe's normal, base flush,
drawn turned), onto a hill (Battlefield's sides, Smashville's ramps); a wall (side special) up a slope (sections square
to it, joined); a slab on a slope; that the hitboxes follow the turned model (the posture rotation turns the article's
joints: not confirmed for hitboxes); a sideways pillar out of a pillar's side near the floor (it sits on the floor and
stands).

Not confirmed in game: the posture rotation on these articles (proven on others), the wall's model stretch (ModelModule
0 non-uniform on its bones: hiding by scale 0 is proven), the hitboxes' turn; the jab hold on a real airborne victim;
the back throw's 14 % through the DAMAGE variable mid-throw (the variable is proven on fighters; not on one in Thrown).
Approximations: a block's tilt is fixed when it is made (from the line at its base's middle: a base across a kink in the
floor takes the middle's slope); a tilted block's hitbox test uses the hitbox's box bounds in the block's frame
(conservative for long capsules); the back throw's frame-28 hit gives its damage only (its 32 deg / KBG 80 / BKB 60
knockback and Ultimate's hit effect left out: the throw takes the fighter 2 frames later).

**Not in v3.3.6** (next):
- **Animation blending** (aerials 4 - 6 frames, every animation added since v1): the lead (the motion table's high flag
  byte: Wait 0x06, dashes 0x03, aerials 0) is still not confirmed in code. Checked: no `srwi` (rlwinm 8, 24, 31) of a
  word loaded from +4 in 0x02C40000 - 0x02C80000 (MotionModuleImpl's range); the byte may be read with `lbz` (+4 of an
  entry) or elsewhere. Next: trace a change_motion with a breakpoint on the table entry's flag word.
- **Pummel tests on a small and a big victim**: no model of a held victim's hurtboxes here (the vl hurtbox shapes of
  other fighters and where a captured fighter's body sits on ThrowN); the v3.3 hitbox (size 6 on ThrowN) is unchanged.
- **A hit effect and sound on a block when it's hit**: not tried. Lead: Greninja's clone article calls `EffectModule(
  0x2710, id, ...)` from its MSC (fighters/gekkouga/weapons/clone.c); whether that draws on a fireball-based article (and
  is safe there) is not confirmed in game; the cave could instead remember the hit point (CEM_HIT_X / _Y exist) for the
  owner's MSC to draw it.

## v3.3.5 (`scratchpad/cementoss_v3_3_5.zip`, sha1 acde9041, over v3.3.4): cement on platforms, carried by them

Executable: **cem15** (`exe_v46z_gkb21_cem15`, sha1 af20d042, over cem14 with `tools/cementoss_cave.py --rpx cem14 --over
cave14_args.txt`; scratch `v335/exe/`, word diff `v335/exe/cem15_vs_cem14.txt`: the cave rebuilt, its six hook words
re-pointed as every rebuild does, and **the text region grown to 0x04C10000**, textRegionSize 0x2C00000 -> 0x2C10000).
MSC: cementoss.mscsb (beta's floor probe) and the four articles.

**The cave's second region** (docs/runtime-collision.md section 7): the first region was full (188 bytes left).
0x04C00000 - 0x04C0C000 is new code (`CAVE2` functions) plus every read-only constant and .data word of the cave (moved
out of the first region: it now holds code only, 19 848 of 20 480 bytes, 632 free), 0x04C0C000 - 0x04C10000 its
tables. Nothing else in the repo grows or uses the text past 0x04C00000 (every cave's limits, the weapon-append and
extra-kinds tools, Sm4shCloneTool checked); the weapon-append gap 0x04BFE258 - 0x04BFE800 is left free for them.

**Platforms** (the user: "make cement formable over platforms and follow the platform", "If the platform disappears, the
block should break as if it wasn't on the ground", "The gamma slabs should still be the exception to the ground rule"):
- Forming: the balls already met drop-through platforms when falling (never rising: ceilings stay solid-only) and the
  support rule already counted them. **Beta's floor probe didn't** (`cem_b_floor`, solid lines only though its comment
  said otherwise): now a second probe with drop-through lines from just over his base down, the higher floor of the
  two (never a platform over his feet), so his wall forms on a platform.
- Following: every block (pillar, slab, wall section on the stage plane, stairs) asks the executable for the line its
  base face is on (CEM_PLAT 0x3F0, the game's own line query, drop-through lines in, its own box passed over; the stairs
  from their higher end) and each frame moves itself by that line's move (CEM_PDX / CEM_PDY; its start, its full size
  in the cave and the model); its collision moves by the game's vertex moves, which carry whoever rides it. Positions
  are the cave's own record of the spot on the line (not the vertices' "previous" words: no drift when a platform
  stops). The first read puts its face back on the line when it is more than 0.1 off (a block made from a contact a
  frame or more old on a moving platform: sunk in it, its support probes missed it). Any line: a moving stage platform
  (the game's handle pass), a moving floor, a wall (a sideways pillar), another block (a block on a block).
- The platform gone (its ground switched off or freed, or a jump of more than 40 in a frame): a pillar or wall section
  runs its support check at once (v2.7's rule as before: a stage wall beside it still holds it; v3.3.4 waited up to 6
  frames), the stairs crumble, a slab stays where it is and still counts as ground.
- Not covered: a beta section off the stage plane (no collision) isn't carried; a block on a tilting platform keeps
  its own angle (its base point follows the line).

Tests:
- `cementoss_cave_test.py cem14 cem15 --over cave14_args.txt`: **189 / 0** (177 + 12 `platform_checks`, on the game's own
  ground code: a pillar on a drop-through platform reads the game's vertex moves (+3 +1, none, -1.5 -1.5), its full size
  moved with it, a block on a block carried by the lower one's moves, a platform moved by the game's handle pass (pivot,
  position, the manager's pass 0x02D4A758) read the same, the platform removed: 2 (gone, sticky), a block on a wall,
  a floating block (nothing), descending stairs found by their higher end, a 200-unit jump: gone, the snap onto the line
  (0.6 under / 0.9 over; 0.05 left), CEM_PLAT 0, the entries freed).
- `cementoss_msc_test.py` `v335_tests` (the articles' MSC on a line-test world whose lines move, CEM_PLAT modelled as the
  cave does it): Battlefield's left platform (its lvd) moving 0.5 right / 0.2 up a frame carries a pillar, a slab and a
  wall section exactly (39.0, 15.6 over frames 71 - 149) and none breaks; taken away at 110: the pillar and the section
  break at 110, the slab stays put; a pillar on a still floor never moves; a pillar out of a sinking wall is carried down;
  beta's floor probe: a platform at his base is floor (v3.3.4: none), one over his feet is not, a solid step over a
  platform wins. Full run: **739 ok, 0 failures** (730 + 9; log `v335/log/msc_a.log`). Preview `v335/previews/
  platforms.png` (`cementoss_preview.py platforms`, the MSC test's boxes: `CEM_DUMP`). `cementoss_motion_test.py`: not
  run (no motion file changed). `cementoss_wallrun_test.py` 0 failed; msc_stack_check 0 problems (globals 128 / 128
  his, cemball 64, cempillar 54, cemslab 65, cemwall 55).
- Sm4shCommand: CEM_PLAT / CEM_PDX / CEM_PDY in its variable aliases and in SET_FLOAT / Float_Var_Compare's help (what
  they do, the ways, the reads, the snap, gotchas) with an example (a block moved by its line's move with SUB_FLOAT_2,
  the gone case); Events.cfg regenerated; every SET_FLOAT / Float_Var_Compare example compiles and round-trips (`nvx`,
  new_var_test.cs with those two in its filter: 305 ok, its one known failure the effect.bin else-if count). Data files
  only (no Sm4shCommand code changed).

In game, check first: a pillar, a slab and a wall on Battlefield's platforms (they form and stand); on a moving
platform (Delfino's ride, Town and City's, Wuhu's, Smashville's): the block rides it with him on top; a platform that
vanishes (Mute City, Wily Castle, Delfino's): pillars / walls / stairs on it break at once, a slab stays.

**Not in v3.3.5** (next): sloped cement (oriented boxes, tilted models; the v3.3.4 sideways pillar sunk in the floor),
animation blending (the motion table's high flag byte: not yet read in code), the jab holding airborne opponents, back
throw's mid-throw hits, the pummel tests, the block hit effect / sound.

## v3.3.4 (`scratchpad/cementoss_v3_3_4.zip`, over v3.3.3.1): opponents break blocks, no block inside another

Executable: **cem14** (`exe_v46z_gkb21_cem14`, sha1 602e0031, over cem13 with `tools/cementoss_cave.py --rpx cem13 --over
cave13_args.txt`; scratch `v334/exe/`, word diff `v334/exe/cem14_vs_cem13.txt`: the cave and its five hook words
re-pointed, plus one new hook word, 0x02FF5118 `bl 0x02C117F4` -> `bl cem_pair_hook`). The cave's code is 20 292 bytes
of 20 480 (188 free: the new code and the HUD / reset / cem_apply functions are compiled for size), its .bss to
0x04BFFF0C. MSC: cementoss.mscsb (one line) and the four articles. Platforms (item 3), sloped cement (item 4) and the
leftovers are **not** in v3.3.4 (v3.3.5: see the end of this section).

**1. Opponents break the blocks** (the user: "It seems like the cement blocks aren't breakable to opponents").
- v2.2 - v3.3.3 never saw a real hit: a 0-damage "detector" hitbox whose clanks never fired in game (and an opponent's
  attack could clank with it), plus guesses: an opponent in an attack status near the block (cm_opp_attacks), his own
  VAR_31 damage word near his hands (cm_owner_attack). All three are gone.
- **The game's own hurt collision for articles** (Pac-Man's hydrant, Villager's tree: a weapon HitModule + DamageModule)
  was not used: Greninja's clones v3 / v4 gave a weapon kind hurtboxes and crashed in game when one was made
  (docs/native-notes.md "Clones v4"); Cementoss's blocks are fireball-based kinds without those modules.
- **cem14's pass** (`cementoss_cave.c cem_hitpass`): the battle step runs the collision pair pass at 0x02FF5118 (`bl
  0x02C117F4`, r3 the collision manager `[0x10338CB0]`); its attack list (list 0: mgr +4 / +8, emptied at the frame's
  start by 0x02C118C4 and filled by the objects' updates) is walked just before it: each container is an AttackModule
  + 8 (+0x18 the object id, +0x20 its team object), each hitbox `[AM +0x40] + id x 0x84` (AM +0x3C of them: +0x6C out,
  +0x68 its collision node, +0x18 damage, +0x74 its Part), each node's own swept box (+0x18 - +0x24, the box the pair
  pass culls with; on: +0x3C). A hitbox meets a block when its box meets the block's (a round hitbox, a square box: its
  circle); the stairs: the band 6 under their line. **Once a hitbox Part a block** (the Part's hitboxes share one hit
  log in the game: a move's sweet / sour spots count once, the lower id's damage), again only after that Part has had
  no hitbox out for a frame (a multi-hit's next hit, the next attack).
- Whose: his own body's attacks (the container's object = his hurt container's, `[acc +0x58] + 8`) go to CEM_DMG_OWN
  (x 2 in the MSC, as before: `cm_own_mult`); anything the game's own team / owner test 0x02C0F180 (the one asked
  before an attack meets his hurtbox) would keep off HIM is skipped (a teammate's attack with friendly fire off, his
  own projectiles, items and blocks); the rest is CEM_DMG at its damage. Opponents' projectiles count (a weapon's
  attack container like any other).
- No hit record is made: nothing in the game sees a hit on the block (no hitlag for the attacker, never a hit on him).
- Every block reads it every frame it has collision, growing included (`cm_hits`: pillar, wall section, slab from its
  push-up, stairs); health and crack as before (v3.3's halved values, cracked at 2/3, broken at 0).
- **Not done: the game's hit effect / sound on the block.** An article spawning a common effect from its MSC
  (EffectModule 0x2711) isn't proven anywhere in the repo and I can't see it here; the block shakes (v2.4) as before.
- Variables (Sm4shCommand help / examples / aliases): CEM_DMG 0x3E9 (write his slot; read others' damage, then 0),
  CEM_DMG_OWN 0x3EA, CEM_HIT_X / _Y 0x3EB / 0x3EC (the latest hit's point).

**2. A pillar into a growing pillar** (the user: "a 2nd pillar being made inside of the first one").
- The cause, as suspected: the game's line test meets a line from its front only and the boxes' faces look out, so a
  ball whose step starts inside a box that grew over it (a pillar rising past it) passes through it to the floor
  under it, and the new pillar was made there, inside the first.
- **The ball meets the growing collision**: `cb_sweep` (CEM_SWEEP 0x3EF) tests each step against every live box (a
  start inside one: the face it came in through, back along its step; slab tops only falling, as its line test); the
  nearer of that and the line test is its contact.
- **No block overlaps another's full size**: each block registers its full size (CEM_FINAL 0x3ED: the box it will have
  grown, before it grows; a slab during its warning / wait too). A new pillar / slab / wall section asks CEM_PLACE
  (0x3EE) with its full size: overlapping another's (0.25 of slack; a wall's own sections are one family and ignore
  each other), it is moved out through the face its ball came from (the ball's flight, in 22.5-degree steps, rides on
  its request: surface + 16 x way, `cb_way`; his MSC passes it on, `surf % 16` for the slab's floor test), its far side
  flush with it; with no ball (beta), up onto it. Moved: its base there, its length swept again from there (cm_free).
  Still overlapping after 6 moves: refused (it isn't made, nothing drawn). Stairs aren't placed (they build while he
  holds the button).

Tests:
- `cementoss_cave_test.py cem13 cem14 --over cave13_args.txt`: **177 / 0** (155 + 22: the hook word; the pass on fake
  containers with the game's own team test (stub team objects): an opponent's jab once while out and again after a
  gap, a corner its circle misses, a smash's two hitboxes of one Part once + another Part, a projectile on the slab and
  its hit point, the stairs' band, his own (CEM_DMG_OWN), a teammate with friendly fire off and his own ball (nothing),
  friendly fire on, one hitbox over two blocks, an idle / 0-damage hitbox, the hook then the game's pass; the sweep:
  from above, from inside falling / moving right / moving out, a miss, a slab's top falling / rising; the placement:
  from above onto the full top, from the left / right beside it, as is, onto a placed one, a wall's family, a row of 7:
  refused, gone after their CEM_OP 0).
- `cementoss_msc_test.py` (`v334_tests` with a Python model of the cave, PyCave, the C code's rules line for line):
  an opponent's jab 3 / smash 15 / projectile 6 and his own jab 2.7 (x 2) on a pillar, a slab and the stairs (broken
  when the health runs out), a wall section cracked by a smash and broken after, a pillar broken while it grows; a
  second ball at frames 1 / 10 / 30 of a pillar's rise from above, the side, the side low and steeply down: its pillar
  never overlaps the first one's full size, from above it stands on its full top; a ball the pillar has grown over
  meets the face it came in through, not the floor; cm_take's surface + 16 x way. `self_damage_tests`: CEM_DMG as it is,
  CEM_DMG_OWN x 2, the owner written each frame, the guesses gone. Full run: **730 ok, 0 failures** (log `v334/log/msc_a.log`); `cementoss_wallrun_test.py` 0 failed; msc_stack_check 0 problems (globals 128 / 128 his, cemball 61, cempillar 51, cemwall 52, cemslab 62). Sm4shCommand: the seven aliases added, Events.cfg regenerated; every SET_FLOAT / Float_Var_Compare example compiles and round-trips (`new_var_test.cs` with those two commands in its example filter: 304 ok; its one failure, the effect.bin else-if count, is the body used, not the help).

In game, check first: an opponent's jab / smash / projectile on a pillar, a slab, a wall section and the stairs (they
crack and break); a teammate with friendly fire off doesn't break them; his own attacks still do (x 2); a second ball
into a growing pillar (from above: on its full top; from the side: beside it).

**Not in v3.3.4** (v3.3.5): platforms (item 3: blocks on drop-through platforms, following moving ones, breaking when
the platform goes), sloped cement (item 4: oriented boxes and tilted models), and the leftovers (animation blending:
the motion table's high flag byte looks like the blend frames, 6 on Wait / walks, 3 on dashes, 0 on the aerials, not
read in the code yet; the jab holding airborne opponents; back throw's mid-throw hits; the pummel tests). The cave has
188 bytes left: v3.3.5's cave work needs room (a second cave region, or the weapon append room 0x04BFE258 - 0x04BFE800).

## v3.3.3.1 (`scratchpad/cementoss_v3_3_3_1.zip`, over v3.3.3): beta's wall hits again

Executable: **cem13** (`exe_v46z_gkb21_cem13`, sha1 6cbecf77, over cem12 with `tools/cementoss_cave.py --rpx cem12 --over
cave12_args.txt`; scratch `v3331/exe/`, word diff `v3331/exe/cem13_vs_cem12.txt`). MSC unchanged.

The user: "Side special's wall doesn't hit opponents anymore" (v3.3.2 / v3.3.3). What was checked, in order:
- **The MSC side** (`wall_hit_tests`): an opponent 20 / 40 / 60 / 95 ahead (both facings) is covered by a section his
  MSC places, and that section's own MSC makes its hitbox (16.67, bone 0, base to top, radius half its width) every
  rising frame with the group key after it; the capsule meets his legs on the floor in it (cem10's case) and carried
  on its top (cem11's cem_ground) on every rising frame. The beta changes of v3.3.2 (corner shift, footprint guard) and
  v3.3's facing / VAR_27 don't move a section off him.
- **The hook, on the game's own code**: 0x02C0F2D0 is called both ways for EVERY pair type by the pair pass 0x02C0F6F0
  (0x02C117F8 runs it over the table 0x10351914, (0, 1) attack / hurtbox included: native-notes "The collision pair
  pass"), so it is the hitbox-vs-hurtbox log question. Run in unicorn on cem12 (`cementoss_cave_test.py` "hitgroup
  pass"): the hook gets (the attack entry, the hurt container's id, 1) and a first contact goes through to the shape
  tests (0x02C0F2E8); a fighter standing in the path is hit once a use.
- **The cause**: cem12's groups also took SHIELD records (+0x23 2) as victims and answered the shield question. A
  section that met a shield (a CPU shields as the wall comes) made the whole use pass through that fighter: the game
  keeps that section's own hit off his body (same object, another type), and the group kept every other section off
  him. Reproduced on cem12's own pass: his shield up for one section's first 4 frames, then down: **0 hits** (cem13: 1,
  from the next section).
- **The fix (cem13)**: only hurtbox records (type 1) make a victim and only the hurtbox question is answered; a shield is
  each section's own business again (as before cem12). Still once a use for a body hit; a second use hits again;
  another fighter's / an item's attack on the same fighter is never asked of the group (`hitgroup pass` checks).
- Not confirmed in game (no emulator here): that the user's opponent shielded. Left as before: a first contact on an
  INVINCIBLE fighter (respawn / ledge: the game logs it, no damage) still counts as the use's hit on him.

Also in cem13 (the cave's room for v3.3.4):
- the cave's .bss (its tables, 4.7 KB) moved to **0x04BFE800 - 0x04BFFA84** (`BSS`; the grown text's last 6 KB): the
  cave's code / data now 15 064 bytes of 20 480 (5.4 KB free; cem12's code + tables filled it to 0x04BFCD6C). The
  weapon kinds' data (`weapon_expand_append.py --append-at 0x04BFD000`) ends at 0x04BFE258 (his article list and its
  zero terminator 0x04BFE248 - 0x04BFE257; the proposed 0x04BFE244 would have overwritten the terminator): a later
  append must use `--append-limit 0x04BFE800`. The builder asserts 0x04BFE258 - 0x04C00000 is zero.
- **Builder fix**: over an older cave every word the old one wrote and the new one doesn't is now written 0 (only
  non-zero words were written: cem13's first build kept a cem12 code word as the low half of the int -> float
  constant 0x43300000 00000000, so a 0 read as 5e-05). cem12 itself had no such word (checked).

Tests: `cementoss_cave_test.py cem12 cem13 --over cave12_args.txt` 155 / 0 (151 + the 4 pass checks; the shield check
of v3.3.2 now expects the game's own answer); `wall_hit_tests` 0 failures.

## v3.3.3 (`scratchpad/cementoss_v3_3_3.zip`, sha1 e9745fd3, over v3.3.2): the wall run's axis, the gamma slab, the stairs, down air, up air

Executable: none (cem12 kept). `tools/cementoss_cave.py --over` now builds over cem12 (its hit-log hook word accounted
for: cem12 rebuilt over itself gives cave12_args.txt word for word).

- **Wall run on the wrong axis** (the user's v3.3.2 screenshot: drawn at the pillar, leaning back with his legs toward
  the camera). Joint 0's rotate (`ModelModule(1, 0, ...)`, v2.6.1's turn, copied from Ryu's joint 2) is no bone
  rotation: node 0 is skipped by the override pass (like its translate, the Star KO's world point) and the angle
  turned him out of the stage plane. Now his whole body is turned by the posture's rotation, `PostureModule(4, tilt, 0,
  0)` (degrees, relative to his facing, + tilting forward: the Star KO's own call, func_223; proven in game on
  Squirtle's water, Greninja's clones and Supamario's Rotation_Set), tilt = atan2(N.x x lr, N.y) (-90 up a wall in
  front of him). Op 7 on joint 0 still draws him at his feet; upright again: rotation 0, the override removed (status
  end, any route). `cementoss_wallrun_test.py`: the drawn up vector along the surface's normal and the front along the
  run, 0 degrees off every frame (pillar both sides, a stage wall); preview `previews/wallrun_v333.png` (his run pose
  turned that way: body flat to the wall, feet on it, head away, facing up it, both facings).
- **Gamma slab vanishing** (the user: "disappear immediately if its center wasn't on solid ground"). cemslab's only
  vanishes are its life, its cap, its health and MHUR's "no surface" delay (cs_alone, 1 s after it stands) for a slab
  made with no surface: cm_surf 0, a ball that hit a fighter or a shield (cb_hit_fighter: the slab made where the ball
  was, its centre in the air when the opponent stood by a ledge or the ball came in low). The weapon framework, the
  cave and cem_requests have no centre / ground check (read: the fireball base's per-frame life / bounce are nop2'd, the
  articles' on_hit takes every hit bit, the cave removes a box only on its op 0 or a 20-frame silence). Now a slab with
  no surface stays when any part rests on something: at the end of its wait (before its own collision exists) probes
  down through it at its contact point and 7 points along its length (from 0.5 over its top to 3 under its bottom,
  platforms counted) and out of both ends; any hit keeps it (`cs_rest`). Not reproduced in game (no emulator here):
  the cause is read, the rule tested in the MSC VM (`support_tests`: a ledge with the centre over air, sunk in the
  floor, only an end over the floor, a platform, an end against a wall stay; nothing near / a floor 6.75 under go).
- **Up special** (the user's four messages):
  - the stance: the first step on frame 14 (`cem_u_spawn_at`; was frame 1), sp000's start played at 24 / 38 to fit,
    the ride from frame 38 (`cem_u_ride_at`); build and ride speeds v3.3.2's;
  - before the first step the stick back turns HIM (facing and model) and the stairs he will make; held back from the
    start it turns him at once (a B-reverse), ground and air. `PostureModule(0x2710)` is reverse_lr alone (the MSC int
    handler -> vt +0x84): v3.1 - v3.3.2 turned his facing and the stairs, never his model; now `PostureModule(2)` after
    it. Up / down there pick rising / descending;
  - from the first step the way is locked: in the ride forward = up, back = down, a stick with a horizontal part past
    0.3 goes by it (forward-down = up, back-up = down: "diagonals prefer the facing direction input"), else its
    vertical part; never a turn, never a walk (his speed the ride's);
  - **stuck going down** (the user's clip: the new stairs built from where he pressed, he left on the old ones walking
    in place): the old stairs learnt of the new ones only once the spawn's code was taken (VAR_27 is the spawn's
    parameter meanwhile), so their belt carried him on up a frame or two and his feet were out of the cave's hand-over
    window (1.5 over the new line at most) when the new floor appeared; then the old stairs stopped under him (his walk
    energy off). Now a two-step hand-over: the frame he asks, the new generation goes out (the old stairs stop, no belt),
    the next frame the new stairs spawn at his feet as they are (`cem_u_new_ask`, `cem_u_new_stairs`);
  - the stairs stay 5.5 s (`st_stay` 330; was 3 s) after they stop.
  `u333_tests`: the stance (no stairs through frame 13, rate 24 / 38, the spawn on 14), up / down picks, back turns
  (from the start / at frame 8: facing and model, the stairs his new way; after the first step: no turn), ground / air,
  both facings; all 8 stick directions + neutral at 3 points of the ride, both facings; the two-step hand-over; 2 s of
  building from the first step; releases.
- **Down air**: the sweetspot (IDs 0 - 3, x 1.4 as before) on the thighs only (joints 4 / 8 LLegJ / RLegJ at 1.0 and 2.4
  along them), the sourspot (IDs 4 - 5, a weak spike, no bounce) on the shins 3.4 down with radius 3 (knee to past the
  ankle, the foot mostly in); v3.0 - v3.3.2 had the sweetspot on the thighs and shins, the sourspot on the feet. The
  spheres overlap round the knee, where the lower ID wins (the sweetspot reaches ~1.6 under it). CEM_HITID's sweet test
  (IDs 0 - 3) unchanged. Six IDs kept (no ID past 5 is known to work). Preview `previews/dair_v333.png`.
- **Up air** (the user: "make Cementoss's upper body larger during up air, like ness"): Ness's up air scales only his
  HeadN (frames 7 - 13, peak 1.16 at 7). His BustN (chest: shoulders, arms, neck, head) now follows that curve to
  `UAIR_BUST_PEAK` 1.35 and his HeadN on top to `UAIR_HEAD_PEAK` 1.35 (the head 1.82 at the peak; v3.3.2's head alone
  1.5). Its hitbox (on HeadN) grows with the head: 10.8 x 1.81 = 19.56 on its first frame, then `Change_Hitbox_Size`
  each frame (19.05, 17.57, 15.36). Preview `previews/uair_v333.png` (v3.3.2 / v3.3.3 at frames 0, 7, 10, 13).

Tests: `cementoss_msc_test.py` 0 failures (708 ok: log `v333/log/msc_b.log`), `cementoss_wallrun_test.py` 0 failed, `cementoss_motion_test.py`
0 failed (the up air's peaks / frames, BustN's children), msc_stack_check 0 problems (globals 128 / 128 his, cemslab
60). game.bin: only attackairlw / attackairhi differ from v3.3.2's; main.pac: only C05AttackAirHi.

In game, check first: the wall run's body (both facings, a pillar and a stage wall); the stairs (back held as he starts:
he faces the new way; down / back in the ride: onto the new stairs, never stuck; forward / back no longer turn him);
the slab from a ball that hit an opponent by a ledge; down air's sweet / sour by where it hits; up air's size and hitbox.

Not done in v3.3.3 (v3.3.4): the pillar formed inside a growing one (item 5: cem13), opponents breaking his blocks
(cem13), platforms (cem13), sloped cement, and the leftovers (blending, the jab hold, back throw's mid-throw hits, pummel
tests, CEM_HITGROUP in Sm4shCommand).

## v3.3.2 (in progress, over v3.3.1): the rest of the user's playtest list

Executable: **cem12** (`exe_v46z_gkb21_cem12`, over cem11 with `tools/cementoss_cave.py --rpx cem11 --over
cave11_args.txt`; scratch `v332/exe/`, sha1 76ac67f5). Two changes: the safety pass leaves sides that don't move, and
hit groups (CEM_HITGROUP 0x3E8) with one new hook word, 0x02C0F2E4 (`b 0x02C1118C` -> `b cem_log_hook`).
`cementoss_cave_test.py cem11 cem12 --over cave11_args.txt`: 151 / 0.

- **Wall run drawn in the middle of the stage** (the user's clip). Cause: `ModelModule(7, 0, x, y, z)` (op 7 on joint 0)
  is not a bone override. MotionModuleImpl's override pass skips node 0 (0x02C6006C), and the game's only use of op 7
  on joint 0 is the Star KO (func_223, every fighter): it puts the whole model at that WORLD point. v2.6.1's
  `ModelModule(7, 0, 0, 0, 0)` (meant to hold TransN's travel at 0) drew his body at the stage's origin, Smashville's
  floor centre, turned, for the whole run. Now op 7 gets his feet (the point the run just set) every frame.
  `cementoss_wallrun_test.py`: the drawn root is at his feet and his middle 11 from them every frame, on a pillar (both
  sides) and on a stage-style wall (v3.3.1's build: off by 50 - 84). Also (cem12) the safety pass no longer pushes a
  fighter beside a box whose side by him didn't move this frame: cem11 moved anyone within 4 of a pillar's side 4 out
  of it every frame of its life (the run's feet, set on the face by his MSC, and anyone standing against a pillar).
- **Face reset**: every motion (body 303, result 7) keys all 55 bones under `face` (eyes, jaw, eyelids, cheeks, lips,
  the 8 type bones) at their bind wherever it doesn't key them (`cementoss_v33.py with_face_rest`, last in the motion
  build): the angry plate no longer stays out after an attack. Tracks in vbn order. `cementoss_motion_test.py`.
- **Up air head**: Ness's HeadN scale x `UAIR_HEAD_GAIN` 3.125 about 1 (peak 1.5). The face, plates, HatN and FaceN are
  HeadN's children: they grow with it.
- **Beta sections inside each other**: the corner shift (v3.3: 4.5 x 0.6 = 2.7) pushed every run after a corner 3.8
  into the corner section (the x 0.6 sections are 16.15 long on a 14.44 grid but still 15.05 deep: a corner already
  overlaps 1.16). Now `cem_b_corner()` is computed so a corner overlaps exactly as a run's join (1.71): 0.55. And a
  footprint guard (`cem_b_inside`, each section's cell + direction + shift packed in 10 bits): a section that would
  overlap any placed one by more than a join on both axes is skipped (the next choice, or it waits).
  `beta_tests`: every stick sequence (neutral / forward / back / up / down) of 5 steps, both facings, with him in the
  way and not (12 500 walls); the full 7 steps (312 500) run once (log `v332/log/beta_full.log`).
- **Beta hits once a use** (cem12 hit groups): every section of one use writes CEM_HITGROUP = 1 + his slot + 8 x the
  use's number while it rises (its hitbox), 0 when it stands. The game asks an attack entry's hit log before every hit
  (0x02C0F2D0 -> 0x02C1118C: entry, the other container, its object id, its type; 1 = already hit); the hook answers 1
  for a member's entry when the group's members' logs (kept after they leave) hold that object (hurtbox or shield).
  Cave test: a fighter through 4 sections is hit once; another fighter once; the next use hits again.
- **Stairs, down in the ride** (the user's v3.3.1 clip): the new descending stairs were drawn far ahead at his height.
  An article takes its owner's facing as it's made; `cm_turn`'s set_lr (PostureModule 0) never turned the model (the
  game turns it on update_rot_y_lr, MSC PostureModule(2), as vanilla weapons' func_35 does after 0x271C). Descending
  stairs (their model rises back toward him) and stairs turned in the start were drawn unturned. Now cm_turn calls
  PostureModule(2). Test: the drawn model's top at his feet, both facings, held down at the start and in the ride.
- **Stairs, stick his way / back** = up / down in the ride (fixed in the world for the ride: his way as it began, so a
  turn never flips a held stick); back = down makes the new descending stairs as stick down did. Back in the start
  still turns. **His control energy (3) is off in the ride** once on the stairs (the stick's walk added to the belt:
  "faster than the stairs are created"); on only for his step onto their foot. Not confirmed in game: that energy 3 is
  what the stick fed.
- **Down throw** (the user: KOs ~70 %, wanted ~120 % mid-stage, more damage): its hit 10 -> 12 (14 % with the throw's 2),
  BKB 90 -> 72 (`dthrow_fit`: the knockback at 120 % equals v3.3's at 70 %, what KO'd in game), KBG 120 and 30 degrees
  kept. By `supamario_sf_build.ko_percent` (Smash 4's formula, throws weight-dependent as other hits, mid-Battlefield, no
  DI) v3.3's KOs Mario at 165 %, not the 70 % the user sees: the in-game launch is stronger than that model; the fit is
  relative (+50 %), so the new one reads 216 % there.
- **Jabs** x 1.15 (Set_Frame_Duration 1 / 1.15 on all three: the chain / input span are motion frames, they follow);
  jab 3's finisher BKB 40 -> 55, KBG 160 -> 190. **Forward air** opponent hitstop x 2.
- **Forward air tracking by distance**: toward a target (the 51 / 51 box, in front) each frame from 2 to its first
  active frame (13) his velocity is the rest of the way to the aim point over the frames left (x and y): the target's
  middle (feet + 8) on the first hitbox's centre + half its size (17.6 ahead, 10.44 up). Never backed away from; after
  13 the velocity kept (no clamp), the tracking ends once the target is behind. v2.9's 3.0 floor and MHUR's jump
  momentum are no longer used toward a target. A hovering forward air with a target follows its height until 13, then
  holds that height; **with no target, a hovering one keeps his own air drift** (its height held).
- **Forward air from standing / walking / dashing / running / crouching** (Wait, Walk, Dash, Run, Squat, SquatWait): the
  forward-air input (attack with the aerial choice forward, jump held or stick up) is the low hovering forward air at once.

Tests (this build): `cementoss_msc_test.py` 629 / 0 (the v2.9 / v3.3.1 fair checks of the 3.0 floor marked superseded by
`fair_aim_tests`); `cementoss_wallrun_test.py` 0 failed; `cementoss_cave_test.py` 151 / 0; `cementoss_motion_test.py`
0 failed. Package `scratchpad/cementoss_v3_3_2.zip` (sha1 3447c33e): cem12, his MSC and the four articles', game.bin,
body and bodyresult main.pac, preview `previews/wallrun.png`.

Not done in v3.3.2 (for the coordinator): see the hand-back report (the jab hold, the down air sourspot, blending,
back throw's mid-throw hits, pummel tests, the gamma slab's vanish, platforms (v3.3.3)).

## v3.3.1 (in progress): the items v3.3 didn't finish, the user's newer playtest lists

Executable: **cem11** (`exe_v46z_gkb21_cem11`, built over cem10 with `tools/cementoss_cave.py --rpx cem10 --over
cave10_args.txt`; scratch `v331/exe/`, word diff `v331/exe/cem11_vs_cem10.txt`: the cave 0x04BF8000 - 0x04BFC0F4 and
its four hook words re-pointed, as cem10's). Tests: `cementoss_cave_test.py cem10.rpx cem11.rpx --over cave10_args.txt`
140 / 0 (117 + the grounded, fade and hit-id checks below).

Done (each one constant, named):
- c03 / l03: no attack-brow plate on the armour costume (`HIDE_BONES`). One beta wall at a time stays (the user).
- **Grounded fighters onto new cement** (cem11 `cem_ground`; the user's clips: the slab around him and DK, both left
  standing on the stage floor inside it; the pillar leaving him in a fall pose on its top). A grounded fighter's
  GroundCollisionObject keeps its floor contact line (slot 3, `+0x30`) and the game's step keeps it on that line
  (docs/runtime-collision.md "A grounded fighter keeps its floor line": read, then run on the game's own step in
  unicorn: cem10 left him at y 0.01 under a pillar rising 1 a frame). Every grounded fighter whose feet are on / in a
  new or growing surface is now given its line (and the point on it): solid boxes every frame (feet from the bottom
  - 2.5 to the top + 0.3), slabs / platforms as made (bug 25 kept), ramps every frame (feet 3 under to 1.5 over, 0.5
  past either end), newer ramps take a fighter from older ones, never back. And the safety pass lifts only feet UNDER
  a top (cem10 lifted anyone standing on it 0.04 every frame: an airborne rider never landed, the fall pose).
  Tested on the game's step: a pillar from his feet carries him (top + 0.01 every frame), grounded (Wait-able) on it
  for its life; one beside it stays on the floor; an airborne one lands on it; the slab made at his feet: on its top;
  falling onto the slab: lands on its top; stairs from his feet take him off the floor; descending stairs off a ledge;
  new descending stairs on the stairs he rides.
- **Down in the stairs ride** (the user's item 9 too): stick down on rising stairs spawns NEW descending stairs from his
  feet his way (cemslab code 6 + 256 x generation, parameter 1 / 2 + 4 + 8 `st_on_stairs`: its free length probed
  from under his feet; built at 2 x the belt, `cs_belt`, ahead of him; building restarts, `cem_u_build_max`); the old
  stairs read the newer generation (VAR_27 + 32 x gen) and stop; no turn. Not taken within `cem_u_new_wait()` 6
  frames (the cemslab cap 4: 3 slabs + stairs): withdrawn, he walks down the old ones. Up on them: as before (turn).
- **The stairs follow his turn** any time in the start (v3.3: only under 12 built), the base mirrored about his x (in
  the air it was 4 ahead of him after the turn: no stairs under him).
- **Down air bounce** by which hitbox hit: cem11's `CEM_HITID` (0x0F0003E7, read: the sum of 2^id of the hitbox ids
  whose hit log holds a hurtbox hit; AttackModule +0x14 entries 0x174, log [+0x130], node +0x23 1 = a hurtbox); the
  sweetspot ids 0 - 3 (`cem_dair_sweet_ids` 16: CEM_HITID mod 16) bounce, whatever the hitstop. Sm4shCommand help /
  examples / variables.txt / Events.cfg updated (no mono here: Sm4shCommand not rebuilt).
- **HUD fade** (cem11 `cem_fade_step`): the panel's own fade (slot +0x250) is part of the target, the column eases at the
  game's 0.08 a frame both ways (cem10 took it as a min() at once: "fades almost instantly"); faded floor
  `HUD_FADE_FLOOR` 40 alpha (was 0.2 x 75 = 15: "disappears entirely").
- **Block cracks** at 2/3 of health left, every block (`cm_crack_frac` 0.6667; MHUR's: 1/3 pillar / wall, 1/2 slab).
- **Forward air** keeps its speed at the target: the v2.9 stop at its front (`cem_fair_stop`, 12) is gone; straight at
  it at full speed while it is in front, passed: tracking ends, the speed carried (`cem_fair_vx`). The jab's stop kept.

Not done yet (in the coordinator's order): the wall-run regression (model drawn off his origin: v2.6.1's Run motion,
TransN / RotN / HipN tracks, motion slot 0x12, bone 0 and the wall-run MSC are all unchanged since v2.6.1, read here:
the cause is elsewhere, not found; a lead: the clip's runs are on a cement PILLAR, where the cave's safety pass moves
any fighter within 4 of a growing / live box's side (`MX`) out of it every frame, writing his posture while the wall
run writes it too; v2.6.1 was tested on stage walls only. The pass could skip a fighter in status 0x158 (accessor
+0x20 StatusModule +0x48) or one not grounded), the face reset (key every face / type bone in every motion), up air head x 1.5,
beta sections inside each other, beta hitting once a use, jabs x 1.15 / jab 3 finisher BKB + 15 KBG 190, fair hitstop
x 2 / drift with no target / buffered from standing, crouching, dashing, block cracks at 2/3, down air sourspot to the
knee, animation blending, the jab hold (sf_hold), back throw's mid-throw hits, the pummel tests, the package.

Build state (scratch): MSC `v31/kf/fighter/cementoss/script/msc` (cementoss + the four articles, rebuilt from HEAD);
game.bin / main.pac still v3.3's (`v33/out`). MSC test runs of the changed parts (`v31_tests`, `stairs_tests`,
`v30_tests`, `fair_tests`, `v33_tests`, `v2_tests`): 0 failures; the full `cementoss_msc_test.py` (before the crack
change): 0 failures (614 ok); `cementoss_wallrun_test.py`: 0 failed.

## Status: v3.3 (`scratchpad/cementoss_v3_3.zip`, over v3.2): the user's playtest list (before the rest of the MHUR effects, now v3.4)

No executable change (cem10 stays). Every number below is one constant (named in brackets).

| # | the user | v3.3 | where |
|---|---|---|---|
| 1 | blocks: less health, his moves x2 on them | every block's health and crack health x 0.5 (`cm_hp_scale`): pillar 20, wall 26.7, slab / stairs 13.3; every hitbox of his marks his cement with x 2 its damage (`CEMENT_ALL`; the jabs were x 2 already) | cementoss_articles_msc.py; cementoss_v33.py + cementoss_build.cement_marks |
| 2 | jab 1 much more forward | its travel x 2.5 (`cem_jab1_travel`: 14.7 -> 33.8 units), its speed cap 3.0 (`cem_jab1_max_speed`); jabs 2 / 3 unchanged; still stops at the opponent's front | cementoss.c |
| 3 | forward air: tracking range | an opponent within 51 units ahead AND within 51 above / below, in front only (`cem_fair_reach`; was MHUR's 652.4 circle). From the user's screenshot (Smashville, DK beside him ~260 px apart at 1265 px wide; his 23.5 units ~119 px tall). The jabs' stop at the opponent uses the same search | cementoss.c |
| 3 | forward air: buffered out of ground attacks | a forward-air input (attack / C-stick with the game's aerial choice forward, plus the jump button held or the stick up) during a ground attack (statuses 0x25 - 0x33) is kept while no older than 8 frames (`cem_fair_buf`); at the attack's cancel window or its end the forward air comes out at once, 2 off the ground (`cem_fair_lift`), hovering | cementoss.c `cem_fair_buffer` |
| 3 | forward air: hovering, no landing lag | a buffered forward air, or one started within 6 of the ground (`cem_fair_low`, a line test), holds its vertical speed at 0 (no fall) the whole move; on the ground it goes on to its end, then Wait (no landing lag) | `cem_fair_stay` |
| 3 | forward air: triple hitstop | Extra hitboxes, the opponent's hitstop x 3 (`FAIR_HITSTOP`), his own unchanged | cementoss_v33.py |
| 4 | beta: KO ~118 %, always his way | KBG 90 / BKB 40 -> 76 / 34 (`cw_kbg`, `cw_bkb`): KOs Mario (weight 98, gravity 0.087) at 118 % from mid-Battlefield (blast zones 224 / 200), no DI (Smash 4's knockback, launch decay: supamario_sf_build.ko_percent; the old values gave 90 % by the same test). Facing Restriction 3: launched along his facing when it was made (carried in VAR_27 bit 2^19: v2.2 - v3.2 took the run's way, so a run into the screen always faced right), whichever side of a section the opponent is on | cemwall (articles_msc `cw_*`), cementoss.c `cem_left` |
| 4 | beta: 60 % sections, level 9's count | each section x 0.6 along the wall (`cem_b_seg` / `cw_seg` / `WALL_SEG`: 26.9 -> 16.1, its model, collision, hitbox; spacing 24.06 -> 14.4, corner shift 4.5 -> 2.7: overlap 1.7 kept), 8 a wall (MHUR's 数 at level 9), hold 48 frames. **One wall at a time** (`cw_cap` 3 -> 1): the executable's 16-cemwall cap holds one standing wall (8) plus the last one's 8 crumbling; two standing walls of 8 would need a bigger cap (an executable change: the user's call) | |
| 5 | up special | the steps' scales set every frame (the motion put each bone's own scale back: they showed all at once); the stick back in the start (before the ride) turns him round once and the stairs with him (VAR_27 + 16); held down at the start: descending stairs from his feet (spawned + 4: the model rising back toward him, its foot as far down as it can go, max 132; steps shown from his feet down as built; its floor line from the built part's lower end up to his feet), ridden down | cementoss.c `cem_u_*`, cemslab `st_*` |
| 8 | up air | +6 frames of wind-up (`UAIR_DELAY` = cem_uair_startup_add, the user: "more than 3"): Set_Frame_Duration 14 / 8 over frames 0 - 8 (the hit 8 -> 14, the motion and cancel window with it); Ness's head scale (his HeadN scale track, peak 1.16) on his HeadN; KBG / BKB x 0.8 (109 / 13 -> 87 / 10) | cementoss_v33.py |
| 9 | down throw | angle 30, KBG 100 -> 120 | |
| 10 | down air | the link hits (10 - 12) angle 365 (Smash 4's autolink); the sweetspot (the legs, IDs 0 - 3) x 1.4; the bounce: the sweetspot is an Extra hitbox with its own hitstop 14 frames (`DAIR_SELF_STOP`), the MSC bounces on 11 or more (`cem_dair_sweet`; the sourspot gives 5, the old rule told 9 from 5) | cementoss_v33.py, cementoss.c |
| 12 | pummels | x 1.6 as fast (Set_Frame_Duration 0.625), the hitbox on the catch bone (ThrowN, joint 0x1A: where the held fighter is) size 6, not 10 ahead of his feet | |
| 13 | gamma stall | in the air at the fling his speed is saved (status floats 0x1000006 / 7) and zeroed, held at 0 for 4 frames (`cem_g_stall_frames`), then given back x 1.1 (its upward part only: a fall isn't), with the push away from the aim | `cem_g_loop` |
| - | neutral air / up air snap back (the user) | the retarget had copied the source's hip about TransN x the hip ratio (2 - 3): his middle rose ~10 and swung ~10 off his origin. Each frame's body now moved so its middle (half way hip - head) stays where his Fall pose has it (`CENTRED`, `DRIFT_KEEP` 0); their landings the same across (not in height); no root travel | cementoss_v33.py `centred` |
| - | voice (the user: "a pool of low level voicelines") | the stairs' start says one of five LOW-level lines at random, never twice in a row: AttackUnique1S_0, 2S_0, 3S_0, UniqueAir1S_0, UniqueAir3S_0 (labels 0x4E - 0x52, the last of Mario's voice row; SpAction2toH gone). All 18 S lines would need his own label row (fighter_own_bank.py: a soundlabeltable row + the executable's alias): the user's call. Bank 2 496 620 bytes (v2.4's shipped 2 441 724) | cementoss_sound.py, `cem_vc_u` |
| - | faces (the user: "pick by look") | MHUR's alternate eye plates, the whole motion: eyetype_A (angry brows) in every attack (his, the borrowed and Mario's: jabs, tilts, smashes, aerials, specials, pummels, throws, get-up / ledge / trip attacks, item swings: 58 motions), eyetype_C (one eye shut) hurt (40), eyetype_D (eyes shut) asleep / lying out / drowning (7); each plate 0.6 cm forward of its place to clear the base eye plate (MHUR hides that by a material flag). The mouth plates aren't used (their opening shows the closed mouth MHUR would hide) | cementoss_v33.py `EXPRESSIONS` |

**Not in v3.3** (next, v3.3.1): 5's "he doesn't leave the ground" / the grounded-state bug (cement appearing under a grounded fighter: finding what keeps him on his old ground line needs the executable's ground code), 5's switch to down in the ride building new descending stairs (down in the ride still walks down the stairs being built), 6 (animation blending), 7 (the jab holding airborne opponents: Supamario's sf_hold; jab 3's finisher KBG 160 IS in), 11 (back throw's mid-throw hits).

### In game: check these first
1. Beta's hit at ~118 % on Mario and its way (his facing, from either side); the narrower sections joined; one wall at a time.
2. The stairs building step by step; turned in the start; held down: descending, ridden down.
3. Forward air out of a ground attack (its last 8 frames) and the hover (no fall, no landing lag); the 51 box.
4. The down air bounce on every sweetspot hit (its 14 frames of hitstop: also a longer freeze on hit).
5. The face plates in front of the eyes (no flicker); the armour costume (c03): the brows' edge pokes above the goggles.

### Tests
- `cementoss_msc_test.py`: 596 / 0 (558 + 38: the fair box / buffer / hover, jab 1's travel / cap, gamma's stall, beta's 8 sections / x 0.6 / his facing / KO 118 %, the block health, the S pool, the stairs' per-frame steps / turn / descending, the bounce at 11).
- `cementoss_wallrun_test.py`: 0 failed. msc_stack_check: 0 problems (globals 128 / 128 his: `cem_fair_hov` the last; cemslab 58, cemwall 50).
- Previews: `previews/` centring (nair / uair, origin cross, hip ring, v3.2 / v3.3), uair_head, dair_sweet (hitboxes at the chop), expressions.

Rebuild (over v3.2; IN = v3.2's game.bin / body main.pac):
```
python3 tools/cementoss_sound.py V1_SOUND ASSETS OUT/sound
python3 tools/cementoss_build.py msc KF; python3 tools/cementoss_articles_msc.py --compile KF
python3 -I tools/cementoss_build.py articles SRC MARIO OUT                       # cemwall x 0.6
python3 -I tools/cementoss_v33.py scripts IN/game.bin OUT/game.bin
python3 -I tools/cementoss_v33.py motions IN/main.pac OUT/main.pac NESS/motion/body/main.pac NESS/model/body/c00/model.vbn \
    OUT/model/body/c00/model.vbn
```

## v3.2 (`scratchpad/cementoss_v3_2.zip`, over v3.1.1): MAX-level voice, MHUR's slash arc as his trail, the face rig

The user's v3.2 decisions (after the v3.2 inventory): MAX-level effects and voice (gameplay stays level 1); his MHUR
melee keeps its own slash arcs, borrowed moves whose source had a swing trail get MHUR's arc in its place, moves whose
source had none get none; the face rig restored. Built here: the voice, the trail (MHUR's attack01_00 arc) and the face.
**His full MHUR effects (beta, gamma, the balls / blocks, jab 3, taunts, jump / land, the hand glow and light flashes:
the other 61 systems) are v3.3.** No executable change (cem10 stays).

### In game: check these first

1. **The face** deforms only in the motions that key it (below); every other motion leaves the new face bones unkeyed,
   and the game holds an unkeyed bone at its bind (vanilla Mario's motions key none of his fingers, HatN or FaceN). If
   his face looks crumpled anywhere, that assumption is wrong. 133 bones (Or F1 134); vanilla's most is 138.
2. **The arc** (effect 0x03480016): MHUR's mesh, colours and timing on Smash's own arc shader (below). Its spin over
   life shows only if that shader takes a particle rotation (unknown). Brightness / length / which way it faces on
   either side.
3. Straight speed lines (forward smash, the down tilt's start, ...) became the arc stood up in the thrust's plane;
   impact streaks (down air's end, down tilt's hit) an arc flat at that spot.
4. The voice labels 0x40 - 0x4E (his bank's tones 61 - 75).

### Voice (tools/cementoss_sound.py `EXTRA` / `SKILL_POOLS`, cementoss.c `cem_vc_*`)

| cue | MHUR lines | labels (0x5E00LL) |
|---|---|---|
| alpha, ground / air | AttackUnique1L_0-2 / AttackUniqueAir1L_0-2 | 2E 40 41 / 48 49 4A |
| beta, ground / air (the dive) | AttackUnique2L_0-2 / AttackUniqueAir2L_0-2 | 2F 42 43 / 31 46 47 |
| gamma, ground / air | AttackUnique3L_0-2 / AttackUniqueAir3L_0-2 | 30 44 45 / 4B 4C 4D |
| up special (the stairs start, `cem_u_main`) | SpAction2toH | 4E |

- The L set always (MHUR's SwitchSelector on the visual level: HIGH = L); the S and M tones are gone from the bank (it
  shrank: 2 441 724 -> 2 379 556 bytes). Alpha / gamma in the air now say their own Air lines (they used the ground
  ones).
- **SpAction1toH / V (the user's pick) are silent in MHUR's own bank**: cues 34 / 35 are 141 / 104 ms of zeros (peak
  1-2 of 32767; VoCh101 cues.json). SpAction2toH (1.34 s, the same "to a teammate" callout's other set) stands in: the
  user's call (H / V: the hero / villain teammate variants; H for a pro hero's solo call).
- RandomNoRepeat per cue: `cem_vc_line(k, a, b, c)`; the cues' last picks share the one global `cem_vc_prev` as
  base-4 digits (globals still 127 / 128).

### Trail: MHUR's slash arc (tools/cementoss_fx.py; effect 0x03480016, his bank's entry 0x16, set `PtcCementossSlash`)

MHUR's PS_Ch101_attack01_00, read from its Cascade modules (the library's props: each distribution's lookup table):

| MHUR emitter | mesh | life (delay) | colour over life | alpha over life | turn (turns, turns/s) |
|---|---|---|---|---|---|
| slash01 | SM_ef_locus_001, Size (1, 1, 1.5) | 0.5 s (0.05 s) | (2, 2, 2) | 0.15 to 20 %, -> 0 | -0.15, -0.5 |
| trail_sub_orange | SM_ef_locus_003 | 0.4 s | (4, 10, 4) -> (3, 10, 2.6) | 0.2 to 80 %, -> 0 | -0.2 |
| slash_glow_green | SM_ef_locus_003, Size (1, 1, 2.01) | 0.4 s | (1.5, 3, 1.6) | 0.75 -> 0 at 80 % | -0.15, -0.2 |

Each is a primitive (type 4) emitter cloned from Smash's own arc (common `PtcCommonAttackArc` line1_b / line1_b_Copy1 /
line1_b_Copy2: shader, texture, the same near-zero velocity the vanilla arc has), MHUR's mesh its primitive (x 0.13048,
its Size baked in). Both are the same kind of mesh: an arc about the origin, V along it from the -30 degree end to the
210 degree end, MHUR's in UE's XY plane opening -Y, Smash's in XZ opening -Z, so UE X Y Z -> X Z Y and the two lie
alike; MHUR's mesh turn (about its Z) -> the particle's rotation about Y. Not converted: `wind_loop` (colour 0.01:
nothing shows) and `dist` (refraction).

Where it plays (`cementoss_fx.py scripts`; frames are his scripts' own; each lives 24 frames, slash01 3 + 30, so it is
gone by frame + 33; a Terminate stops nothing already drawn; bone 0 = TransN; size after x 0.937, Smash's arc radius
15.41 over MHUR's 16.45):

| move | source | frame(s) | command | size |
|---|---|---|---|---|
| jab 1 (attack11) | MHUR at001 notify 0.300 s | 11 | EFFECT_FOLLOW_FLIP | 1.0 |
| jab 2 (attack12) | MHUR at002 notify 0.275 s | 11 | EFFECT_FOLLOW_FLIP | 1.0 |
| forward air | MHUR at011 notify 0.286 s | 12 | EFFECT_FOLLOW_FLIP | 1.0 |
| up air | Ness's sys_attack_arc | 9 (Ness: 9 - 14) | Graphic_Effect6 | 1.265 |
| down tilt | Ganondorf's sys_attack_line / impact | 7 / 8 (Ganondorf's 10 / 11, squeezed) | Graphic_Effect2 | 1.02 / 1.178 |
| pummels 1 / 2 | Peach's sys_attack_arc_b | 2 | Graphic_Effect7 | 0.904 |
| down air | Sonic's own 0x3220013 x 2 (dropped in v3.0) + sys_attack_impact | 12, 12 / 14 | EFFECT_FOLLOW_NO_STOP_FLIP / Graphic_Effect2 | 0.937 / 1.926 |
| neutral air, the four throws | (none in the source) | - | - | - |
| up tilt (Mario) | arc | 5 (terminate 11) | EFFECT_FOLLOW_FLIP | 0.843 |
| forward tilts (Mario's attacks3 / hi / lw: unused, his forward tilt is the jab) | arc | 3 / 4 / 4 | EFFECT_FOLLOW_FLIP | 0.89 |
| forward smash (s4 / hi / lw) | line | 14 | EFFECT_FLIP | 0.75 |
| back air (Mario) | line + impact | 6 / 7 | EFFECT_FOLLOW_FLIP / Graphic_Effect2 | 1.031 / 0.937 |
| get-up attacks (downattacku / d) | arc; line + impact | 20, 26; 15 / 16, 21 / 22 | EFFECT_FOLLOW_FLIP / Graphic_Effect2 | 1.078; 0.703 / 0.843 |
| trip attack (slipattack) | line + impact | 18 / 19, 30 / 31 | EFFECT_FOLLOW_FLIP / Graphic_Effect2 | 0.843 |
| script 0xFC753CE8 (Mario's; a ledge attack?) | line + impact | 23 / 24 | EFFECT_FOLLOW_FLIP / Graphic_Effect2 | 1.031 / 0.937 |

- Borrowed / Mario's calls: the same frame, bone, offset and turn; a straight speed line (sys_attack_line / _b: a
  thrust) turned x Rz(90), the arc standing in the call's YZ (forward / up) plane round its point; an impact streak
  (sys_attack_impact) kept as called (flat). The down air's Sonic arcs: turned with the move (v3.0's 180 degrees about X
  at the hip: Y = 2 x hip - Y, Z = -Z, the turn Rx(180) x Sonic's).
- His MHUR melee: the notify's socket (effectjointroot = jointroot, socket rotator (90, 90, 0)), its offset and rotator,
  composed in UE (FRotationMatrix; umodel's Y-mirrored space for the skeleton) on the built motion's own RotN at the
  Smash frame of the notify (`cementoss_mhur_timing.real`), then put relative to TransN (offset; turn as Rz Ry Rx).
- Previews: `previews/arcs.png` (each move's arcs drawn solid on his pose: placement only).

### The face (ue4_config.json `keep_late`, ue4_fighter.py, tools/cementoss_face.py)

- **Bones**: v1 folded MHUR's 70 face bones into `face` (bar the eyes and jaw). Now kept, after v1's 81 bones (their
  indices, the joint table and every earlier file unchanged): the 20 eyelids, 8 cheeks, 16 lips and the 8 alternate-
  geometry bones (eyetype_A-D, facetype_X, mouthtype_A/B, wrinkle), with their psk weights: 133 bones (Or F1 134), every
  costume (all six MHUR models share one face rig, checked: bind locals equal). Not kept: the 10 eyebrow bones, nose_A,
  U_teeth, tongue_A/B (no vertex on them) and T_teeth (284 vertices, never moved by any face animation). No compromise
  was forced by the budget.
- **What MHUR's face animations hold** (Animation/fa, against the bind): fa000_FaceIdle (3 s: eyes and eyelids, one
  blink at 1.17 s), fa006_FaceAct001 (eyelids closed, cheeks and lips: the emote smile), the lip poses fa100 - fa105.
  **fa001 - fa005, fa007, fa008 (FaceAttackPre, FaceAttack, FaceDmgWeak / Strong, FaceDeath, FaceAct002 / 003) move no
  bone**: MHUR makes those faces by geometry swaps: the type bones' alternate plates (in the mesh at 0.01 scale, so
  folded to a point: x 100 gives angry eyes A, narrowed B, one eye shut C, closed D, the shouting face X, an open mouth
  A / closed B) and the material hide flags (ANS_MaterialVisiblity HideA / HideB on fa001 - fa004: face_A_HideA,
  face_B_HideB). Which plate each expression shows is set at run time (no scale track in the animations; no type-bone
  name in the face AnimBPs' name tables, ABP_Ch101 / ABP_Ch000): not found in the uploads. So they are not keyed. **The user's decision**: show those faces by scaling the
  type plates by look (e.g. FaceAttackPre / FaceAttack -> eyetype_A + mouthtype_A, damage -> eyetype_C, death ->
  eyetype_D, all keyed from the bones now in place), or leave them.
- **Keyed** (`cementoss_face.py motions`): the blink, MHUR's FaceIdle (eyelids, eyes) in A00Wait2 / A00Wait3 (Smash
  blinks in its waits: Mario's eyelid pac blinks in Wait2 / 3 only), a stretch of it with the blink in the middle;
  FaceAct001 at MHUR's ANS_FacialAnimation windows (blends 0 in MHUR: a cut): the side taunt (em007 0.134 s + 0.454),
  the down taunt (em003 0.886 + 0.747), the third win (em008 0.630 + 1.691). The up taunt's window is FaceAttackPre (no
  bones). A face bone's local in his skeleton is MHUR's UE local (x 0.13), so the psa keys go in as they are.
- Checked: his posed face against MHUR's own (the psk skinned in UE by the same pose) vertex for vertex: eye / eyelid /
  lower-face materials within 0.06 units at the blink, 0.02 at FaceAct001 (`cementoss_face.py preview`,
  `previews/face_preview.png`); every costume (`previews/costumes.png`).

### Approximations (v3.2)

- The arc's look: Smash's arc shader and its sweep texture, not MHUR's uvscroll material (MHUR's texV_sp sweep of a
  mist mask, its distortion normal); MHUR's HDR colours as the hue (each over its brightest channel) and the light added
  (alpha x that channel, at most 1), drawn additively; its turn needs the shader's particle rotation.
- The arc in place of a speed line / an impact streak: shapes Smash drew differently (above).
- The voice: SpAction2toH for the silent SpAction1to lines.
- The face: FaceAttackPre / Attack / Dmg / Death not shown (above).

### Tests

- `cementoss_msc_test.py`: 558 / 0 (556 + 2: the L pools and air pools with RandomNoRepeat, each cue's own memory over
  60 picks; the up special's callout once at the start; alpha / gamma updated to the L / Air labels).
- `cementoss_wallrun_test.py`: 0 failed. msc_stack_check: 0 problems (globals 127 / 128).
- `cementoss_cave_test.py`: not re-run (no executable change).
- `cementoss_borrow_test.py`: not run: its sources' motion pacs (`v30dl/src/*/motion`) are gone.
- Every package file rebuilds byte for byte from the committed tools (mscsb, ptcl / efc, effect.bin, both main.pac,
  the voice bank; the models from `cementoss_build.py models`).
- `port_check.py cementoss` over v1 ... v3.1.1 + v3.2: the same 4 errors as before (E12, P1, R1, S33); one new WARN,
  E4 (type-4 meshes that move only with their bone): the vanilla PtcCommonAttackArc's emitters have the same fields
  and shaders (it would flag them too).

Rebuild (over v3.1.1's KF; MARIO_C00 = Mario's model/body/c00; COMMON = effect/common/common.010d0000.ptcl; V1_FX =
v1's effect/cementoss; V1_SOUND = v1's sound; SONIC = Sonic's effect.bin; V1_RESULT = v1's bodyresult/main.pac):
```
python3 tools/cementoss_sound.py V1_SOUND ASSETS OUT/sound
python3 tools/cementoss_build.py msc KF/fighter/cementoss
python3 -I tools/cementoss_build.py models SRC MARIO OUT --empty EMPTY          # 133-bone skeletons (c00 - c07, l = c)
python3 -I tools/cementoss_face.py motions SRC OUT/model/body/c00/model.vbn KF/.../motion/body/main.pac OUT/body.pac \
    V1_RESULT OUT/result.pac
python3 -I tools/cementoss_face.py preview SRC OUT/model/body/c00 OUT/body.pac OUT/result.pac face.png
python3 -I tools/cementoss_fx.py build ASSETS COMMON V1_FX OUT/effect/cementoss          # entry 0x16 = 0x03480016
CEM_MARIO_C00=MARIO_C00 python3 -I tools/cementoss_fx.py scripts KF/.../effect.bin OUT/effect.bin \
    KF/.../motion/body/main.pac OUT/model/body/c00 SRC SONIC --id 0x03480016
```

## v3.1.1 (`scratchpad/cementoss_v3_1_1.zip`, over v3.1): the skill HUD fades, 3D stairs, beta's wall joined

The user, after v3.1: the skill HUD should "fade similarly to fighter icons / emblems do when characters are near the
same space"; "the stairs look really 2 dimensional"; "Beta's wall into the Z axis and sometimes X look like they do not
connect to each other".

### In game: check these first

1. **The skill column fades** when any fighter (his own included) stands behind it: down to 20 % of its 75 % over 10
   frames, back up over 10 when they leave, as the damage panels do; and with his damage panel when the game fades
   that. Two things only the game can confirm:
   - the column's screen rect is read from its clip's world matrix (cemhud_mc +0x5C ...) and compared with the game's
     own projected fighter point, assuming both are in the same (1920 x 1080 flx stage) space, as the game's own panel
     test assumes for its `area_mc` rect. If the column fades with nobody near it, or never, this is the cause;
   - the world matrices are the flx draw's: possibly one frame old when read (the panel doesn't move, so harmless).
2. **The stairs** read as 3D steps (tread, riser, sides lit apart; the cement texture on every face) and are 65 deep
   into the screen (the slab's depth): say if they should be narrower.
3. **Beta's wall**: a run into / out of the screen is solid (sections turned along it), corners closed, and on a slope
   or by a step the sections reach into the ground instead of floating at one end.

### The skill HUD fade (executable exe_v46z_gkb21_cem10, cem9 + the cave rebuilt; sha1 281cae6c...)

The game's own fade, read in the executable (vanilla v288 addresses):
- InfoGadgetDmg's update `0x02661808`, each frame, for each panel slot: every player's fighter position
  (`0x02E4FB54(&pos, [0x102F7024], entry, -1)`, the object's vt+0x224) projected to the screen
  (`0x03024C84(&x, &y, &pos, 0, 0, 0)`, ints) and tested inside the slot's rect (slot +0x23C {x0, x1, y0, y1},
  inclusive: `0x03094F28`); and every off-screen bubble (InfoGadget `[[P]+0x75C]`, +0xC0 + 0x740 x player: on at +0,
  +0x710 clear, its rect +0x6F0) for an overlap (strict: `0x03094ED8`). Any: fade out (slot +0x24C = 1), none: fade in
  (2), then `0x02661674`.
- The rect: the panel's own `area_mc` box in dmg.flx (an image `com_area_N`, 32 x 32, scaled 9.4 x 6.4 / 8.3 x 5.1 /
  14.4 x 6.9 / 13.3 x 6.9 in the four layouts), set once by the flx callback `0x02666D04` (registered under
  "com_area_%d" at `0x0265E71C`): its world matrix's scale x half the size around its translation. No padding past
  it: the area is the panel's authored box (about its body; the panel's graphics overhang it a little).
- The fade `0x02661674`: slot +0x250 (1.0 at the start) steps (1 - min) / frames a frame toward min (out) or 1 (in);
  min and frames are `param/ui/damage_info_param.bin`'s (its struct at `0x10576970`, built by `0x030944D8` / read by
  `0x030941DC`: +0x2E8 = 0.2, +0x2EC = 10 frames: 0.08 a frame). Alpha = fade x 100 (`0x032CDF6C`) on +0x60, face_mc,
  mark_mc and ko_mc. cemhud_mc is their sibling in the panel sprite, not their child, so it doesn't inherit it (colour
  transforms compose multiplicatively down the tree: `0x034039D8` / `0x032CA648`).

`cem_panel` (tools/cementoss_cave.c `cem_fade_step`): the column's screen rect = cemhud_mc's world matrix (clip +0x5C a,
+0x68 d, +0x6C / +0x70: the matrix the game's area rect is made from) around COL_BOX (its 4 slots' bases, pictures and
marks in cemhud_mc's units: x -150 .. 170, y -266.5 .. 154.5); the same two tests with the game's own calls; its own
fade stepped at the param's rate; alpha = 75 x the lower of its fade and the panel's (slot +0x250): the panel's fade
followed without a double fade. All 4 entries together (the colour is cemhud_mc's). A new fighter in the slot starts
shown. The diff against cem9: the cave region 0x04BF803C - 0x04BFAA54 and the same four hook sites re-pointed
(0x02D47B28, 0x02FF4F18, 0x04B97920, data 0x10087214); nothing else.

### The stairs (tools/cementoss_build.py `stairs_polys`, `step_mesh`)

Why they looked flat: v3.1 squashed the 500 x 500 x 50 cm slab mesh to 18 x 4.2 x 6 with its smooth corner normals
(every vertex (0.88, 0.34, 0.34)-like) divided by the target sizes instead of the scale factors: a side face's normals
pointed mostly along the run and swung 45 degrees corner to corner, so each step shaded as one smooth blob and the
camera-facing sides as one flat sawtooth (`previews/stairs_3d.png`, bottom row); its UVs were the slab's own, squeezed
(a side face showed a 0.5 x 0.025 strip of the texture over 4.2 x 6 units) and the same on every step. Now each step is
the slab mesh re-cut to its box (its 2.5 cm chamfer kept at his scale, not squashed), flat-shaded (each face its own
normal: tread, riser, sides and chamfers lit apart), the cement texture box-mapped per face at the slab block's own
density (MHUR's tiling (2, 1) over 500 cm), each step its own offset into it, backface culling as before (every
triangle counter-clockwise from outside). Depth: the slab block's (500 cm x 0.13048 = 65.2; v3.1 18). The other
blocks don't share it: the pillar, wall and slab keep MHUR's authored normals at an even scale across them. Collision
unchanged (the ramp line). Previews: `previews/stairs_3d.png` (the game camera, a 3/4 view, a close 3/4 view; v3.1 below).

### Beta's wall joined (cementoss.c `cem_b_section`, cemwall: tools/cementoss_articles_msc.py `cw_*`, model variant 1)

Why it came apart: every section was drawn along the stage (26.9 long, 15.1 deep: SM_ef_Ch101_wall_00's 330 x 184.5
cm at 0.13048 x 0.625), also in a run in / out of the screen, where the cells are 24.06 apart: 15.1-deep sections 24.06
apart, 9 open between each (an article can't be turned after it is made: 0x2717 did nothing in game, v2.4). And at a
corner, even turned, the grid leaves 3.08 open (a section reaches 13.45 along its run, 7.53 across it). On a slope /
by a step a section stood on the ground under its centre, its downhill end floating.
- A section in a Z run (direction 3 / 4) uses cemwall's variant 1 (motion 1, the L2 slot freed by the level cut): L1's
  section turned a quarter about Y in the model (`block_polys` turn 'q'); its cracked copy is variant 4. Its collision,
  hitbox and detectors are its depth wide (15.05), and it has collision while it crosses the stage plane (|Z| under
  13.45).
- Every run after a corner is drawn 4.5 (`cem_b_corner()`) back toward the corner it began at (the whole run, so its
  own sections keep their 2.85 overlap): corners overlap by 1.4. MHUR's generator moves its corners too (RIGHT / LEFT
  offset the point by half the block's thickness and half a step: mhur_exe_values.md 5). The cells, floor tests and
  steering stay on the grid. MHUR's joining section (two points over 230 cm apart) isn't used: the corners close
  without it, and the article cap (16 cemwall, in the executable) has no room for joiners of 3 walls.
- The model reaches `cw_sink` below its base: down to the lower ground under its two ends (a probe each, from 6 above
  its base to 10 below; an end over nothing doesn't count) plus 1 into it; its top stays at base + height. Only the
  model (and its hitbox / detector, offset to match): its collision keeps its base, where the support probes start.
- The straight run along the stage was already joined (2.85 of overlap); unchanged.
Previews: `previews/walls.png` (straight, turning into the screen, in-along-out, over a slope and a step, from a 3/4
camera; the slope from the game's camera too; v3.1 above).

### Tests

- `cementoss_cave_test.py cem9 cem10 --over cave9_args.txt`: 117 / 0 (103 earlier + 14: the column's rect from its
  matrix; 75 with nobody in it; a fighter inside: 69, 63 ... 15 over 10 frames, held; out: back up the same; on the
  rect's edge counts; his own fighter counts; the panel at 0.5: 38, and with both the lower, never under 15; an
  off-screen bubble over it fades it, one flagged off or only touching doesn't; a new fighter starts shown; Mario's slot
  untouched).
- `cementoss_msc_test.py`: 556 / 0 (534 + 22): beta's consecutive sections meet (footprint overlap >= 1 both ways)
  straight right / left, into and out of the screen, X -> Z -> X, behind the start, a U, round him; the wall article:
  motion 1 and a 15.05-wide collision for a turned section crossing the plane, none behind it, 26.91 along the stage;
  the slope sink (the model from 3.7 below, its top kept, its collision from its base); 1 into flat ground.
- `cementoss_wallrun_test.py`: 0 failed. msc_stack_check: 0 problems (globals 127 / 128 his, 50 / 128 cemwall).
- `cementoss_borrow_test.py`: not re-run (none of its inputs changed: motions, scripts, params).
- `port_check.py cementoss` over v1 ... v3.1 + v3.1.1: the same 4 errors as over v1 ... v3.1 (E12, P1, R1, S33).

Rebuild (over v3.1's KF):
```
python3 tools/cementoss_cave.py --rpx CEM9.rpx --over CAVE9_ARGS.txt --out CAVE10_ARGS.txt
python3 tools/rpx_patch.py CEM9.rpx CEM10.rpx $(cat CAVE10_ARGS.txt)
python3 tools/cementoss_cave_test.py CEM9.rpx CEM10.rpx --over CAVE9_ARGS.txt
python3 -I tools/cementoss_build.py articles SRC MARIO OUT      # cemslab / cemwall model.nud
python3 tools/cementoss_build.py msc KF/fighter/cementoss
python3 tools/cementoss_articles_msc.py --compile KF/fighter/cementoss
python3 tools/cementoss_preview.py stairs OUT/ OUT.png V31_ART/; python3 tools/cementoss_preview.py walls OUT/ OUT.png
```

## Status: v3.1 (`scratchpad/cementoss_v3_1.zip`, over v3.0): up special = cement stairs

The user's design (design.md "Up special"): while special is held, stairs build diagonally his way and he (and
everyone standing on them) rides them; stick up / down = up / down; ~walk speed, 2 s of building, they stay 3 s
after, breakable, 14 s cooldown on a 4th HUD entry, quick end (Fall in the air). Corrections: MHUR's special action
plays only for the START, then his walk while riding; the stairs start at the montage's effect notify.

### In game: check these first

1. **Riders carried along the stairs (standing / walking / attacking).** An opponent standing on the stairs while he
   holds should drift along them with him at about walk speed (up the stairs, or down after a stick-down), with their
   own walking / attacks on top; one who walks off their end isn't carried any more. This is the executable's belt
   (below): the game's own moving-ground carry, proven for the Parabeetle and his rising pillars, but never tried on a
   line that doesn't move. If riders aren't carried, say whether standing, walking or attacking ones differ.
2. He rides them himself (the same belt), walking in place on the steps; stick down turns him and carries him down.
3. In the air: the stairs pass just under his feet and he lands on them for the ride; off them he falls (Fall).

### MHUR data used

- `sp000_SpecialAction0`'s montage (`fighters/cementoss/mhur_timing.json`, read with tools/cementoss_mhur_timing.py):
  AN_ProjectileNotify (generator WrappedSpecial) at 0 s, ANS_AttackAnimSpeed x2 from 0.033 to 1.333 s,
  AN_ReturnToNormal 0.778 s, AN_AttackEnd 0.889 s. Smash frames: the stairs start at once (frame 0), the ride / cancel
  at 24 (`cem_u_start()`), the motion is 49 frames (`D02SpecialHi` / `D02SpecialAirHi` in motions.json, "mhur": MHUR's
  real speed).
- MHUR's own special-action bullet (DB `Projectile/Bullet/Ch101/Special.json`, `BPB_Special`) is ONE cement block
  (SM_ef_Ch101_wall_03, grows 1 s, lasts 20 s, HP 1000): not stairs. The stairs are the user's design; their
  numbers are the design's defaults (40 degrees, walk speed, 2 s, 3 s); the steps are MHUR's slab mesh
  (SM_ef_Ch101_wall_02) and his L1 cement material (no new art).
- The HUD entry's picture: `T_ui_SpecialSkill_Ch101` (the special-action icon).

### Executable: exe_v46z_gkb21_cem9 (cem8 + the cave rebuilt; sha1 95eac247...)

`tools/cementoss_cave.c` (`cementoss_cave.py --over cem8's cave_args.txt`: built over cem8 seen as it was before its
cave, the new cave replacing it word for word). The diff against cem8: the cave region 0x04BF800C - 0x04BFA50C (2360
words) and the same four hook sites re-pointed (0x02D47B28, 0x02FF4F18, 0x04B97920, data 0x10087214); nothing else.
- **CEM_OP 4, a ramp**: one floor line (attribute 0x800, not drop-through: his stick-down walks down it) from
  (CEM_X0, CEM_Y0) to (CEM_X1, CEM_Y1) as written, made left to right so its normal is up; grown by moving its points.
- **CEM_BELT (0x0F0003E6)**: the ramp's belt, units a frame along it. Each frame (with CEM_OP 4) every vertex is
  first teleported (0x02D5D5F0: previous = current, nobody carried) to its place less the belt, then vertex-moved
  (0x02D5D668: previous = current, current = place) back to it: the line stays put, but its vertices' previous
  positions lie the belt behind, which is how a moving ground looks to the fighters' ground correction (riders follow
  current - previous). A conveyor out of the game's own moving-ground carry: everyone standing on it, whatever their
  status, their own movement on top.
- **CEM_HUD_U (0x0F0003E5)**: the 4th HUD word (64 x the cooldown left, 0 - 100); `cem_panel` sends `cem_sk3_mc`'s
  picture (dimmed while the cooldown runs) and its bar (`cem_sw_mc`, the cooldown left).
- user_entry 0x3E5 / 0x3E6 checked unused by every hook / tool / doc / alias in the repository; the hook now takes
  0x3DB - 0x3E6 (Line_Test's 0x3D0 - 0x3DA unaffected).
- `cementoss_cave_test.py cem8 cem9 --over cave_args.txt`: 103 checks, 0 failures (the ramp's line, normal, attribute,
  rays from above / the solid-ground ray / nothing from below, growth, a left-built one; the belt: the line kept, every
  previous position the belt behind, + / - / 0, during growth the belt only; removal; the 4th HUD entry; every earlier
  check). Not unicorn-tested: a fighter object following it (the game's fighter ground correction).

### The stairs (cemslab's mode 6: tools/cementoss_articles_msc.py `st_*`; model tools/cementoss_build.py STAIRS)

- Made by his up special (code 6, base under his feet, rising his way); cemslab's motion 1 (the L2 look's slot,
  unused since the level cut) shows them: 24 steps (Step0N - Step23N, joints 0x7D0 + 13 + k), each MHUR's slab mesh
  scaled to a tread 5.5 along a 40-degree line (run 4.21, rise 3.54), 18 across, 6 deep, its top through the line at
  the tread's middle; a step shows once 30 % of it is built. Preview `previews/stairs.png`.
- Each frame it reads his VAR_27: 100 + 1 (building) + 2 x direction (1 up, 2 down); 100 = stopped; values under 100
  (another article's spawn parameter) are ignored; his status leaving 0x154 stops it too.
- Building: 1.1 a frame along the line (`cs_belt()`, = his `cem_stairs_push()`: his walk speed), at most 132 (24
  steps, 2 s), cut short at a wall / ceiling (the free length along it, Line_Test). Its collision: the ramp (CEM_OP 4)
  from the base to the built end; its belt +1.1 up / -1.1 down while he rides, 0 otherwise.
- Stopped: no belt, it stands 180 frames (3 s), then crumbles (its collision off at once, the steps gone top down
  over 20 frames). Breakable as the slab (its detector along the line, his and others' attacks; 26.7 health). Not
  counted with the slabs (their cap of 3), no support rule (it stands where he built it).

### His up special (cementoss.c "v3.1"; status 0x154, was Super Jump Punch)

- Start: motion 0x221 (ground) / 0x225 (air): MHUR's special action at MHUR's speed. The stairs at once: on the
  ground from his feet; in the air passing 0.5 under his feet, starting 4 behind him.
- Held through the start (24 frames): the ride. WalkFast at rate 1 (his walk speed = the belt's); stick up / down
  switches up / down at any time (he turns to face the way; the belt reverses). His own walk only at the stairs' foot
  (to step onto them going up); on them the belt carries him. In the air the ride starts by putting him on the ground
  situation over the stairs (StatusModule 2, 0); if the game finds no ground there, he is in the air: Fall.
- The stairs build while held, 120 frames at most from the start.
- Released in the start: 15 more frames of building (about three steps), then it ends at the start's cancel (24)
  or when they are built.
- The end: on the ground 5 frames (`cem_u_lag()`) then Wait; in the air Fall (**not special fall**: the user's "act
  out of it quickly"). **Exploit note** (flagged for the user): he keeps his jumps and can make a platform off-stage
  to land on; the 14 s cooldown limits it.
- Cooldown 840 frames (14 s) from the move's end (its status end, by any route), counting outside the move; up special
  does nothing while it runs (`global26 = cem_can_u`, and the jumpsquat's own up special check); a KO resets it.
- His scripts for `SpecialHi` / `SpecialAirHi`: emptied (Super Jump Punch's hitboxes, flags, effects and sounds gone;
  the stairs' effects / voice come with v3.2).
- Globals: 127 of 128 (`cem_u`: the building frames, released, direction, which way the stairs rise); the cooldown in
  `cem_v30`'s bits above 512 (its v3.0 fields unchanged).

### HUD (tools/cementoss_hud_flx.py `UP_ENTRY`)

A 4th entry, `cem_sk3_mc`, on top of the column (above alpha), so the column's bottom-left corner by the portrait
stays put: MHUR's slot base, the special-action picture (one frame), the cooldown bar (MHUR's dark red, as the
reload bars). `UP_ENTRY = False` rebuilds v2.8.1's file byte for byte. Changed: dmg.flx, texlist.lst, img-00137.nut
(the picture's cell). Preview `previews/hud_p1.png`.

### Sm4shCommand

CEM_OP's new value 4, CEM_BELT and CEM_HUD_U in the help (New Commands overview, Float_Var_Compare / SET_FLOAT) with
an example each (a 40-degree ramp with a belt; the up special still cooling down), aliases (Aliases/variables.txt),
Events.cfg regenerated; the examples compile and round-trip (SALT / Sm4shCommand v1.7.20's build). ModAnimNames:
cemslab1's comment (the stairs). Data files only: no exe rebuild (`OPTIONAL_Sm4shCommand/`).

### Tests

- `cementoss_msc_test.py` (534 checks, 0 failures) v31_tests: the start (spawn, motions, the air's base), the ride at
  24, building / direction states, his own walk only at the foot, stick down / up (turns), 120 frames of building, the
  ground end (5 frames, Wait), the air (Fall when no ground; landed: the ground end), releases in the start (15 more
  frames), the cooldown (840, refused, HUD word, not counting in the move, a KO resets), cem_v30's packing; the
  stairs article: motion 1, the ramp per frame, growth 1.1 / frame, belt +-1.1 / 0, the cap 132 (24 steps), stopped ->
  stands 180 -> crumbles and goes, rising left, his status over -> stops, another spawn's parameter ignored, a wall in
  the way.
- `cementoss_wallrun_test.py`: 0 failed. `cementoss_cave_test.py`: 103 / 0. msc_stack_check: 0 problems. `port_check.py
  cementoss` over v1 ... v3.1: the same 4 errors as before v3.0 (E12, P1, R1, S33), nothing new.

## v3.0 (`scratchpad/cementoss_v3_0.zip`, over v2.9): nine normals from other fighters

The user's list: Ness's up air (angle 350, more hitstop), Sonic's up air as his down air (turned head up / legs down, a
legs sweetspot that bounces him and launches up, a feet sourspot that spikes weakly), Villager's neutral air, Peach's
jab 1 / 2 as his pummel, Ganondorf's down tilt with less startup, Incineroar's back throw, Roy's forward throw,
Bowser's down throw (more knockback), Donkey Kong's up throw. Tool: `tools/cementoss_borrow.py` (motions / scripts /
params / sheet), tests `tools/cementoss_borrow_test.py` and `cementoss_msc_test.py` (v30_tests).

### Sources

| move (his slot) | source | where from |
|---|---|---|
| up air (AttackAirHi, LandingAirHi) | Ness C05AttackAirHi / LandingAirHi | vanilla `fighter/ness` (main.pac, game / effect / sound / expression.bin, model.vbn / jtb, vl) |
| down air (AttackAirLw, LandingAirLw) | Sonic C05AttackAirHi / LandingAirHi | vanilla `fighter/sonic` |
| neutral air (AttackAirN, LandingAirN) | Villager C05AttackAirN / LandingAirN | vanilla `fighter/murabito` |
| pummel (CatchAttack 0x76 / CatchAttack2 on 0x5B) | Peach C00Attack11 / C00Attack12 | vanilla `fighter/peach` |
| down tilt (AttackLw3) | Ganondorf C02AttackLw3 | vanilla `fighter/ganon` |
| forward throw (ThrowF) | Roy E01ThrowF | vanilla `fighter/roy` |
| down throw (ThrowLw) | Bowser E01ThrowLw | vanilla `fighter/koopa` |
| up throw (ThrowHi) | Donkey Kong E01ThrowHi (the normal throw, not cargo) | vanilla `fighter/donkey` |
| back throw (ThrowB) | Incineroar `throw_b` | **Ultimate's own files**, not the port's output: the user's `gaogaen.zip` (`motion/body/c00/e01throwb.nuanmb`, `model/body/c00/model.nusktb`, `motion_list.bin`; byte for byte the same as `$S/lowmodels/src/ult/gaogaen`'s), the smashline dump (WuBoytH/SSBU-Dumped-Scripts `smashline/gaogaen/gaogaen/ThrowB.txt`) |

Vanilla files came out of the user's Smash 4 dump by range reads (no whole download), Ultimate's out of `gaogaen.zip`
the same way; none are committed.

### Motions (`cementoss_borrow.py motions`)

His Mario-derived motions are Mario's world rotations on his bones (his bone frames are Mario's turned onto his
limbs). A source's bind isn't Mario's, so each standard bone's world rotation is first made "Mario's at that moment":
`W_mario(t) = W_src(t) . inv(R_src_bind) . B . R_mario_bind`, B the smallest turn taking Mario's bind direction of the
bone onto the source's. A limb then points where the source's does and twists as the source's twists. Positions come
from his own bone lengths; TransN / RotN / HipN / ThrowN go about TransN x (his hip height / the source's): Ness 2.53,
Sonic 1.37, Villager 2.97, Peach 1.21, Ganondorf 0.84, Roy 0.98, Bowser 0.93, Donkey Kong 0.84, Incineroar 1.06. The
source's world rotations are taken by polar decomposition: Sonic's landing squashes his bust (x0.27) and Incineroar
stretches his limbs (to x1.45, Ultimate's way). He turns as they do but isn't scaled.
- **Down air**: Sonic's up air flips him forward (torso pitch 43 -> 196 degrees by frame 4), kicks upside down, then
  flips on round to upright (frames 34 - 48). Both half-turns are taken back out about the side axis through his hip,
  following the torso's own pitch, so his torso stays head-up (-5 to 42 degrees the whole move). The scissor's legs are
  spread front / back at 4 - 11 and chop straight down together at 14 - 16. His frames 0 and 54 are Sonic's own pose,
  upright, so the move still meets the jump before it and the fall after it. Preview `previews/down_air.png`.
- **Down tilt**: Ganondorf's frames 0 - 10 (the wind-up to the first hit) are played in 7 frames (70 %, slerped), the
  rest as Ganondorf's: 43 frames for 46.
- **Pummels**: Peach's jabs, 38 frames each (the animations' length: the status ends at the motion's end), ThrowN kept
  from his own CatchWait every frame, so the held fighter stays where his grab holds them.
- Fingers keep their bind pose (the sources' hand poses aren't carried).
- TransN keeps the source's own offsets, which net to zero by the end: the down tilt reaches 7.3 forward, the back throw
  -6.0 to 8.2. Whether the game moves him by them depends on Mario's motion-table flags for those kinds; either way he
  ends where he started.

### Scripts (`cementoss_borrow.py scripts`)

Each script is the source's own, with:
- its joints moved to his (model.jtb table 0, by bone name);
- bone-attached sizes / offsets x the limb's ratio (legs, arms, else the hip ratio), sizes clamped to x0.8 - x1.5
  (Ness's 7.2 head hitbox x 2.53 would be 18 wide; Ganondorf's leg x 0.7 too thin);
- sounds only where common (bank 0), voices replaced by his attack voice pick `0x80000007` (his MHUR pool), a dropped
  fighter sound replaced by a common swing (`0x35` light, `0x36` 8 % and up) or his landing sound `0x2001C`;
- effects only the common ones (`0x100xxxx`); the down air's are mirrored about his hip (head up), the others are
  Sonic's / Ness's own and left out;
- expressions (rumble, slope, quake) as the source's.
Every hitbox's cement mark (VAR_23) is added (v2.3's `cement_marks`).

| move | game script (his) | from |
|---|---|---|
| up air | frame 8 - 12, HeadN (X 8.6 up the head), 13 %, **350 deg**, KBG 109, BKB 13, size 10.8, **hitlag 1.5** (x1.5); landing flag 8 - 27 | Ness; angle / hitlag the user's |
| down air | 10 - 12: link hits on the thighs / shins (3 %, 280 deg, FKB 90) and feet (3 %, 298, FKB 120) = Sonic's first hit (100 / 118 turned 180 with him); `Hit_Reset` at 14; 14 - 15 the chop: **sweetspot** thighs (LLegJ / RLegJ, X 1.8, r 3.6) + shins (LKneeJ / RKneeJ, X 1.4, r 2.6) 6 %, **85 deg, KBG 65, BKB 66**, hitlag 1.3, IDs 0 - 3; **sourspot** feet / lower ankles (LFootJ / RFootJ, X 0.6, r 3.0) 4 %, **280 deg (a spike), KBG 40, BKB 20**, hitlag 0.8, IDs 4 - 5 (the lower ID wins where both reach); landing flag 5 - 16 | Sonic's frames, damage (3 / 6) and BKB 66; positions on his legs, the sourspot's values and both hitlags mine |
| neutral air | 3 - 10: HipN (size 7.5) + both hands (5.4) 9 %, 361, KBG 100, BKB 20; 11 - 23: 5 % (6 / 4.5); flag 3 - 26 | Villager |
| pummel 1 / 2 | frame 2 - 3: a pummel hitbox (Special_Hitbox at TransN +10 up / +10 ahead, size 5, 361, FKB 30, clank off, NoGrabRelease) of **2 % / 3 %** | Peach's jab 1 / 2 damage and hit frame; the hitbox is Mario's pummel's |
| down tilt | **frame 7** (Ganondorf's 10 x 0.7) - 9: RKneeJ / RLegJ, 13 %, 80 / 70 / 60 deg, KBG 100, BKB 30, trip 0.35, sizes 3.8 / 3.8 / 2.4 | Ganondorf |
| forward throw | 5 %, 45, KBG 45, BKB 70; release frame 15 | Roy |
| down throw | 2 %, 50, **KBG 100** (Bowser's 80 x1.25), BKB 90; the slam's bystander hitboxes 45 - 46 (10 %, WaistN / HeadN, 8.9); release 56 | Bowser |
| up throw | 9 %, 90, KBG 50, BKB 70; release 14 | Donkey Kong |
| back throw | **14 %**, 47, **KBG 43, BKB 110**, facing back (4); release 30, Reverse_Direction 50 | Ultimate (below) |

**The back throw, value by value against the dump** (tools/ultimate_acmd.py's Translator, then checked by hand):
- `ATTACK_ABS(THROW, 0, 0.0, 47, 340, 0, 57, ..., ATTACK_LR_CHECK_B)`: 0 %, 47 deg, KBG 340, BKB 57, launched backward
  (Throw_Specifier FacingRestriction 4).
- `ATTACK_ABS(CATCH, 0, 3.0, 361, 100, 0, 60)`: the catch's 3 %, 361, 100 / 60 (Kind 1).
- Frame 28 `ATTACK(1, 0, top, 14.0, 32, 80, 0, 60, 7.0, (0, 2.7, 2.6)-(0, 2.7, -3.0), 1.3, ...)` with
  `set_catch_only_all`. Its disable_hitlag argument is true, so it gives no hitstop. It touches only the held fighter.
  Smash 4 has no catch-only hitbox (a NoGrabRelease one would hit bystanders too), so **its 14 % is folded into the
  throw**: the throw's damage, applied at the release (frame 30, 2 frames after Ultimate's 28). To keep Ultimate's
  launch (0 % with KBG 340 / BKB 57, on a percent that already includes the 14): `((p/10 + p d/20) 200/(w+100) 1.4 + 18)
  kbg/100 + bkb` with d = 14 needs KBG 340 x 0.1/0.8 = 42.5 and BKB 57 + 18 x (3.4 - 0.425) = 110.55, so **KBG 43 /
  BKB 110**, within 0.42 % of Ultimate's launch for weights 60 - 140 at 0 - 200 % (tested).
- `ATK_HIT_ABS` at 30 (the release, Throw_Applier on ThrowN); `REVERSE_LR` at 50 (Reverse_Direction).
- Cancel 52: motion_list `throw_b`'s extra byte 2.
- Ultimate's throw_b has no status code of its own (the common throw status, which is his as well: Mario's Throw
  status functions are the same as Bowser's, Donkey Kong's and Roy's, compared in their decompiled MSC).
- Sound / expression from the dump's, by hand (Ultimate's names have no Smash 4 ids): the grab swing `0x120` at 1,
  his voice at 15 (vc_gaogaen_attack06's frame), `0x121` at 18, the slam `0x127` at 28 (se_gaogaen_throw_mat); effects
  sys_atk_smoke (`0x1000020`) at 22, sys_crown (`0x1000008`) at 28 (reference/ultimate_sys_effects.json); rumble 0xD
  and quake 5 at 28 (rbkind_attackm / CAMERA_QUAKE_KIND_L: reference/ultimate_sound_map.json).
- Left out: CHECK_FINISH_CAMERA (no Smash 4 command), Incineroar's own sounds (se_gaogaen_*), the react sound.

### Params (`cementoss_borrow.py params`)

| | value | from |
|---|---|---|
| cancel (vl group 1 byte 2) | up air 42, down air 40, neutral air 36, down tilt 33 (36 - 3), forward throw 32, back throw 52, up throw 44, down throw 85, second pummel (0x5B) 0 | the sources' vanilla vl files (Ness / Sonic up air / Villager / Ganondorf / Roy / DK / Bowser), Ultimate's motion_list (back throw) |
| landing lag (fighter_param) | neutral 14, up 14, down 11 | Villager, Ness, Sonic's up air |
| throw_weight_flags (0x74) | 8 (the down throw slows with heavy fighters) | Bowser's row (12: his up + down throws); Roy's / DK's 0; the back throw's Ultimate flag isn't in the files here: not set |

`fighter_param.bin` is v2.5's (the newest of his) with his row's 0x1C / 0x1F / 0x20 / 0x74 changed (4 bytes). **If a
newer shared fighter_param.bin is installed, apply those four instead of copying the file:**
`python3 tools/fighter_param.py set FILE OUT 0x48 landing_attack_air_frame_n=14 landing_attack_air_frame_hi=14
landing_attack_air_frame_lw=11 throw_weight_flags=8`.

### MSC (cementoss.c, "v3.0" at the end)

- **Pummel**: CatchAttack's main (func_1067) plays `cem_pummel_motion()`: 0x76 (Peach's jab 1) and 0x5B (jab 2: Mario's
  angled-down forward tilt slot, unused by him, its motion.mtable entry renamed `CatchAttack2`) in turn, jab 1 again at
  every new grab (CatchPull 0x36). The grab timer / mashing are the common status's, unchanged.
- **Down air bounce**: Smash 4 can't tell which hitbox of a move hit, so his own hitstop tells them apart. The chop's
  sweetspot gives floor((6 x 0.3846 + 5) x 1.3) = 9 frames, the sourspot floor((4 x 0.3846 + 5) x 0.8) = 5 (Smash 4's
  hitlag). The AttackAir loop (func_319: it runs in hitstop; Greninja's bounce counts there too) starts counting once
  the chop has hit a hurtbox (AttackModule 0x2727 kinds 2, after the chop's Hit_Reset, frame 14 on). When the hitstop
  ends, 7 or more frames = the sweetspot: Greninja's bounce (ControlModule 0x271F, JumpAerial with the back aerial
  jump's motion 0x1E, aerials / specials / footstool off for that jump), **his double jump not used up**. **A shield
  hit doesn't bounce** (the hurtbox kind only); the sourspot never does.
- Tilts out of run / dash, reverse tilts and the edge behaviour are the statuses' (universal mechanics), so the new
  down tilt gets them as the old one did.
- Globals: 126 of 128 (`cem_v30`: the pummel turn, the bounce owed / in it, the chop's hitstop count).

### Tests

- `cementoss_borrow_test.py` (165 checks, 0 failures):
  - every motion's length;
  - every limb along the source's, frame by frame (worst 0.6 degrees, except Bowser's / Incineroar's forearms at 3.7 /
    3.9: their hand sits a little off the forearm's line, not chased down);
  - the down air head-up every frame, its feet below the hip at the chop, its first / last frames Sonic's;
  - the down tilt's frame 7 = Ganondorf's 10;
  - the pummels' ThrowN = his CatchWait's;
  - each throw's held fighter (ThrowN) following the source's path x the ratio up to the release, never under the
    floor, at the source's place at the release, launched the source's way facing either side (light / middle / heavy
    knockback printed);
  - the back throw's folded launch;
  - every script's joints, common effects / sounds and his voice only;
  - the up air's 350 / x1.5, the down throw's KBG, the down tilt's frames, the pummels, slot 0x5B, the down air's
    sweet / sour layout;
  - the cancel frames, landing lags and weight flag.
- `cementoss_msc_test.py` (507 checks with v2.9's, 0 failures) v30_tests:
  - the pummels alternate and a new grab restarts on jab 1 (CatchAttack's main too);
  - the chop's hitstop from the built game.bin (sweet 9 >= 7 > sour 5; the link hits before the Hit_Reset);
  - the bounce at the hitstop's end for 9 / 7 frames, none for 5 / 6, on a shield, before frame 14, or in another
    aerial;
  - the bounce's JumpAerial (motion 0x1E, the terms off, back on once out of it), a plain double jump unchanged.
- `cementoss_wallrun_test.py`: 0 failed. `port_check.py cementoss` over v1 ... v2.9 + v3.0: the same 4 errors as
  over v1 ... v2.9 alone (E12 Mario's custom-move effects, P1 / R1 the Ultimate-only stats / win cameras, S33 on
  v2.6.1's `cem_ride_land`), nothing new.
- Sm4shCommand round trip: all 911 scripts of his four files decompile and compile back byte for byte (SALT /
  Sm4shCommand v1.7.20's build with the repository's Events.cfg). The `CatchAttack2` name and its animation line are in
  ModAnimNames.txt, a data file the exe reads, so the exe needs no rebuild (`OPTIONAL_Sm4shCommand/`).

### Rebuild (over v2.9's KF; SOURCES = the vanilla fighters' files + gaogaen/ as in the tool's help)
```
python3 -I tools/cementoss_borrow.py motions SRC MARIO SOURCES KF/.../motion/body/main.pac OUT/motion/body/main.pac
python3 -I tools/cementoss_borrow.py scripts KF/fighter/cementoss MODEL_C00 SOURCES DUMP/smashline/gaogaen/gaogaen/ThrowB.txt
python3 -I tools/cementoss_borrow.py params VL_V22 VL_OUT PARAM_V25 PARAM_OUT
python3 tools/cementoss_build.py msc KF/fighter/cementoss
python3 -I tools/cementoss_borrow_test.py SRC MARIO SOURCES KF/fighter/cementoss MODEL_C00 VL_OUT PARAM_OUT DUMP_THROWB
python3 -I tools/cementoss_borrow.py sheet SRC MARIO SOURCES PAC MODEL_C00 OUT.png --game GAME_BIN "C05AttackAirLw@10,14:attackairlw"
```

### Not confirmed (not run in game)

- The down air's sweet / sour split by hitstop rests on Smash 4's hitlag formula. Hitting a crouching or
  electric-hitlag fighter changes neither his side nor the 9 / 5 frames, but if both spots hit two fighters in one frame
  his hitstop is the longer, so the sweetspot's.
- Whether JumpAerial's transition terms 0x1F00000A / E / F are status work (Greninja turns them back on itself, and so do
  we, on leaving the bounce).
- How big the sizes look in game: Ness's up air hitbox (r 10.8, x1.5 of Ness's) and Villager's neutral air (7.5 / 5.4)
  come from the x1.5 clamp.
- TransN offsets (down tilt, pummels, back throw) may or may not move him in game (Mario's motion-table flags).
- The CPU AI's attack data (ATKD) is still Mario's moves' (ranges / frames): the CPU may misjudge the new ones.

## v2.9 (`scratchpad/cementoss_v2_9.zip`, over v2.8.1): faster forward air, capped and tracking jabs, held jab hits, lobbed balls

- **Forward air** (the user: "snap to the opponent faster"; "reach them sooner"): through frames 2 - 15, with a target
  in range, his speed toward it is at least `cem_fair_min_speed()` 3.0 a frame (MHUR's momentum when bigger: an air jump
  3.48); the approach stops at their front (`cem_fair_stop()` 12 centre to centre: his front at theirs), in the window
  and after it for the rest of the forward air (the kept speed cut there, `cem_fair_hold_front`). The rest as v2.7:
  pointed at the target every frame, the speed kept after, the roll-off cap hold.
- **Jab cap and tracking** (the user: "clamp speed down past a certain extent and give it tracking in front ... so he
  can't pass the opponent"): his forward speed from a jab (the root motion + the chase) at most `cem_jab_max_speed()`
  1.5 a frame; never past the nearest opponent in front: cut where his front meets theirs (`cem_jab_stop()` 12, inside
  the jab's 22.2 reach); the chase ends there too. Edge-cancelling keeps the speed he has at the edge.
- **Jab hits hold a grounded opponent** (the user: "unable to make a grounded opponent slip off the edge"):
  `Hitbox_Hold(0, 1)` (ground hold, exe_v46y_hold and later: cem8 has it) after jab 1's, jab 2's and jab 3's first two
  hitboxes; not on jab 3's launcher. A grounded victim the hit doesn't launch upward (361 under 60 knockback) isn't
  moved; airborne victims as before; the links hold (no slide at all now).
- **Lobbed balls** (the user: "make the projectiles slightly lob / have gravity"): gravity `cem_ball_gravity()` 0.03 a
  frame a frame from the first step (no fall-speed cap; was MHUR's x 0.0625 from 0.1 / 0.3 s), the aim raised
  `cem_ball_lob_deg()` 6 degrees (never past straight up), the raise faded out from 30 degrees below the horizontal to
  straight down (shots at his feet as before). Speeds (4.35 / 7.07) and the 2 s kept. Straight ahead from his palm
  height: alpha at frames 30 / 60 / 120 at (125, +1.0) / (255, -24.5) / (515, -156.5), gamma (204, +9.2) /
  (415, -7.7) / (836, -122.7) (range, height change). Preview `previews/ball_paths.png`.
- Globals: his MSC 125 of 128 (none added).
- Tests (`cementoss_msc_test.py`, 491 checks, 0 failures; wall-run 0 failed): forward air's speed per frame toward a
  target ahead / above / below at 8 - 80, both facings, never past its front to frame 30; each jab with an opponent
  8 - 60 ahead both facings: never above 1.5, never past their front; nobody in front: the root motion capped; the
  hitstun links (no slide now); Hitbox_Hold on the right hits; an opponent 1 from Battlefield's stage ends / a
  platform's end, either facing: held there by jab 1 / 2 / 3's first hits, the launcher still launches; the balls'
  paths frame by frame for aims 0 / 30 / 60 / 90 up and 45 / 90 down both facings, gamma from above still hits, the
  slab where the path really meets the floor, the ride / lift from a shot at his feet, the spawn at his palm.

## v2.8.1 (`scratchpad/cementoss_v2_8_1.zip`, over v2.8): the skill HUD at 1.75x

The user: "Please reduce the size of the hud" (1.75x, asked). `tools/cementoss_hud_flx.py`: one constant, `HUD_SCALE`
(1.75; was 2.5 since v2.2), scales the whole column (icons, type marks, both bars); its bottom-left corner stays where
the 2.5x column had it (`ANCHOR_SCALE` 2.5: v2.2's placement), so it sits as close to the portrait as before (the same
gap over the portrait's top: 29.0 / 18.3 / 30.5 / 30.5 in the four panel layouts) inside the old column's area: nothing
newly overlapped. The executable (cem8) holds no scale or position for it (only its 75 % opacity, `CTF_HUD`, and the
clips' frames): unchanged. Only `ui/info/dmg/dmg.flx` changes; at 2.5 the builder still gives v2.8's file byte for
byte; the sheet (img-00137.nut) and texlist.lst are unchanged.

| panel layout (dmg.flx sprites 1 - 4) | 2.5x: centre, scale | 1.75x: centre, scale |
|---|---|---|
| 1 | (-57.41, -196.74) 0.7454 | (-90.95, -163.19) 0.5218 |
| 2 (the small 5 - 8 player panel) | (-97.68, -101.52) 0.4708 | (-118.87, -80.33) 0.3295 |
| 3 / 4 | (-51.80, -206.20) 0.7846 | (-87.11, -170.89) 0.5492 |

## v2.8 (`scratchpad/cementoss_v2_8.zip`, over v2.7): no levels

The user: "We're cutting the level-up gimmick"; every special stays at MHUR's level 1 for good (design.md, 412a802).
Gameplay is level 1's, unchanged: the same sizes, damage, shots, reloads and penalties as before (the level
variables were always 1).

- **Removed:** `cem_lv_a` / `cem_lv_b` / `cem_lv_g`, `cem_lv()` and `cem_tier()` (cementoss.c), `cm_level` / `cm_tier()`
  and the per-level switches (the articles), the level digit in the spawn / request codes (now type + 256 x seq /
  surface) and in the HUD word, the "level change" handling in the magazines, the level-picked voice sets (level 1's S
  lines always). Level 1's values are constants: magazines 5 / 1 / 2 shots, reloads 150 / 240 / 540 frames, penalties
  510 / 240 / 720; ball damage 40 / 44, pillar 60, slab 73, wall 125 (MHUR / 7.5); pillar 30.99 x 46.97, rise 60,
  hit 30; slab 65.3 x 6.5, wait 30; wall section 26.91 x 32.60, rise 9; beta 4 sections, ground search 57.07 down;
  health / crack 300 / 100, 200 / 100, 400 / 133 (/ 7.5). Globals: his MSC **125 of 128** (3 free), each article one
  fewer.
- **Not built any more:** MHUR's L2 / L3 block variants (their polygons and their two cement looks): `cementoss_build.py`
  builds level 1's variant and its cracked copy only (the variant numbers kept, the L2 / L3 slots empty; the 4 motion
  slots kept, the article plays motion 0). Each block's model: 8 / 2 / 2 polygons (pillar / wall / slab; was 24 / 6 / 6),
  3 textures (was 9). The per-level data stays below (v2.5 / v2.7 tables) as reference.
- **The skill HUD:** the "Lv." text and its digit (`cem_lv_mc`) are no longer placed (`tools/cementoss_hud_flx.py`);
  the icons, the type marks, the magazine and reload bars stay where they were. Only `ui/info/dmg/dmg.flx` changes
  (its texture sheet and texlist unchanged: the "Lv." / digit cells are left unused). The executable (cem8, unchanged)
  still sends a goto to `cem_lv_mc`, which now finds no clip and does nothing (`hud_goto` checks for none); its level
  from the word is 0 -> 1: the icon's frame 1, as before.
- No card / menu code existed (the only v3 mention, a comment about a level menu, is gone).
- Tests: the level cases dropped (damage by level, maxima / reloads by level, the level-up reload, HUD level, alpha /
  gamma M lines, L4 / L9 pillar ride and slab lift); level 1's kept. `cementoss_msc_test.py` 366 checks 0 failures,
  `cementoss_wallrun_test.py` 0 failed.

## v2.7 (`scratchpad/cementoss_v2_7.zip`, over v2.6.1)

### The jabs' momentum (MHUR's root motion and chase) and edge cancel

- **Root motion** (MHUR's montages move him by the clip's Root bone, `bEnableRootMotion`; his Smash motions have that
  travel left out): every frame of a jab his energy 3 speed is the Root track's forward step (`cem_jab_d`, generated
  by `tools/cementoss_jab_root.py` from the psa Root track (MHUR forward = -Y) on the montage's play-rate timing; jab 1
  x 0.5 from AN_SetRootMotionScale's 0.017 s to its 0.5 s one): 14.7 / 17.1 / 15.6 units by the motions' ends (the
  track's last 1.3 / 0.1 / 0.5 fall after them).
- **The chase** (MHUR.exe, READ: `scratchpad/cem2/mhur_exe_values.md` "phase 2"): the jabs' ANS_AttackChase sets the
  speed (its `_enableSetSpeed` default true): 0 (`_initialSpeed` default) -> 1000 cm/s = 2.175 a frame linearly over
  `_speedSpan` 0.2 s (12 frames) from frame 2, toward the nearest opponent in front within 652.4 (the Melee BP's
  target, v2.5), ended when he is past it (`_endDistance` 0) or at the window's end (frames 14 / 11.4 / 12), then
  falling to 0 over `_inertiaSpan` 0.1 s (6 frames; `_clearSpeedAsEnd` default true, `_inertiaRate` 1.0). Added to the
  root motion's step. Not done: the chase's turn toward a target behind him (`_turnTime` 0.3 s; a target in front only).
- **Edge cancel** (the user: "make all jabs edge cancellable and retain their momentum, similar to how our rolloff
  works"): the Attack status (jabs 1 - 3 and the forward-tilt input's jab, `func_244`) is now kinetic 0x6 (the roll's:
  his MSC sets the speed) with ground correction 1 (slides off edges; was Mario's 0xF / 0x9); off an edge it goes into
  Fall (the status's own air check) and its end (`cem_jab_end`, status slot 2) runs the rolls' end code
  (`rolloff_slid_off`, shared with func_381 / 382): the air speed cap off, the speed carried x `rolloff_air_speed_mult()`
  once, held while the stick holds his way (global63 / 64), no landing lag (Fall, not a landing).
- Tests (`cementoss_msc_test.py` `jab_move_tests`): each jab's travel both facings with nobody in front; the chase's
  speeds frame by frame (an opponent 60 ahead) both facings; ended past an opponent 8 ahead then its inertia; none for
  one behind; off an edge in each jab, both facings, stick held / neutral: the roll-off's marks; ending on the ground:
  none.

### Beta's wall at the other blocks' size (the user: "adjust the size of the beta walls to match the other blocks")

The whole wall at 62.5 % of MHUR's real size (the pillars' share, bug 34; it was 30 %), every length from MHUR's own
(cm x 0.13048 x 0.625): a section's height ARiseCement's 533 cm x 最大スケール 0.75 / 1 / 1.4 (DB Unique2 L1 / L4 / L9;
v2.5 had taken L1's as 1 and scaled the others from it), its width SM_ef_Ch101_wall_00's 330 cm (its own at every
level), the generator's 開始距離 300, 生成距離間隔 295, 生成検知 +300 / -700 / -1000 / -1350 cm (DB Generator Unique2).

| | before (30 %) | after (62.5 %) |
|---|---|---|
| section height L1 / L4 / L9 | 20.88 / 27.84 / 38.97 | 32.60 / 43.47 / 60.85 |
| section width (all levels) | 12.96 | 26.91 |
| spacing (生成距離間隔) | 11.55 | 24.06 |
| first section's centre (開始距離) | 11.74 | 24.46 |
| ground search up / down L1 / L4 / L9 | 11.74 / 27.4 / 39.1 / 52.8 | 24.46 / 57.07 / 81.53 / 110.07 |
| model (wall_00 mesh scale) | 0.3 | 0.625 |

Its collision and hitbox follow the section (cw_width / its length, as before); the grid steering (sideways, one row
in / out, round him) works on the new spacing. At start the first section's near edge is 11.0 ahead of him (centre
24.46 - half width 13.45): clear of his body. Tests: `cementoss_msc_test.py` beta (spacing, attached, Z turn, facing
left, a ledge, round him, the start clear of him), all passing.

### Support: pillars and walls must touch ground (the user; slabs exempt and count as ground: the user's exception)

- MHUR's own rule (READ): the projectile DB's `設置先が存在しない時に消えるまでのディレイ` / `設置先の壁が存在しない時に消えるまでのディレイ`
  (vanish this long after the surface / the wall it was set on is gone) are read for every bullet (MHUR.exe 0x143caeb3a /
  0x143caebca), but Cementoss's DB sets them only for gamma's slab (1.0 / 1.2 s); the pillar (Unique1) and beta's
  wall (Unique2) have none. The slab is exempt here (the user), so the rule for pillars and walls is the coordinator's.
- **Directional** (so a cluster can't hold itself up: the user's screenshot): a pillar / wall section is supported while
  something is **under** it (a probe down out of its bottom meets stage, a slab or another block), or a probe out of a
  **side or its top** meets **stage or a slab** (a pillar / wall block counts only from below: "below" has no cycle, so
  a floating cluster loses its lowest block first, then the rest, a check at a time; a chain on the ground holds).
  What a side / top probe met: a slab or a stage platform when a drop-through line is near (line tests with and without
  passable lines, 21 up / down through it); else a pillar / wall block when it is a closed box no deeper than a block
  along the probe (a probe back from 95 past the contact meets its far face; the longest block is 94); else stage.
  Probes: 3 a face (0.15 / 0.5 / 0.85 along it), 1.5 out, plus a sweep along each side and the top 0.3 outside it for
  a slab touching between them (counted only when a drop-through line is there). Checked when its growth ends and
  every 6 frames after; unsupported it breaks at once (collision gone, the quick crumble). Slabs never checked.
- **Either line test**: each block's collision is its box inset 0.02 (`cm_box`), and its probes start 0.01 inside its
  nominal face: outside its own collision (never met, one-sided or two-sided) and before anything touching it (at the
  nominal face), which is met either way. Tested with the test model's line test one-sided and two-sided: the same.
- Limits: a stage piece thinner than 95 across reads as a block from the side or above (a pillar touching only that is
  not held); a stage platform within 21 of a block's contact reads as ground.
- Beta's link choice: **each section its own block** (MHUR's wall is 4 - 8 bullets, each set on the ground its
  generator found). A section off the stage plane (a Z row) has no collision and isn't checked.
- Tests (`cementoss_msc_test.py` `support_tests`, the articles' MSC against a line-test world, one-sided and
  two-sided): a floating pillar breaks as its growth ends; on the floor, against a stage wall only, its top against a
  floating slab's underside, beside a floating slab's side: stands; a wall section on a slab stands; a pillar on a
  wall section on the floor stands and breaks on its next check after the section goes; the screenshot's cluster (a
  floating pillar, wall sections joined to its side and on its top): the pillar breaks as its growth ends, the side
  section at its first check, the top one on its next check after the pillar; two floating pillars side by side
  break; Battlefield's left platform: a pillar on it stands, breaks the frame after the platform goes (Smashville's
  lvd isn't in the uploads); the slab never checked.

### Jab hitstun (the user: "jabs don't have enough hitstun to connect into themselves")

MHUR's jab hits (ParamDB DamageParamTable 地上格闘1 - 3: DamageType 2, a weak flinch, AdditinalSeconds 0; hitstop
HitSlow 0.15 / 0.15 / 0.06 s) put the victim in its weak damage reaction (Ch000 dm102_DmgFrontNagara, 0.7 s), longer
than the gap to the next jab's hit; Smash's hitstun from the same knockback (set 15 / 20: KB ~30 -> 11 - 13 frames)
isn't. MHUR's timing and knockback kept; frames added with Extra hitboxes' HitstunMul (negative = frames more):

| hit | gap to the next jab's hit (its first frame -> chain + first hit, + 1) | Smash hitstun (weights 70 - 130) | HitstunMul |
|---|---|---|---|
| jab 1 (f 14 - 18) | 28 + 11 - 14 + 1 = 26 | 11 - 12 | -15 |
| jab 2 (f 11 - 14) | 23 + 12 - 11 + 1 = 25 | 12 - 13 | -13 |
| jab 3 hits 1 / 2 | 7 / 6 | 11+ | -3 (margin) |
| jab 3 hit 3 | (the launch) | | none |

Set knockback (jabs 1 / 2): the same at any percent; grounded or airborne the same hitstun. The victim's slide by the
next hit (9 / 11.5 / 9.6 / 8.4 units at most) keeps it inside the 22.2-unit reach (his own travel and chase not
counted), so no Hitbox_Hold. Tests: `cementoss_msc_test.py` `jab_hitstun_tests` (the built game.bin's hitboxes; the
formula over weights 70 - 130, 0 / 100 %).

### MHUR.exe phase 2 (READ results applied / reported)

The chase (above); MHUR's tween types (FScaleImpl, 0x1440a85f0, READ): LINEAR u, ADD u^2, SUB 1 - (1 - u)^2: the
blocks' rise / spread and the balls' scale already use SUB's curve: no change, now READ rather than a guess.

### Forward air (MHUR.exe READ; the user's choice (b))

| item | v2.7 | source |
|---|---|---|
| the chase's speed | none: at011's ANS_AttackChase has `_enableSetSpeed` false, and the begin handler (0x143d5c9a0) sets a speed (0x143e80d60) only with it: its `_initialSpeed` 1500 cm/s is unused (v2.5's 3.262 lunge and its 30 / 60-frame fades removed) | montage; MHUR.exe |
| the speed he moves at | MHUR: BP_InheritSpeed(all) at the air melee's begin (BP_Ch101_ActionAttack_Melee) restores the movement's five speed channels, saved and zeroed as the attack began (0x143e79fa0 / 0x143e73c30): his momentum. In Smash (the user's (b)): through frames 2 - 15 the bigger of his own horizontal speed and MHUR's movement speed for the jump before it: a forward jump (Jump with the stick sideways) 1.74 -> 1.52 a frame over the 60 frames from the jump (JumpForward 800 -> 700 cm/s, 1 s), an air jump 3.48 (AirJumpForward 1400 -> 1600 cm/s over 0.01 s); a straight-up jump, a fall, a wall-run jump, a roll-off: his own speed | Kismet; MHUR.exe; ParamDB ActionParamTable Ch101 |
| its direction | with a target (the nearest in front within 652.4; ActionMain turns the chase flag on when one is found): straight at it across (the chase tick 0x143d498a0 turns channels 1 and 5 at `_turnRate` 1: 0x143a752c0, straight every frame; `_targetDirectionTo2D`: across only), never past it (Smash: under / over a target he stays there); none: his own way | MHUR.exe; montage |
| up / down | untouched (gravity's) | `_targetDirectionTo2D` |
| after frame 15 | nothing cleared (`_clearSpeedAsEnd` false: the end handler 0x143d5c860 does nothing): the speed kept; the air speed cap off while the stick holds that way, back with the roll-off's hold (global64 / rolloff_hold_update) | MHUR.exe; the user |

Tests (`cementoss_msc_test.py` `fair_tests`): 1 / 30 / 59 frames after a forward jump and after an air jump (frame by
frame through the window), a target ahead / above / below / behind / out of range / none, both facings, 20 frames
after the window with the stick held and let go, a roll-off's hold kept; no jump: as it is.

## v2.6.1 (`scratchpad/cementoss_v2_6_1.zip`, over v2.6): the user's first v2.6 bugs

### v2.6.1

Install over v2.6: `INSTALL_TO_data/fighter/cementoss/script/msc/` (his `cementoss.mscsb` and the four articles'
`cemball` / `cempillar` / `cemslab` / `cemwall`; the executable stays cem8). Built without v2.7's jab momentum
(`cem_jab_move` / kinetic 0x6 / `cem_jab_end`: in the source, not in this package). Bugs 41 - 46 (`bugs_v2.md`).

- **41 the wall run's lean** (the user's screenshot 60: the model slid into the wall): the pitch's sign was right
  (op 1 replaces TransN's rotation: -90 about X with him facing right puts his head away from the wall); his run's
  own TransN travel (FitMarioBodyMainA02Run: up to 15 forward, yaw -20) turned with it and carried the model into the
  wall. Now each frame of the wall run TransN's translation is held at 0 too (`ModelModule(7, 0, 0, 0, 0)`, op 7:
  vt+0x144 -> 0x02C642C8) and leaving it removes both overrides (`ModelModule(2, 0)` x 2: op 2 removes one entry a
  call). Preview `previews/wallrun.png` redrawn the game's way (TransN's rotation replaced, its translation 0).
- **42 a dash started next to a wall** went to StopWall (0x69): Dash / Run's own wall check (func_641, from their
  loops) ran before the per-frame hook. `cem_wr_try()` (the entry: Dash, Run, Turn, TurnRun; grounded; stick his way
  0.6+; a ray 2 behind to 8 ahead at 4 up) now runs first in func_641 too. Battlefield has no wall rising from a floor
  (its sides go down from the floor's ends), so the tests use a pillar on it (0 / 1 / 4 from its face).
- **43 riding a pillar up left him in the air** until he attacked or jumped: the lift put him in the air on the
  rising top and the cave's safety pass put his feet back 0.05 above it every frame, the top rising into him from
  below: no landing the game sees. `cem_ride_land()` (from `cem_lift`): in the air, not rising (0.5 a frame at most),
  in a state that lands (Wait / walk / dash / run, Jump, Fall, his specials; not an aerial, a hit, the air tech, the
  wall run), a floor line within 0.3 under his feet (never one above: a platform he drops through) -> on the ground
  there (situation, correction 1, fall stopped; LandingLight out of Jump / Fall). Works while it rises and after.
- **44 the gamma slab didn't lift him**: the slab's collision appears whole at its push-up (its box, its top 6.5 /
  8.1 / 19.5 above the floor at L1 / L4 / L9) and the lift only reached 6 above his feet (an L1 slab is 6.5 thick).
  While a slab of his on his floor pushes up (`cem_rs`: its point, tier and a countdown from the request: spread 15 +
  wait 30 - 3 x tier + push 6 + 8 frames; the last 20 of them) and he stands within its length, the reach is its
  thickness + 1.5 (21 at L9). MHUR (DB Unique3: 突き上げ補間時間 0.1 s, the push-up's hitbox launching up): the slab's
  hitbox launches opponents standing on it (90 degrees); the cave's carry for slabs runs only when the box is made
  (v2.4, bug 25), and a grounded opponent's position write is undone by the game, so opponents go up by that launch.
- **45 the balls' spawn and speed** (the user's screenshot 62: the ball well past DK on its first frame): the spawn
  was a guess (12 / 13 along the aim from 16 / 13 above his feet), the ball stepped a whole step (17.4 / 28.3) on the
  frame it was made, before its first drawn frame, and MHUR's speeds are too fast for Smash's camera. Now:
  - it appears at his throwing palm on the throw frame (`cem_hand_k`, generated by `tools/cementoss_hand_table.py`
    from his built motions and skeleton: the middle of the hand joint and the middle finger's first joint, per aim
    step, ground / air; alpha the right hand, gamma between both palms, which is where MHUR's AN_ProjectileNotify puts
    gamma's: socket `chest` + (15, -50, 0) cm, i.e. about 6.5 in front of his chest; alpha's generator names no
    socket);
  - its first frame draws and hits there, no step (`cm_t <= 1`);
  - **speeds x 0.25 (`cem_ball_speed_mult()`, the user's change from MHUR)**: alpha 8000 cm/s = 17.4 -> 4.35 a frame,
    gamma 13000 = 28.27 -> 7.07 (the conversion was right: cm/s x 0.0021747); gravity x 0.0625 (alpha 0.04349 ->
    0.002718, gamma 0.03554 -> 0.002221), its start time kept in seconds (0.1 / 0.3 s): the same arc over the same
    distance. Range in its 2 s (kept): alpha 522, gamma 848 units (Battlefield's floor is 137 wide);
  - the hit before the ground: the ground check (a line test one whole step ahead) made the block on the frame
    before the ball got there, so the ball never had a hitbox over its last part (from a few units above an
    opponent it was a slab at once: the VM run of v2.6's ball, his feet 12 over a Mario-sized opponent, made the slab
    on its first frame). Now the ball moves to where it meets the surface and keeps its hitbox there one frame (the
    block the frame after, unless it hit: gamma's slab is then made on that surface), and a second capsule (ID 1, the
    same Part: one hit record) runs back along its last step so nothing is stepped over. The hit check (its hit
    status from last frame's hitbox) still comes before the ground check. MHUR's -30 / -40 cm h1 offsets stay
    unapplied (their axis unknown): the capsules are centred on the ball.
- **46 forward air from the jumpsquat for any press**: only a press the game reads as forward air (ControlModule
  0x10 = 2, func_311's choice: stick or C-stick, his facing) is kept; neutral / back / up / down are the game's own.
- **the 128-global limit**: the jab's press / first frame / held flags packed into `cem_jab_bits`
  (127 of 128 used).

Tests: `tools/cementoss_msc_test.py MSCSB FIGHTER_PARAM [MODEL_VBN]` (0 failures, 318 checks on the package's
build): the ride (pillars L1 / L4 / L9 at his feet, both facings: lifted, on the ground on the top a frame later while
it still rises, grounded to its end; a jump during the ride left alone and landed on the top later; a ground attack
after it untouched; a platform dropped through, an aerial, the wall run, Jump going up: left alone), the slab (L1 /
L4 / L9, both facings: lifted onto its top, grounded; a platform 15 above / a block outside the slab: not lifted),
the balls (speeds / gravity; the first frame at the start point; gamma straight down and 45 degrees down from his
feet 12 - 170 above a standing opponent, both facings: hit every time; nobody there: the slab where it reaches the
floor and the ball drawn there first; alpha / gamma aimed down: the block under him), the spawn against his motion's
palm joints (both balls, ground / air, both facings, 5 aims), the jumpsquat buffer (stick and C-stick in each
direction, both facings; a special press). `tools/cementoss_wallrun_test.py`: TransN's translation held each turned
frame and both overrides removed at the end (both facings, a jump), a dash / run / turn / run turn 0, 1, 4 from a
pillar both facings through func_641 and the hook, no run with the stick let go, none at Battlefield's ends; 0 failed.
Not known until seen in game: ModelModule op 7 / op 2 on TransN in Cemu, the landing's look on a rising top
(LandingLight's few frames), whether the game's own grounded carry keeps him on a pillar rising faster than 1 a frame
(L9: 1.12; if not, the lift / landing alternate a frame each).

## v2.6 (`scratchpad/cementoss_v2_6.zip`, over v2.5): the wall run

### v2.6

Install over v2.5: `INSTALL_TO_data/fighter/cementoss/script/msc/cementoss.mscsb` (the executable stays cem8).

**The wall run** (design.md "Wall run", the user; `cementoss.c` "the WALL RUN"): dashing / running (Dash 0x3, Run 0x4)
with the stick held his way into a wall carries him up it, following the surface (Thunder Jolt's way: up walls and
steep faces, round convex edges, over the top onto the floor above, where he runs on), never along a ceiling, at most
7 s; letting go drops him off; Jump leaves with his regular jump carrying the momentum; a hit ends it. Status 0x158
(F.L.U.D.D.'s shot, free since v2): in the air, ground correction 0, no kinetic energy; his MSC puts his feet on the
surface every frame with the stage line test (the cave's LINE_* variables), the model turned with TransN
(`ModelModule(1, 0, pitch, 0, 0, 1)`, as Ryu's MSC turns a joint; the pitch = atan2(N.x x facing, N.y)).

| value | v2.6 | source |
|---|---|---|
| Iida | MHUR character Ch005 (DB `Character/Ch005`: run 700, dash 700 -> 1200 cm/s, its Unique1 / 2 "突進" rushes at 3000 cm/s, the only `ジャンプ` `壁` (wall jump) entry: 0.4 s, 250 cm, 400 -> 600 cm/s); the staff roll's Tenya Iida | DB, ParamDB StaffRollTable |
| the wall dash | BP_ActionWallDash (Ch000): the dash's own speeds (BP_SetSpeedEasy(_actionDash_InitialSpeed, _LastSpeed, _AccelSpan)), gravity off, the surface's normal as his "vertical", its dash loop animation; Cementoss's dash: 800 -> 1000 cm/s over 4 s = 1.74 -> 2.175 a frame over 240 frames | Kismet (`scratchpad/cemexe/py/kis.py`), ParamDB ActionParamTable Ch101 |
| Wall Runner T.U.N.I.N.G. | ParamDB RollSlotParamTable `ActionParam_WallDash`: x 1.01 / 1.02 / 1.03 / 1.04 the wall dash's speed (a T.U.N.I.N.G. slot; also Ch006's unique variation 0); not applied (no T.U.N.I.N.G. in Smash) | ParamDB |
| what may follow | only a jump (AirJumpBegin) or another wall dash (BP_ActionWallDash BP_IsEnableShiftAction): no attacks / specials on the wall | Kismet |
| the jump off it | his regular jump (Jump 0xB, his MHUR jump motion: the user) with the run's velocity along the surface plus MHUR's wall jump (BP_ActionWallJump: along the wall's normal SetSpeedEasy(WallJumpInitialSpeed 600 -> 500 cm/s over 1 s): 1.305 a frame at the start; up SetSpeedJump(WallJumpHeight 250 cm, WallJumpSpan 0.4 s): risen 32.6, 2.384 a frame under his gravity); the air speed cap off while the stick holds his way (the roll-off's global64) | Kismet, ParamDB Ch101 (WallJump*) |
| floor / wall / ceiling | a floor up to 60 degrees (normal Y >= 0.5: ends the run into Run), a wall within 30 degrees of upright, a ceiling past that (drops him) | DB Ch000 ActionParam.json MovableFloorDegrees 60, MovableWallDegrees_Max / Min +-30 |
| over the top | wrapped round the edge onto the floor above (the user's Thunder Jolt way); MHUR's own BP_ActionRideOverWall hops it (SetSpeedEasy 100 -> 500 cm/s over 0.2 s, SetSpeedJump(capsule half height + radius, 0.2 s)) | user; Kismet |
| 7 s, the stick held, the reach into it (8 ahead, 4 up), the run animation | the user (7 s, his run); guesses (the rest) | |

Tests: `tools/cementoss_wallrun_test.py MSCSB STAGE_ROOT` runs the status in the MSC VM against Battlefield's and Yoshi's
Island (Melee)'s lvd lines plus cement boxes laid out as the cave makes them (the game's line test answered from them):
up a pillar's side and onto its top both facings (feet on the side, pitched -90), the speed curve, no run without a
wall / the stick / running, 7 s up a tall wall, the jump's velocity on a wall (both facings), a 70-degree slope and
just under the top edge, the Jump status taking it, no run at a 60-degree face (a floor in MHUR). 0 failed.
Preview: `previews/wallrun.png` (his run turned on a floor / a 70-degree slope / a wall, both facings).
Not known until seen in game: ModelModule's rotation sense on TransN (`cem_wr_sign()` flips it), that the engine
leaves his position alone with ground correction 0 and every energy at 0, Smashville (its lvd isn't in the uploads).

Guesses looked at again (v2.6): the hit volumes' axis is MHUR's (umodel writes psk / psa facing -Y:
`tools/ue4_fighter.py`), no longer a guess. Still guesses, and exactly what is missing: the blocks' rise curve (MHUR's
"Sub" tween: the FScaleImpl evaluator in MHUR.exe wasn't found), forward air's and the jabs' chase curves (the native
ANS_AttackChase code: its initial speed default and curve; the jabs' data is _lastSpeed 1000 cm/s, _speedSpan 0.2 s,
_turnTime 0.3 s, _inertiaSpan 0.1 s: not implemented), alpha's 3 s hold (MHUR has none: kept as a Smash safety), the
balls' hit capsules' offsets (-30 / -40 cm: the axis of the BP's h1 location isn't known), opponents' damage to blocks
by status group and the clank detector's 8 (no hurtbox on the articles: Smash-side), the cracked look (a texture on the
intact mesh: MHUR's _Crack meshes are too heavy), the lift's 6-unit reach and the wall run's reach (Smash-side).

## Status: v2.5 (`scratchpad/cementoss_v2_5.zip`, over v2.4): MHUR's DB values, bugs 33 - 40, gamma holdable 1 s, the jab's real cause

### v2.5

Install over v2.4: `INSTALL_TO_code/cross_f.rpx` = **exe_v46z_gkb21_cem8** (sha1 0decb88b...: cem7 with the box's top as
its middle line; every trap kept), `INSTALL_TO_data/fighter/cementoss` (articles, body motions, body / weapon scripts, MSC),
`INSTALL_TO_data_and_data_us_en/param/fighter/fighter_param.bin` (v2.2's file, his row's 0x51 / 0x52 only: 5 bytes
differ). A debug build, `cementoss_v2_5_jabdebug.zip`, is the same with `cem_jab_debug()` 1: a sound (Special_L01)
when a jab press is kept, another (Special_L02) when the chain fires.
Sources: **DB** = MHUR's `Content/DB` JSON (the user's upload: `Projectile/Bullet/Ch101/*.json`,
`Projectile/Generator/Ch101/Shot.json`, `Character/Ch101/*.json`); **montage** = the montages' notifies
(`tools/ue4_cooked.py info ... --props`); **exe** = MHUR's executable (`scratchpad/cem2/mhur_exe_values.md`); **user**;
**guess**. Conversions: 1 cm = 0.13048 units, cm/s x 0.0021747 = units a frame, s x 60 = frames; health / damage / 7.5
(the % scale of v2.2's damage). Levels: L1 1 - 3, L4 4 - 8, L9 9.

| value | v2.5 | source |
|---|---|---|
| pillar width / length | 31.0 / 37.2 / 46.5 wide (wall_01's 190 cm x スケール XY 2 / 2.4 / 3), 47.0 / 75.2 / 94.0 long (576 cm x LevelScale 1 / 1.6 / 2), all at 62.5 % | DB Unique1.json, Unique1_Shot.json; exe (576 cm); user (bug 34: 62.5 %) |
| pillar rise / hit / health / crack / max | 60 / 72 / 84 frames (Z 開始から終了への到達時間 1 / 1.2 / 1.4 s, Sub: eased, its curve a guess); hitbox the first 30 / 36 / 42 frames (h1 終了時間); health 40 / 53.3 / 66.7 (体力 300 / 400 / 500); cracked from 13.3 / 17.7 / 22.1 (ひび割れ体力); 3 at most (最大設置数); 30 s (寿命) | DB Unique1.json |
| wall section | 12.96 wide, 20.9 / 27.8 / 39.0 tall (the user's 60 % of v2.4's at L1, MHUR's 最大スケール 0.75 / 1 / 1.4 over it); rises linearly in 9 / 8 / 9 frames ((最大スケール - 初期スケール 0.01) / 伸びる速度 5 / 7 / 9); health 53.3 / 66.7 / 80 (400 / 500 / 600), cracked from 17.7 / 22.1 / 26.7 (133 / 166 / 200); 50 s | DB Unique2.json; exe (linear, hit only while rising); user (sizes) |
| beta's wall | 4 / 6 / 8 sections (数), one every 6 frames (発射間隔 0.1 s), 11.55 apart (生成距離間隔 295 cm), the first's centre 11.74 ahead (開始距離 300 cm), each on the ground found from 11.7 above to 27.4 / 39.1 / 52.8 below (生成検知 +300 / -700 / -1000 / -1350 cm): all at the wall's 30 %; the hold until every section is placed (24 / 36 / 48 frames; AttackParam 硬直時間 0.4 / 0.45 / 0.5 s: equal at L1) | DB Generator/Ch101/Shot.json "Unique2", AttackParam.json |
| slab | 65.3 / 81.6 / 97.9 long, 6.5 / 8.2 / 19.5 thick (the user's L1 size, x MHUR's 補間後メッシュスケール 2 / 2.5 / (3, 3, 6) over L1's; MHUR's own is twice this); a warning (spreads, nothing solid: 警告メッシュ補間時間 0.25 s), a wait (補間終了後待ち時間 0.5 / 0.45 / 0.4 s), the push-up (突き上げ補間時間 0.1 s: solid, its hitbox); without a surface (on an opponent) gone 1 s after (設置先が存在しない時に消えるまでのディレイ); health 26.7 / 40 / 53.3 (200 / 300 / 400), cracked from 13.3 / 20 / 26.7; 3 at most; 30 s | DB Unique3.json; user (sizes) |
| balls | alpha 8000 cm/s = 17.4 a frame, gravity 1200 cm/s/s (0.0435) from 0.1 s; gamma 13000 = 28.27, 980.6 (0.0355) from 0.3 s; both 2 s; scale 0.1 -> 1 over 0.1 / 0.05 s (hit and model) | DB Unique1_Shot / Unique3_Shot.json |
| cracked look | from ひび割れ体力: the block's cracked copy (the same mesh, its texture darkened along T_ef_Ch101_wall_0N_Crack_C's crack lines (G) and shaded by its pieces (R)); MHUR swaps in a _Crack mesh (5 - 7 thousand triangles each: too heavy for 8 - 16 variants x 8 costumes) | DB; the textures (first upload); the mesh swap approximated |
| a break | health 0: its collision gone at once, a quick crumble (8 frames) | user (bug 37) |
| jab | fighter_param 0x51 / 0x52 (combo_input_frame_attack12 / 13: the frame the game stops reading the attack button for jab 2 / 3) = 33.4 / 28.0, MHUR's ANS_AttackComboInputSpan ends (Mario's 24 / 24 were the in-game bug); his MSC keeps a press from the jab's 2nd frame and starts the next jab at AN_AttackComboChain (28 / 23); hit volumes: a sphere r 11.74 (90 cm; jab 3's last 13.05: 100 cm) 10.44 ahead, 13.05 up | montage (at001 - at003); coordinator / user (the param) |
| forward air | (v2.7: rewritten, see "Forward air" at the top) v2.5: chase from frame 2 to 15 (ANS_AttackChase), 3.262 a frame (_initialSpeed 1500 cm/s) easing to 0 over 30 frames, straight at the target, never past it; after it the across speed fades over 60 frames; target: the nearest in front within 652.4 (BP_Ch101_ActionAttack_Melee: NEAREST_AIMING_CHARACTER, 180 degrees; the aim's range 5000 cm: ActionParam エイミング アシスト有効距離); hit volume: r 10.44 (80 cm capsule, half height 145) from 12.4 to 29.4 ahead, 10.44 up; landing only from frame 36 (AN_SetEnableAttackLanding 0.833 s), before it on the ground the move goes on (braked x 0.8 a frame); buffered in the jumpsquat (bug 39) | montage (at011), BP, DB |
| air tech | the knockback (kinetic energy 4) cleared with its own clear-speed (op 7), as Smash's own tech; 1.74 -> 0.435 a frame along the stick; actionable at 24 | exe / game code (tools/cementoss_tech_kinetic_test.py); exe (BP_ActionDamageAirRecover) |
| gamma | holdable 1 s (user): a tap plays MHUR's sa040 / sa050 straight through, the ball at frame 24 (AN_ProjectileNotify) aimed as the stick was when let go; held, the stick aims, the fling on the release or at 60 | user; montage |
| jump -> fall | the jumps' (and double jumps') last 8 frames eased into co023_Fall's first pose (`motions.json` "end_into"; `previews/jump_fall.png`) | user |

Bugs 33 - 40 (`bugs_v2.md`):
- **33 (not carried up from the ground)**: a grounded fighter stays on the line he stands on (his ground correction
  each frame), so the cave's position writes were undone in game (its test only sees the write). Now his per-frame hook
  (`cem_lift`) line-tests up to 6 above his feet: a floor line there (a block's top) puts him in the air on it (MSC
  `StatusModule(2, 2)`, air ground correction 5) and he lands on that line next frame, then rides its vertex moves (the
  Parabeetle's way). MSC test: the lift and its conditions; **not emulated**: the engine's landing on the line (its
  ground / landing code isn't run here). Only Cementoss is lifted (opponents at the spot get the cave's push).
- **34 (sizes)**: pillars at 62.5 % of MHUR's (with the DB's XY 2: 31 wide at L1); walls 60 % of v2.4's (12.96 x 20.9 at
  L1, thickness in proportion, collision the same); slabs unchanged at L1.
- **35 (slab's left end)**: the box's vertices were Mario Maker's order: its top the last line, its right end shared with
  the right side and its left end the closing copy of the first vertex, joined to nothing. Now the top is the middle
  line, both ends shared with a side (cave test: the top line's vertices are the sides' own). Rolling off either end not
  emulated (the fighters' edge code isn't run here).
- **36 / 32 (jab)**: the cause (the coordinator / the user, found in the data): Mario's fighter_param 0x51 / 0x52 (24 /
  24) stop the game reading the attack button before MHUR's chain frames, so a press never counted after 24 and the
  chain flag only came at 28: no window at all. Shipped: the param (33.4 / 28.0) **and** his own chain (a press kept
  from the 2nd frame, read as the button's "pressed" input or its going down; the next jab started at the chain frame by
  func_269, or at the motion's end if that comes first; Mario's combo flags no longer set). The MSC test models the
  param (a press after it is not seen): with 24 / 24 it fails (the in-game bug), with the shipped file it passes
  (`cementoss_msc_test.py MSCSB FIGHTER_PARAM`). Other frame params checked: 0x56 (rapid jab inputs) 0, jab type 1 / 3
  jabs / no rapid jab (0x106 - 0x108) fit; landing_attack_air_frame_f 26 no longer used (forward air lands without
  landing lag from 36).
- **37 (cracks)**: above. **38 (air tech)**: the knockback is energy 4, set by the hit (0x02C5474C: type 1, then turned
  on); MSC op 0x11 can't reach it and op 0xC (v2.2 - v2.4) only switched it off until the game turned it on again; op 7
  (its clear-speed, vt +0x24) is what Smash's own tech uses: run through the game's handlers in unicorn.
- **39 / 40**: above (forward air).

Still guesses / approximations: the rise curves (MHUR's "Sub" tween: eased here), the forward air's speed curve shape
(linear over _speedSpan), block health's % scale (/ 7.5 as damage), the opponents' damage to blocks by status group,
alpha's hold limit (3 s), the cracked look (a texture, not MHUR's crack mesh), the lift's 6-unit reach, the jab chase
(at001 - at003 have ANS_AttackChase: _lastSpeed 1000 cm/s, _speedSpan 0.2 s, _turnTime 0.3 s, _inertiaSpan 0.1 s: not
implemented), the hit volumes' offsets read as "MHUR's root faces -Y". DB values not used, and why: DamageParam.json
and MagazineParam.json differ from ParamDB (which has the slab's damage the DB lacks: ParamDB is the newer; the
magazines are the user's design) and ActionParam.json's run / dash speeds differ from ParamDB's too (kept ParamDB's;
its air jumps 0 would remove his double jump, which the design keeps).

### v2.4

Install over v2.3: `INSTALL_TO_code/cross_f.rpx` = **exe_v46z_gkb21_cem7** (sha1 f5161734...: cem6 plus the cave's
slab kind, the grounded carry and the HUD alpha; every trap kept: Greninja's descriptor case 0x04BAB6D4, the Kirby
copy-pool hooks, the sound-alias row 0x04BAE12C, weapon kinds 0x1A5 - 0x1A8), `INSTALL_TO_data/fighter/cementoss`
(the articles' models / motions / scripts / MSC, his MSC and body scripts; the sound bank from the v2.4 build).
Sources: **MHUR data** = the uploads (ParamDB, montages, Projectile blueprints, meshes); **MHUR exe** = MHUR's
executable read statically (`scratchpad/cem2/mhur_exe_values.md`: READ = at an address, INFERRED = a reading); **user**
= the user's design / bug reports; **guess** = mine.

- **23 (blocks took no damage)**: his own attacks: every body hitbox writes its damage (jabs x2: user) to VAR_23 while
  out, his MSC passes it to the blocks, and the block his attack's point reaches takes it once an attack. Opponents:
  a block takes damage from an opponent whose attack status (jab 3, tilt / dash 8, smash 15: a guess per status
  group) puts him within reach, once a status; the detector's clanks (8: guess) stay. Hit shake on damage. Cement
  never damages cement (Clang 0). **Approximation**: no real hurtbox; an opponent's hit is inferred from his status
  and distance, not from his hitbox. The reliable route is a native hurtbox (the hydrant / tree way: weapon HitModule
  slot 6 / DamageModule slot 20), not built (Greninja's clone hurtbox attempt crashed in v3 / v4), untested.
- **24 (riding from the ground)**: a fighter standing at a block's base as it grows under him is carried up on its top
  (the carry tests the block's old footprint), never teleported aside; side growth only pushes (cave tests).
- **25 (the slab)**: gamma's slab is a new cave kind (op 3): solid sides and underside, a top that is a drop-through
  platform (line attributes 0x800 | 0x2000); a fighter who drops through is left alone inside it (cave tests: landing,
  dropping through, side, underside).
- **26 (HUD)**: the skill HUD at 75 % alpha (user).
- **27 / 31 (pillars on walls / ceilings; the pillar's near side didn't draw)**: no turns (0x2717 did nothing in game)
  and no facing change (an article's model keeps its made facing: port_check W9). The pillar has 8 variants: 0 - 2 the
  standing L1 - L3 (up), 3 lying along +Z (out of a wall the made facing's way), and their copies turned 180 degrees
  (4 - 6 about X: down from a ceiling; 7 about Y: out of a wall the other way). v2.3's ceiling / left-wall pillars
  moved a Tip the other way, which mirrors the mesh: drawn inside out (front faces culled, back faces showing, the
  user's screenshot). Worse, every standing pillar was inside out already: MHUR's Z-up mesh read with Y and Z swapped
  is a mirror, and the triangles kept umodel's order (the wall's and slab's axis swaps are rotations, so they drew).
  Now every triangle is wound counter-clockwise seen from its normals' side, checked on the grown variant
  (`cementoss_build.py wind_out`): 652 / 652 front-facing outward on every pillar variant, 268 / 268 wall, 44 / 44 slab;
  MHUR's three meshes are closed (no open face). Motion k shows variants k and k + 4; the MSC scales the unused one to
  nothing (`ModelModule(0, joint, 0, 0, 0)`; if that override didn't take, it is a flat sliver inside the surface).
  Renders (back faces culled as the material says: 1029): `previews/faces.png` (each case 30 degrees off the game's
  camera, then from behind; v2.3's for comparison: its floor pillar shows its inside), `previews/blocks.png` (last two
  rows: floor, ceiling, both walls made facing right / left, wall, slab; front and back).
- **28 (half size)**: pillar and wall at half MHUR's (user); the slab unchanged. Pillar 12.4 wide x **37.6** long
  (MHUR exe: ACement's length 576 cm x LevelScale, 0x1441b17a0, halved; v2.4's first cut used the mesh's 497.6 cm);
  wall section 21.6 x **34.8** (MHUR exe: ARiseCement 533 cm x MaxScale, 0x1442a5d90; MaxScale is DB data: 1
  taken; halved); slab 65.3 x 6.5 (MHUR data).
- **29 (voice lines)**: each special its own MHUR skill lines (table below). MHUR exe (ACB): each skill cue is a
  SwitchSelector on the skill's visual level over S / M / L line sets, each a RandomNoRepeat: alpha says its S lines
  below level 8 and its M lines from 8 (MHUR: HIGH = L, not in his bank: M stands in), gamma S at levels 1 - 2 and M
  from 3 (MHUR: MIDDLE from 3), beta S and M both (no level data in the uploads); never the same line twice in a row.
- **30 (alpha's ball vanished on a hit)**: alpha's ball ignores its hit status (a fighter, a shield, a reflect or a
  clank all report it, and none removes it now), hits each fighter once (its hitbox's hit record: rehit 0) with no
  flinch, flies on until it meets a surface (its pillar there) or passes a blast line (StageData 0 - 3: removed), 10 s
  at most. Gamma's ball keeps v2.3's: it forms its slab on hitting an opponent (user). Tests: through two fighters, then
  the wall's pillar asked for; past the right blast line, gone. Also fixed: the ball's line test took passable
  platforms when rising and not when falling (the other way round from its comment).
- **32 (jab 2 / 3 unusable)**: found by running his Attack status (Mario's func_263 / 267 / 268 / 270, combo type 1, 3
  jabs) in the MSC test with the built ACMD's flags and real input patterns. Mario's jab goes on only on a press while
  the combo flag 0x2100000D is on (or the button held through a hit); v2.2 opened it at MHUR's chain frame (28 of 85),
  so a press during the swing, MHUR's way, was lost; and with Mario's 0x21000013 set at the same frame, the starting
  press held to 28 restarted jab 1 (both reproduced in the test). Now (MHUR data: the montages' ANS_AttackComboInputSpan
  and AN_AttackComboChain): a new press any time from the jab's 2nd frame to the input span's end (jab 1 33.4, jab 2
  28.0) is kept (`cem_jab_input` in func_267) and the next jab starts at the chain frame (jab 1 28, jab 2 23: Smash
  frame 29 / 24, MHUR's 28.4 / 23.1); a press after the span does nothing (the ACMD closes the flag at 34 / 29) until
  Smash's IASA (44 / 36), where a press starts a jab again; no held restart; held through a hit still chains (Smash's).
  MHUR's input span starts at 14.2 / 17.4: presses from the start are the coordinator's / user's rule. Ch000's
  BP_ActionAttack's own buffering wasn't read (its Kismet isn't decoded for this).
- **Gamma (user: "make gamma act like how it does in MHUR")**: no hold (MHUR exe: BP_ActionAttack_Unique3 fires at
  once and plays sa040 / sa050 to its end). The aim is the stick at the press, set once (the arms posed for it); the
  ball leaves at the montage's AN_ProjectileNotify (clip 0.733 s at its x2 time stretch: Smash frame 24; MHUR data);
  the move ends at AN_AttackEnd (frame 70). Kept from the user's design: pushed 1.2 away from the aim, the air stall
  until the throw (fall at most 0.6), momentum x 1.1.
- **MHUR exe values folded in**: the balls' hit capsules (alpha r 64 cm = 8.35; gamma r 96 cm = 12.5, half-height
  144 cm: a capsule +-6.3 along its Y; the offsets -30 / -40 cm not applied); a pillar / wall section cut short where a
  sweep along its growth meets the stage (ACement / ARiseCement: a ceiling or the wall across; `cm_free`, test: a
  ceiling 11 up -> 11 long); the wall section grows linearly (ARiseCement's Tick) with its hitbox only while rising;
  the air tech actionable at 0.4 s (24 frames: BP_ActionDelay(0.4)) and its push at MHUR's 800 -> 200 cm/s (1.74 ->
  0.435 a frame) along the user's stick direction (the user's rules kept: tumble only, Jump, intangible only in the
  flip, x0.3; MHUR's +200 cm/s vertical pop left out: the user's neutral moves nothing). Not used: block HP (MHUR
  `体力` is DB data, not uploaded), the x10 self-damage multiplier (INFERRED), beta's generator steps (spacing, count,
  interval: DB data), Damage / Attack pools' no-repeat (they are Smash sound sequences, which pick by weight).
- Still guesses: block health (40 / 50 / 30), the opponents' damage per status group and their reach, his attack's
  reach to cement, rise / spread times and curves (MHUR's scaleInfo is DB data), ball speeds, alpha's hold limit (3 s;
  MHUR: none), beta's hold (1.5 s) and 3 sections, the ball's lifetime cap (alpha 10 s), the tech's 10 intangible
  frames.

#### Voice: every MHUR in-battle cue (VoCh101) and where it plays

| MHUR cue | Smash event | how |
|---|---|---|
| AttackUnique1 S_0-2 / M_0-2 | alpha (neutral special) at the throw | MSC `cem_vc_a`: S below level 8, M from 8 |
| AttackUnique2 S_0-2 / M_0-2 | beta (side special) at the wall's start on the ground | MSC `cem_vc_b` |
| AttackUniqueAir2 S_0-2 / M_0 | beta in the air (the dive) | MSC `cem_vc_b_air` |
| AttackUnique3 S_0-2 / M_0-2 | gamma (down special) at the throw | MSC `cem_vc_g`: S at levels 1 - 2, M from 3 |
| Attack1 / AttackAir1 / AttackS / AttackM _0-2 | his attacks' voice (soundseq 7: jabs, tilts, aerials) | Mario's attack voice picks, equal weights |
| AttackL / AttackL2 _0-2 | strong attacks (soundseq 8: smashes, jab 3) | Mario's strong-attack picks |
| AttackCharge_0-1 | a smash attack's charge | tones 019 / 020 |
| DamageMedium_0-4 | damage (soundseq 9) | Mario's damage voice pick |
| DamageBlowOff_0-2, DamageHard_0-4 | launched (soundseq 10, DamageFly01 / 02, MissFoot01) | Mario's fly voice pick |
| DamageDead | star KO (Damage_hoshikie), MissFoot02 | tone |
| DamageSurprise_0-2 | teetering (Ottotto, FuraFura; soundseq 6) | MHUR: in order (Sequential); Smash's sequence picks at random |
| DamageKnockDown_0 | asleep / dizzy (FuraSleep) | tone |
| ItemGet_0 | a heavy item picked up (HeavyGet) | tone |
| Climb_0 | a ledge caught (CliffCatch) | tone |
| Recover | a tech (Passive) | tone |
| Jump_0 | swimming up (SwimUp) | tone |
| Win; Out ResultS / ResultA | the win poses (Win01 - 03) | tones |
| Cmc Emotion002 / 007 / 003 | up / side / down taunt | soundseq 11 - 13 |

Unused, and why: **AttackUnique1-3 L** and the **UniqueAir1 / Air3** lines (not in his bank yet: 30 more tones; alpha
level 8+ says M instead of L; alpha / gamma in the air use their ground pools); **AttackUnique1-3 b S/M/L** (MHUR's
second-phase lines, e.g. a skill's follow-up: his specials have one voiced moment each); **Assult / AssultFinish**
(MHUR's assault rush: no such move); **AttackKill / AttackFinish / AttackProjectile** (Smash has no KO-hit / finisher
/ projectile voice event: his specials voice their own); **PlusUltraH / V, SpAction*** (Plus Ultra: his Final Smash,
not made yet); **CardUse*** (MHUR's cards: v3); **OutOfAmmo** (a press on an empty magazine: a good fit, not in his
bank yet); **DamageLight, DamageElectric / Ice / Captured / Seal / DeadPoisonFog** (Smash plays one damage voice
pick for every damage kind); **Dash, Jump_1-4, Land, LandHigh, ClimbUp, Getup, Guard, GuardPoint0** (Smash fighters
have no voice on these: Mario's bank has none); **AppearSolo / Squad / SquadMember, Respawn, RespawnThank, Dying*,
DeadMember, Rescue*, SallyDecide, SidekickJoining, Pin_* (27 callouts), Lose** (MHUR's team / match flow: Smash has no
such events; the results screen's loser has no voice); **ItemUse*** (Smash has no item-use voice).

### v2.3

Install over v2.2: `INSTALL_TO_code/cross_f.rpx` = **exe_v46z_gkb21_cem6** (sha1 0f7d2f17...: cem5's cave with the
carry; every other word as cem5), `INSTALL_TO_data/fighter/cementoss` (articles, MSC, body scripts).
- **18 (a taunt froze the game on its first frame)**: v2.2's frame-1 cancel ran the Wait status's transitions inside
  the taunt, and the taunt's own button (still down on its first frame) matched func_52's taunt transition: back into
  the taunt, whose main runs its loop again at once: an endless re-entry in one frame. The three taunt transitions
  (terms 0x1E000039 / 3A / 3B) are now off inside a taunt. Regression test: each taunt held from its first frame runs
  its whole length to Wait without re-entering; the cancels (walk, jump, special, shield) still leave at once.
- **19 (his attacks didn't hurt his cement)**: MHUR's blocks take damage from their owner too (Projectile
  BPB_Cement / BPB_RiseCement DurableBullet `_friendryFireDamage` / `_selfAttackDamageMul` true; the multiplier's value
  isn't in the uploads). Clanks can't see his own attacks, so every hitbox of his body scripts writes its damage to his
  VAR_23 while out (`cementoss_build.py cement_marks`, 29 scripts; 2 with blocks left alone), his MSC passes it in
  VAR_31's low bits, and a block his attack's point reaches (9 ahead, 9 up, within 7: a guess) takes it once an attack.
  The jabs x2 (MHUR's BGDamageRate for 地上格闘1-4 is 1.0: x2 is the user's "extra"). Cement hitboxes (balls, growing
  blocks) have Clang 0: they never clank with, so never damage, cement; opponents' clanks still do (8 each: a guess).
- **20 (riding)**: the cave carries a fighter whose feet are over a solid block at / above its top (or at its base as it
  starts under him) onto the rising top each frame, and a passable platform (gamma's slab) made at his feet the same;
  only fighters beside a block are pushed out (cave test 75 / 0).
- **21 (beta made pillars)**: v2.2's beta sections were tall columns like alpha's pillars. MHUR's Projectile
  blueprints settle it: alpha's pillar BPB_Cement = the column SM_ef_Ch101_wall_01, beta's BPB_RiseCement = the wall
  SM_ef_Ch101_wall_00 (v2.2 had them the wrong way round, from the break effects), gamma's BPB_Cement3 = wall_02. Beta
  now builds sections of the wall mesh, its broad side along the stage, side by side (3 at most: ~130 long, a guess);
  test: every beta spawn is article 7 (cemwall), never 6.
- **22 (too big)**: on hold (the user): v2.3 shows MHUR's real sizes first. The blueprints' collision meshes
  (SM_ef_Ch101_wall00 / 01 / 02_collision) have the meshes' own bounds, so collision = model; the per-level children
  (_L1 / _L2 / _L3) change no size (so one size at every level now: the x1.15 / x1.3 of v2.2 is gone). At his scale
  (180.1 cm = 23.5): pillar 24.8 wide x 24.5 deep x 64.9 tall; wall section 43.1 long x 24.1 thick x 64.9 tall; slab
  65.3 x 65.3 x 6.5; ball r 7.2. The blocks are 2.76x his height. MHUR's hit boxes (BoxExtent) are a little larger:
  pillar 220 x 220 x 520 cm, wall 400 x 280 x 560, slab 520 x 520 x 60.
- Still guesses: block health (40 / 50 / 30), the opponents' clank damage (8), his attack's reach to cement, rise /
  spread times, ball speeds, hold limits, beta's 3 sections (the uploads' generators / bullets hold no speeds, times,
  counts or HP).
- Leads not used yet: sa040's AN_ProjectileNotify (generator Unique3, socket chest, offset 15 / -50 / 0 for Ch101): the
  balls' spawn points; BPB_Cement's Kismet constant 1.2.

## Status: v2.2 (`scratchpad/cementoss_v2_2.zip`, over v2.1): the user's 17 bugs from Cemu (`bugs_v2.md`), MHUR's own timing / data

See "v2.2" below (before "v2"). Earlier versions' notes follow, unchanged where v2.2 doesn't say otherwise.

## Status: v2.1 (`scratchpad/cementoss_v2_1.zip`, over v2): he crawls (see "v2.1: the crawl")

## Status: v2 (`scratchpad/cementoss_v2.zip`, over v1): his three specials with cement collision, the skill HUD, MHUR sounds / voice, the facing fix, Ch000's shared animations, the air tech

v2 is described in "v2" below; v1's notes follow it unchanged (where v2 changed something, v2's section says so).

## Status: v1 (`scratchpad/cementoss_v1.zip`): playable slot, model, animations, placeholder UI, jab / forward air

Install over everything installed so far (the newest: corrin_cyan_trail_v1's exe_v46z_gkb21 and every data package
before it). Not yet seen in game.

What v1 is (the scope the user set): the slot, his model and every animation, placeholder UI, the trait, the
universal mechanics, and three normals as designed (the 3-hit jab, the forward-tilt input doing the jab, the forward air
with its 40-unit tracking). **Every other move is Mario's** (his scripts, hitboxes, timings, MSC), on Cementoss's
animations where one fits; the specials keep Mario's behaviour (fireball, cape, Super Jump Punch, F.L.U.D.D.) and play
Cementoss's own special animations. Not in v1 (their own packages and research): cement blocks with collision, aiming,
magazines, level-up cards and their menu, the HUD gauges, Plus Ultra, his effects (the user sends them), his art.

### The slot (executable exe_v46z_gkb21_cem2, sha1 7b95c6f8...)

exe_v46z_gkb21 (the installed one) + kind 0x48:
- `tools/kind_expand_incremental.py build GKB21 KINDS_WITHOUT_CEMENTOSS tools/extra_kinds.json ARGS --list 0x47=0x04B9C728`
  (the seven-kind spec reproduces gkb21 but for three words other caves wrote into kind_expand's region: kirby_copy_pool's
  two hooks and Greninja's descriptor case, below); 9706 words (the cave grows 0x04BAAC78 -> 0x04BAC084, below
  costume_group_cave's 0x04BAD800; base_effects 2, base_customs 3).
- **Greninja's descriptor case kept**: `gekkouga_clone_cave.py` writes kind 0x30's entry of kind_expand's descriptor switch
  table (`DESC_TABLE` 0x04BAA208 + 4 x 0x30 = 0x04BF49E0, his descriptor copy). Adding a kind re-lays kind_expand's whole
  cave: the table moved to **0x04BAB614**, so entry 0x30 (0x04BAB6D4) is set to 0x04BF49E0 again. **The next Greninja
  executable build must use DESC_TABLE = 0x04BAB614** (gekkouga_clone_cave.py line `DESC_TABLE = 0x04BAA208`) and build on
  an executable with kind 0x48, or it drops Cementoss.
- `kirby_copy_pool_cave.py` run again on the result (its hooks sit on Sephiroth's moved load / unload cases); its owner
  table now also knows Byleth's weapons 0x19E - 0x1A0 (the tool's current output; harmless).
- `sound_alias_cave.py`'s table row for 0x48 (se 2004, vc 6001, cheer 6086: Mario's rows; 3 words at 0x04BAE12C), his
  banks renumbered to their own ids 46224 / 46225 / 46226 (`tools/sound_bank_ids.py renumber`,
  `reference/port_sound_ids.json`): with Mario (or Supamario / Squirtle) in the match neither goes silent.
- Tests: `kind_expand_test` (incremental): every 0x48 check ok (switches, descriptor, names, character id 66, kind -> id,
  vl load / unload of Mario's params, loader); the 22 failures are the original-is-expanded ones Byleth's notes list
  plus the four words above. `base_effects_test` 0 failed; `base_customs_test` 1 (as Byleth's: id 59 already mapped);
  `kirby_copy_pool_test` functional checks ok (its "original" failures as before).

### Data (each file the user's newest + his row; with it taken out, byte for byte theirs)

`tools/add_fighter.py --only cementoss` on fighter_params_v2's fighter_param.bin, byleth_sound_v1's
ui_sound_call_voice_db, byleth_userdata_v2's param / melee.msbt, the user's param folder: fighter_param (Mario's row; size
words from Ganondorf's: shield 12.6, tumble box 4.41, effect_scale 1.25, freeze 11.2 / z 3, inhaled star 2.9; scale 1.0:
the model is built at his size), the AI / amiibo / Classic / cheer rows (Mario's), ui_character_db id 66 (Mario's entry:
series Mario, 8 costumes), ui_layout_db / ui_skill_db / ui_sound_call_voice_db (Mario's: the announcer says "Mario" until a
call is made), melee.msbt (4 labels), `fighter_param_vl_cementoss.bin` (Mario's, then: his jab / forward air cancel frames,
his hurtboxes / ECB / ledge boxes, below). `fighter_extras.py common / fanfare`: commonsoundtable record (Mario's KO voices),
bgm_fighter (Mario's fanfare). `result_param.py port`: his loser panel (Mario's framing x 1.99, his head height over
Mario's), win frames 130 / 97 / 149. No chara.lm change (Squirtle's layout covers up to 72 entries; he is the 66th).
Not done: the custom-move labels (`add_fighter_customs.py`: the user's current menu.msbt isn't at hand).

### Model (`tools/ue4_fighter.py model`, `tools/cementoss_build.py models`)

- **Skeleton**: Mario's 26 standard bones first (names, order, parents, hashes), from his UE bones (`STANDARD`: root,
  jointroot, COG, legs, waist, chest, collars, arms, hands, neck, head, the weapon bones as HaveN); UE's `hip` and `spine`
  folded between them (kept as extra bones for their weights); then his other bones (fingers, the `_EX` twist bones, the
  face bone, eyes, jaw); the other 70 face bones dropped (their weights to the nearest kept bone: the face doesn't
  deform; MHUR animates it with them); Mario's joint table 1 (HatN, FaceN) as leaves of their own. 81 bones (82 for Or F1).
- **Bone frames**: each standard bone's bind frame is Mario's own, turned by the smallest rotation onto his limb, so
  Mario's hitbox / hurtbox offsets on a bone point along his limb and Mario's animations retarget by copying world
  rotations.
- **Size**: 0.13 Smash units per MHUR centimetre: his head joint at 20.4 (Mario 10.2, Ganondorf 22.0), 23.5 tall; hip
  2.01 x Mario's. My pick ("a Ganondorf-sized hero").
- **Meshes**: everything in Mario's always-visible `Gamemodel` slot (one polygon per MHUR material), every other Mario
  slot one empty triangle (his face / eyelid material animations toggle those: harmless). Material: Mario's 0x9A011063
  body material, colour = the material's `_D` texture x its `_AO` (0.35 + 0.65 AO), a flat normal map, wrap repeat.
  No blink / expressions (his eyes are open in every motion).
- **Costumes** (`COSTUMES`): c00 Default, c01 Original F1 (the white suit), c02 Original H1 (military), c03 Original K1
  (armour), c04 Equip F1 (pink suit), c05 Fashion A1 (T-shirt); **c06 = Default again, c07 = Original F1 again** (MHUR has
  six models; no recolours: the user's art rule). lNN = cNN (copies). Texture ids 0x40C80000 + 0x400 x NN.
- Previews: `scratchpad/cementoss_v1_previews/` (in the zip).

### Motions (`fighters/cementoss/motions.json`, `tools/ue4_fighter.py`)

- **His MHUR animations** (resampled 30 -> 60 fps; the body turned to face Mario's -X with Mario's idle's 18-degree turn
  toward the camera: yaw -72; taunts -50, entry -40, wins -15; his root motion left out; air motions with the pelvis held
  at the standing 73 cm): wait / walk / dash / run / run brake / jump squat / jumps / falls / landings (co*), the jab
  (at001 from its frame 5 to 30, at002 0 - 24, at003 whole: each ends where the next starts, the best pose match: at001
  f30 -> at002 f0 2.6 units RMS, at002 f24 -> at003 f0 0.85), the forward air (at011), the neutral special (ab001 2 - 23:
  its first and last frames are a T-pose), side special (ground sa000 + sa002, air sa010 + sa011 + sa013), down special
  (sa040 / sa050 split as F.L.U.D.D.'s start 0 - 5, hold 5 - 22, shot 22 - 48), taunts (em002 up, em007 side, em003 down),
  entry (ou000's last 11 frames + ou001), wins (ou003 + ou004 loop, ga100 + its last pose held, em008 + its last pose).
  Re-timed to Mario's own length where his status or script timing needs it (dash, run brake, jump squat, jumps,
  landings, every special: Mario's behaviour keeps Mario's timing).
- **Everything else is Mario's animation retargeted** (smashes, tilts, other aerials, grabs / throws, damage, ledge,
  shield, rolls, sleep, items, swim, ladder, Final Smash, up special, lose): each standard bone (and finger) takes Mario's
  world rotation; positions from Cementoss's bone lengths; RotN / HipN about TransN at the hip ratio; **TransN where
  Mario's is** (root motion distances stay Mario's: the Super Jump Punch rises as high). Ledge motions keep his hands where
  Mario's are (`grip`: CliffCatch / CliffWait held there; the climb / attack / roll / jump off ease back by the end).
  Mario's hand-pose layers (lhand / rhand.pac) are emptied (they turn Mario's finger bones).
- Retargets to look at in game: Mario's arms are short and his poses cartoonish, so Cementoss's long arms reach further
  than Mario's hitboxes in some (the smashes, throws); grabs and throws hold the opponent where Mario's ThrowN puts them
  (scaled); the ledge hang is matched on the hands only. None looked broken in the contact sheets.

### Normals (`tools/cementoss_build.py`, `fighters/cementoss/cementoss.c`)

Damage: MHUR / 7.5 (the user's). Angles / knockback: like comparable Smash moves (my picks).

| move | MHUR | damage | frames (hitbox) | angle / KBG / FKB / BKB | notes |
|---|---|---|---|---|---|
| jab 1 (at001) | 20 | 2.7 % | 12 - 15, right hand slam | 361 / 100 / 15 / 0 | next jab from 20, IASA 36, 51 frames (Mario's jab 1's numbers) |
| jab 2 (at002) | 30 | 4.0 % | 17 - 20, left hand slam | 361 / 100 / 20 / 0 | next jab from 24, IASA 40, 49 frames |
| jab 3 (at003) | 25 | 3.3 % | four palm strikes 12-15, 20-23, 30-33, 40-43 (one hit) | 361 / 80 / 0 / 45 | IASA 100 of 119 (MHUR's long hold) |
| forward air (at011) | 60 | 8.0 % | 16 - 21, right hand rising swing | 55 / 90 / 0 / 30 | landing lag window 3 - 57, IASA 58 of 69 |

Hitboxes: hand (size 3.6, 2.0 along the fingers) and forearm (2.6). The hit frames are where his hands move fastest
and reach furthest (measured on the converted animations: at001 f11-13, at002 f9-10, at003 f6-7 / 10 / 15 / 20, at011
f8-11). Their effects are emptied (his effects come later); sounds: Mario's swing sounds at the hit frames.

- **No forward tilt**: every place Mario's MSC went into AttackS3 (standing, crouching, walking) goes into the jab
  (`cem_ftilt_jab`); with the stick held back he turns round first (as a forward tilt back did).
- **Forward air tracking** (`cem_fair_update`, from the per-frame hook): on frames 0 - 2 of the forward air (status 0x34,
  motion 0x69) the nearest opponent in the area **40 in front of his feet, 2 behind to 40 ahead, 20 above to 20 below**
  is the target; frames 1 - 5 set his speed toward the point 9 in front of it so he'd arrive at the hit (frame 16):
  (gap / frames to the hit), at most 4 a frame, across in energy 3 and up / down in energy 1 (gravity's); from then to the
  end of the move he keeps that speed (no air control: energy 2 zeroed; no air speed cap) with gravity acting; out of the
  move the cap comes back (a roll-off's own hold kept) and normal air control. Nobody in the area: Mario's air control as
  usual. Defaults I chose (the design gives 40 and "first few frames, about 1 - 5"): the area's height (+-20), the 9 gap,
  the 4-a-frame top speed, gravity after the homing (the move "keeps the momentum").
- `tools/cementoss_msc_test.py` (rolloff_hold_test's MSC interpreter, the modules stubbed): 20 checks, 0 failures (the
  speeds, the arrival at the hit, the kept speed, no air control, the cap, nobody out of the area / behind / too high /
  on the ground / in another aerial, facing left, the top speed, a roll-off's hold kept; the forward-tilt input -> jab
  with and without the back turn). msc_stack_check 0 problems (globals 70 / 128), rolloff_hold_test as Hero's.

### Collision shapes (vl)

Hurtboxes on Mario's ten bones, each a capsule along his own limb (waist to neck, head to 45 % of its height, upper arm,
forearm to the fingers' middle, thigh, shin), radius the 60th percentile of his skin's distance from it; ECB on Mario's
bones (head +1.5); ledge boxes Ganondorf's (0, 15, 17, 17) / (0, 4, 10.2, 10.2). Approximated.

### UI (placeholders from his MHUR GUI art; no art made)

`tools/cementoss_portraits.py` runs `ultimate_portraits.py`'s framing with his pictures: each costume's render is the
MHUR costume thumbnail of its outfit (`GUI/Costume/LL`, T_ui_Thumb_4_101000000 Default, 101605100 Or F1, 101607100 Or H1,
101610100 Or K1, 101005100 Eq F1, 101100100 Fm A1), his head found in it by matching CharaImage's head, framed where
Mario's face is at Mario's face size; the CSS hexagons / chr_10 / 11 / 12 / 13 / 70 / 90 from that, stock icons = MHUR's
face icon (T_ui_com_cahraface_Ch101, the same for every costume), name plates "CEMENTOSS" from the game's own lettering.
chr_40 is Mario's art (no set framing for it).

### Other

- Kirby: `kirby_copy_trait()` 0x48 -> Shooter, kirby.mscsb rebuilt (only that function differs from the shipped one;
  0 stack problems, globals 118 / 128, rolloff_hold_test and kirby_newcopy_test ok). Kirby can't copy new kinds (as
  Squirtle / Byleth): the trait is ready for when he can.
- Sounds / voice: Mario's (his banks under Cementoss's names, own ids).
- Sm4shCommand: no new scripts or motion slots (a note under his heading in ModAnimNames.txt, shipped as
  OPTIONAL_Sm4shCommand/ModAnimNames.txt: a text file next to the exe, no rebuild needed for it).

### port_check (tools/port_check.py cementoss PKG)

Over the v1 package: what doesn't apply to a non-Ultimate port, and why:
- P1 stats-base ERROR: his stats are Mario's on purpose (v1: Mario's moves; his own stats come with his moveset).
- R1 win-camera ERROR: Ultimate's win cameras; MHUR has none (the result scene's default camera plays).
- E12 effect-leak ERROR: Mario's own custom-move effect scripts (slots 0x211 - 0x218, 0x223, 0x227: the fireball
  variants' hand fire), byte for byte Mario's but the moved ids; vanilla Mario plays them the same.
- P2 / P4 (Ultimate's stats / sizes): skipped (INFO; port_check now says so for a fighter Ultimate doesn't have).
- WARN E1 / E3 (Ultimate effect conversion), F1 (Sephiroth's Shadow Flare ring: no Ultimate params for him; it uses its
  default ring), A1 (soundlabeltable: unchanged, his banks alias Mario's rows).
The real one it found, A6 (his banks on Mario's ids), is fixed.

### Not yet tested in game

Everything: the slot and executable, the model / costumes / textures in Smash 4's renderer, every motion, the jab
chain, the forward air's tracking (energy 3 / 1 in an aerial is Hero's fix 88 pattern, which was), the retargeted
Mario moves' hitboxes on his bones, the hurtboxes, the ledge hang, the portraits / CSS, the loser panel framing, the
sounds with Mario in the match.

## v2.2

Install over v2.1 (only the changed files): `INSTALL_TO_code/cross_f.rpx` = **exe_v46z_gkb21_cem5** (sha1 1e92088d...:
cem4 + the cave's new safety pass; the weapon kinds, Greninja's case, Kirby's pool hooks and the sound-alias row as
before), `INSTALL_TO_data/` (his body motions, the four articles' models / motions / scripts / MSC, his MSC and body
scripts, sound banks + soundseq, the HUD's `ui/info/dmg`), `INSTALL_TO_data_and_data_us_en/param/fighter/`
(`fighter_param.bin`: run / dash speeds; `fighter_param_vl_cementoss.bin`: the jab / forward air IASA).

### Where every value comes from

"MHUR data" = read from MHUR's own files: the montages / sequences (raw `Character/Ch101/Animation/**`, through
`tools/cementoss_mhur_timing.py` -> `fighters/cementoss/mhur_timing.json`), the meshes (`Effect/Mesh/*.pskx`), the
Cascade effect props, the ParamDB master tables (`ParamDB/MasterParam/*.json`, group / row Ch101). "guess" = no MHUR
data for it in the uploads.

| value | v2.2 | source |
|---|---|---|
| every MHUR-sourced motion's speed | MHUR's real play time at 60 fps: sequence RateScale (1) x montage segment rate (1) x the `ANS_AttackAnimSpeed` time stretch (`_defaultRate`) | MHUR data (montages) |
| jab 1 / 2 / 3: hit frames | 14-17 / 11-13 / 12-14, 18-19, 23-25 (the third hit 地上格闘4: a launch) | MHUR data (`ANS_Attack`) |
| jab: next jab (flag 0x2100000D, which v1 left out: bug 16) | jab 1 frame 28, jab 2 frame 23 | MHUR data (`AN_AttackComboChain`) |
| IASA (vl cancel frame) | jab 44 / 36 / 51, forward air 36 | MHUR data (`AN_ReturnToNormal`) |
| forward air hit / homing / landing lag | hit 13-24, homing frames 1-15 at most 3.26 a frame (1500 cm/s), landing lag 3-36 | MHUR data (`ANS_Attack`, `ANS_AttackChase _initialSpeed`, `AN_SetEnableAttackLanding`) |
| specials' frames (MSC) | alpha shot 44 (fire 1); beta slam 23 / 33, hold loop 59, rise 14, flip 11, dive loop 15, landing slam 25 / 38, air end 16; gamma start 6, hold loop 20, fling 47 (fire 1) | MHUR data (montages + `AN_ProjectileNotify` / `BP_ProjectileNotify2`) |
| loops | Wait1-3: co000's Loop section (0.8 - 1.83 s); beta's hold sa001 and gamma's hold segment eased into their start (loop_blend) | MHUR data (sections) / seam blend (mine) |
| damage | ball / pillar / wall / ball / slab per level = DamageValue / 7.5 (alpha 個性1 + 個性1(柱), beta 個性2, gamma 個性3 + 個性3(柱); jabs 地上格闘1-4, forward air 空中格闘1) | MHUR ParamDB DamageParamTable |
| hit kind | DamageType 1 no flinch (alpha's ball: flinchless, 0 knockback), 2 a flinch (gamma's ball: 361 / KBG 30 / BKB 20), 3 a launch (KBG 60 + 25 x HitPower, BKB 40) the way DirectionType says (structures 4: up / the growth; wall 1: forward 40) | MHUR ParamDB (DamageType / HitPower / DirectionType); the Smash numbers from them: mine |
| magazines | as v2 (the table matched) | MHUR ParamDB MagazineParamTable (identical to design.md's) |
| block sizes | pillar (alpha) = SM_ef_Ch101_wall_00: 24.1 wide x 64.9 tall (43 deep); wall section (beta) = wall_01: 24.8 x 64.9 (24.5 deep); slab (gamma) = wall_02: 65.3 x 6.5 (65.3 deep); ball r 7.2 (hitbox 5.8); x1 / 1.15 / 1.3 at L1 / L2 / L3 | MHUR data (meshes, cm x 23.5 / 180.1: his SK_Ch101 is 180.1 cm); which mesh is which: the skills' break effects' pieces (wallBreak_00-09 / 10-19 / 20-29) and the projectile generators (Unique1 / WrappedUnique2 / Unique3); the x1.15 / x1.3: guess |
| block orientation | broad side across the shot (seen edge-on from the camera), as MHUR faces a wall to its shooter | MHUR (meshes); preview `blocks.png` |
| run / dash | run max 1.833 (walk 1.1 x DashLastSpeed / RunLastSpeed 1000 / 600), dash 1.467 (x DashInitial / DashLast 0.8); walk, jumps, gravity: Mario's | MHUR ParamDB ActionParamTable (Ch101; ActionParamSGTable is the same row plus ParkourableAssistMaxHeight: SG not used) as ratios on his Smash walk |
| crawl 0.66 | CrouchMoveRate 0.6 x walk | MHUR ParamDB ActionParamTable |
| block health | pillar 40, wall section 50, slab 30 (x size); an attack's clank with its detector hitbox takes 8 | guess (MHUR gives none; BGDamageRate 1.0: attacks hurt cement fully) |
| rise / spread times | pillar 18, wall section 12, slab 15 frames | guess |
| projectile speeds / life | alpha 3.2, gamma 2.6 a frame, 2 s | guess (life: website) |
| hold limits | alpha 3 s, beta 90 frames, a section every 8 frames, 4 sections | guess |
| air tech | user's numbers (x0.3, 12 units / 8 frames + 0.5, intangible 10, act 16); MHUR's BP_ActionDamageAirRecover constants (Kismet scan: 0.8, 0.3, 800 / 200 / 1.0, 200 / -10 / 500, 0.4, 1.5) noted as leads only | user / MHUR blueprint leads |

### The bugs (`bugs_v2.md`) and what changed

1. **Walk / dash / run didn't move him**: Smash moves walks, runs and rolls by the motion's root (TransN) travel and
   MHUR's clips have none. Walk Slow / Middle / Fast, Run, the forward roll (EscapeF) and the tech roll (PassiveStandF)
   now carry Mario's travel per frame (`motions.json` `"move": "base"`, `tools/ue4_fighter.py base_root`: his own curve
   when the lengths match, else its rate per frame). Every other MHUR / Ch000 motion was checked: the rest of Mario's
   travelling motions (dash attack, get-up rolls, ledge, items) are Mario's retargeted ones with his travel.
2. **Air tech**: the tumble's momentum is the damage energy (4 / 5), which v2 left on, and v2's speeds (KineticModule op
   0x11 on energy 3) do nothing in the air. Now: the damage energies off at the tech's start, and every speed through
   the energies' reset (op 0xE: Mario's cape does it so) - `cem_set_speed`.
3. **Forward air**: the same speed fix (it only got gravity's part before); the area now 40 above / below him too;
   MHUR's chase window and speed.
4. / 5. **No hitboxes**: the articles' ACMD hitbox waited for FRAME 1 of a motion played at rate 0. Their MSC now makes
   the hitbox every frame through AttackModule op 0x272C (ACMD Extended_Special_Hitbox's own path): the balls while
   they fly, the pillar / wall section / slab only while growing (a capsule base to tip, launching the way it grows).
6. **Choppy aim**: the aim strips are interleaved (frame = time x 13 + aim): the MSC sets a fractional aim index, and
   the game's own in-between of two frames blends the two neighbouring aims: the arms follow the stick continuously.
7. **Loops**: Wait1-3 loop MHUR's Loop section only; the holds' loops are seamless (loop_blend); the strips loop inside
   their own segment.
8. **Growth blocked by fighters**: the cave no longer holds a box for a fighter: he rides the top, or is pushed out of
   the side / onto the top / under it (`tools/cementoss_cave.c cem_safety`; cave test: 72 / 0).
9. / 15. **Orientation / size**: the blocks rebuilt from MHUR's meshes at his scale and orientation (above).
10. / 11. / 13. **Beta**: built as sections - each step (8 frames while held) one more column next to the last on a grid
   of its width: forward on neutral or forward, Z only when steered there (one row each way), never onto itself, never
   back behind its start on the stage line unless it has been in Z, around him (into the screen) instead of through
   him, never past a ledge. Sections never move or grow sideways (no jutting); collision only for the stage-plane ones.
12. **Breakable**: health per block; while standing a harmless detector hitbox (0 damage, no flinch, no effect) clanks
   with attacks (AttackModule op 0x2726, kind 0) and each clank takes 8; at 0 it breaks (crumbles at once). MHUR's
   break effects (wallBreak_*) are Cascade particle systems: not built (effects are a to-do); no crack textures yet.
14. **Aim behind**: never: a back input aims straight up / down (or keeps the aim when level), no turn.
16. **Cancel windows**: MHUR's (above); the jab combo flag v1 had left out.
17. **HUD**: each slot 2.5x, the three stacked above his portrait, lower (previews `hud_before_after.png`; fits a
   4-player panel, clear of the percentage and name).
- **Taunts** (the user): actionable from their first frame (the Wait status's transitions in the appeal loop, `func_690`:
  tested walk / jump / special / shield), each says its emote's own line (MHUR's emNNN with VoCh101_EmotionNNN)
  through a voice pick (Low_Voice_Clip 0x8000000B-D) at once, not cut when cancelled.
- **Voice pools** (the user): MHUR's cues pick among their waveforms; the variants are added (tones 51-76 at Mario's
  labels 0x36-0x4F) and the voice picks roll among each pool (equal weights: MHUR's ACB pick rule isn't in the decoded
  cue sheets): attacks (Attack1 / S / M _0-2), strong attacks (L / L2 _0-2), damage (DamageMedium_0-4), launched
  (BlowOff_0-2 + Hard_0-4), teeter (Surprise_0-2); the skills' lines one of AttackUnique1S / 2S / 3S / UniqueAir2S _0-2
  at random (MSC randi).

### Tests

`cementoss_msc_test.py` 0 failures (v2's, v2.1's and: aim fractional / never behind, beta sections (attached, forward,
Z, depth, facing left, ledge, around him), air tech energies, forward air 40 up / down, taunt cancels, MHUR timing of
the specials / jabs / forward air against `mhur_timing.json`, the articles' damage per level 1-9 (never shared between a
projectile and its structure), alpha no flinch / gamma flinch, the pillar's rising hitbox); `cementoss_cave_test.py`
72 / 0 (the safety pass's pushes); msc_stack_check 0 (globals 115 / 128); `import_call_check` 0; port_check over v1,
v2, v2.1, v2.2: the three non-Ultimate errors only (P1, R1, E12), the C4 warning gone. Previews: `blocks.png` (the
blocks at growth stages, L1-L3, next to him), `aims.png`, `hud_before_after.png`.

### Not known until tested in game

The fractional strip frames' blend (the game interpolating a set frame), the article hitboxes from MSC (0x272C on a
weapon), the clank-based breaking (a weapon's detector hitbox clanking with fighters' attacks: may also make an
attacker rebound), the articles' turned hitbox axes (pillars from walls / ceilings), the energy resets in the air,
the taunt sequences' persistence, the pushes' feel.

## v2

Install over v1 (no wrapper folder: `INSTALL_TO_code/cross_f.rpx` = **exe_v46z_gkb21_cem3**, sha1 3869497d...;
`INSTALL_TO_data/` fighter/cementoss and ui/info/dmg). The scope the user set: his three specials as designed
(`design.md`), cement with growing collision, magazines, the skill HUD, MHUR's sounds / voice, the facing fix,
Ch000's shared animations, the air tech. Not in v2: effects (MHUR's are Cascade particle systems: none built; to do),
level-up cards (levels are variables, fixed at 1: below), Plus Ultra, the up special (the user's), his art.

### The executable (exe_v46z_gkb21_cem2 -> exe_v46z_gkb21_cem3)

Two patches on v1's executable, nothing else changed (Greninja's descriptor case 0x04BAB6D4 = 0x04BF49E0, Kirby's copy
pool cave / hook and the sound-alias row 0x04BAE12C compared word for word: unchanged; `import_call_check` 0):
- `tools/cementoss_cave.py` (C: `tools/cementoss_cave.c` + `cementoss_cave_hooks.S`, clang for the 750, ld.lld at
  0x04BF8000): the text grown to 0x04C00000. **The cement table**: any object may own one box of stage collision
  (docs/runtime-collision.md's recommendation): made with the game's own ground creator (0x02D49F2C: a solid box is
  Mario Maker's 5-vertex block, a passable slab one 0x2000 line), reshaped every frame its owner rewrites it (vertex
  move 0x02D5D668 + recompute 0x02D5C3F4: the box grows, riders carried by the game's moving-ground code), removed
  through the game's queue (0x02D4A27C); a safety pass (a fighter in a new / grown box is put on top or out of the
  nearer side; "held" while one stands where it would appear); the pools checked before every create (grounds +48,
  lines / vertices +240, handles +48 raised in the manager's sizing, computed path and Stage Builder's), at most 40
  boxes alive, a box not rewritten for 20 frames (owner gone) removed, all cleared at the manager's init. The
  user_entry variables CEM_X0 ... CEM_LIVE (0x0F0003DB - 0x3E1) and the HUD words CEM_HUD_A / _B / _G (0x3E2 - 0x3E4)
  on the hv_var chain before Line_Test's. **The HUD**: a hook on the damage panel's update (vtable 0x10087214 +0x3C,
  chained after Greninja's gauge / the trait badge) shows "cemhud_mc" on a Cementoss's panel and drives its frames. **His
  motion table**: 8 of Mario's special slots for kind 0x48 renamed to his new animations (0x212 SpecialNShot, 0x216
  SpecialAirNShot, 0x21A SpecialSHold, 0x21B SpecialSEnd, 0x21E SpecialAirSDive, 0x21F SpecialAirSLand, 0x220
  SpecialAirSEnd, 0x22A PassiveAir).
- `tools/weapon_expand_append.py --append-at 0x04BFD000 --append-limit 0x04C00000` (the grown space; from cem13 on the
  limit is **0x04BFE800**: the cave's .bss lives above it, v3.3.3.1): his four articles,
  weapon kinds **0x1A5 cemball, 0x1A6 cempillar, 0x1A7 cemwall, 0x1A8 cemslab** (Mario's fireball copies with their own
  singletons, the fireball's native per-frame code off: `nop2` 0x1C / 0x3C, port_check W1), after Greninja's reserved
  0x1A1 - 0x1A4 (`reserved_weapon_kinds`); his article list 0x0, 0x1, 0x2, 0x4, 0x5, 0x1A5 - 0x1A8.

**The next build on top of this one** (Greninja's or anyone's): build on exe_v46z_gkb21_cem3; the cement cave owns
0x04BF8000 - 0x04BFD000, the appended kinds 0x04BFD000 - 0x04C00000, the hv_var chain's 0x3DB - 0x3E4 and the damage
panel vtable +0x3C (chain to it, as it chains to the previous one).

Tests: `tools/cementoss_cave_test.py` (unicorn on the game's own ground manager, constructed and sized by its own code):
71 checks, 0 failures (the words, the slack, the motion table; create / grow / ray hits / platform / remove / safety
push / owner sweep / pool limits / reset; the HUD words and frames on a fake panel). `weapon_expand_append.py test`:
the four kinds through the 13 switches, descriptors, getters, accessors, path builders, singletons (nop2 slots lead to
a blr), the article list; its 22 failures are the known ones (the by-design "cave within", Greninja's 0x1A1 - 0x1A3 not
in the spec, the motion info check that fails the same for Byleth's arrows / whip).

### The specials (`cementoss.c` "Cementoss v2", `fighters/cementoss/weapons/*.c` from `tools/cementoss_articles_msc.py`)

Damage = MHUR's / 7.5 (alpha ball 5.3 - 8, pillar 8 - 10.7; beta wall 16.7 - 24; gamma ball 5.9 - 8, slab 9.7 - 13.3,
level 1 - 9). Levels: `cem_lv_a / b / g` (MSC globals, 1 until the cards come: everything below reads them: shots,
reloads, penalties, size+ at 4 and 9, MHUR's L1 / L2 / L3 cement variation at 1-3 / 4-8 / 9).
- **Magazines** (design.md's table): a use spends a shot; shots reload one at a time after the delay; emptying it
  starts the penalty (its delay, then its reload). Refilled at the match start and after a KO.
- **alpha, Pillar Split** (neutral, status 0x152): held (at most 3 s), aimed with the stick (13 steps of 15 degrees
  from straight down to straight up; a back input turns him), the arms / bust / waist follow the aim (the hold pose is
  ab001 frame 5 with the aim applied procedurally: MHUR's ai000 - ai005 poses are mesh-space additive and could not be
  checked). On release the throw (ab001 2 - 24, its strip per aim): the cement ball (speed 3.2, 2 s) flies; where it
  meets the stage a pillar rises (18 frames) out of the surface's normal (floor, wall or ceiling): 42 tall x 9 wide at
  level 1 (x1.15 / x1.3 at 4 / 9), solid, 30 s, at most 7 (the oldest goes). Fired at his feet, he rides it up (its
  top carries him).
- **beta, Load-Bearing Wall** (side, 0x153): ground sa000 (the slam, the wall starts 14 in front) -> sa001 hold (at
  most 90 frames) -> sa002; air sa010 flip -> sa011 dive (falls at 3.2 until he lands, at most 90 frames; sa013 if it
  ends in the air) -> sa012 landing slam -> hold -> rise. While held the tip grows 2.5 a frame where the stick points:
  left / right along the stage, up / down into / out of the screen (Z, at most 36 deep), never back behind its start on
  its first line (a reversal is ignored) unless it has been into Z and come back, and around his body (in, along, back
  out) rather than through it; it waits at a ledge (no floor ahead: Line_Test). Each turn starts a new section (an article: at
  most 16 a wall); the whole wall is 100 / 115 / 130 long at most by level (30 at least, a tap), 18 tall x 3.2 thick
  (x size), standing 50 s; collision where a section crosses the stage plane (its on-plane part as a solid box; a
  section crossing in Z: its thickness). At most 3 walls (the oldest goes) and 16 sections alive.
- **gamma, Structural Slab** (down, 0x155): sa040 / sa050 start (10 frames), the arms-forward part (5 - 22) looped
  while held and aimed (a slight air stall: fall speed 0.6), the fling on release: the ball (speed 2.6) becomes a
  passable slab where it lands (32 x 3 at level 1, x size; spreads in 15 frames), 30 s, at most 3; he is pushed 1.2
  away from the aim and his momentum is kept x1.1.
- Cement **grows with its collision** every frame (the model's joints and the box from the same length); a fighter in
  the way stops a pillar / slab growing until he is clear (nobody inside); riders are carried; at the end it shrinks
  away and its collision goes with it.
- Hitboxes: each article's game script is one Extra_Special_Hitbox whose damage / size are its MSC's VAR_0 / VAR_1
  (size 0 = off): the ball while flying, the pillar / slab / wall section while growing.

### Skill HUD (`tools/cementoss_hud_flx.py`, cave `cem_panel`)

MHUR's own skill slot (WBP_UniqueInfo) rebuilt from its sprites (no art made): the magazine base, the skill picture,
the alpha / beta / gamma type mark, the yellow magazine bar (shots / max), the dark red reload bar, "Lv." + digit. Three
slots in a row **above his damage panel** (2.5 x the portrait hexagon's width, centred 0.55 of it to the right, its
bottom 0.62 of the hexagon's height above the hexagon's top), on his panel only; a skill in its penalty reload is
dimmed. The data: `ui/info/dmg/dmg.flx` + `texlist.lst` (the newest installed, Greninja's beetle safety v1, + texture
slot 137 `img-00137.nut`, id 0x2800FE32). Previews: `hud_row.png`, `hud_panel1.png`, `hud_panel3.png`.

### Sounds and voice (`tools/cementoss_sound.py`)

His own banks (ids 46224 / 46225 from v1) with MHUR's audio swapped in by tone index (Mario's labels and volumes kept;
the packed audio rebuilt without the replaced tones'): se swings / dash / aerial whooshes <- SeCh101_Attack1 /
AttackKillWhoosh; the specials' tones <- SeCh101's shot, wall rise, wall crash, Unique3 charge / shot (played from MSC:
`cem_sound`, alpha's shot, the pillar, beta's start / dive / landing, gamma's hold / fling, the slab). Voice: every one
of Mario's 50 named tones but his name call <- VoCh101 (attacks: Attack1 / AttackAir1 / AttackS / M / L / L2 /
AttackCharge variants; damage: DamageMedium / BlowOff / Hard / Light; KO: DamageDead; Climb, Recover (tech), ItemGet,
Jump, DamageSurprise (teeter, dizzy), DamageKnockDown (sleep); taunts: chat emotes Emotion000-002; wins: Win, ResultS,
ResultA); the specials' lines (AttackUnique1M / Unique2M / UniqueAir2M / Unique3M) on Mario's unused 046 - 049.
Kept Mario's: footsteps, landing, jumps, rolls, smash charge sounds, the up special and Final Smash sounds (MHUR has no
such cue in the upload), the cheer bank. The cement crumble at the end of a block is silent (an article plays no fighter
sound: to do).

### Facing fix (the user's v1 report: walk / forward air facing the camera)

MHUR's forward is the model's +Z turned 20 degrees toward the camera (`ue4_config.json` yaw -20; v1's -72 put his
front to the camera). Every MHUR-sourced motion rebuilt; Mario's retargeted motions byte for byte as v1 (247 same, the
46 that differ are exactly the MHUR-sourced ones). Proof: `tools/cementoss_facing.py` (chest / feet yaw, 0 = his
facing; Mario's in the same measure) and game-camera sheets side by side with Mario: previews `facing_*.png` (Wait1,
WalkMiddle, Dash, Run, AttackAirF, Attack11, the crouch, damage, rolls, down, capture, the air tech, the specials).

### Ch000 shared animations (`motions.json`, `"Ch000:"` pieces; `tools/cementoss_build.py motions --ch000`)

MHUR's shared character's clips retargeted rotation-only onto his bind (Ch000's bind differs: pelvis height x
84.9 / 90.3), re-timed to Smash's frame counts ("frames": "base"), the same facing rule:

| Smash motion | MHUR clip |
|---|---|
| Squat / SquatWait (+Item) / SquatRv | co151 CrouchBegin / co150 CrouchIdle / co152 CrouchEnd |
| DamageHi1 / N1 / Lw1 | dm102 DmgFrontNagara (yaw 10) |
| DamageHi2-3 / N2-3 / Lw2-3 | dm110 DmgFrontWeak (yaw 10) |
| DamageAir1-3 | dm118 DmgFrontWeakAir (yaw 10) |
| DamageFlyN / Top, Hi, Lw, Roll | dm020 BlowOffBack, dm029 BlowOffFront, dm019 FallOffBack, dm023 BlowOffBackMomi |
| DamageElec | dm050 DmgElectricShock |
| DownBoundU / WaitU / StandU | dm030 KnockDownFaceUp (its last frame for the wait) / dm080 GetUpFaceUp |
| DownBoundD / WaitD / StandD | dm031 KnockDownFaceDown / dm101 DownFaceDown / dm081 GetUpFaceDown |
| Passive (ground tech), PassiveStandF | dm090 RecoverFront, co050 AvoidF |
| FuraFura, FuraSleepLoop | dm040 DmgStun |
| CaptureWaitHi / Lw, CapturePulledHi / Lw, CaptureDamageHi / Lw, CaptureJump | dm060 DmgCaptured, dm055 DmgCaught 0-20 / 20-40, dm061 DmgCapturedAir |
| EscapeF (forward roll) | co050 AvoidF, turned -70 over 25-85 % (the roll ends facing back, as Smash's) |
| LightGet / HeavyGet, LightEat | co160 PickUpItem, co161 UseItemStart |
| PassiveAir (new, the air tech) | co055 PassiveAir |

v2.1 adds SquatF / SquatB (co153 / co154: the crawl, below). Kept Mario's, and why: EscapeB, EscapeN,
PassiveStandB: MHUR has only a forward dodge roll; FuraFuraStart / End, FuraSleepStart / End, CaptureCut: no matching
clip (the loops are mapped); dm065 - dm067 (freezing): Smash's freeze is a held pose, no motion; co162 / co163 UseItem:
Smash's item uses are throws / swings (Mario's fit); the other dm1xx variants (back / side hits): Smash 4 has front
damage motions only.

### v2.1: the crawl (the user: MHUR's crouching walk)

Smash 4's crawl is the game's own common code once a fighter has it; what a kind that never crawled needs:
- **The flag**: fighter_param **0x11B** (`0x1300011B`, squat_walk_enable; `reference/fighter_param_attributes.csv`
  column 285 "Has Crawl", its row 1 the ID) = 1 for kind 0x48 (`tools/fighter_param.py set`; the file v1 installed,
  one byte changed, round trip OK). The fighters with the flag set (Yoshi, Pikachu, Luigi, Bowser, Sheik, Wario, Zero Suit,
  Diddy, Lucario, Rosalina, Wii Fit, Duck Hunt, Greninja, Pac-Man, + Giga Bowser, Wario-Man, Mega Lucario) are
  exactly the ones whose motion tables in the executable name SquatF / SquatB (checked: Lucario, Wario, Diddy, Duck
  Hunt, Greninja, Bowser, Luigi, Pac-Man, Pikachu, Rosalina, Sheik, Wii Fit, Yoshi; Mario's slots are empty).
- **The statuses are already in his MSC** (every fighter's mscsb has the common code): SquatWait's main (func_601)
  reads the flag and enables the crawl transitions (func_618 / 620 -> func_619 / 621 on the crawl commands
  `global31` 0x400 / 0x800); SquatF / SquatB are statuses 0x13 / 0x14 (main func_605 / 607, kinetic type 0xE
  MOTION_LOOP: the animation's TransN moves him); func_626 / 627 / 632 take the speed toward the stick's rate (common
  sensitivities 0x200001B - 1E) x the max and set the motion's rate so the TransN travel matches it.
- **The max speeds** are instance floats 0x16 / 0x17 (func_629), which a crawler's own native set-up fills from its
  vl (Greninja's m17 "Crawling" 0.7 / 0.5) and nothing fills for Mario's kind: his MSC sets them (`cem_crawl_speeds`,
  in the statuses' pre and init keys before the game's func_595 / 596 / 626): **0.66** forward and back (MHUR's
  crouching move rate 0.6 x his walk_speed_max 1.1).
- **The motions**: `A05SquatF` / `A05SquatB` from co153 / co154 (MHUR's 22-frame loops, 30 fps -> 45 frames), the facing
  rule (yaw -20), and TransN carried 29.04 / -29.04 along +Z over the loop (`motions.json` "move",
  `tools/ue4_fighter.py move_frames`), as the game's crawls are made (Greninja's SquatF: TransN 0 -> 8 over 21 frames,
  SquatB 0 -> -8, the last frame the first's pose); MHUR's clips have no root motion (bEnableRootMotion false).
- **The executable** (exe_v46z_gkb21_cem4 = cem3 + 4 words): kind 0x48's motion table slots 0x37 / 0x38 were empty
  ({0, 0}): `cementoss_cave.py` CRAWL gives them FitMarioBodyMainA05SquatF / B and the crawlers' flags 0x06000006
  (extra_kinds.json "motions" records the same, so a kind_expand rebuild writes them).
- No ACMD scripts on the crawl (his motion.mtable has none for 0x37 / 0x38: silent, as Mario's unused slots).

Tests: `cementoss_msc_test.py` crawl checks (SquatWait + the forward / back crawl input -> 0x13 / 0x14 with the flag,
nothing without it; the speeds 0.66; the motion rate at full speed 0x1000007 = 0.66 / (29.04 / 45); a second of full
stick: speed ratio 1, about 0.66 a frame of TransN), the cave test's slot check (72 / 0), port_check over v1, v2,
v2.1 (v2's three non-Ultimate errors only). Preview: `facing_SquatF_SquatB.png` (from the game camera next to
Greninja's, TransN held at the origin for the drawing; chest / feet yaw -21 / -22, as his other motions).
Not known until in game: what the game's MotionModuleF(0, motion) reads as a motion's travel (the test assumes the
TransN travel; if it read under 0.5 the game's code takes 20, and he would crawl at about 1.0 a frame), and whether
the frame count it divides by is 45 or 44 (0.675 or 0.66 a frame).

### Air tech (status 0x157, `cem_tech_*`; the user's design)

Tumble recovery only: tumbling in the air after hitstun (DamageFall), the jump button does the tech instead of the
double jump (the double jump is still there otherwise). co055 PassiveAir; intangible its first 10 frames only (leaving
the status ends it: nothing lingers); actionable from frame 16 (aerials, jump, air dodge, specials), Fall at its end
(25); momentum x0.3; the stick at its first frame picks a direction (8 directions; neutral none): a 12-unit shift over
the first 8 frames, then 0.5 a frame extra that way; once per airborne stint (reset on landing, the ledge, being hit;
v3.4.3: once per airtime, back only on the ground or at a ledge, not when hit).

### Sm4shCommand

Script / motion names (`ModAnimNames.txt`: his 8 new body slots, his articles' 16 scripts with their animations),
the CEM_* variable aliases, their help in New Commands' overview and Float_Var_Compare's / SET_FLOAT's help with
examples (`acmd_ext_help.py`, Events.cfg regenerated; every example compiles and round-trips). The package's
`OPTIONAL_Sm4shCommand/` holds the three data files (no exe change).

### Tests

- `tools/cementoss_msc_test.py` (cementoss.mscsb): 0 failures: magazines (shots, delays, reloads, penalties, levels,
  the HUD word), aim steps and the back turn, alpha's hold / release / 180-frame cap / throw frame / ball code, gamma's
  stall / fling / push / momentum, beta's steering (no reversal on its first line, Z turns, depth cap, facing left,
  ledge wait, the detour around him), the air tech (directions incl. diagonals, both facings, intangibility only in
  it, act-out leaves none, once per stint), the specials' sounds. msc_stack_check 0 problems (globals 111 / 128); the
  articles' four mscsb 0 problems.
- `tools/cementoss_cave_test.py` 71 / 0, `weapon_expand_append.py test` (above), `import_call_check` 0.
- Renders: `blocks.png` (each block at growth stages and L1 / L2 / L3), `aims.png` (the specials' poses at several
  aims), the facing sheets, the HUD.
- `tools/port_check.py cementoss cementoss_v1.zip pkg_v2`: 3 errors, all v1's non-Ultimate ones below (P1 stats-base:
  Mario's stats on purpose; R1 win-camera: MHUR has none; E12 effect-leak: Mario's own fireball-variant hand fire in
  his custom-move slots, 6 scripts now (v2 emptied two)). v1's M8 (the motion table naming animations main.pac lacked)
  is gone with v2's main.pac. W1 (the fireball's native code in his articles) was real and is fixed (nop2). WARNs as
  v1: A1, E1, E3, F1, and C4 on the air tech's shift (world X on purpose: the stick's direction on screen, tested
  facing both ways).

### Defaults chosen (not in the design; the user may change them)

Hold times: alpha 3 s, beta 90 frames (and a 90-frame dive cap), gamma until release (stall 0.6); block sizes above
(pillar 42 x 9, wall 18 x 3.2 (100 - 130 long), slab 32 x 3, x1 / 1.15 / 1.3 by level); no block health (cement
stands its full time; MHUR's health values are not on the page); caps: 7 pillars, 3 walls / 16 sections, 3 slabs, 40
collision boxes in all; HUD placement above the panel (above).

### Approximations

The aim poses are procedural (rotations of waist / bust / shoulders on MHUR's throw), not MHUR's additive ai poses;
article turns for wall / ceiling pillars use one sign rule (`cm_zsign`) not yet seen in game; the HUD's L1 / L2 / L3
pictures are the same image (the variants' pictures are not in the upload); the skill sounds are MHUR's cues on the
closest moment (MHUR's own cue timing is in its Blueprints, not read).

### Not yet tested in game

Everything new: the cave's grounds in a real match (layer pick, carry of riders on moving cave grounds, the safety
push's writes, the raised pool reserve on the heap), the articles (op 7 joint translation on weapon joints, the
0x2717 turn signs, the fireball base with nop2), the HUD (placement in the flx, frames / visibility), the specials'
feel, the sounds' timing and volume, the air tech's intangibility clear, gamma's ground push (energy 3), one pending
spawn at a time (VAR_24 mail).

## Rebuild

Inputs: his rip (`SRC` = `.../Ch101`), Mario's vanilla fighter folder (the user's `mario - Copy.zip`), the user's newest
data files (above), exe_v46z_gkb21, the empty swing / helper bone files the Ultimate ports use (`EMPTY`: Cloud's model.sb, Kirby's model.nhb; port_sources.json empty_dir).
```
python3 tools/add_fighter.py --param FIGHTER_PARAMS_V2/param --param BYLETH_SOUND_V1/param --param BYLETH_USERDATA_V2/param \
    --param USER/param --param VANILLA/param --ui USER/ui --msbt BYLETH_USERDATA_V2/ui/message/melee.msbt \
    --kinds tools/extra_kinds.json --only cementoss --out DATA
python3 tools/add_fighter.py --kinds tools/extra_kinds.json --only cementoss --folder MARIO KF
python3 -I tools/cementoss_build.py models SRC MARIO KF/fighter/cementoss --empty EMPTY
python3 -I tools/cementoss_build.py motions SRC MARIO KF/fighter/cementoss
python3 -I tools/cementoss_build.py scripts MARIO/script/animcmd/body KF/fighter/cementoss
python3 -I tools/cementoss_build.py vl VL_MARIO DATA/param/fighter/fighter_param_vl_cementoss.bin SRC MARIO KF/fighter/cementoss
python3 tools/cementoss_build.py msc KF/fighter/cementoss
python3 tools/sound_bank_ids.py renumber KF/fighter/cementoss/sound --name cementoss --out OUT
python3 -I tools/cementoss_portraits.py SRC/GUI USER/ui/replace/chr DATA/ui/replace/chr OUT --contact PNG
python3 tools/result_param.py port RESULTS_PANELS_V1/result_param.bin OUT cementoss --like mario --base-skel MARIO_VBN \
    --base-result MARIO/motion/bodyresult/main.pac --skel KF/.../c00/model.vbn --wins KF/.../bodyresult/main.pac
python3 tools/cementoss_msc_test.py KF/fighter/cementoss/script/msc/cementoss.mscsb
```
Executable: as "The slot" above, then sound_alias_cave's table row (`sound_alias_cave.build()` against the executable:
only the 0x48 row differs).

Executable (the builder after v3.4.3): `tools/cementoss_cave.py` lays Mewtwo's cave over its words as its last step (its
args carry it; `--no-mewtwo` for this cave alone), so every build below ends with his hook outermost in the panel chain
("Executable builds: Mewtwo's cave laid over" above).

v2 (over v1's KF; ASSETS = the MHUR asset library, CH000 = MHUR's Ch000 export, E = a work folder):
```
python3 -I tools/cementoss_build.py motions SRC MARIO KF/fighter/cementoss --ch000 CH000
python3 -I tools/cementoss_build.py articles SRC MARIO KF/fighter/cementoss
python3 tools/cementoss_build.py v2scripts KF/fighter/cementoss
python3 tools/cementoss_build.py msc KF/fighter/cementoss
python3 tools/cementoss_articles_msc.py --compile KF/fighter/cementoss
python3 tools/cementoss_sound.py V1/fighter/cementoss/sound ASSETS KF/fighter/cementoss/sound
python3 -I tools/cementoss_hud_flx.py INSTALLED/ui/info/dmg ASSETS OUT/ui/info/dmg
python3 tools/weapon_expand_append.py CEM2.rpx KINDS_V1.json tools/extra_kinds.json E/weap_args.txt \
    --append-at 0x04BFD000 --append-limit 0x04BFE800      # (0x04C00000 before cem13: v3.3.3.1)
python3 tools/cementoss_cave.py --rpx CEM2.rpx --out E/cave_args.txt
python3 tools/rpx_patch.py CEM2.rpx CEM3.rpx $(cat E/cave_args.txt) $(sed 's/grow:0x[0-9A-F]* //' E/weap_args.txt)
python3 tools/cementoss_cave_test.py CEM2.rpx CEM3.rpx E/weap_args.txt
python3 tools/weapon_expand_append.py test CEM3.rpx CEM2.rpx KINDS_V1.json tools/extra_kinds.json 0x04BFD000 0x04C00000
python3 tools/cementoss_msc_test.py KF/fighter/cementoss/script/msc/cementoss.mscsb
python3 tools/port_check.py cementoss cementoss_v1.zip cementoss_v2.zip
```
v2.1: `cementoss_build.py motions ... --only A05SquatF,A05SquatB`, `cementoss_build.py msc`, `fighter_param.py set
V1/param/fighter/fighter_param.bin OUT 0x48 0x11B=1`, the cave built again (`cementoss_cave.py`: CRAWL) and patched as
above (CEM4.rpx), `cementoss_cave_test.py CEM2.rpx CEM4.rpx E/weap_args.txt`.
KINDS_V1.json: extra_kinds.json as v1 built it (Cementoss's record without "weapons").

## MHUR cooked assets (`tools/ue4_cooked.py`; the asset library for v2 / v3)

The user's second upload is MHUR's raw cooked UE4 packages (uasset / uexp / ubulk, legacy file version -7, UE4 version
0), plus GUI.zip's `GUI/InGame` and `GUI/Common` (read from Drive by range requests) and the loose English CriWare voice
banks. `tools/ue4_cooked.py` (tool code only; the outputs are game data, never committed) reads them without a .usmap:
- **Properties parse without mappings**: MHUR cooks without `PKG_UnversionedProperties`, so every property is tagged.
  Material parameters, data assets / tables, sprite rectangles, blueprint defaults and **UMG widget trees** (slot
  anchors / offsets / sizes, brushes, progress-bar styles, text) come out as JSON (`dump_package`, `widget_tree`).
- **Textures** (FTexturePlatformData by its PF_ FString, then the mip table; BC1-7, BGRA8, G8, FloatRGBA ...; cubes as
  crosses), **static meshes** (vertex / index buffers found by structure, materials from StaticMaterials -> OBJ + the
  umodel-style static .pskx `ue4_fighter.Psk` reads), **sounds** (ACB @UTF tables -> cue names -> AFS2 / HCA ->
  ffmpeg -> wav; streamed voices from `<bank>.awb`, matched by the ACB's MD5), **StringTables**, **PaperSprite** crops,
  **.locres** (none uploaded yet).
- Checked against umodel / the user's UModel fork: the 56 Ch101 effect meshes and 38 Supply meshes match (triangles,
  positions, UVs, winding, per-triangle materials); 252 HUD pngs are pixel-identical; 80 HUD material instances'
  parameters match. `pskx_mesh()` reads UModel exports, so later ones drop into the same tools.

The library (`scratchpad/cem2/assets/`, built by `ue4_cooked.py library OUT raw gui_raw --awb raw/CriWare/en`):
5564 packages indexed in `index.json`, 1389 textures, 312 meshes, 289 sprites, 420 widget outlines, 393 wavs (16 SE,
377 English voice lines; HCA cipher 0, no key), `props/` (every package's properties), contact sheets in `_sheets/` and
card renders in `_renders/`, and `SUMMARY.md` (what each item is). The points the next parts depend on:
- **Level-up card** = MHUR's rainbow "Lv. UP" card, supply **Su011** (`DA_Su011` = LEVELUP): mesh `SM_Su011` (face
  `MI_Su011_hologrampaper_B` with `T_ef_Rainbow_Supply` over `T_Su011_Item_D` / `_ColorMask` / `T_Su_kira_N`, frame
  `MII_Su011_main`, vertical glow beams), HUD icon `T_ui_HUD_Su011`, pickup effect `PS_it000_get_03`, vanish dissolve
  from `BP_SuBase`. (`SM_Su021_levelCard`, despite its name, is the pink "Re" respawn card, DA_Su021 = RESPAWN.)
- **Skill icons**: `T_ui_Skill_Ch101_Unique1` = alpha pillar, `_Unique2` = beta wall, `_Unique3` = gamma slab (MHUR's
  Unique1 / 2 / 3 everywhere: icons, DataAssets, effects `PS_Ch101_skill01/02/03*`, SE `SeCh101_AttackUnique1/2/3*`).
- **HUD widgets** (layouts in their `.widget.txt`): skill slot `WBP_UniqueInfo` (magazine bar + cooldown bar, level
  counter `WBP_AbilityLevelCounter` = "Lv." + `T_ui_level_number` digit flipbook), level-up message `WBP_LvupMessage`,
  level-up menu `LVupShortcut/WBP_LVupShortcut`, Plus Ultra gauge `WBP_PUInfo`, HP / GP `WBP_PlayerStatus`.
- **Voices**: every in-battle cue by name (attacks, AttackUnique1-3 S/M/L, PlusUltraH, damage, KO, Win, CharaSelect).
- Not in the upload: the English (or any) **text**: MHUR's StringTables hold placeholder keys; the translations live in
  `Localization/Game/<culture>/Game.locres`. The Japanese voice AWBs. Ch101's `Unique*_2` skill icons.

## Series: My Hero Academia (css_portraits_fix_v2)

User: "This should be the logo used for Cementoss. Please make it match the style of the other Series symbols (Grey
semitransparent)" (the MHUR logo, a user file: neither it nor the textures are in the repo), then "Yes, build the new
executable for both series." Cementoss's series is My Hero Academia, id 0x2C (44): `tools/series_cave.py --add
0x2C:myheroacademia` (with Dragon Quest 0x2B: the executable 101a3866, rebuilt by `tools/exe_chain.py` on
Incineroar v5's c5f30431; docs/kind-expansion.md "The series symbol"); extra_kinds `ui.series.cementoss.series`
"myheroacademia". `tools/add_series.py`: `ui_mark_db` row `[44, 1, 33, 0]`, `Mmen_MarkN_myheroacademia` "My Hero
Academia" (en / fr / sp), a stand-in results emblem (no such model: the Smash Bros. emblem, `--result-model`,
texture 0x2803A032). port_check U5: series 44 (myheroacademia).

**The symbol** (v2; v1's dropped the lightning, the user: "Keep the words the same but make the lightning part of the
icon rather than turning it into lines", then "The lightning should still be gray"):

    python3 tools/logo_to_mark.py LOGO.png --effect keep --name myheroacademia --templates <install>/ui/replace/mark \
        --out OUT --tex-id 0x2803A010 --preview OUT/preview.png

- Kept: the whole MY HERO ULTRA RUMBLE wordmark (the logo's black lettering and bars: dark, unsaturated, opaque
  pixels). Its white rims become the gaps between letters and bars.
- The lightning (`--effect keep`): its cyan pixels (saturation >= 0.15) with alpha >= 0.3, and its light core next to
  them, become symbol as solid shapes (grown 1 px), merged with the letters they cross. A symbol has one flat tone,
  so the lightning is the same grey as the letters, with no cyan or outline (5883 px kept).
- One flat tone, as every vanilla symbol: mark_00 / 30 white on black BC4, mark_60 black with a 5 px white outline,
  BC3. The game's layouts draw them grey and semi-transparent.
- Fit: the logo is wide (~3:1), so it is fitted as Smash 4's wide symbols are (Duck Hunt 0.977, F-Zero 0.961,
  Street Fighter 0.992 of the texture's width): 0.96 / 0.96 / 0.92, centred (598 x 109 px). At ~3:1 it is short on
  the screen; a tighter crop (the "MY HERO" line alone) would read larger if the user wants one.
