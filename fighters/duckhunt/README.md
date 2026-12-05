# Duck Hunt (`duckhunt`) MSC and float

`duckhunt.c` is Duck Hunt's MSC as shipped. It has two parts:

- **The user's build.** This is the user's own `script/msc/duckhunt.mscsb` from `duckhunt - Copy.zip`, decompiled.
  That build already has the universal mechanics: roll-off, reverse tilts and out of run (`global62`–`global66`,
  `func_2341`–`func_2352`). The decompile is commit `0dc02ea`, and it compiles back to the user's file byte for byte
  (sha1 `cd8c0bd026fb01d952123525d4898f9dee007905`). Four `printf` strings needed fixing: their line breaks were
  joined back as `\n` plus 8 spaces.
- **The float**, appended at the end of the file (the `dhf_` block), plus two calls:
  - `dhf_frame()` at the end of the per-frame hook `func_82`;
  - `dhf_init()` at the end of the fighter init `func_2247`, which runs after the common status registrations.

Duck Hunt's trait (docs/character-traits.md) is **Shooter** (kind `0x2D`).

From v2 the float also has data files of its own: its motion (`tools/duckhunt_float_anim.py`, below). They are built
from the user's own files:
- `motion/body/main.pac`, `duckhuntpt1.pac`, `duckhuntpt2.pac`, `duckhuntpt3.pac`: each gains one animation, and
  every animation already there keeps its bytes;
- `script/animcmd/body/motion.mtable`: slot `0x13` is renamed.

The user's other files are untouched: `game.bin`, `expression.bin`, `effect.bin`, `sound.bin` and the effect files.
`game.bin` and `expression.bin` are the user's own (they differ from vanilla).

## Build

```sh
python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/duckhunt/duckhunt.c -o duckhunt.mscsb
python3 tools/msc_stack_check.py duckhunt.mscsb fighters/duckhunt/duckhunt.c   # 0 of 2380; globals 75 of 128
python3 tools/rolloff_hold_test.py duckhunt.mscsb                              # duckhunt ok
# the float's motion, from the user's fighter/duckhunt folder (wrap check per bone; --render: PNGs)
python3 tools/duckhunt_float_anim.py DUCKHUNT_DIR OUT_DIR [--render PNG_DIR]
# DATA_DIR: the install's fighter/duckhunt (the new motion.mtable with the user's ACMD files)
python3 tools/duckhunt_float_test.py duckhunt.mscsb --data DATA_DIR            # 239 checks, 0 failures
```

| Version | File | Size (bytes) | sha1 |
|---|---|---|---|
| v1 | `duckhunt.mscsb` | 317168 | `df9be8db288f14f178e703d73551f7f6660c1e0b` |
| v2 | `duckhunt.mscsb` | 317264 | `aab755cf1b6a32e336deab510823bc06d7f6a61d` |
| v2 | `main.pac` | 2427720 | `2a7bc590c75a51be213ad334ef78b29533d00c0e` |
| v2 | `duckhuntpt1.pac` | 89224 | `bebad2afa3cf3d4aa9a0026da4c7ac6c0cb7e9b5` |
| v2 | `duckhuntpt2.pac` | 170320 | `65cc1a87cbc5a39b9ff1cca34d55df0518c43759` |
| v2 | `duckhuntpt3.pac` | 1396032 | `4e1cab631f2df39665915eee1c22d785040b0a59` |
| v2 | `motion.mtable` | | `5efa15feb8d4cc4edb0947f72d74b6e428dd1b38` |
| v3 | `duckhunt.mscsb` | 317440 | `84a4a5e26defdff6628da3ac036c558d7d849cfd` |

v3 changes only `duckhunt.mscsb`; the v2 data files stay as they are.

The data files are built from the user's files, which have these sha1s:

| File | sha1 |
|---|---|
| `main.pac` | `9a249cd2b6aa37a00bc05648156e36e87e8a24f7` |
| `duckhuntpt1.pac` | `8e74008eee10c9f35252baf4c1dda89b19cdae11` |
| `duckhuntpt2.pac` | `cb6bae0f8ef16429a7d535e7a2bb2ed71759ef54` |
| `duckhuntpt3.pac` | `06c9b26ae6d46990bcca5beff8f3de03c8603f3a` |
| `motion.mtable` | `d4ab8fd38f0a34e4a92f9f411264304dc1c183e7` |

