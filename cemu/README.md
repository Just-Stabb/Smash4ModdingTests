# Cemu patches: Smash 4 rollback netplay

Rollback netplay for Smash 4 runs in Cemu (docs/rollback-netplay.md). The Cemu changes are kept here
as patches against one pinned Cemu commit; you build Cemu yourself.

- Base: `cemu-project/Cemu` commit `29f2f1fae4631e2317977debd9eacd55cc28dd7d` (2026-10-22).
- Patches, applied in order:

| patch | what |
|---|---|
| `patches/0001-smash4-rollback-probe.patch` | Probe: logs battle seeds, clock seeds, threads, time reads, heap creation, frame times and which memory a battle writes; can force the seeds |
| `patches/0002-smash4-rollback-probe2.patch` | Probe 2 (phase 0, on top of 0001): CPU time per battle logic step for every guest thread, logic steps per input read / per presented frame, which thread reads the pads, Latte's writes into guest memory, snapshot save / restore timings |

The phase 0 checklist the user follows (which build, which sessions, what to send back) is
`docs/rollback-phase0.md`.

## Ready-made build (GitHub Actions)

`.github/workflows/cemu-smash4.yml` builds Cemu at the commit above with every patch in `patches/`,
on GitHub's Windows machines, whenever a patch changes (or by hand: Actions tab > "Cemu (Smash 4
patches)" > Run workflow). On the finished run's page, under **Artifacts**, download
`cemu-smash4-windows-x64`: `Cemu.exe` with its `gameProfiles` and `resources` folders. Unzip it to its
own folder and run `Cemu.exe`; it uses your normal Cemu settings (`%APPDATA%\Cemu`). The first run
takes about 1-2 hours (it builds Cemu's libraries; later runs reuse them from the cache).

## Build on Windows yourself

Needs git and Visual Studio 2022 with "C++ CMake tools for Windows" and a Windows 10/11 SDK (Cemu's
BUILD.md).

```
git clone --recursive https://github.com/cemu-project/Cemu Cemu-smash4
cd Cemu-smash4
git checkout 29f2f1fae4631e2317977debd9eacd55cc28dd7d
git submodule update --init --recursive
git apply path\to\Smash4ModdingTests\cemu\patches\0001-smash4-rollback-probe.patch
git apply path\to\Smash4ModdingTests\cemu\patches\0002-smash4-rollback-probe2.patch
```

Then open the `Cemu-smash4` folder in Visual Studio ("Open a local folder"), Project > Configure CMake
(the first time takes a long while: it builds the dependencies), choose the release configuration,
and Build All. The exe lands in `bin\`. It uses the same settings folder as your installed Cemu
(`%APPDATA%\Cemu`: game paths, keys, controllers, graphic packs) unless a folder named `portable`
sits next to the exe, in which case it keeps its own settings there.

Checked here: the patches apply to that commit in order (also with the workflow's own apply step), and
every file they change compiles (g++ 13 `-fsyntax-only -std=c++20` against Cemu's headers with
Cemu's precompiled header forced in, and fmt 12.1, Boost 1.83, glm, pugixml and the EGL headers;
0002's probe file also with `-Wall -Wextra`, clean). A full build wasn't possible here (no room for
the dependencies), and nothing could be run: no Windows build, no game.

## Probe (0001): how to run it and what to send back

For phase 0, follow `docs/rollback-phase0.md` instead: its part A is this section's sessions with
fixed names, and part B the extra session for probe 2.

The probe turns itself on only when the game's code matches Smash 4's executable at its two hook
addresses (vanilla or the modpack's). It writes `smash4_probe.log` in Cemu's user folder (next to
`log.txt`: `%APPDATA%\Cemu`, or the `portable` folder). Set `CEMU_SMASH4_PROBE_OFF=1` to disable it.

1. Settings: CPU mode **Single-core recompiler** (Cemu's own game profile for the USA / EUR versions
   already sets it; set it by hand for the Japanese one).
2. Run the modpack, play two short matches in Training or Smash mode (one on Battlefield, one on the
   Minecraft stage if you can), leave to the menu, close Cemu.
3. Send me `smash4_probe.log` and `log.txt`.

Determinism check (optional, after that): start Cemu from a command prompt with a fixed seed,

```
set CEMU_SMASH4_SEED=0x12345678
set CEMU_SMASH4_CLOCKSEED=0x9ABCDEF0
Cemu.exe
```

and play the same CPU-vs-CPU match twice (same characters, stage, rules, no inputs once it starts).
With both seeds fixed, the logged `rng0` / `rng1` values should match line for line between the two
runs if the battle depends only on the seeds; where they part is where something else (time, threads,
loading) leaks in.

What the log shows:
- `battle seed 0x... (caller ...)`: each time the game seeds the battle RNG (instance 0), and the
  active threads at that moment (name, entry point, priority).
- `clock seed taken`: each time the game seeds from the clock (RNG instance 1, used by menus, our
  biome / monster picks).
- every 60 input reads: average / longest frame time, both RNG states, and the game's time reads by
  calling address.
- every 600 reads after a battle seed (`CEMU_SMASH4_HASH_EVERY`, 0 = off): which 64 KiB blocks of
  the 1 GiB MEM2 changed since the last sample. That's the memory a rollback snapshot has to cover.
  Each sample reads all of MEM2, so expect a short hitch every 10 s.
- `heap create`: the game's expanded heaps (start, size, caller).

## Probe 2 (0002): what it adds

Same log file (`smash4_probe.log`), same switches as 0001 (`CEMU_SMASH4_PROBE_OFF`, the seed
overrides, `CEMU_SMASH4_HASH_EVERY`). It hooks three more game addresses the same way (an HLE opcode
in place of a function's first instruction, which the handler then runs: `mflr r0`, `stwu r1` or a
cave's `b`): `0x02BF2544` (the battle object world's first phase: once per battle logic step) and the
game's pad-read wrappers `0x03370848` (VPADRead), `0x03371CF4` (KPADReadEx), `0x03458640` (HPADRead).
It also counts in Cemu's scheduler (thread load / store), `GX2SwapScanBuffers`, and every place
Latte (Cemu's GPU thread) or the vsync timer writes guest memory. It changes nothing the game sees.

Extra switches: `CEMU_SMASH4_PROBE2_OFF=1` turns only probe 2 off (0001's lines stay);
`CEMU_SMASH4_SNAP=0` skips the snapshot timing; `CEMU_SMASH4_SNAP_MAX_MB` caps its two buffers
(default 512 MiB each: the timing needs up to 1 GiB of free RAM).

New log lines (0001 builds never write these):
- `probe 2 installed: ...`: which hooks are on, and Cemu's CPU mode (it must say `single-core
  recompiler`; the per-thread times assume it).
- `[step N] logic step (0x02bf2544) runs on thread ...`: the thread running the battle's logic
  step and its caller (logged again whenever either changes).
- `[step N] 60 steps: wall A / B ms per step, guest threads C / D ms (avg / max); steps per
  VPADRead(0) 0:.. 1:.. 2:.. 3+:..; per swap ...`: every 60 logic steps. **C is the measure for the
  rollback gate**: the host CPU time all guest threads took per battle frame, which a re-run frame
  costs at least (the probe's own sampling is left out). The histograms count main-loop passes by the
  logic steps they ran: anything outside the `1:` column means a pass ran 0 or 2+ steps.
- `[step N] K logic steps since the last VPADRead(0) / GX2SwapScanBuffers`: the first 20 passes that
  ran two or more steps.
- every 600 steps, `[step N] per thread over the last 600 steps`: each guest thread's host CPU ms per
  step (average and the largest single step) and emulated Mcycles per step, the logic step's thread
  marked; then `pad VPADRead / KPADReadEx / HPADRead (...): N calls from thread ... (caller ...), the
  logic step's thread / NOT the logic step's thread`; the swap thread; and `gpu writes KIND: count
  (per step), bytes, blocks: ranges` for each kind of Latte write (MEM_WRITE, EOP_TIMESTAMP,
  SEMAPHORE, REG_SHADOW, STRMOUT_*, SAMPLE_TIMER, BOP_TIMESTAMP, QUERY_RESULT, TEX_READBACK,
  SURFACE_*, FLIP_COUNT).
- at each MEM2 sample (every 600 reads, as 0001): `snapshot timing (probe 2): battle-written MEM2 X
  MiB in R ranges; save (game -> buffer) .. ms, restore (buffer -> scratch copy, not the game) ..
  ms`: copying every 64 KiB block the battle has written so far into a buffer and from that buffer
  into a second scratch buffer, twice; plus the copy rate and what a full 1 GiB copy would take.
- `page hashes (probe 2)` and, one frame later, `1-frame dirty (probe 2): P of Q pages (KiB) in R
  runs`: how much of that memory one frame writes, at 4 KiB pages (Windows' write-watch grain), and
  how long copying just those pages takes.
- `logic steps resume after N ms`: the averages restart after a pause, the menus or loading.

Added after run 1 (0001's first results, `docs/rollback-netplay.md` "Phase 0 results: run 1"):
- The `[step N] 60 steps` line ends with `rng0 changed in A steps, rng1 in B`: in how many logic steps
  each RNG instance changed.
- `probe 2 census: ...`: the census hooks installed.
  - Function entries: `0x033FB734` (the OSGetTime helper behind ~45 reads a frame), `0x04AE185C` (NU's
    timer), `0x024F6BE8` (RNG instance 1 % n).
  - Every inline step of RNG instance 1 in the vanilla code: the first store into `0x105759D0`-`DF`
    after a `lis 0x1057`. It finds 93 in the modpack's executable.
  - The hooks also accept `lis` and `stw` as the replaced instruction.
- Every 600 steps, `census NAME 0x...: X per step from caller 0x... on thread ...` for the function
  entries, and `census RNG1 inline step at 0x...: X per step` for each inline step that ran.
- `[step N] write attribution over 1 logic step (probe 2)` then `writes by THREAD: K KiB in R runs:
  ranges`, once every 1800 steps (single-core only).
  - Pages: the 4 KiB pages of the MEM2 blocks the battle has written.
  - Each page goes to the guest thread during whose slice it changed, or to "between threads" (Cemu's
    host side: the GPU thread, audio, alarms).
  - Latte runs at the same time, so cross-check with `gpu writes`.
  - Costs up to ~2 s once (a budget; `ABORTED` if it runs over). `CEMU_SMASH4_ATTRIB=0` turns it off.
- `heap create kind 1 / 2 / 3 / 4`: frame heaps, unit heaps, user heaps, and default-heap blocks of 512
  KiB or more (0001 logs only kind 0, the expanded heaps).

How to run it and what to send back: `docs/rollback-phase0.md`, part B.

## Updating the base

When moving to a newer Cemu: check out the new commit, `git apply --3way` each patch, fix conflicts,
regenerate the patch with `git diff`, update the commit above.
