# rb_probe: the console measurement plugin (rollback on a Wii U, P0)

An Aroma plugin for Smash 4 (v288's `cross_f.rpx`; a console on update v304 runs the same file). It measures what
rollback on a real Wii U would cost. It recognises the vanilla executable and the modpack's (the words it checks are the same in
both); on a console, play the vanilla game, since the modpack's executable doesn't run on one yet. The study it serves, and what its numbers decide: `docs/rollback-console.md`.

**What it does not do:**
- It opens no network connection. It has no socket code; its imports are `coreinit`, `dmae` and Aroma's memory mapping
  module only (checked in the built file: no `nsysnet` import).
- It writes no save and no game file. Its only files are under `sd:/wiiu/rb_probe/`.
- It changes none of the game's code. It replaces system library functions for the game's process only (WUPS function
  replacement): `VPADRead`, and since v0.2 the waits `OSWaitEvent`, `OSWaitEventWithTimeout`, `GX2WaitForVsync` and
  `GX2WaitForFlip`, which time the game's main thread and call the real function at once. It only reads the game's memory.
- It writes game memory only if `rb_probe.ini` asks for it (`rng_frame`, off by default): 64 bytes of RNG state, once
  a battle.
- Nothing needs Nintendo, Pretendo or any online file. Run it offline. Wi-Fi may stay on (run 1 was played that way, offline).

## What it measures

| file | what |
|---|---|
| `rb_probe.log` | where the console's loader put the game (`[locate]`); memory (`[mem]`); the core-time calibration (`[coretime]`); the copy tests (`[bench]`); every 600 battle frames the frame times, waits and busy time (`[frames]`), the waits by call site (`[waits]`) and every thread's core time (`[threads]`); every main-loop pass over 50 ms, menus and loads included (`[stall]`); the SD card's own cost at the end (`[log]`) |
| `rb_frames.csv` | one line a main-loop pass in a battle (v0.2): `session, battle_frames, pass_us, wait_us, busy_us, render_wait_us, core_us, gline_us, fighters, core` |
| `rb_checksums.log` | the Cemu probe's gameplay checksum (G lines, every field but `ground`) and V lines, numbered by the battle's own frame counter |
| `rb_tape.bin` | (`tape=record`) the GamePad's reads of the last battle, for `tape=replay` |

`python3 -I tools/wiiu_rb_probe/summarize.py FOLDER` prints a run's key numbers (v0.1 or v0.2 logs): frame pacing, the main
thread's waits / busy time / core time and k, the G line's cost, every copy method's speed, memory, stalls.

How:
- **The tick.** The game's pad wrapper (`0x03370848`, buffer `0x10574160`) reads the GamePad once a main-loop pass, on the
  game's main thread, at the start of the scene step. The plugin's `VPADRead` sees that call (by its buffer address) and
  takes its measurements there, before the real read.
- **The main thread's waits (v0.2).** In the game's order, the main loop's top (`0x033FA75C` -> `0x033026E0`) waits for the
  scene render's done event: `0x033026EC bl 0x033026D8`, which tail-calls `OSWaitEvent(renderer + 0x2618)` (the only import
  call there; read in vanilla v288's `cross_f.rpx`). The render is paced by the swap, so the vsync comes during that wait.
  `GX2WaitForVsync` is called once in the whole executable (`0x036F5044`, NU's command manager's frame wait `0x036F5008`) and
  `GX2SwapScanBuffers` once (`0x036F4E9C`): NU's command manager, which Cemu's probe saw on a swap thread of its own (if
  the main thread ever called them, `[waits]` would show it). The plugin times every `OSWaitEvent` /
  `OSWaitEventWithTimeout` / `GX2WaitForVsync` / `GX2WaitForFlip` of the main thread, by call site (`[waits]`; the return
  address `0x033026F0` + the code's move is the render's done event), and the first other thread that waits for the vsync or
  the flip. **busy = the pass less its waits**; the game's own = busy less the G line.
- **The main thread's core time.** v0.1 read `OSThread::coreTimeConsumedNs` (wut's +0x600): it stayed 0 for every thread on
  the console, so no core time and no `[threads]` line (a line needed an earlier non-zero value). v0.2 reads the system's
  context counters (`OSContext::coretime[3]`, +0x2E0, added to at each switch-out, and `starttime`, +0x2F8) and, after a
  calibration (the bench thread spins 30 ms twice and logs which counter moved and in what unit, `[coretime]`), uses the
  one that counts; the main thread's own adds the time since its last switch-in, so a pass's figure is exact. If no counter
  moves, the core time is 0 and the waits give the busy time alone. The core the main thread runs on is in the CSV.
- **The G line** is `src/ghash.c`. It is the Cemu probe's code (0105) made host-independent; `tests/ghash_test.cpp` checks
  it against 0105's own code byte for byte. "ground" is left out; `tools/rollback/compare_checksums.py` compares the fields
  both logs have. Outside a battle v0.2 only counts the fighters (v0.1 hashed every pass, menus included).
