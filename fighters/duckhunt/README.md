# Duck Hunt (`duckhunt`) MSC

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

The user's other files in the zip were left as they are:

- `game.bin` and `expression.bin` differ from vanilla. They are the user's own and are not touched.
- `effect.bin`, `sound.bin`, `motion.mtable`, `main.pac` and the effect files are vanilla.
- The float adds no script or motion slot, so there is nothing for ModAnimNames.txt. It adds no ACMD command either.

## Build

```sh
python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/duckhunt/duckhunt.c -o duckhunt.mscsb
python3 tools/msc_stack_check.py duckhunt.mscsb fighters/duckhunt/duckhunt.c   # 0 of 2374; globals 77 of 128
python3 tools/rolloff_hold_test.py duckhunt.mscsb                              # duckhunt ok
python3 tools/duckhunt_float_test.py duckhunt.mscsb                            # 91 checks, 0 failures
```

v1 output: `duckhunt.mscsb`, 317168 bytes, sha1 `df9be8db288f14f178e703d73551f7f6660c1e0b`. Two builds of this
source give the same bytes.

## Float

The user asked for "a float like Peach that loops his double jump animation with feather effects". It should:

- start with a few frames with no gravity and no falling, then descend slowly;
- control like Peach's float;
- be usable during aerials.

They later changed one rule: "he should be able to get as many floats as he wants in the air, but only the first
one in the air should completely stop his falling for the first few frames".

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

**Starting**

- Peach's two hooks are set as `global43 = dhf_enter_down` and `global44 = dhf_enter_hold`, with the same inputs and
  transitions as hers.
- Peach's once-per-airtime flag is replaced by `dhf_rel`. A float that ended with jump still held (it timed out) needs
  jump let go before the next one starts.
- There is no limit on floats per airtime.

**Each float frame (`dhf_tick` and `dhf_kinetics`)**

- Gravity: energy 1's acceleration is 0 and its speed is set each frame.
  - The speed is 0 during the hold. The hold is the float's start frame plus the first `dhf_hold_frames()` loop frames,
    and only on the first float of the airtime (`dhf_hold`).
  - After that the speed is `-dhf_fall_speed()`.
- The fast fall flag `0x21000001` is cleared.
- Each main also applies the kinetics on its own frame, because the status pre's type `0x13` has just put gravity back.
- Air control is not written. It is the statuses' energy 2, as above.

**Ending**

- The float ends in either of these cases:
  - jump is let go (Peach's check: the stick held up keeps it on);
  - `dhf_time()` frames of the loop have run.
- `dhf_stop` puts his gravity back: acceleration `-0x3000018` and max fall `0x3000019`. This matters for an aerial
  that the float ends in, because that aerial keeps its status and so no kinetic set-up runs.
- The hover goes to Fall. An aerial goes on as a normal one, with its fast fall back (`func_316`).

**The hover's loop (`dhf_hover_loop`, Peach's `func_2293`)**

It checks, in order:
1. ledge;
2. landing;
3. the float's end;
4. specials;
5. A, which starts an aerial in AttackAir with the float still on.

It also does the following:
- loops JumpAerialFront (motion `0x1D`, his double jump);
- kills that motion's frame-0 air jump ring (`0x100001D`, from effect.bin JumpAerialFront) for 3 frames after each
  restart;
- spawns his up special's feathers every 21 frames.

