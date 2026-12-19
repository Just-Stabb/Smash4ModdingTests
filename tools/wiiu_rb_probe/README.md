# rb_probe: the console measurement plugin (rollback on a Wii U, P0)

An Aroma plugin for Smash 4 (v288's `cross_f.rpx`; a console on update v304 runs the same file). It measures what
rollback on a real Wii U would cost. It recognises the vanilla executable and the modpack's (the words it checks are the same in
both); on a console, play the vanilla game, since the modpack's executable doesn't run on one yet. The study it serves, and what its numbers decide: `docs/rollback-console.md`.

**What it does not do:**
- It opens no network connection. It has no socket code; its imports are `coreinit`, `dmae` and Aroma's memory mapping
  module only (checked in the built file: no `nsysnet` import).
- It writes no save and no game file. Its only files are under `sd:/wiiu/rb_probe/`.
- It takes no memory of the game's and no locked cache the game holds. Its memory is Aroma's (its own heap, and, for the DMA
  tests only, two GPU-visible buffers while 4 MiB of that heap stay free). Since v0.4 the DMA tests also take a 4 or 16 KiB
  block of coreinit's system heap (`OSAllocFromSystem`, which the game never calls; not the game's heaps or its foreground
  bucket, whose free area the game takes at boot) for a few milliseconds, only while three quarters of its biggest free block
  stay free, and give it back at once (v0.3 asked for 64 KiB with 512 KiB free and got none).
- It changes none of the game's code. It replaces system library functions for the game's process only (WUPS function
  replacement): `VPADRead`, and since v0.2 the waits `OSWaitEvent`, `OSWaitEventWithTimeout`, `GX2WaitForVsync` and
  `GX2WaitForFlip`, which time the game's main thread and call the real function at once. It only reads the game's memory.
- It writes game memory only if `rb_probe.ini` asks for it (`rng_frame`, off by default): 64 bytes of RNG state, once
  a battle.
- Nothing needs Nintendo, Pretendo or any online file. Run it offline. Wi-Fi may stay on (run 1 was played that way, offline).

## What it measures

| file | what |
|---|---|
| `rb_probe.log` | where the console's loader put the game (`[locate]`); memory (`[mem]`); the core-time calibration (`[coretime]`); the copy tests (`[bench]`); the DMA engine's tests (`[dmae]`, v0.3; v0.4: the app's own range, the re-reads, `the answer`); every 600 battle frames the frame times, waits and busy time (`[frames]`), the waits by call site (`[waits]`) and every thread's core time (`[threads]`); every main-loop pass over 50 ms, menus and loads included (`[stall]`); the SD card's own cost at the end (`[log]`) |
| `rb_frames.csv` | one line a main-loop pass in a battle (v0.2): `session, battle_frames, pass_us, wait_us, busy_us, render_wait_us, core_us, gline_us, fighters, core` |
| `rb_checksums.log` | the Cemu probe's gameplay checksum (G lines, every field but `ground`) and V lines, numbered by the battle's own frame counter |
| `rb_tape.bin` | (`tape=record`) the GamePad's reads of the last battle, for `tape=replay` |

`python3 -I tools/wiiu_rb_probe/summarize.py FOLDER` prints a run's key numbers (v0.1 to v0.4 logs): frame pacing, the
main thread's waits / busy time / core time and k, the G line's cost, every copy method's speed (a wrong result has none, and
is never "the fastest"), the DMA engine's verdict by buffer, memory, stalls.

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
  - the DMA engine: v0.2 ran `DMAECopyMem` in 64 KiB requests between the plugin's heap buffers and from the game's memory
    into them. **Run 2: every word of every destination was wrong** (all still differing from the source, at what looked like
    3 GB/s). v0.3 replaces it with a suite of its own (`dmae_suite` in `src/bench.c`, `[dmae]` lines), below.
  The DMA tests (LC and DMA engine) run only on buffers whose every 4 KiB page the system translates (`OSEffectiveToPhysical`,
  and for Aroma's memory the same as Aroma's `MemoryMappingEffectiveToPhysical`) to one contiguous physical range: a DMA is
  given one physical address. The cache work a DMA needs (the source's flush, the destination's flush and invalidate) is
  timed apart. Each buffer's "cached" check (a 16 KiB re-read) and physical address are logged, and Aroma's mapped memory's
  free space in all.