Two builds of the source give the same bytes, for the MSC and for the motion.

## Float

**What the user asked for**

v1: "a float like Peach that loops his double jump animation with feather effects". It should:
- start with a few frames with no gravity and no falling, then descend slowly;
- control like Peach's float;
- be usable during aerials.

They then added: "he should be able to get as many floats as he wants in the air, but only the first one in the air
should completely stop his falling for the first few frames".

v2 changes:
- "make the float not have a timer for it to end, but for when it currently would end now make it slowly accelerate
  Duck Hunt's fall speed while still leaving him floating and make each float until it resets carry on how far
  through the float timer he had";
- the dog loops "the back falling part" of its animation ("what happens currently if the player floats while holding
  backwards"), looped cleanly, while the duck keeps the current one;
- more feathers;
- "make the float's fall speed cap lower than his normal fall speed and please remove the double jump effect from the
  float".

v3 change: "make it so that stick input doesn't affect Duck Hunt's rotation when floating" (below, **The stick lean**).

### Peach's Smash 4 float (what this is copied from)

All of this was read from the game's own files, not from memory:

- vanilla `peach.mscsb`, decompiled;
- `fighter_param_vl_peach.bin`;
- the v1.1.7 executable.

**Status `0x15E`, `func_2291`–`func_2296`**

- `func_2291` is the pre: `StatusModule(0x5, 0x2, 0x6E, ...)`, so the float stays in the air and uses kinetic type `0x6E`.
- `func_2292` is the main:
  - It sets `0x20000079`, her once-per-airtime flag.
  - It sets the timer `0x11000005` from vl `0x14000000`. That value is **150 frames**: `fighter_param_vl_peach.bin`,
    group 16, entry 0.
  - It plays motion `0x251`.
- `func_2293` is the loop.
- `func_2294` handles aerials.
- `func_2295` counts the timer down.
- `func_2296` is the end.

**Starting the float: two hooks in the common air-jump check `func_67`**

- `global43 = func_2310` runs before the double jump. It needs:
  - transition `0x1E00003F`;
  - the flag off;
  - jump held;
  - the stick Y at or below the crouch threshold (common `0x0200001A`).

  So down plus jump floats right away, even while rising and even with a double jump left.
- `global44 = func_2311` runs after the double jump. It starts the float in either of these cases:
  - jump is held while falling (vertical speed below 0), with `0x1E00003F`;
  - with `0x1E00003E`, the stick is held up past the tap-jump threshold (common `0x0200001F`) while falling.

**Ending the float**

The float ends in either of these cases:
- jump is let go and the stick is not held up: `ControlModule(0x2713, 2)` and stick Y at or below `0x0200001F`;
- the timer reaches 0.

It then goes to Fall `0xE`. If an aerial is playing, the aerial goes on as a normal one.

**What the hover allows**

- ledge `func_56`;
- landing `func_55`;
- specials `func_58`;
- A, which plays the aerial inside the same status (picked by `func_311`);
- an item throw.

There is no air dodge, double jump or fast fall.

**Aerials in the float**

- Landing during an aerial goes to LandingAir `0x18`.
- At the aerial's end or its cancel frame, she starts the next aerial if A is held. Otherwise she goes back to the hover.

**Kinetics (exe v1.1.7)**

- Peach's kinetic type `0x6E` setter is at `0x02F48950`. It resets only energy 2 (air control) with reset type 0, plus her
  X speed (`0x02C5474C(2, 0, ...)`). It does not enable gravity (energy 1), so the float has no vertical movement.
- Fall and AttackAir use the common type `0x13` (`0x02E7B5D0`). Like type 0 (`0x02E7A720`), it resets energy 1 with
  type 0 and energy 2 with type 0.

So the float's drift is the fighter's normal air control, in the same energy with the same reset. Duck Hunt in Fall or
AttackAir gets exactly that energy, from his own air speed and acceleration.

The vl `0x0400000x` values are her Final Smash, not the float.

### Duck Hunt's float

**Where it lives**

- The hover runs in **Fall `0xE`**. An aerial in the float runs in **AttackAir `0x34`**.
- Duck Hunt's MSC statuses end at `0x160` (`global7 = 0x161`), so there is no free slot for a status of his own.
  Instead, `dhf_init` replaces the two statuses' mains (`sv_set_mem(1, 1, ...)`):
  - `dhf_fall_main` and `dhf_air_main` run the float when `dhf_on` is set;
  - otherwise they run the vanilla mains, `func_501` and `func_315`.
- Both statuses' pres are untouched: kinetic type `0x13`, air control as above.

**The stick lean (v3)**

What turned him with the stick in a float was **Fall's per-frame exec, `func_582`**, the common FallF / FallB lean:
- It is registered as Fall's kind 4 callback, `sv_set_mem(0x1, 0x4, 0xe, func_582)` (also for `0xF` and `0x10`).
  `func_74` (the system line) calls the status' kind 4 callback every frame unless the fighter is stopped. The hover
  runs in Fall, so it ran under the float.
- Each frame it eases the stick X (`global48`) into work float `0x1000006` at common param `0x02000029` (0.1).
  Past `0x0200002A` (0.05) it blends a second motion over the main one: FallF (`0x25`) when the stick points the way
  he faces (stick X x `PostureModuleF(0)` > 0), FallB (`0x26`) the other way. Their slots come from Fall's init,
  `func_581`. The main motion's weight is `1 - |stick| - ...`, so with the stick held the dog and duck show about
  96% FallB or FallF and almost none of DuckhuntFloat. The community spreadsheet's descriptions of those two params
  ("Animation blend speed for Fall to FallF/FallB animations", "Minimum animation blend amount") agree.
- Nothing else in the float turns him. Facing (`PostureModule`) is never written from the float's functions or from
  Fall's and AttackAir's callbacks; `func_88` only reads it. AttackAir's per-frame exec (`func_340`,
  `FighterUtil(0x1)`) is not a rotation either. In the v1.1.7 exe, `FighterUtil` (sys `0xC`, table entry at
  `0x104187A0` -> `0x030AF760`) case 1 goes to `0x02E67D44`. That reads common param `0x0200011E` and energy 4's Y
  speed, then sets a GroundModule flag (vt `0xC4`). It is the same callback Peach's aerials use.
