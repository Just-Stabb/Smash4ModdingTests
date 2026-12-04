# Mewtwo (kind 0x33): turning up-air shadow balls, Time Stacks HUD

The user's Mewtwo mod (his `fighter/mewtwo` folder) with two changes:

1. **Up air.** The shadow balls now fly at the angles the user wrote.
2. **Time Stacks.** A HUD counter next to his damage display.

The trait is **Technical**, for Kirby's copy (`docs/character-traits.md`, `kirby_copy_trait()`, commit 46d3645).

The user's game data stays out of the repository: his mscsb, game.bin, models, motions, effects and sounds. The build
tools read them from his folder.

## Files

| File | What it is |
|---|---|
| `fighters/mewtwo/shadowball_turn.c` | The shadow ball's turn code, compiled after his `shadowball.mscsb` decompiled. |
| `tools/mewtwo_build.py` | Builds `shadowball.mscsb` (his file decompiled, its status 2 edited, the code above appended) and `game.bin` (his up air's volley rebuilt). |
| `tools/mewtwo_cave.py`, `tools/mewtwo_cave.c` | The executable: the HUD cave and the shadow ball's max count. |
| `tools/mewtwo_hud_flx.py` | The damage panel (`ui/info/dmg`): the clock icon and its digits. |
| `tools/mewtwo_msc_test.py` | Runs the MSC in the repo's MSC interpreter and reads the built game.bin. |
| `tools/mewtwo_cave_test.py` | Runs the cave in unicorn over the patched executable. |
| `tools/exe_layout.py` | The release chain's region table and the damage panel's update chain (`--chain RPX`). |
| `tools/mewtwo_chain_test.py` | Checks that the Cementoss and Greninja builds carry the cave: orders, re-runs, byte for byte. |
| `tools/mewtwo_hud_test.py` | Checks the built dmg files. |

## Up air: the balls at the user's angles

### What the user wrote

His message's up air sets an angle after each of its 11 balls:

```
SET_INT(Value=0x14, Variable=fighter_param_common-Float[1])
```

The values run 0x14 to 0xD2, that is 20, 30, 50, 70, 90, 110, 130, 150, 170, 190 and 210 degrees. The balls come out at
frames 9, 11, 13 and so on to 29, inside the `Int_Var_Compare(0x10000001 (jumps used) == 3)` branch.

### Why the angle did nothing

1. **The variable is a read-only stat.** `fighter_param_common-Float[1]` (0x2xxxxxxx, WorkModule category 2) is a
   fighter_param_common float.
   - Nothing reads it for the ball.
   - `SET_INT` on a float stat does nothing useful.
2. **The ball's direction is fixed in native code.** The shadow ball's MSC (`func_57`, status 2) has no direction code.
   The game's shoot method sets the direction once. That method is the article's +0x4C at 0x02B1BFA0, called through
   ArticleModule op 0x2719, which ACMD `Set_ExAnchored_Article_Action` uses.
   - The angle is vl param 0x02000001 (0 rad).
   - The speed is a lerp of 0x02000002 (1.6) and 0x02000003 (2.3) by the charge.
   - It sets energy 0 = (cos a · speed · lr, sin a · speed), using cosf at 0x04ADF434 and sinf at 0x04ADEB48.
   - The per-frame update, status 2 at 0x02B1CBF4, moves the ball by energy 0's speed (plus the uncharged ball's
     wobble).
   - So every ball flew straight ahead.
3. **The installed game.bin differs from the message.** It has two balls at frame 11, none at frame 13, and no
   `SET_INT` at all.
4. **Balls 9 to 11 were never made.** Mewtwo's article list allows 8 shadow balls (0x10099D08:
   `{0x166, 8, 0x027B3E60, 0x027B41FC}`). Each ball lives 80 frames (vl 0x12000000 when its int 0x1000000C is 2), so
   all 11 are alive at once.

### The fix

1. **The script (`game.bin` attackairhi).** Inside the jumps-used == 3 branch, each ball is now:

   ```
   SET_FLOAT(Value=angle, Variable=VAR_24)
   GENERATE_ARTICLE(ID=0)
   Set_ExAnchored_Article_Action(Article=0, Action=2)
   ```

   - The frames are 9, 11, …, 29, one ball each, with the user's 11 angles in order.
   - `SET_FLOAT(Value=0, Variable=VAR_24)` at frame 31 clears the variable.
   - Everything else is as the user's: the hitboxes at 10, the removal at 15, the 0x2100000D flag at 3 and 36, and the
     other branch.
   - `True` and `False` offsets are recomputed.
   - VAR_24 is used because the extension variables are floats only, so `SET_INT` can't write them
     (`docs/acmd-extra-commands.md`, "Variables").
   - Angles are degrees along his facing: 0 is forward, 90 is up. The value 0 means "no angle", so a straight-ahead ball
     would be written as 360.
   - No new command or variable is involved (`SET_FLOAT` and `VAR_24` are documented in Sm4shCommand already), and no
     new script slot.