**Aerials in the float (`dhf_air_loop`, Peach's `func_2294`)**

- The float timer and vertical speed carry on through the aerial.
- Landing gives the aerial's landing lag (`func_317`).
- At the motion's end or its cancel frame (`CancelModule(0x2713)`):
  - if A is held, the next aerial starts;
  - otherwise he goes back to the hover.
- `dhf_air_g16` is AttackAir's per-frame script `func_316` without the fast fall (`func_553`) while the float is on.

**When the hold comes back**

`dhf_frame` runs every frame. It sets `dhf_used = 0` when he is:
- on the ground (`global18` 0);
- on a ledge (`global18` 1, or statuses `0x72`–`0x7A`);
- hit or grabbed (`0x3F`–`0x4C`);
- KO'd (`0xB1`);
- on the respawn platform (`0xB2`);
- in limbo (`0x14C`).

The next float then has the hold again.

A double jump, a special or an aerial does not bring the hold back.

`dhf_frame` also turns the float off once the status is anything but Fall or AttackAir. `dhf_req` allows two frames
for a requested Fall or AttackAir change to arrive.

### Values

| Value | Where it comes from |
|---|---|
| `dhf_time()` 150 frames | Peach's float time: vl `0x14000000` = 150 (`fighter_param_vl_peach.bin`), set by her `func_2292` into `0x11000005`. The user said "about 120"; Peach's real value was used. This is a one-line change. |
| `dhf_hold_frames()` 10 | Picked for "a few frames". The hold is the start frame plus 10 loop frames. |
| `dhf_fall_speed()` 0.3 a frame | Peach's parasol float fall speed, vl `0x07000006`. Her float itself has no descent: it holds height. |
| Drift | His own air control (energy 2, reset type 0 from Fall's / AttackAir's kinetic `0x13`). This is the same mechanism as Peach's float, from the exe above. Duck Hunt's air speed is 1.1. |
| Motion `0x1D` | JumpAerialFront (`JumpAerialF`, 52 frames), his double jump, from motion.mtable. |
| Feathers | His up special's: effect.bin SpecialHi `External_Graphic(0x32D000A PtcDuckhuntFeather, bone 0x3EB DuckRotN, X 0, Y 4, Z 0, X rot 20, size 0.9)`, every 21 frames (its loop's `WAIT 21`). |
| Ring kill | `EffectModule(0x2723, 0x100001D, 1, 1)`, the common air jump ring that JumpAerialFront plays at frame 0. |
| Stick thresholds | Common params `0x0200001A` (-0.66, crouch) and `0x0200001F` (0.6625, tap jump), as in Peach's hooks. |

### Tests

`tools/duckhunt_float_test.py` runs the compiled file in `tools/rolloff_hold_test.py`'s MSC interpreter, with the modules
stubbed. Each frame runs in `func_11`'s order: the hook, then `global16`, then the status loop; a status change runs
its pre's kinetic reset and then its main.

It covers:
- the hold, then the 0.3 descent;
- 150 frames;
- the let go, and the stick held up keeping the float on;
- the gravity restore;
- several floats in one airtime, with the hold only on the first;
- no new float while jump is still held after a time-out;
- the hold coming back after landing, a hit, a grab, a ledge, a KO and the respawn platform;
- no hold coming back after a special or a double jump;
- the down plus jump start (before the double jump), the falling start and the tap-jump start;
- aerials: the float kept through them, the timer, the cancel frame, chaining, the let go and the time-out in an
  aerial, landing in one, and no drop on an aerial's first frame;
- the feathers, the ring kill and the motion loop;
- no energy other than gravity written;
- both pres using kinetic `0x13`.

### Not confirmed in game

These have not been played:

- **Frame order.** In the interpreter, a main's loop first runs the frame after the main. If the game runs the loop on
  the main's own frame, the float and the hold are one frame shorter.
- **Gravity after leaving the float.** When a special, a hit and so on ends a float, gravity relies on the new
  status's kinetic set-up to restore the acceleration. Duck Hunt's own special status `0x157` (`func_2270`) sets its acceleration and
  max fall with no restore of its own and relies on Fall's reset in the same way.
- **The feathers.** The `EffectModule(0x2712)` rotation is taken to be in degrees, because the ACMD handler passes
  `External_Graphic`'s values through as they are. The terminate flag is 0.
- **The double-jump sound** (sound.bin JumpAerialFront, frame 2) plays again on each motion loop, every 52 frames.
- **Down plus jump in the air** floats instead of double jumping. This is Peach's behaviour.
- **Item throw.** The hover does not throw items. Peach's does.
- **When Peach's own flag clears.** Her `0x20000079` is cleared natively and was not traced. The resets here are the
  list above.