- Peach's float is its own status `0x15E`, registered with a main (`func_2292`) and an exit (`func_2296`) only. It has
  no per-frame exec, so her stick never leans her. Her float aerials are AttackAir with `func_340`, as his are.

The fix (`dhf_fall_exec`):
- `dhf_init` registers it as Fall's kind 4 callback in `func_582`'s place.
- When no float is on, it runs `func_582` unchanged, so falling outside a float still leans.
- In a float it runs `func_582` as it runs with the stick at neutral: the second motion removed, the main motion at
  full weight, and `0x11000004` = -1, under the same `0x2100000E` / `0x2000004E` gates and with the same
  `0x2100000D` count. It also holds the smoothed stick at 0, so nothing carries out of the float. When the float ends,
  Fall's init resets it anyway and the lean eases back in.
- If he was already leaning when the float starts, the lean is gone on the float's first frame: the status change
  runs Fall's exit `func_583`, which removes the second motion.
- Aerials are not changed: `func_311` picks the aerial from the stick against his facing as before. A back air is a
  back air, and he does not turn. His drift is the statuses' air control (energy 2, in the exe), which the float has
  never written; v3 does not change that.
- `0xF` and `0x10` (FallAerial, FallSpecial) keep `func_582`.

**Starting**

- Peach's two hooks are set as `global43 = dhf_enter_down` and `global44 = dhf_enter_hold`, with the same inputs and
  transitions as hers.
- There is no limit on floats per airtime.
- v2 drops v1's `dhf_rel` (with no time-out, a float only ends when jump is let go).

**Each float frame (`dhf_tick` and `dhf_kinetics`)**

- Gravity: energy 1's acceleration is 0 and its speed is set each frame.
  - The speed is 0 during the hold. The hold is the float's start frame plus the first `dhf_hold_frames()` loop
    frames, and only on the first float of the airtime.
  - After that the speed is `-dhf_descent()`.
- The fast fall flag `0x21000001` is cleared.
- Each main also applies the kinetics on its own frame, because the status pre's type `0x13` has just put gravity back.
- Air control is not written. It is the statuses' energy 2.