- **The DMA engine's tests (v0.3).** Run 2's buffers were Aroma's plugin heap, at physical 0x2F954000 / 0x31001000. Aroma's
  MemoryMappingModule (`source/memory_mapping.h`, its GPU-visible heap's table) says "The GPU doesn't have access to the
  0x28000000 - 0x32000000 area", where its plugin heaps are, and takes its GPU-visible heap
  (`MEMAllocFromMappedMemoryForGX2Ex`) from the loader's shared heap at physical 0x1A020000 instead. The DMA engine is the
  GPU's, so that is the likeliest reason (not yet confirmed). The game itself copies by DMA only its own memory (0x034007A0:
  below 64 KiB `OSBlockMove`, else `DCFlushRange` of both ranges, one `DMAECopyMem(dst, src, size / 4, 0)` for the whole copy
  and `DMAEWaitDone`, submitting again while that returns 0). v0.3 tests, with each buffer's physical address and where it
  lands (Aroma's heaps, Aroma's GPU-visible heap, the app's own range):
  - the buffers a plugin may use without taking them from the game: the plugin heap (as in run 2), Aroma's GPU-visible memory
    (two buffers of 4 MiB, or 1 MiB, only while 4 MiB of it stay free; freed after the tests), coreinit's system heap
    (`OSAllocFromSystem`: 64 KiB, in the app's own physical range, only if 512 KiB are free), and 64 KiB of the plugin's
    `.bss`; the game's `.data` as a source only (never written);
  - `DMAEFillMem` and `DMAEFillMemPhys` (a physical address this plugin gives) on each: whether the engine writes there at
    all, with and without dmae.rpl's own address translation; then `DMAECopyMem` between every pair at 64 KiB, and at 1 and
    4 MiB the main pairs, each in 64 KiB requests and in one request for the whole copy (as the game does; wut documents no
    maximum): the per-request cost apart from the transfer;
  - for each: the time to submit apart from the time in `DMAEWaitDone`, `DMAEWaitDone`'s result, the timestamps
    (`DMAECopyMem`'s, `DMAEGetLastSubmittedTimeStamp`, `DMAEGetRetiredTimeStamp` before and after; exported by dmae.rpl and
    linked by wut, not in its headers: `bench.c` declares them), the first 4 words of source and destination at the start
    and at the last request, and what the destination holds (`src/dcheck.c`): right, still the poison (not written), zeros,
    byte-swapped (16-bit halves, 32-bit, 64-bit), partly written, or other data (and then where its words are in the source);
  - the verdict first on each line: `OK, N MB/s` or `WRONG: ...: no speed`. A wrong copy's time is no speed;
  - a restore: the save copied back into a second buffer standing in for the game's memory (the game's own is never written),
    on the first buffer kind the engine copies into correctly (and into the system heap's 64 KiB, in the app's own range);
  - a verdict a buffer kind (`[dmae] verdict`): does the engine write it, read it, and its fastest right copy.
  Every buffer kind on core 2; on cores 0 and 1 the main ones (GPU-visible, the game's data into it, the plugin heap). The log
  is synced to the card before the first DMA of each core.
- **Run 3 (v0.3): the engine wrote nothing anywhere.** Every fill and copy, into every buffer (GPU-visible at physical
  0x1A12C000 / 0x1A52D000, the plugin heap at 0x2F951000 / 0x31001000, the `.bss` at 0x2F3F38E0), with dmae.rpl's translation
  or with the plugin's physical address, on cores 2, 0 and 1, left the poison in every word; yet `DMAEWaitDone` said TRUE 525
  times of 525, the timestamps went up one a request with no request of anyone else's in between, and the time grew with the
  size (64 KiB 30 us, 1 MiB 0.34 ms, 4 MiB 1.33 ms: about 3.1 GB/s, fills as copies). The system heap had no 512 KiB free and
  wasn't tried. The game's own DMAs (247 before the tests) work: they are its movable-block heap's compaction
  (`0x032D35F8`, called from `0x032D47B8`, moves a block with `0x034007A0` when the heap's flag +0x86 is set), inside its own
  MEM2 heap, which it then reads with the CPU. So the likeliest reading (not yet confirmed): the engine writes only inside
  the app's own physical range (`OSGetDataPhysAddrRange`, 0x50000000 + 959 MiB), where every one of the game's destinations
  is and none of the plugin's.
- **The DMA engine's tests (v0.4)** test that:
  - first on each core, the app's own range (`dmae_app_range`): after a calm menu, the system heap's biggest free block is
    probed (256 KiB down to 8 KiB, each probe given back at once); a 16 KiB block if it is 64 KiB or more, 4 KiB if 16 KiB or
    more, else none. Its halves are a source and a destination: a fill, a fill by physical address, and copies into it from
    itself, the game's `.data` (read only), GPU-visible memory, the plugin heap and `.bss`; the tests don't wait for anything
    while the block is held, and it goes back at once (`held N us` is logged);
  - every wrong result is read again: 2 ms later after a second `DCInvalidateRange`, and on another core after its own (a
    result the CPU's cache hid would show there);
  - `[dmae] the app's memory, physically`: where MEM1, the foreground bucket and its free area, and the game's data are,
    physically (read only);
  - `[dmae] the answer, core N`: does the engine write the app's own range, and outside it;
  - `rb_probe.log`'s second line says whether `rb_probe.ini` was read and which keys weren't taken (run 3's log showed no sign
    of the `bench=dma` it was asked to have; the parser now also takes spaces around `=` and a byte order mark).

## Install and run (the user)

1. A Wii U with Aroma (the one Sm4shCloneTool's plugin ran on is fine) and an SD card.
2. Copy `rb_probe.wps` to `sd:/wiiu/environments/aroma/plugins/`. Optionally copy `rb_probe.ini.example` to
   `sd:/wiiu/rb_probe/rb_probe.ini` and edit it (the defaults are v0.2's, run 2's: every copy method, DMA included).
3. **Run 1 (done, v0.1, 2026-12-19).**
4. **Run 2 (done, v0.2, 2026-12-19):** the main menu for two minutes, then two 1v1 matches against a level 9 CPU.
5. **Run 3, the DMA rerun (done, v0.3, 2026-12-19):** its `bench=dma` wasn't read, so the whole bench ran (harmless).
6. **Run 4, the app's range (v0.4, about 90 s in the menu).** Replace `rb_probe.wps` with v0.4's and delete any `rb_probe.ini`
   (the defaults are wanted). Start Smash 4, go to the main menu and stay there, touching nothing, for about 90 s, until
   `rb_probe.log` says `[bench] done`. No match is needed. Quit to the Wii U Menu and send `sd:/wiiu/rb_probe/` (zipped).
7. **The replay run (the console replays itself).** In `rb_probe.ini`, set `rng_frame=1`, any 128 hex digits as `rng=`, `bench=0`
   and `tape=record`. Play one match on the GamePad against a CPU. Then set `tape=replay` and play the same match again:
   the same fighters, stage, rules and costumes, and don't touch the GamePad. Copy `rb_checksums.log` after each match:
   the plugin rewrites it at each start of the game.
8. Send `sd:/wiiu/rb_probe/` (zipped) from each run.

## Build

The toolchain of Sm4shCloneTool's plugin (`tools/sm4shclonetool/aroma/Makefile` explains why: a WUPS 0.8.1 plugin, built
with the May 2024 wut, is accepted by every Aroma plugin loader since May 2024):

```
# DEVKITPRO with: ghcr.io/wiiu-env/devkitppc:20240505 (/opt/devkitpro),
#                 ghcr.io/wiiu-env/wiiupluginsystem:20240505 and ghcr.io/wiiu-env/libmappedmemory:20230621 (/artifacts)
export DEVKITPRO=/opt/devkitpro DEVKITPPC=/opt/devkitpro/devkitPPC
make            # rb_probe.wps
sh tests/run_tests.sh   # on a PC: the G line against the Cemu probe's code, the statistics (fstats.c), the DMA checks'
                        # verdicts (dcheck.c), align_frames.py, summarize.py
```

The images can be pulled without Docker: each layer is a tarball from `https://ghcr.io/v2/wiiu-env/<name>/blobs/<digest>`
with an anonymous token from `https://ghcr.io/token?scope=repository:wiiu-env/<name>:pull`; only `opt/` (devkitppc) and
`artifacts/` (the others) are needed. This is how it was built here. v0.1 to v0.4 built with no warning; WUPS 0.8.1
meta, build date May 2024; every section aligned to 16 bytes or less, but the `.bss` since v0.3 (32: its 64 KiB DMA test buffer is
aligned to a cache line; the loader places sections aligned to 64 bytes at most). Imports: `coreinit`, `dmae`,
`homebrew_memorymapping` only.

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