- **The SD card (v0.2).** Lines go to memory rings; a writer thread on core 2 writes them in 64 KiB writes only once the main
  loop has run normally for a second (not during a load), and writes a ring that is half full anyway. It flushes the
  checksums and the CSV every 10 s, `rb_probe.log` every second and before the first DMA test of each kind (so a crash there
  leaves its last line on the card). v0.1 wrote every 100 ms and flushed every second, loads included.
- **The copy tests** run once, from about 20 s after the game starts, only while the game sits in a calm menu (they pause
  during loads and battles, `[bench] starts` / `done` give the times). A thread of their own, at a low priority, on core 2
  (every method) then cores 0 and 1 (the main ones). Each method runs 7 times on 64 KiB, 1 MiB and 4 MiB; the median, the
  minimum and the first (cold) run are given (v0.1 printed the first run with two stray zeros: 100 times too large). Every
  copy's result is checked (the destination against the source; a read's sum against a plain read's):
  - memcpy, a `dcbz` copy, and since v0.2 a `dcbt` + `dcbz` copy with the source prefetched 2 / 4 / 8 / 16 lines ahead;
  - a read (one word a 32-byte line), and the same with `dcbt` 2 / 4 / 8 / 16 ahead; a write only (`dcbz` + stores);
  - the G line's hash and memcmp;
  - from the game's own `.data` / `.bss` (a save's real source): memcpy, the `dcbz` and prefetching copies, the reads;
  - the locked cache's DMA (coreinit's LC API: `LCEnableDMA`, `LCAlloc`, `LCLoadDMABlocks`, `LCStoreDMABlocks`,
    `LCWaitDMAQueue`, `LCDisableDMA`; exported by coreinit and linked by wut, not declared in wut's headers of May 2024, so
    `bench.c` declares them): memory -> locked cache (a DMA read), memory -> locked cache -> CPU stores, and memory -> locked
    cache -> memory, in 1 KiB chunks (one request each), double-buffered in 2 KiB. The game uses the locked cache too: it
    takes 14 KiB of each core's 16 KiB at times (`LCAlloc(0x3800)` at 0x036F754C, which traps if it fails, then
    `LCEnableDMA`) and its jobs take what is left (0x033744AC). So each LC measurement checks first that nobody holds any of
    this core's locked cache and that its DMA is off, takes 2 KiB for that measurement only and gives it back after (the DMA
    is turned off again only if the locked cache is all free); otherwise the test is skipped and the log says so;
  - the DMA engine (`DMAECopyMem`, in 64 KiB requests), between buffers and from the game's memory.
  The DMA tests (LC and DMA engine) run only on buffers whose every 4 KiB page the system translates (`OSEffectiveToPhysical`,
  and for Aroma's memory the same as Aroma's `MemoryMappingEffectiveToPhysical`) to one contiguous physical range: a DMA is
  given one physical address. The plugin's buffers are tried first, then GPU-visible ones; the cache work a DMA needs (the
  source's flush, the destination's flush and invalidate) is timed apart. Each buffer's "cached" check (a 16 KiB re-read) and
  physical address are logged, and Aroma's mapped memory's free space in all.

## Install and run (the user)

1. A Wii U with Aroma (the one Sm4shCloneTool's plugin ran on is fine) and an SD card.
2. Copy `rb_probe.wps` to `sd:/wiiu/environments/aroma/plugins/`. Optionally copy `rb_probe.ini.example` to
   `sd:/wiiu/rb_probe/rb_probe.ini` and edit it (v0.2's defaults are run 2's: every copy method, DMA included).
3. **Run 1 (done, v0.1, 2026-12-19).**
4. **Run 2 (v0.2: the measurements again, with every copy method).** Start Smash 4 and stay in the main menu for about two
   minutes after the title screen (the copy tests; they pause if a load starts). Then play two 1v1 matches against a level 9
   CPU (Smash, 2 minutes, items off): one on Battlefield, one on a busy stage. Quit to the Wii U Menu, so the plugin writes its
   last lines.
5. **Run 3 (the console replays itself).** In `rb_probe.ini`, set `rng_frame=1`, any 128 hex digits as `rng=`, `bench=0`
   and `tape=record`. Play one match on the GamePad against a CPU. Then set `tape=replay` and play the same match again:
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
sh tests/run_tests.sh   # on a PC: the G line against the Cemu probe's code, the statistics (fstats.c), align_frames.py,
                        # summarize.py
```

The images can be pulled without Docker: each layer is a tarball from `https://ghcr.io/v2/wiiu-env/<name>/blobs/<digest>`
with an anonymous token from `https://ghcr.io/token?scope=repository:wiiu-env/<name>:pull`; only `opt/` (devkitppc) and
`artifacts/` (the others) are needed. This is how it was built here. v0.1 and v0.2 built with no warning; WUPS 0.8.1
meta, build date May 2024, every section aligned to 16 bytes or less.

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
- `[threads]` walks the system's active-thread list while the game runs (27 times in run 1 without trouble). If that ever
  crashes, set `threads_every=0`.
- The waits are timed by the return address the replacement sees; if Aroma's patcher ever changed the link register, the
  `[waits]` sites would show it (no site at `0x0D3026F0`), and the totals would still be right.
- The busy time counts what preempts the main thread on its core as busy; the core time doesn't.
