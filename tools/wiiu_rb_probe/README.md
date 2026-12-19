# rb_probe: the console measurement plugin (rollback on a Wii U, P0)

An Aroma plugin for Smash 4 (v288's `cross_f.rpx`; a console on update v304 runs the same file). It measures what
rollback on a real Wii U would cost. It recognises the vanilla executable and the modpack's (the words it checks are the same in
both); on a console, play the vanilla game, since the modpack's executable doesn't run on one yet. The study it serves, and what its numbers decide: `docs/rollback-console.md`.

**What it does not do:**
- It opens no network connection. It has no socket code; its imports are `coreinit`, `dmae` and Aroma's memory mapping
  module only.
- It writes no save and no game file. Its only files are under `sd:/wiiu/rb_probe/`.
- It changes none of the game's code. It replaces the system's `VPADRead` for the game (WUPS function replacement) and
  only reads the game's memory.
- It writes game memory only if `rb_probe.ini` asks for it (`rng_frame`, off by default): 64 bytes of RNG state, once
  a battle.
- Nothing needs Nintendo, Pretendo or any online file. Run it with the console offline (Wi-Fi off is fine).

## What it measures

| file | what |
|---|---|
| `rb_probe.log` | where the console's loader put the game (`[locate]`); memory (`[mem]`: MEM1 / MEM2 bounds, the game's MEM2 base heap free, the biggest block of Aroma's mapped memory); the copy tests (`[bench]`); every 600 battle frames the frame times (`[frames]`) and every thread's core time (`[threads]`) |
| `rb_frames.csv` | one line a main-loop pass in a battle: the pass's wall time and the game's main thread's core time (us), and the G line's own cost |
| `rb_checksums.log` | the Cemu probe's gameplay checksum (G lines, every field but `ground`) and V lines, numbered by the battle's own frame counter |
| `rb_tape.bin` | (`tape=record`) the GamePad's reads of the last battle, for `tape=replay` |

How:
- **The tick.** The game's pad wrapper (`0x03370848`, buffer `0x10574160`) reads the GamePad once a main-loop pass, on the
  game's main thread, at the start of the scene step. The plugin's `VPADRead` sees that call (by its buffer address) and
  takes its measurements there, before the real read.
- **The main thread's core time** is coreinit's `OSThread::coreTimeConsumedNs`, read at each tick. It counts up to the
  thread's last switch-in, so a pass's figure is shifted by at most one run slice: the long-run averages and
  percentiles hold, a single pass's value is approximate.
- **The G line** is `src/ghash.c`. It is the Cemu probe's code (0105) made host-independent; `tests/ghash_test.cpp` checks
  it against 0105's own code byte for byte. "ground" is left out; `tools/rollback/compare_checksums.py` compares the fields
  both logs have.
- **The copy tests** run once, about 20 s after the game starts, while you stay in the menus. They run on a thread of
  their own on cores 2, 0 and 1 in turn, at a low priority. Each method runs 7 times on 64 KiB, 1 MiB and 4 MiB:
  - memcpy, a `dcbz` copy, a read, the G line's hash and memcmp, between buffers in Aroma's mapped memory;
  - memcpy and the `dcbz` copy from the game's own `.data` / `.bss` (a save's real source);
  - with `dmae=1`, the DMA engine (`DMAECopyMem`), between GPU-visible buffers and from the game's memory, with the cache
    flush and invalidate it needs. It runs only if the system's address translation agrees with Aroma's for the
    buffers.

## Install and run (the user)

1. A Wii U with Aroma (the one Sm4shCloneTool's plugin ran on is fine) and an SD card.
2. Copy `rb_probe.wps` to `sd:/wiiu/environments/aroma/plugins/`. Optionally copy `rb_probe.ini.example` to
   `sd:/wiiu/rb_probe/rb_probe.ini` and edit it.
3. **Run 1 (measurements).** Start Smash 4 and stay in the main menu until about 40 s after the title screen (the copy
   tests). Then play a few 1v1 matches against a level 9 CPU (Smash, 2 minutes, items off): one on Battlefield, one on
   a busy stage. Quit to the Wii U Menu, so the plugin writes its last lines.
4. **Run 2 (only if run 1 went through).** The same with `dmae=1` in `rb_probe.ini`.
5. **Run 3 (the console replays itself).** In `rb_probe.ini`, set `rng_frame=1`, any 128 hex digits as `rng=` and
   `tape=record`. Play one match on the GamePad against a CPU. Then set `tape=replay` and play the same match again:
   the same fighters, stage, rules and costumes, and don't touch the GamePad. Copy `rb_checksums.log` after each match:
   the plugin rewrites it at each start of the game.
6. Send `sd:/wiiu/rb_probe/` (zipped) from each run.

## Build

The toolchain of Sm4shCloneTool's plugin (`tools/sm4shclonetool/aroma/Makefile` explains why: a WUPS 0.8.1 plugin, built
with the May 2024 wut, is accepted by every Aroma plugin loader since May 2024):

```
# DEVKITPRO with: ghcr.io/wiiu-env/devkitppc:20240505 (/opt/devkitpro),
#                 ghcr.io/wiiu-env/wiiupluginsystem:20240505 and ghcr.io/wiiu-env/libmappedmemory:20230621 (/artifacts)
export DEVKITPRO=/opt/devkitpro DEVKITPPC=/opt/devkitpro/devkitPPC
make            # rb_probe.wps
sh tests/run_tests.sh   # on a PC: the G line against the Cemu probe's code, align_frames.py
```

The images can be pulled without Docker: each layer is a tarball from `https://ghcr.io/v2/wiiu-env/<name>/blobs/<digest>`
with an anonymous token from `https://ghcr.io/token?scope=repository:wiiu-env/<name>:pull`; only `opt/` (devkitppc) and
`artifacts/` (the others) are needed. This is how it was built here. It built with no warning; WUPS 0.8.1 meta, build
date May 2024, every section aligned to 16 bytes or less.

## Comparing with Cemu (P1)

`align_frames.py CEMU_smash4_checksums.log rb_checksums.log OUT.log` moves the console's frames onto the Cemu log's. It
matches the `battle_frames` values in both logs' V world lines, so the Cemu run needs `CEMU_SMASH4_GAMEPLAY_VALUES=1`.
Then `tools/rollback/compare_checksums.py CEMU.log OUT.log` compares them.

A console-to-Cemu comparison needs more than this plugin has:
- the same inputs on both sides (a tape both can replay);
- the same seeds;
- the virtual clock.

That is P1 (`docs/rollback-console.md`).

## Limits

- The tape is the GamePad's only (VPAD). A Pro Controller or Wii Remote (KPAD) or GameCube adapter (HPAD) isn't recorded.
- A pass with a second GamePad read (none seen in Cemu's probe) shows as a pass of about 0 ms in `rb_frames.csv`.
- `[threads]` walks the system's active-thread list while the game runs. If that ever crashes, set `threads_every=0`.