2. **The ball (`shadowball.mscsb`).** Status 2's init (`func_57`) calls `sb_start()`, and its loop is `sb_loop()`, which
   still runs the user's `func_58`.
   - **Taking the angle.** During its first 2 frames, the ball takes the angle from the nearest Mewtwo (slot kind 0x33)
     whose shared VAR_24 holds one. That variable is `SLOTn_SHARED_0` (0x0F000340 + 8·slot), the same pattern as
     Cementoss's `cm_find_owner`. It then clears that variable to 0, marking the angle as taken.
   - **Turning the flight.** Every frame, energy 0 is set to (cos a · |v| · lr, sin a · |v|) with
     `KineticModule(0x11, 0, x, y)`. Here |v| is the speed the game shot it at (`KineticModuleF(0xA / 0xB, 0)`) and lr
     is the ball's facing.
   - **A reflected ball** (its facing turned) flies mirrored.
   - **A ball with no angle** keeps the game's flight. The neutral special's balls are like this.
   - **The order doesn't matter.** It works whichever way round the game runs the shoot and the status init. If the shoot
     comes after the init, the first frame flies forward and the turn starts from the next frame.
3. **The executable.** The shadow ball's max count goes from 8 to 12 (`tools/mewtwo_cave.py`). That covers the 11 balls
   plus a neutral special ball. Kirby's star missile count was raised the same way (`docs/native-notes.md`).

## Time Stacks: the variable

The user's `mewtwo.mscsb` stores it as **int 0x210000DB** (WorkModule category 1, index 0xDB). All of this is read from
the decompiled `func_74`, his per-frame system function.

- **Gaining a stack.** Each frame, while flag 0x210000AC is on and he hit (`AttackModule(0x2727, 2) &&
  AttackModule(0x2726)`, or slowed and hit) before motion frame 16:
  - stacks +1 (`WorkModule(0x9, 0x210000DB)`);
  - flag 0x200000AB set.

  Flag 0x210000AC is the neutral special shot's window (game.bin `specialnshoot`: on at 12, off at 15).
- **The same on the side special.** Flag 0x210000AD is the side special's window (`specials`: 12 to 20). There, a hit
  also stops him (`StopModule(2, 1)`) and calls `PostureModule(3, x + 0x280, …)`, which adds an int to a float.
- **Spending.** When the stacks are at least 6 and flag 0x210000BB comes on (`specialnshoot` frame 28, `specials`
  frame 16):
  - motion 0x21C plays (hash 0x5DCEA692, no game script; its effect script tints the screen and runs
    `Time_Manipulation(10, 240)`; its sound script plays 0x0BFC0048);
  - he heals 5% (`DamageModule(9, -5)`);
  - the stacks go back to 0 and the flag is cleared.
- **The up taunt** (expression.bin `appealhir`, frame 49) sizes its landing effect by the stacks: 2 → 5.3, 3 → 10.3,
  4 → 20.3, 5 or more → 40.3.