**The descent and the float clock (v2)**

- `dhf_elapsed` counts float frames over the airtime: every loop frame of every float, hover or aerial. The hold
  frames count too, since they are float time.
- The clock carries over from one float to the next. It is cleared with the hold (below).
- While the clock is at or below `dhf_ramp_start()`, 150, the descent is `dhf_fall_speed()`, 0.3. The 150 is Peach's
  float time, where v1's float ended.
- After that the descent grows evenly to the cap over `dhf_ramp_frames()`, 75 frames, about 0.0092 a frame. The cap
  is `dhf_cap_ratio()` 0.6 × his max fall speed: common param `0x03000019` = 1.65, so **0.99**. It is read in game,
  so it follows his param.
- A float that starts with the clock past 150 starts at the ramp's speed for that clock. Past 225 it starts at the cap.
- Example: float 100 frames, let go, float again. The second float has 50 more frames at 0.3 (clock 100 → 150), then
  the ramp.

**Ending**

- The float ends only when jump is let go, with the stick not held up (Peach's check). There is no time limit.
- When the float ends, `dhf_stop` puts his gravity back (acceleration `-0x3000018`, max fall `0x3000019`).
- The hover goes to Fall. An aerial goes on as a normal one, with its fast fall back (`func_316`).

**The hover's loop (`dhf_hover_loop`, Peach's `func_2293`)**

It checks, in order:
1. ledge;
2. landing;
3. the let go;
4. specials;
5. A, which starts an aerial in AttackAir with the float still on.

It also does the following:
- plays motion `0x13` (DuckhuntFloat) and restarts it at its end;
- spawns feathers every `dhf_fx_period()` 7 frames, in the hover and in float aerials (v1: 21, the hover only).

The stick does not change the motion: the MSC always plays `0x13`.

**Aerials in the float (`dhf_air_loop`, Peach's `func_2294`)**

- The clock and the vertical speed carry on through the aerial.
- Landing gives the aerial's landing lag.
- At the aerial's end or cancel frame, he starts the next aerial if A is held; otherwise he goes back to the hover.
- `dhf_air_g16` is AttackAir's per-frame script without the fast fall.

**When the hold and the clock come back**

`dhf_frame` runs every frame. It clears `dhf_used`, `dhf_elapsed` and `dhf_count` when he is:
- on the ground (`global18` 0);
- on a ledge (`global18` 1, or statuses `0x72`–`0x7A`);
- hit or grabbed (`0x3F`–`0x4C`);
- KO'd (`0xB1`);
- on the respawn platform (`0xB2`);
- in limbo (`0x14C`).

A double jump, a special or an aerial clears nothing.

**Sound**

- v1 replayed the double jump's sound (sound.bin JumpAerialFront, `0x7650015`) on every 52-frame loop.
- v2 plays it once at each float's start, from the MSC (`SoundModule(0x2710, dhf_sound())`).
- It does not play when the float starts inside the double jump (statuses `0xC` / `0xD`), which has just played it.
- The float's motion has no sound script.

### The float's motion (v2): slot `0x13`, DuckhuntFloat

**Why slot `0x13`**

- An animation is picked by its file name's hash in the executable's per-fighter motion table
  (docs/params/fighter_files.md 4.2), so a new motion slot would need an exe change.
- Slot `0x13` (`runbrake`) is the run brake's fallback. The MSC's run brake (`func_719`) plays it only when the
  fighter has no RunBrakeL (`MotionModule(0xC, 0x15)`). Duck Hunt has one, so he never plays `0x13`.
- The table's hashes for the slot are `FitDuckhuntBody{Main,Duckhuntpt1,Duckhuntpt2,Duckhuntpt3}A02RunBrake`
  (`E0CBD352` / `D0D19466` / `A74F4696` / `3CEA0AF9`). None of his packs had them, so the float's animations take
  those names.
- In `motion.mtable` the slot's script name changes from `runbrake` (`D7F912B4`) to **DuckhuntFloat** (`DA5062BF`).
  No ACMD file has scripts under that name. This removes the user's `runbrake` dust, sound and expression scripts
  from it, and means **no effect script plays in the float**: no air jump ring (v1 killed it after it spawned) and
  nothing else from JumpAerialFront's effect script, which was only that ring.
- JumpAerialFront and JumpAerialBack (`0x1D` / `0x1E`) and their scripts are unchanged, so the real double jump keeps
  its effect and sound.
- The slot is named in Sm4shCommand's ModAnimNames.txt, with a Hitbox Viewer line.

**Which animation the dog loops**

- The dog's "back falling" part is **JumpAerialBack** (motion `0x1E`, `FitDuckhuntBodyMainA03JumpAerialB.omo`, 48
  frames), **frames 6–10**: the dog lies on its back, belly up and head down to the left, under the duck.
- How I confirmed it:
  - In v1 the hover always played `0x1D`. No stick input reaches its motion choice.
  - The one stick-dependent animation on the way into a float is the double jump. Its main (`func_496`) plays
    `0x1E` when the stick is held back (`func_89()`, stick X × -facing, ≥ common `0x02000021`), and `0x1D` otherwise.
  - The float can start inside the double jump: `func_497` → `func_41` → `func_67` → `global44`, once he falls.
  - So a player who double jumps holding back and keeps jump held sees JumpAerialBack, then the float.
  - The renders show its frames 4–11 as the screenshot's pose: the dog on its back, the duck on top.
- JumpAerialFront has no such pose. Its dog curls up and hangs from the duck.

**The loop (`tools/duckhunt_float_anim.py`, 52 frames, JumpAerialFront's length)**

- **The dog** (`main.pac`'s 26 joints, pt1's head and jaws, pt2's tail):
  - It plays JumpAerialBack 6 → 10 → 6, twice a loop (26-frame cycles), eased on a cosine. It slows to a stop at
    each end, so the frames between the source's are interpolated (slerp / lerp).
  - The wrap from frame 51 to frame 0 falls on an eased end.
  - Checked per bone on the encoded file: every dog bone's rotation and translation step across the wrap is below
    its largest step inside the loop. For example, HipN 0.33° vs 2.86° and 0.006 vs 0.064; the largest wrap step is
    RFootJ's 0.72° vs 4.94°.
- **The duck** (pt3):
  - Every bone below DuckTransN plays JumpAerialFront frame for frame, as the v1 hover did: its flaps, and its body's
    bob on DuckHipN.
  - JumpAerialFront is a one-shot jump, so its last 6 frames are faded (slerp) into its first, and its wrap is smooth
    too (also checked per bone).
  - DuckTransN, the duck's place on the dog, is JumpAerialBack's, on the dog's clock. Its parent is the dog's HipN.
    So the duck stays on the dog's belly as in the back double jump and rides its rocking.
  - JumpAerialFront's own DuckTransN lifts the duck about 8 units off the dog and back down. In JumpAerialFront that
    lift carries the dog, which hangs from the duck. Here, with the dog lying on its back, that version (tried first)
    flew the duck off the top of the frame, so it was dropped.

### Values

| Value | Where it comes from |
|---|---|
| `dhf_ramp_start()` 150 float frames | Peach's float time: vl `0x14000000` = 150 (`fighter_param_vl_peach.bin`), v1's end. |
| `dhf_ramp_frames()` 75 | Picked: "slowly accelerate", within the 60–90 asked for. |
| `dhf_cap_ratio()` 0.6 | The user asked for a cap lower than his normal fall speed (55–65% asked for). It gives 0.99, from his max fall 1.65 (`fighter_param` `0x03000019`; the zip has no `fighter_param`, so it is vanilla's; the game reads it). |
| `dhf_hold_frames()` 10 | Picked for "a few frames". The hold is the start frame plus 10 loop frames, counted on the clock. |
| `dhf_fall_speed()` 0.3 a frame | Peach's parasol float fall speed, vl `0x07000006`. |
| `dhf_motion()` `0x13` | DuckhuntFloat: see above. |
| `dhf_fx_period()` 7 | Picked: "more often" (v1 21, his up special's `WAIT 21`). |
| Feathers | His up special's: effect.bin SpecialHi `External_Graphic(0x32D000A PtcDuckhuntFeather, bone 0x3EB DuckRotN, X 0, Y 4, Z 0, X rot 20, size 0.9)`. |
| `dhf_sound()` `0x7650015` | sound.bin JumpAerialFront / JumpAerialBack's `Transient_Sound_Effect`. |
| Dog loop | JumpAerialBack frames 6–10, ping-ponged, 26-frame cycles. |
| Duck loop | JumpAerialFront, 52 frames, the last 6 faded into the first. |
| Stick thresholds | Common params `0x0200001A` (-0.66, crouch) and `0x0200001F` (0.6625, tap jump), as in Peach's hooks. |

### Tests

`tools/duckhunt_float_test.py` runs the compiled file in `tools/rolloff_hold_test.py`'s MSC interpreter, with the
modules stubbed. It makes 239 checks.

The float itself:
- the hold, then 0.3;
- no time-out: on for 441 frames with jump held;
- the ramp frame by frame: it starts once the clock passes 150, reaches the cap after 75 frames, holds 0.99 (60% of
  1.65), and grows at most 0.0092 a frame;
- the clock carrying over: 100 frames, let go, then 50 more at 0.3 and the ramp;
- a float started past 150 at the matching ramp speed, and past the ramp at the cap;
- every reset clearing both the hold and the clock: landing, a hit, a grab, a ledge, a KO, the respawn platform,
  limbo;
- no reset after a special or a double jump;
- the starts, and the stick held up;
- aerials: the float and clock carried through them, the cancel frame, chaining, the let go, landing, and the ramp in
  an aerial.

The look and sound:
- the motion `0x13` whatever the stick does;
- feathers every 7 frames, in the hover and in aerials;
- no other effect call in the float;
- the sound once a float, and not on loops or from the double jump;
- no energy but gravity written;
- both pres using kinetic `0x13`.

The stick (v3; the frame also runs the status' kind 4 exec, with Fall's init `func_581` and exit `func_583`):
- outside a float, Fall still leans: FallF toward his facing, FallB away, none at neutral, for both facings;
- in the hover, with the stick held back, forward, up, down, back + down, forward + up and half back, for both
  facings, over 120 frames:
  - no second motion is ever added, and DuckhuntFloat stays at full weight;
  - facing is unchanged and there is no PostureModule call;
  - the smoothed stick stays at 0;
  - height, vertical speed and kinetic writes are the same as at neutral (gravity only, no energy 2);
- a lean already on when the float starts is gone on its first frame, and is back in Fall after the float is let go;
- float aerials with the stick neutral, forward, back, up and down, for both facings: nair / fair / bair / uair / dair
  as `func_311` picks them; facing unchanged through the aerial and back into the hover with the stick reversed; no
  second motion; gravity the only energy written.

The v2 build fails 36 of these checks (the lean in the hover); v3 passes all 239.

With `--data`:
- `motion.mtable` `0x13` = DuckhuntFloat with no script in any of the four ACMD files;
- `0x1D` and the double jump's effect script unchanged.

`tools/duckhunt_float_anim.py` checks the wrap per bone and that every animation already in the packs is unchanged.

### Not confirmed in game

These have not been played:

- **The new motion slot.** Slot `0x13` playing the new animations by name is how the game picks animations
  (fighter_files.md 4.2, and the Kirby copy packs use it), but not on this slot. A missing or unloaded file would show
  as a T-pose or the last motion.
- **What the user saw when holding back.** v2 said here that no code in the MSC blends a Fall motion by the stick.
  That was wrong: `func_582` does (v3, above). So in v1 and v2, holding back in the hover showed mostly **FallB**
  (motion `0x26`, `FitDuckhuntBodyMainA04FallB.omo`) over the float motion. That is probably the "back falling" pose
  the user asked v2 to loop, rather than JumpAerialBack frames 6-10, which v2's dog loop uses. With v3, the hover shows
  only DuckhuntFloat. The dog's loop can be rebuilt from FallB if the user wants that look. `0x13`'s table flags are
  `0x0`, as JumpAerialFront's were in v1.
- **Frame order.** In the interpreter, a main's loop first runs the frame after the main. If the game runs it on the
  main's own frame, the hold is one frame shorter. The motion restart at its end may show frame 51 twice. That frame
  is an eased end, so it should not show.
- **Gravity after leaving the float** relies on the new status's own set-up, as in v1.
- **The feathers.** The rotation is taken to be in degrees, and the terminate flag is 0.
- **Down plus jump in the air** floats instead of double jumping (Peach's behaviour). The hover throws no items
  (Peach's does).