- **The only reset** is `func_5` (the MSC's status-shift init) at his set-up. Nothing resets it on a KO unless that init
  runs again.

## Time Stacks HUD

### What it shows

The user's clock icon (`mewtwo_clock_icon.png`, 120 × 120, used as is) with the count drawn over its face, placed over
the percent's left.

- **Digits.** The 11 digit images are 0 to 9 and "9+":
  - Inter Black Italic, the percent's heavy italic;
  - white to lavender (255,255,255 → 214,178,255);
  - a dark purple outline (34,6,52), close to the icon's rim;
  - a violet glow (160,70,255), close to its splash colour.
- **Size.** The icon is 0.70 × the portrait hexagon's height.
- **Position.** It sits 0.98 × the hexagon's width right of the hexagon's centre and 0.66 × its height up: above the
  percent, right of "Lv.". On his panel that spot is free: Greninja's radar and the trait badge (Kirby only) are not
  shown there.
- **Previews.** `tools/flx_render.py` renders panels 1, 2 and 3.

### When it shows

**Whenever the panel is Mewtwo's**, from the start. Other panels never show it. The code is clear about this, so there
was nothing to ask.

- At 0 stacks the icon is drawn at 55% (its count is 0).
- With stacks it is at 100%.
- It follows the panel's own fade (the fade near fighters), because the clip is not a child of the faded parts.
- The game spends the stacks at 6 or more. Nothing marks that threshold beyond the number.

### How it is drawn: an executable cave

The HUD is a new flx clip, and the panel can only show it, and set its frame, from code. So it needs an exe cave, the
same route as Cementoss's skill HUD and Greninja's gauge.

- **`ui/info/dmg`** (`tools/mewtwo_hud_flx.py`), built over the installed dmg (Cementoss v3.1's, the newest):
  - `mwclock_mc` holds the icon and its child `mwnum_mc` (11 frames).
  - It is placed in every panel sprite (1 to 4) at alpha 0.
  - There is one new texture: slot 138, `img-00138.nut`, BC3 256 × 256, id 0x2800FE33, after the trait badge's
    0x2800FE00 / 01, Greninja's 0x2800FE30 / 31 and Cementoss's 0x2800FE32.
  - BC3 is the format every shipped HUD texture uses. The icon decodes back within a small error.
- **The executable** (`tools/mewtwo_cave.py`):
  - **Region.** The text region grows from 0x04C10000 (Cementoss's end) to 0x04C11000, with
    `textregion:0x2C11000 grow:0x04C11000`, the mechanism Cementoss's second region used. It holds the cave's header
    (`mw_head`: magic 'MW2H', version, the chained update, the hook), its code (1296 bytes) and its tables. About
    2.6 KiB is left free.
  - **The hook.** InfoGadgetDmg's update word (vtable 0x100871D8 + 0x3C) now points to `mw_panel_hook`.
    1. It first runs the update that was there. In the master executable that is Cementoss's `cem_panel_hook`
       (0x04BFC3F4), which chains Greninja's `gk_panel`, the trait badge, then the game's 0x02661808.
    2. Then it runs `mw_panel`.
  - **`mw_panel`.** For every panel slot whose kind byte (+0xA) is 0x33, whose state (+8) is not 2, and whose fighter
    object is a live Mewtwo (the trait badge's lookup):
    1. It finds `mwclock_mc` in the slot's root clip (+0x5C) and shows it.
    2. It reads the stacks through his WorkModule's `get_int` (vtable +0x84) with 0x210000DB, the same read his MSC
       makes.
    3. It sends `mwnum_mc` to frame 1 + stacks, or 11 ("9+") past 9, stopped, every frame.
    4. It sets the clip's alpha from the panel's fade (slot +0x250).
  - **The shadow ball count** at 0x10099D08: 8 → 12.
  - Every replaced word is asserted. The update word has no relocation.

### Part of every Cementoss and Greninja executable build

The user asked for the HUD to go "along with their executables": every executable the Cementoss and Greninja builds
make carries this cave, so a later rebuild of theirs never drops it and nobody re-applies it by hand.

- **Design: Mewtwo's hook is always the outermost update, laid over last.** `tools/cementoss_cave.py` and
  `tools/gekkouga_clone_cave.py` end with Mewtwo's cave as their last step:
  1. They read the executable through `mewtwo_cave.without()`. That is the executable as if this cave weren't there:
     the update word reads as the update his header chains, the shadow ball count as 8 and his region as 0.
  2. They build their own words against it, chaining the update they read, as they always have.
  3. `mewtwo_cave.layer()` lays this cave over their words. His header then chains their new hook, and his region is
     rewritten in place. Any old copy of his cave in the executable that the new one doesn't overwrite is written 0.
  4. Their args (`--out`, and the `--over` args of the next build) carry his words and grow the text to his region's
     end.
- **Why this design and not a shared hook list.** A list that every cave walks would need Cementoss's and Greninja's
  existing hooks rebuilt into a new shape. That would change cem16's and gkb21's code and drop the byte-for-byte
  rebuilds their tests rely on. Keeping the chain and only fixing who is outermost leaves their code as it is. And
  because each builder strips Mewtwo's cave before it reads the chain, no builder can ever chain Mewtwo's hook under
  its own, so his hook can't appear twice.
- **One table of regions.** `tools/exe_layout.py` `REGIONS` lists every cave region past the base: Greninja's,
  Cementoss's two and their tables, the weapon data, and Mewtwo's 0x04C10000 - 0x04C11000. All three builders take
  their addresses from it, and an import fails if two regions overlap.
  - If Cementoss's region grows, the table moves Mewtwo's region past it, and his old place goes in `RETIRED`.
  - His builder finds an old copy there (its header 'MW2H' at a region's start, its hook the update word), rebuilds at
    the new place and writes the old one 0. `mewtwo_chain_test.py` tests this with the table moved one page up.
- **`--no-mewtwo`** on either builder leaves this cave out: the args of cem16 / gkb21 and before, byte for byte
  (`gekkouga_clones_test.py` uses it for the shipped Greninja packages' executables).
- **By hand.** `mewtwo_cave.py` on any executable of the chain, with or without this cave, gives the same words.
  `--undo` still prints the two words that take it out of the chain.
- **Byte for byte.** Rebuilding cem16 through the new path, `cementoss_cave.py --rpx cem15 --over cave15_args.txt`,
  then `rpx_patch.py`, gives Mewtwo v1's `cross_f.rpx` byte for byte (sha1 bc9394ef). The same file also comes out of:
  - cem16 `--no-mewtwo` followed by `mewtwo_cave.py`;
  - Mewtwo's cave on cem15 first, then Cementoss's over it;
  - any number of re-runs of either builder over the result.

  The executable bytes don't change, so there is no new package.
- **Greninja.** `gekkouga_clone_cave.py --rpx exe_v46z_ui10.rpx` now also carries the cave. The chain is
  `mw_panel_hook` -> `gk_panel` -> the trait badge -> the game's, and the text is grown to 0x04C11000 with Cementoss's
  regions still zero. The Cementoss steps that follow (kind 0x48, the weapon append, his cave) find his regions free.
  His cave then goes into the chain under Mewtwo's hook.

## Building

The commands below assume this setup:

- `MEWTWO` is the user's `fighter/mewtwo`.
- `DMG` is the installed `ui/info/dmg`.
- `ICON` is the clock icon.
- `MASTER` is exe_v46z_gkb21_cem16.

```
python3 tools/mewtwo_build.py all MEWTWO OUT/data            # shadowball.mscsb, game.bin
python3 tools/msc_stack_check.py OUT/data/fighter/mewtwo/script/msc/shadowball/shadowball.mscsb
python3 tools/mewtwo_hud_flx.py DMG ICON OUT/data/ui/info/dmg  # then ship dmg.flx, texlist.lst, img-00138.nut
python3 tools/mewtwo_cave.py --rpx MASTER --out ARGS.txt
python3 tools/rpx_patch.py MASTER OUT/code/cross_f.rpx $(cat ARGS.txt)
```

The executable can equally come from Cementoss's builder, which lays this cave over its own (`CEM15` is
exe_v46z_gkb21_cem15):

```
python3 tools/cementoss_cave.py --rpx CEM15 --over cave15_args.txt --out ARGS.txt
python3 tools/rpx_patch.py CEM15 OUT/code/cross_f.rpx $(cat ARGS.txt)   # the same file, byte for byte
```

## Tests

- **`python3 tools/mewtwo_msc_test.py USER_shadowball.mscsb BUILT_shadowball.mscsb BUILT_game.bin`** (12 checks).
  - **The script.** It has 11 balls at frames 9 to 29 with the user's angles. Each ball is
    `SET_FLOAT(VAR_24)`, `GENERATE`, `Set_ExAnchored`. VAR_24 is cleared at 31, and the other branch has no ball.
  - **The ball**, run through status 2's init and loop with the modules stubbed:
    - all 11 fly at their angle along the facing at the shot's speed, facing right and left, with the shoot before and
      after the init;
    - each angle is taken;
    - a ball with no angle flies as the game shot it;
    - a later angle (the next ball's) is left alone;
    - with two Mewtwos, the nearest one's angle is taken;
    - another fighter's VAR_24 is never read.
- **`python3 tools/mewtwo_cave_test.py MASTER [PATCHED]`** (27 checks). MASTER may already carry the cave (a
  builder's output: seen through `without()`), and PATCHED may be a Cementoss or Greninja build.
  - **The words:** the hook, the header's chained update, the count 12, the panel chain with this hook once and
    outermost, the rebuild giving the same arguments, `--undo`.
  - **A fake damage panel in unicorn:**
    - the chained update runs first with the hook's arguments, and its result is returned;
    - the stacks are read with get_int 0x210000DB;
    - the frames are 1 + n, 9+ and clamped at 0;
    - the alpha follows the fade, dimmed at 0;
    - other fighters' slots, a non-Mewtwo object, state 2 and a panel without the clip are left alone.
- **`python3 tools/mewtwo_chain_test.py CEM15 cave15_args.txt --v1 MEWTWO_V1_RPX --ui10 UI10`** (30 checks):
  the builds carrying this cave.
  - **Cementoss.** Its args are its own `--no-mewtwo` args plus this cave over them. The chain is Mewtwo ->
    `cem_panel_hook` -> `gk_panel` -> the trait badge -> the game's. The file is Mewtwo v1's byte for byte, and the
    same as the two-step build and as Mewtwo-first-then-Cementoss.
  - **Re-runs.** Cementoss over its own output (`--over` its own args, or cem16's args without Mewtwo's words) and
    Mewtwo over that, twice: the same args, the same file, his hook once.
  - **The region moved** (the table edited as a Cementoss growth would, Mewtwo one page up, the old place retired):
    his cave rebuilt at the new place, the old region all 0, his hook once and chaining `cem_panel_hook`; built again,
    and Cementoss rebuilt over it, no change.
  - **Greninja.** His build carries the cave (Mewtwo -> `gk_panel` -> the badge -> the game's), the same file as
    `--no-mewtwo` then `mewtwo_cave.py`, and Mewtwo's builder over it changes nothing.
- **`cementoss_cave_test.py`** and **`gekkouga_clone_cave_test.py`** check their builds' panel chain too (Mewtwo's
  hook outermost when the build carries it), and that running Mewtwo's builder (and Cementoss's, `--over` its own args)
  again changes no word.
- **`python3 tools/mewtwo_hud_test.py DMG ICON BUILT_DMG`** (26 checks).
  - **dmg.flx:** one `mwclock_mc` on top of each panel at alpha 0, the panel's other places unchanged.
  - **The clip's parts:** the icon plus `mwnum_mc` with its 11 digit frames.
  - **The textures:** the old texlist entries unchanged, 12 new ones on slot 138, the texture's id, format and size, the
    icon decoding back, and the other .nut files byte for byte the same.
- **`msc_stack_check`** on the built shadowball.mscsb: 0 of 71 scripts with stack problems (24 of 128 globals).

## Where the values come from

| Value | Source |
|---|---|
| The angles, the frames, the ball count | The user's message (`SET_INT` values, `FRAME`s). |
| Hitboxes and the rest of the up air | His game.bin. |
| The shoot and per-frame behaviour | The vanilla executable (a4cc56d8; the same code in cem16): shadow ball singleton 0x105506AC, vtable 0x100E7B0C, shoot 0x02B1BFA0, status 2 per-frame 0x02B1CBF4. |
| `KineticModuleF` ops 0xA / 0xB reading energy e's speed | Its native float handler 0x02C534E0. |
| Speed 1.6 / 2.3, life 80 | `reference/params/vl/Mewtwo.csv` (vl 0x02000002 / 03, 0x12000000). |
| Max count 8 | 0x10099D08 in both executables. |
| Time Stacks | His `mewtwo.mscsb` decompiled (`func_5`, `func_74`). |
| The game.bin and expression.bin readings | His files. |
| Panel offsets, flx calls, the fighter lookup | `tools/cementoss_cave.c` `cem_panel` and the trait badge cave. |
| WorkModule get_int at vtable +0x84 | `docs/native-notes.md`. |

## What is in the user's files

- **`script/msc`:** mewtwo, shadowball, bindball, search, psychobreak, mewtwom. Only shadowball changes.
- **`script/animcmd`:** the body and the five weapons. Only the body's game.bin changes.
- **AI params.**
- **His models, motions, effects and sounds** are untouched. Their `body - Copy` folder was ignored.

## Not confirmed in game

- **The shoot and status init order.** Either way works. If the shoot comes after the init, a ball's first frame
  (about 1.6 units) flies forward.
- **The wobble.** The uncharged ball's native wobble (floats 3 / 4, every 0x12000004 frames) still applies on top of the
  turned flight. It is a cosmetic offset.
- **The count of 12.** Raising the max count is the same edit as Kirby's star missile. That the game makes all 11 balls
  in game hasn't been seen yet.
- **A move cut short.** An angle is only left waiting in his VAR_24 if a ball could not be made (or take it) and the up
  air ends before frame 31 clears it. His next shadow ball (the neutral special's) would then take it and fly at that
  angle. This should be rare: each ball takes its angle in its first frame, and the clear comes 2 frames after the last
  ball.
- **Where 0x210000DB lives.** Index 0xDB is in category 1 (status work). It holds its value across statuses in his
  build, which suggests it is past the status table's cleared range. The HUD reads it the same way the MSC does, so it
  shows what the MSC sees.
- **How many stacks a hit gives.** The gain runs every frame of the window in which the hit test is true, so one hit
  may count more than once. That would explain values above 6. The HUD shows up to 9 and then "9+".
- **The HUD's look in game.** The placement, the size and the panel fade were checked in renders and in unicorn only.
