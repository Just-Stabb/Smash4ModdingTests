# Rollback on a real Wii U, cross-compatible with Cemu (a study)

2026-12-19. This is research and design only. Nothing here changes the shipped executable chain or the Cemu build. One tool came out
of it: the P0 measurement plugin, `tools/wiiu_rb_probe/` (section 8). **Runs 1 and 2 of it have been played on the user's
console; their numbers are in "Run 1 results" and "Run 2 results" below and replace the estimates they measured.** Run 3
(plugin v0.3, the DMA rerun) found that **from a plugin, the DMA engine has so far written nothing we can read**, into any
memory a plugin has ("Run 3 results"); plugin v0.4 tests the one place left, inside the game's own physical memory. Until
then **CPU saves, at about 150 MB/s, are the only measured way to save**. (The console's own replay, called run 3 in earlier
versions of this study, is now "the replay run".)

The user's conditions, which every section below is checked against:
- "I'd want Wii U rollback only if we can make it cross compatible with Cemu": a console player and a Cemu player in the same 1v1
  match. A console-only version isn't wanted.
- "If these optimizations make rollback cheap enough, I'd like real hardware Wii U rollback"; "Keep in mind we might need 0229 for
  an eventual Wii U port. We'd need to optimize as much as possible in that case".
- Keep the delay as low as possible: "our rollback runs much smoother and with much less jitter when played at 2 frames", "2 frames
  of delay and below has given us the best results historically". So the console's target is **an input delay of 2 frames or
  less**. A higher delay counts against feasibility.
- No player ever dumps online files (otp, seeprom, certificates, keys). Nothing connects to Nintendo's or Pretendo's servers.
- The rollback compatibility rules for executable changes (`docs/rollback-netplay.md`, `cemu/README.md`): no hooked or read word
  moves, and a cave's deterministic data lives only in snapshot regions.

How to read the numbers: each one names its source. **"Estimate"** marks a number worked out here, not measured. **"Unknown"**
marks something nobody has measured or found; the plan in section 6 says which step measures it.

## The answer in short

**Feasible with conditions, on short links only, and only if saving state is made much cheaper than a CPU copy.** Nothing
found makes it impossible. Runs 1 and 2 measured the console: it has the CPU time for re-run frames, but not the copy speed
for the saves and restores they need. Four things stand in the way, and the first one is about the delay the user asked for:

1. **Speed, at delay 2.** Measured (run 2): the game's main thread works **3.86 ms** of each 16.68 ms frame (p99 5.72) and
   **waits 12.65 ms** for the vsync; every core is about 75 % idle. k against Cemu is **2.03 - 2.76 on the average** (3.0 - 4.1
   at p99), the fast end of the study's guess. So resimulation alone would fit **about 3 re-run frames on the average and 1 at
   p99** in the idle time (2 and 1 if the render's own work must follow the step in the same frame; section 2.4). That is only
   if saving and restoring cost nothing, and they don't (point 2). At delay 2 the rollbacks Cemu measured on a ~100 ms round
   trip were 2.6 frames deep on average and **5 at worst** (run 88, N12C). **So, with symmetric rollback, a console holds delay
   2 smoothly only on LAN and same-city links (worst depth 1 - 2), and only with a cheap save.** Beyond that it would drop
   frames, or need a delay of 3 or more, which the user rejects.
   - One way around this keeps delay 2: let the Cemu side take most of the rollback (a skewed frame advantage, section 2.5). The
     PC has the power to spare. The cost is that the Cemu player sees more corrections of the console player's fighter. It needs
     testing (P3).
2. **Saving state.** Our snapshot relies on Cemu-only tools: Windows' write watch to find the changed pages, and a 270 MiB mirror
   in PC memory (778 MiB with the Extended Memory pack). A console has neither: no write watch, and plugin memory of **45 MiB
   free in all** (run 2; its biggest block 14 MiB), shared by every Aroma module; the game's own heap has nothing free. A new
   way to find changed pages has to be built (page-table bits or copy-on-write faults). That is research-grade kernel work
   (section 2.1). **And copying is slow: about 150 MB/s for the best CPU copy** (runs 1 and 2; software prefetch makes it
   slower), so a 1 MiB save costs 6.8 ms and leaves **no rollback at all** (0 re-run frames, section 2.4). Either a frame's save
   shrinks to about 0.25 MiB (a game-aware save: 1 re-run frame on the average, 0 - 1 at p99), or a DMA copies it. **The DMA
   engine has written nothing a plugin can read** (runs 2 and 3: every fill and copy, into the plugin heap, Aroma's GPU-visible
   heap and the plugin's `.bss`, on every core, though the engine reported each job done and took time in step with its
   size). The likeliest reason is that it writes only inside the game's own physical memory, which the game takes all of at
   boot; plugin v0.4 checks that on a few KiB of the system's heap there. **With CPU saves only, delay 2 needs a frame's save
   of about 0.18 MiB or less for a depth of 2 on the average (0.06 if the render's work must follow), about 0.65 MiB or less
   for a depth of 1; at p99 no save fits a depth of 2** ("Run 3 results").
3. **Bit-for-bit agreement with Cemu: unknown.** Cemu doesn't reproduce some of the console's floating-point rounding (its
   multiply-add isn't fused; section 3.2). Whether Smash 4's simulation ever hits that difference is unknown. A comparison of
   per-frame state hashes from the same inputs, console against Cemu (P1), decides it. If they differ, cross-play is off unless
   Cemu is changed to match, which would change Cemu's own rollback.
4. **The modpack doesn't run on a console today** (section 5). Its executable is built for Cemu: data in code caves, code that
   can't be moved, and the Extended Memory pack (a console has 1 GiB, the pack 1.75 GiB). A cross-play match needs the same game
   on both sides. So either the modpack gets a console build, or cross-play is played without it.

**Still unknown, and deciding:** whether the DMA engine writes the game's own physical range (v0.4, a minute and a half in the
menu) and, if it does, whether memory there can be had for saves without taking the game's; the size of a frame's save on a
console and what finding its pages costs (P0-Cemu, P2); the console against Cemu, frame for frame (P1).

**Recommendation.** Finish P0: the v0.4 test (a minute and a half in the menu), then the replay run (the console's own
replay). Then P1. Both are cheap, need no network and decide most of the unknowns. Go on only if **a save method that keeps a
frame's save under about 1 - 2 ms on the main thread** is found (a DMA engine that copies correctly into memory a plugin may
have, or a CPU save of a few hundred KiB: about 0.18 MiB for delay 2 on the average), and P1 shows the console and Cemu agree
frame for frame. k (measured) is no longer the blocker.

## Run 1 results (2026-12-19)

The user ran run 1 of the P0 plugin (v0.1) on their console: the vanilla game, with the console's Wi-Fi on but played offline
(the plugin has no network code either way), two 1v1 matches against a level 9 CPU. The user: nothing different "other than
load times being slightly longer". `python3 -I tools/wiiu_rb_probe/summarize.py FOLDER` prints the numbers below from the
three files.

**What measured:**
- **The game was found** where the study expected it: code at +0x0A000000, data at +0x00503000 (the MEM2 arena 0x11275000 +
  941 MiB). G lines were written every battle frame: 15,956 in `rb_checksums.log`, two sessions.
- **The display runs at 59.94 Hz.** A main-loop pass takes 16.683 ms on average mid-match (battle frames 600 to 7000, 12,802
  passes): 59.941 Hz. This replaces section 1's "commonly given as about 59.94 Hz (unknown for this console)": **measured**.
  So the Cemu side must follow the console's clock (section 1: at 60.000 Hz against 59.94 one side stalls a frame about every
  17 s).
- **Frame pacing mid-match:** p50 16.68 ms, p99 17.41, p99.9 18.14, max 18.66, min 14.7; nothing over 25 ms, so no missed vsync
  mid-match (the pass is measured at the pad read, so it wobbles about ±2 ms around the vsync's period). The match's start holds
  the load (one pass of 424 / 422 ms at battle frame 0, then a few 33 ms passes: the first frames run at 30 Hz); its end one
  pass of 32 - 34 ms (battle frame 7452 / 7454); after it, the results' load (967 / 994 ms).
- **The G line costs 0.17 - 0.19 ms a pass on the main thread** (0.186 and 0.172 ms average by session, 0.30 ms max). That is
  about 1 % of a frame: a console can afford the desync checksum every frame.
- **Memory:**
  - Aroma's mapped memory (the plugin heap, shared with every Aroma module): **its biggest block was 14 MiB** (14,336 KiB;
    13,568 KiB GPU-visible), with the plugin's own 3 MiB of log rings already taken. The study's "about 49 MiB" is the heaps'
    total from the module's source; what is free in all is measured by v0.2.
  - **The game's MEM2 base heap: 0 KiB free.** The game takes its whole base heap at start (as most games do), so there is no
    spare game memory to borrow: an undo log lives in plugin memory or nowhere.
- **Copy speed (the CPU), every core, 7 runs each, the median:**

  | | 64 KiB (in the cache) | 1 MiB | 4 MiB | the study's estimate |
  |---|---|---|---|---|
  | memcpy | 1170 MB/s | 64 - 73 | 65 - 75 | 400 - 800 MB/s, at most about 1 GB/s |
  | `dcbz` copy (no read of the destination) | 1040 - 1057 | 151 - 160 | 133 - 154 | the same |
  | read only (one word a 32-byte line) | 3276 - 3449 | 195 - 207 | 174 - 202 | - |
  | the G line's hash | 165 - 173 | 78 - 83 | 75 - 83 | - |
  | memcmp | 799 | 94 - 97 | 87 - 99 | - |

  The same from the game's own MEM2 (`.data` / `.bss`) as from plugin memory, and the same on cores 0, 1 and 2. **At 152
  MB/s a 1 MiB save takes 6.5 ms and a 4 MiB one 27 ms**, 5 to 10 times the estimate. Reads at 200 MB/s are latency-bound:
  about 160 ns a 32-byte line, a 750-class core with no hardware prefetch waiting for each line. Plugin memory is cached
  (the 64 KiB runs read at 3.4 GB/s, which a cache-inhibited mapping can't), so that isn't the cause.
- **The DMA engine wasn't run** (`dmae=0`, as planned for run 1).

**What didn't measure, and v0.2's fix:**
- **The main thread's core time was 0 in every pass**, so k (the console's main thread against Cemu's) is still unknown, and
  **no `[threads]` line was written**. Both came from one cause: v0.1 read `OSThread::coreTimeConsumedNs` (wut's +0x600), which
  the console never updated, for any thread; a `[threads]` line needed an earlier non-zero value, so none was printed. v0.2
  reads the system's context counters (`OSContext::coretime[3]` and `starttime`, +0x2E0 / +0x2F8), after a calibration that finds
  which counter moves and in what unit (`[coretime]` lines), and logs every candidate's raw values so run 2 shows which one is
  live even if the choice is wrong.
- **A second, independent measure: the main thread's waits.** In the game's order the main loop's top (0x033FA75C ->
  0x033026E0) waits for the scene render's done event: `0x033026EC bl 0x033026D8` tail-calls `OSWaitEvent(renderer + 0x2618)`,
  with the return address 0x033026F0. That is where the vsync's time goes (the render is paced by the swap; Cemu's phase 1 saw the
  vsync land during this wait). `GX2WaitForVsync` has one call in the whole executable (0x036F5044, NU's frame wait 0x036F5008) and
  `GX2SwapScanBuffers` one (0x036F4E9C): NU's command manager's, which Cemu's probe saw on a swap thread of its own. v0.2 replaces
  `OSWaitEvent`, `OSWaitEventWithTimeout`, `GX2WaitForVsync` and `GX2WaitForFlip` for the game (pass-throughs for every other
  thread), times the main thread's waits by call site, and writes **busy = the pass less its waits** next to the core time, in
  the CSV and the `[frames]` lines, with the core the main thread ran on. The busy time is the room rollback has: what is left
  of 16.683 ms is the time a re-run frame, a save and a restore must fit in.
- **The "first" column** (the cold run) was printed 100 times too large: the format `first %llu%s%llu%s%llu` printed two stray
  zeros after it for every CPU method ("first 5726000" is 57,260 us). The cold runs are 0.86 - 1.2 times the medians at 1 MiB
  and up: no cold-start penalty worth the name. Fixed in v0.2; `summarize.py` corrects v0.1's.
- **"Load times slightly longer":** the likeliest causes, in order:
  1. the copy tests, if a load overlapped them: v0.1 ran them about 20 s in with no check of what the game was doing, on all
     three cores in turn, at 70 - 200 MB/s on a bus the game's loader shares (and their start and end weren't timestamped, so
     run 1 can't show whether they overlapped);
  2. the SD card: v0.1 wrote every 100 ms and flushed every second, loads included, through the same file system service the
     game reads its files with;
  3. the G line hashed on every pass, menus and loading screens included (0.18 ms);
  4. the `VPADRead` replacement itself: one branch and a comparison a call, too small to see.
  v0.2: the copy tests run only while the game sits in a calm menu and pause during loads and battles (`[bench] starts` / `done`
  give the times); the SD card is written only after a second of normal passes, in 64 KiB writes, the big files flushed every 10 s
  (a ring half full is written anyway); outside a battle only the fighters are counted; every pass over 50 ms is logged with
  its time (`[stall]`), so run 2's loads can be compared with run 1's (424 / 422 ms at a match's start, 967 / 994 ms after it).

**What it means for saving state.** At the measured CPU speed (152 MB/s, the `dcbz` copy) a save of the undo-log estimate
(0.66 to 4.2 MiB a frame, section 2.1) costs **4.3 to 29 ms a frame**, and a restore as much again. Section 2.2's table had
1 to 5 ms. With that, **no rollback of any depth fits a frame, even at the optimistic k** (k = 2, 1 MiB a frame: live 3.3 + save
6.5 + restore 6.5 + one re-run with its save 3.2 + 6.5 = 26 ms). Unless run 2's faster methods change the picture, a save has to
be one of these:
- **much smaller than the undo-log estimate**: at 152 MB/s a depth-1 rollback fits the optimistic column only if a frame's save
  is about 0.5 MiB or less (3.3 + 3.2 + 3 x save <= 16.68), and depth 2 only at about 0.2 MiB. The page-granular undo log (168 to
  1074 changed 4 KiB pages a frame) is far above that. A game-aware save of the gameplay state only (fighters at 0x76B0 bytes
  each, items, weapons, the fighter manager, the RNG: a few hundred KiB, unmeasured) is the size that fits, which section 2.1
  advised against for its completeness risk; it would have to be reconsidered;
- **or done by DMA alongside the game**: the locked cache's DMA or the DMA engine copying while the main thread waits for the
  render (that wait is most of a frame if the busy time is small) or while it steps, so the main thread pays only the cache
  flush. Whether either runs faster than 152 MB/s, and what the flush costs, is run 2.
- Software prefetch (`dcbt` ahead of the copy) may lift the CPU copy itself, since the reads are latency-bound; run 2 measures
  2 / 4 / 8 / 16 lines ahead.
The P0 gate "a 4 MiB copy under 4 ms" (1 GB/s) **fails by about 7 times on the CPU methods measured so far**; it stays open for
run 2's.

**Run 2 answered these** ("Run 2 results"): k is 2.03 - 2.76 on the average; prefetching makes the CPU copies slower; the DMA
engine's copies were all wrong (plugin v0.3 reruns them on other memory); the locked cache's DMA couldn't be measured (the
game holds it in the menus).

## Run 2 results (2026-12-19)

The user ran run 2 (plugin v0.2) on their console: the vanilla game, about two minutes in the main menu (the copy tests), then
two 1v1 matches against a level 9 CPU. Every number below is **measured** on that console unless it says otherwise;
`python3 -I tools/wiiu_rb_probe/summarize.py FOLDER` prints them from the three files. Mid-match means battle frames 600 to
7000 (12,802 passes in the two matches).

**Frame pacing and loads:**
- **59.941 Hz**: a pass takes 16.683 ms on average, p50 16.674, p99 17.448, p99.9 18.13, max 19.0; none over 25 ms (no missed
  vsync mid-match), 104 over 17.5 ms. The same as run 1.
- The loads are run 1's: a match's start 423.7 / 421.8 ms (run 1: 424 / 422), its end 34.2 / 33.8 ms, the results' load
  973 / 994 ms (967 / 994). The copy tests ran from 30.6 s to 64.3 s, 17 s of it paused while the game loaded.

**The main thread (core 1 in every pass):**
- **It waits 12.65 ms a pass** (p50 12.76, p99 13.42, max 13.73), all of it in one wait: `OSWaitEvent` on the scene render's
  done event, called from 0x033026EC (the return address 0x033026F0). It calls no other wait in a battle.
- **It is busy 4.03 ms a pass** (the pass less its waits; p50 3.90, p99 5.92, p99.9 7.13, max 8.66). Less this plugin's G line
  (0.172 ms on average, max 0.274), **the game's own work is 3.86 ms** (p99 5.72, max 8.44).
- Its core time (the system's context counters, `OSContext::coretime[]` + the time since its last switch-in, in timebase
  ticks: the calibration picked them and they moved) is **3.69 ms** a pass (p99 5.46, max 8.03): a little less than the busy
  time, as it should be (what preempts it on its core counts as busy).
- **k** (the game's own 3.86 ms against Cemu's main thread, 1.4 - 1.9 ms a frame in phase 0): **2.03 - 2.76 on the average,
  3.0 - 4.1 at p99.** The study's guess was 2.5 - 5 (central 3.5): the console is at the fast end on the average.
- NU's command manager (core 0) waits 13.1 ms a frame in `GX2WaitForVsync`: the render side too is paced by the vsync, not by
  its own work. The game is vsync-bound: it finishes a frame's CPU work in about a quarter of the frame and waits.

**The cores (27 `[threads]` tables, battles):**
- **Every core is busy about 4 ms of the 16.68**: by the core each thread last ran on, core 0 3.2 - 4.2 ms a tick, core 1
  3.9 - 4.6, core 2 4.1 - 4.4 (one table each during a load: 10.0 / 5.3). **About 75 % of each core is idle.**
- The threads (the median of the tables, ms a tick): the main thread 3.70 (core 1), `nus::DeviceUpdateThread` 3.24 (core 2),
  `NU::CommandManager` 1.77 and `core0_scene_render` 1.44 (core 0), the sound (`{SYS AX IST}`, core 2) 0.87; every other
  thread 0.33 or less.

**Copies (the CPU), 7 runs each, the median, 1 - 4 MiB, over cores 0 / 1 / 2:**

| | plugin -> plugin | the game's MEM2 -> plugin (a save) | run 1 |
|---|---|---|---|
| memcpy | 65 - 72 MB/s | 66 - 71 | 64 - 75 |
| `dcbz` copy | 118 - 126 | **133 - 154** | 133 - 160 |
| `dcbz` copy with `dcbt` 2 / 4 / 8 / 16 lines ahead | 82 - 94 | 86 - 96 | - |
| read only (a word a line) | 180 - 193 | 186 - 191 | 174 - 207 |
| read with `dcbt` ahead | 103 - 116 | 107 - 113 | - |
| write only (`dcbz` + stores) | 750 (4 MiB) - 1054 (1 MiB) | - | - |
| the G line's hash | 74 - 84 | - | 75 - 83 |
| memcmp | 88 - 100 | - | 87 - 99 |

- **Software prefetch makes it worse**: `dcbt` ahead slows a copy from about 150 to about 90 MB/s and a read from 190 to 110,
  whatever the distance. The best CPU copy is still the plain `dcbz` copy: **about 150 MB/s, 6.5 - 7.4 ms a MiB**.
- Writing is cheap (750 - 1054 MB/s with `dcbz`); the reads are the cost (one 32-byte line at a time, about 160 ns each).
- The cache work a DMA would need, as measured around the DMA runs: the source's and the destination's `DCFlushRange`
  together 0.32 - 0.58 ms a MiB copied, the destination's `DCInvalidateRange` 0.17 - 0.38 ms a MiB. These ran on lines the
  run before had already flushed (none dirty), so a frame's dirty state would cost more (unknown).

**The DMA engine: every copy wrong.**
- Run 2 copied with `DMAECopyMem` in 64 KiB requests, then `DMAEWaitDone(last)`, between two of the plugin's heap buffers
  (virtual 0x81094000 / 0x816C1000, **physical 0x2F954000 / 0x31001000**: the system's translation and Aroma's agreed, every
  page contiguous) and from the game's `.data` (physical 0x507F9C00) into them. **Every check was wrong**: all 16,384 of
  16,384 words differed at 64 KiB (log line 60, "check WRONG: 16384 of 16384 words differ"), all of them at 1 and 4 MiB, and
  the copies from the game's data differed in 1,048,575 of 1,048,576 words (the CPU's copies of the same data differ in at
  most 288 words, which the game wrote meanwhile).
- The times (about 21 µs a 64 KiB request: 32 µs for 64 KiB, 338 µs for 1 MiB, 1354 µs for 4 MiB, "about 3 GB/s") are **no
  speed**: they can't tell an engine that copied at 3 GB/s from one that paid a cost per request and wrote nothing.
- Run 2 logged neither `DMAEWaitDone`'s result (the game itself submits again while it returns 0, 0x0340081C) nor what the
  destination held (the poison, zeros, a byte-swapped copy).
- **The likeliest cause** (not confirmed): the GPU's DMA engine can't reach those buffers. Aroma's MemoryMappingModule says
  so in its source (`source/memory_mapping.h`, its GPU-visible heap's table): "The GPU doesn't have access to the 0x28000000 -
  0x32000000 area, so we need memory from somewhere else", and it takes its GPU-visible heap (`MEMAllocFromMappedMemoryForGX2Ex`,
  13.25 MiB free) from the loader's shared heap at physical 0x1A020000. Run 2's buffers were inside that area. The game uses
  the engine on its own memory (0x034007A0: whole copies of 64 KiB and up in one `DMAECopyMem`, in the app's range,
  physical 0x50000000 + 982,656 KiB). The GPU-visible buffers were never tried: v0.2 used them only if the plugin's heap
  failed its page check, which it passed.
- **v0.3** (`tools/wiiu_rb_probe/`, the short rerun `bench=dma`) tests the engine on every buffer a plugin may use without
  taking it from the game, each with its physical address (the plugin heap, the GPU-visible heap, 64 KiB of coreinit's
  system heap in the app's own range, the plugin's `.bss`; the game's data as a source only): a `DMAEFillMem` and a
  `DMAEFillMemPhys` first, then copies, in 64 KiB requests and in one; `DMAEWaitDone`'s result, the timestamps, the time to
  submit apart from the wait, what the destination holds; and a restore into a buffer standing in for the game's memory.
  Until it runs, **the DMA engine's real speed, and whether it reaches any buffer a save could use, are unknown.**

**The locked cache's DMA: not measured.** Every LC test was skipped: in the menus the game holds 14 KiB of each core's 16 KiB
the whole time ("2048 of 16384 bytes unallocated, DMA on"), and the plugin takes the locked cache only when nobody holds any
of it, which never happened. As designed; the game's locked cache stays the game's.

**Memory:** Aroma's mapped memory has **45 MiB free in all** (46,080 KiB in blocks of 256 KiB or more: 14,336 + 13,568 +
7,168 + 6,272 + 4,736; the 13,568 is its GPU-visible heap), with the plugin's log rings taken. The biggest block is 14 MiB, the
GPU-visible one 13.25 MiB, as in run 1. The game's MEM2 base heap: 0 KiB free.

**Other:** 16,107 G lines and 16,647 V lines (two sessions); the SD card took 5,434 writes, 6,776 KiB, 1.24 s in all (the
longest 117.5 ms, held back during loads), no line dropped; the longest main-loop pass outside a battle 1,224 ms (a load).

**What it means** (sections 2.2 and 2.4 have the arithmetic):
- **The main thread has the time; the copies don't.** It is idle 12.65 ms of each 16.68 ms frame, waiting for the vsync, and
  every core is about 75 % idle. If saving and restoring cost nothing, that idle time would hold about **3 re-run frames on
  the average and 1 at p99** (a re-run frame costing what a live frame's own work costs, 3.86 / 5.72 ms; estimate, an upper
  bound: the render's own work after the step, about 3.2 ms on core 0, may have to fit in the same frame, which leaves 2 and 1).
- **A CPU-copied save takes it all.** At about 150 MB/s a 1 MiB save costs 6.8 ms, and a restore as much: with 1 MiB a
  frame, **no rollback fits** (0 re-run frames, average and p99). A save of about 0.25 MiB a frame (a game-aware save; the
  size is an estimate) leaves **1 re-run frame on the average, 0 - 1 at p99**.
- **A DMA save could give back most of it, if the engine works.** If v0.3 finds a buffer the engine writes correctly and the
  engine really copies near 3 GB/s (unconfirmed), a 1 MiB save costs the main thread only its cache work, and the save can
  run during the 12.65 ms wait: **1 - 2 re-run frames on the average, 0 - 1 at p99** (conditional on v0.3; the flush of a
  dirty frame's state is unmeasured). At 4 MiB a frame, 0 - 1.
- **Still unknown:** the DMA engine's real speed and reach (v0.3); how big a frame's save is on the console (the page-granular
  undo log's 0.66 - 4.2 MiB is Cemu's; a game-aware save's size is unmeasured) and what finding the changed pages costs (P2);
  whether two cores copying at once each keep 150 MB/s (not measured: the tests ran one core at a time).

## Run 3 results: the DMA rerun (plugin v0.3, 2026-12-19)

The user ran v0.3 in the main menu. Its `rb_probe.ini` wasn't read (the log's first line says `bench 1`), so the whole bench
ran, CPU copies included, instead of the DMA tests alone: harmless, and the CPU numbers repeat run 2's (the `dcbz` copy 134 -
158 MB/s). v0.4 logs whether the ini was read and takes spaces around `=` and a byte order mark. Every number below is from
the run's `rb_probe.log` (read as data; `python3 -I tools/wiiu_rb_probe/summarize.py FOLDER` prints the totals).

**From a plugin, the DMA engine has so far written nothing we can read. CPU saves run at about 150 MB/s.**

**What the run shows:**
- **Every DMA left the poison in every word of its destination**: 75 tests of 7 runs (525 runs), fills (`DMAEFillMem`, and
  `DMAEFillMemPhys` with the plugin's own physical address) and copies, on cores 2, 0 and 1. Into Aroma's GPU-visible heap
  (physical 0x1A12C000 / 0x1A52D000, the memory Aroma gives the GPU), the plugin heap (0x2F951000 / 0x31001000) and the
  plugin's `.bss` (0x2F3F38E0); from those and from the game's `.data` (0x507F9C00). Run 2's "every word differs" was this
  too: the destination was never written.
- **The system heap wasn't tried**: v0.3 asked for 64 KiB only if 512 KiB were free, and less than 512 KiB were.
- **The engine did the jobs, as far as dmae.rpl can tell.** `DMAEWaitDone` returned TRUE 525 times of 525. Each request's
  timestamp was one above the last (0xF8 to 0x1858, 5,985 requests) and `DMAEGetRetiredTimeStamp` had caught up after each
  wait; from one suite to the next the counter didn't move, so nothing else used the engine during the 4.5 s of tests. 247
  jobs (0xF7) had been submitted before them, since the game started.
- **The time grew with the size, as a real transfer's would**: the wait for one request was 28 - 40 µs at 64 KiB, 0.32 - 0.37
  ms at 1 MiB and 1.31 - 1.57 ms at 4 MiB: about 336 µs a MiB (3.1 GB/s), the same for a fill (which reads nothing) as for a
  copy, and the same whatever the destination. 64 requests of 64 KiB took about as long as one of 4 MiB.
- **The game kept running normally** through and after the tests (the bench ended at 63.8 s, the log closed cleanly when the
  game quit), so none of the jobs' writes, whatever became of them, landed in the game's memory.

**The reading** (the evidence; not yet confirmed):
- **Not the CPU's cache.** The plugin writes the poison, flushes the destination (`DCFlushRange`: written back and dropped
  from the cache), runs the DMA, then invalidates the destination before reading it, so the read can only come from memory.
  The game's own routine does less (it flushes both ranges before and doesn't invalidate after) and reads its results with
  the CPU. v0.4 re-reads every wrong result 2 ms later after a second invalidate, and on another core, anyway.
- **Not dmae.rpl's translation**: `DMAEFillMemPhys`, given the physical address by the plugin, failed the same way.
- **Not GPU addresses that differ from the CPU's**: GX2 gives the GPU the CPU's physical addresses (Cemu's GX2, which follows
  the console's library, calls `memory_virtualToPhysical` for surfaces and command buffers), and the GPU-visible heap failed too.
- **Not a per-core or per-thread setting**: cores 0, 1 and 2 the same. (Something set up per process can't be excluded: the
  plugin uses the game's own copy of dmae.rpl, which the game has used.)
- **Not a broken engine**: the game uses it and works.
- **The likeliest: the engine writes only inside the app's own physical memory** (`OSGetDataPhysAddrRange`: 0x50000000 +
  959 MiB), where every one of the game's destinations is and none of the plugin's buffers. Its time says it moves the data;
  the writes outside are dropped or go nowhere we can see.

**Where the game itself DMAs** (vanilla v288's `cross_f.rpx`, read as data): its copy routine 0x034007A0 (below 64 KiB
`OSBlockMove`; else `DCFlushRange` of the source and the destination, one `DMAECopyMem(dst, src, size / 4, 0)`, `DMAEWaitDone`,
again while that returns 0, no invalidate after) has three callers, all in 0x032D35F8: a function of the game's movable-block
heap that moves a block to a new place (by DMA when the heap's flag +0x86 is set, else `memcpy`), called from the heap's
compaction loop (0x032D47B8), which then points the block's handle at the new copy. So the game DMAs inside its own MEM2 heap
(not GX2 buffers), and it reads the results with the CPU. It imports only `DMAECopyMem` and `DMAEWaitDone` from dmae.rpl.

**The next test (plugin v0.4).** The only memory inside the app's range a plugin can have without taking the game's is
coreinit's system heap (`OSAllocFromSystem`: the game never calls it; coreinit and the system libraries do). The game takes
everything else at boot: all of its MEM2 default heap (0x03374EC0 - 0x03374F00, after the `OSReport` "Replace coreinit.rpl's
default heap with a minimal heap ..."), all of MEM1's frame heap (0x0337491C - 0x0337493C), and all of the foreground bucket's
free area (`MEMGetBaseHeapHandle(8)`, `MEM_BASE_HEAP_FG`, and `MEMAllocFromFrmHeapEx` of all of it, 0x033749A8 - 0x033749CC); the
rest of the bucket is the system's (the HOME Menu's saved screens and the copy area, Cemu's `coreinit_FG.cpp`). It calls
`OSGetForegroundBucket` only with null pointers (0x03374EB0) and doesn't use ProcUI's bucket or MEM1 storage. So v0.4:
- after a calm menu, it probes the system heap's biggest free block (256 KiB down to 8 KiB, each probe given back at once)
  and takes 16 KiB if the block is 64 KiB or more, 4 KiB if 16 KiB or more, else nothing: three quarters always stay free;
- into the block's second half: a fill, a fill by physical address, and copies from its first half, from the game's `.data`
  (read only), the GPU-visible heap, the plugin heap and `.bss`; then the block goes back (a few ms; the time held is logged);
- every wrong result re-read (2 ms later after a second invalidate, and on another core); the app's memory's physical places
  logged (read only); `[dmae] the answer, core N`: does the engine write the app's own range, and outside it.
- **Risks.** The plugin holds 16 KiB or less of the system heap for a few ms while at least 48 KiB stay free in its biggest
  block: a system library's allocation in that window fails only if it needs more than is left (unlikely). If the engine's
  writes went somewhere other than the block, run 3's ~6,000 jobs of up to 4 MiB did the game no harm, and v0.4 adds about
  120 runs of 8 KiB or less (over the three cores). A crash would come in the menu, while nothing is being saved (the plugin writes only its own log; the
  game saves only when the player changes settings or finishes a match). The game's memory is only read.

**What v0.4's answer means:**
- **The block is written:** the engine works only inside the app's range. A DMA save then needs memory there, and the
  system heap's few KiB are far too small: it would mean taking memory from the game at boot (shrinking the default-heap
  claim above). The game takes all of it, so first it has to be shown that it can spare some (how much of its arena it ever
  uses, measured read-only through whole matches); a crash at boot or later is then a possible outcome of trying.
- **It isn't:** the DMA engine is unusable from a plugin, and the CPU saves below are what there is.

**What fits at delay 2 with CPU-only saves** (about 150 MB/s: 6.8 ms a MiB copied; a rollback of depth N costs N x (restore
+ re-run + save), the re-run taken as the live frame's own work, 3.86 ms on the average and 5.72 at p99; the room is the main
thread's 12.65 ms wait, 10.76 at p99, or 9.45 / 7.56 if the render's 3.2 ms must follow in the same frame; the live frame's
own save moved to another core during the wait; estimates from measured figures). The biggest save a frame can have:

| depth | average | average, the render after | p99 | p99, the render after |
|---|---|---|---|---|
| 1 | **0.65 MiB** | 0.41 | **0.37** | 0.14 |
| 2 | **0.18 MiB** | 0.06 | none | none |
| 3 | 0.03 MiB | none | none | none |

With the live save on the main thread too: 0.43 / 0.15 MiB for depths 1 / 2 on the average (0.27 / 0.05 with the render
after), 0.25 / none at p99. So:
- **On LAN and same-city links** (worst depth 1 - 2): a save of about 0.18 MiB a frame or less holds depth 2 on the average
  frames, and depth 1 at p99 up to about 0.37 MiB; a depth-2 rollback on a p99 frame hitches whatever the save (two re-runs
  at 5.72 ms already exceed the 10.76 ms). If the render's work has to follow, the sizes are a third of that.
- **Beyond that** (100 ms links: 2.6 on the average, 5 at worst): out of reach with CPU saves, as before; only the skew
  (section 2.5) could bring the console's own depth down to 1 - 2.
- **The size needed is far below what Cemu's page-granular undo log saves** (0.66 - 4.2 MiB a frame, 0202): a page-granular
  CPU save doesn't fit even depth 1 at p99. It takes a game-aware save of a few hundred KiB at most, whose real size on the
  console is unmeasured (P0-Cemu can measure the state it would have to cover).

## 1. What a console has in place of our Cemu patches

On a console, Aroma (the homebrew environment the user's Sm4shCloneTool plugin already runs on) loads WUPS plugins into the game's
process. A plugin's code runs on the Espresso CPU, in the game's own address space. So the Cemu "host side" (C++ in the emulator)
becomes plugin code running next to the game. Its state is outside the game's memory, as on Cemu, and costs console CPU time,
unlike on Cemu.

Where things are: the console's loader puts the game's code at 0x0C000000, 0x0A000000 above its link address. The data moves by
0x00503000 (`docs/manifold-notes.md`; Sm4shCloneTool measures both, `docs/sm4shclonetool.md`). Cemu loads at the link addresses.
Every hook address in our Cemu patches therefore moves on a console. The plugin finds the deltas from the code itself (section 8).

| Cemu responsibility (Smash4Probe / our patches) | On a console | Cost / risk |
|---|---|---|
| Replace a system library call for the game (coreinit, VPAD HLE hooks) | WUPS function replacement (`DECL_FUNCTION`, `WUPS_MUST_REPLACE_FOR_PROCESS`, the game process only). rb_probe does it for `VPADRead`. | One extra branch a call. Proven (rb_probe built; Sm4shCloneTool's plugin uses the same API). |
| Hook game code at an address (GamePatch, the recompiler's hooks) | Aroma's FunctionPatcher (a jump stub, the original kept callable) or a branch written with `KernelCopyData` (the clonetool's way) | Cheap. The address moves by 0x0A000000. The hooked words must be checked first, as on Cemu. |
| Read and write game memory | Direct: same address space. Data addresses move by 0x00503000. | Free. rb_probe reads only inside the data image and the MEM2 arena, after `OSIsAddressValid`. |
| A hook once a frame | The game's pad read (rb_probe's tick, section 8), or a FunctionPatcher hook on the scene step | Proven on a console (rb_probe run 1: a tick every main-loop pass, two whole matches). |
| Clock (`OSGetSystemTime` and the rest) | coreinit's own calls; `OSGetSystemTime` for timing | Free. |
| Log files | SD card through wut's devoptab (`fs:/vol/external01/...`) | rb_probe writes from a thread of its own on core 2, so the game never waits for the SD card. |
| Host threads (the net thread, the log writer) | `OSCreateThread` with a core affinity and priority | Real CPU time on a real core: it competes with the game's own threads. rb_probe's `[threads]` lines show which core has room (from v0.2; v0.1's core-time counter never moved). |
| Sockets / UDP | nsysnet's BSD sockets (`socket`, `sendto`, `recvfrom`) | Works without an NNID (homebrew FTP servers use it). The Wii U system itself may contact Nintendo's hosts when it joins a network; that is the system, not our code (unknown what it does when those hosts are blocked). |
| Snapshot: find the changed pages (Windows' `GetWriteWatch`, 0.45 - 0.76 ms a save; `cemu/README.md` 0202) | **None ready.** Research: the page table's changed bits through libkernel (`KernelReadPTE` / `KernelWritePTE`), or write-protected pages with a DSI handler (`OSSetExceptionCallbackEx`) copying each page before its first write | Unknown cost. Kernel-level work on three cores: a cleared page-table bit needs a TLB invalidate on every core. Section 2.1. |
| Snapshot: the mirror (270 MiB of PC memory; 778 MiB with Extended Memory, 0151) | **No room.** A ring of the changed pages' old contents (an undo log), plus at most a mirror of the pages a battle ever writes (size unknown, P0-Cemu) | Section 2.1. |
| Single-core mode (guest threads take turns) | **None.** The console's three cores run truly in parallel. | The save, restore and re-runs must happen where the other cores don't touch the saved state: at the loop top, with 0229's order (section 4), and with Cemu's exclusion lists. Suspending threads (`OSSuspendThread`) can stop one holding a lock the main thread needs: avoid. |
| GPU: drain (RbGpuDrain), readback, knowing which memory the GPU wrote | `GX2DrawDone` / `GX2Flush` for the drain. Nothing tells a plugin what the GPU wrote. | The regions learned on Cemu (what the GPU writes, what the snapshot leaves out) have to be carried over as game-relative addresses: the same game code makes the same buffers. Heap addresses may differ between the two (unknown; rb_probe logs the console's MEM2 arena). |
| Sound (Cemu drops or holds re-run sound) | Hook the game's sound-request entries and drop them on re-run passes | The audio hardware runs in real time; there is no AX frame to hold. A guest-side drop. |
| Rumble | Replace `VPADControlMotor` (and the KPAD / HPAD ones) and drop it on re-runs | Cheap. |
| 0182's NU scene net (scene instances a restore leaves behind) and 0142's teardown quarantine | Port the host code to plugin C: both only read and write guest memory, and hook game functions | Their cost moves onto the console's CPU (unknown). |
| Pacing (0233: a 60.000 Hz timer or a phase lock to a 60 / 120 Hz display; 0186 balances the frame advantage by stretching frames 0.25 ms) | The console's vsync, which can't be changed. **59.94 Hz measured** (run 1: 16.683 ms a pass mid-match). | **The Cemu side must follow the console's clock.** At 60.000 against 59.94 Hz, without it, one side stalls a frame about every 17 s (from the measured rate). 0186's frame-advantage balance can do this from the Cemu side only. |
| Desync detection (0105's G checksum) | `tools/wiiu_rb_probe/src/ghash.c`: the same hash, made independent of byte order | Tested equal to 0105's code (section 8). **0.17 - 0.19 ms a frame on the console's main thread** (run 1, measured). |
| The hello (both sides agree on the build and the patch set) | A shared hello; the console sends the fields it has | The console has no graphic packs; its game files come from SD loading. Hashing thousands of files on a console is slow (estimate): a file list's hash, made once, may have to do. |
| The pad remap and the stand-in pad | The console player's own pads (VPAD; KPAD and HPAD for a Pro Controller and the GameCube adapter) | Cheap. |
| The friend kit UI (bats, environment variables) | An ini file on the SD card (as rb_probe), or WUPS's config menu | A room code typed on a console needs an on-screen entry. |

### What only Cemu has, and what replaces it

- **GPU readback and write attribution:** nothing on a console. The lists Cemu learned are carried over by address.
- **Single-core mode:** nothing. The loop-top order (0229) and the exclusion lists have to make the cores' work safe instead.
- **Host threads that cost the game nothing:** nothing. On a console every helper thread costs a core's time. But every core
  has room: run 2 measured about 4 ms busy of 16.68 on each (core 2: `nus::DeviceUpdateThread` 3.24 ms and the sound 0.87).
- **The mirror in PC memory:** nothing that size. An undo log in plugin memory instead (section 2.1).
- **0182's NU scene net and the other host-side repairs:** plugin code, on the console's CPU.
- **Write watch:** nothing ready (section 2.1).
- **iroh (0162):** not on a console (section 3.5).

## 2. Budget: memory and time

### 2.1 Memory

| item | size | source |
|---|---|---|
| Plugin memory (Aroma's memory mapping module), its heaps | about 49 MiB in all (heaps of 23296 + 14464 + 7296 + 4864 KiB), shared by every Aroma module and plugin | wiiu-env MemoryMappingModule source |
| Plugin memory free: the biggest block | **14 MiB** (14,336 KiB) with the plugin's 3 MiB of log rings taken, the user's Aroma set-up | **measured** (run 1) |
| Plugin memory free in all | **45 MiB** (46,080 KiB in blocks of 256 KiB or more: 14,336 + 13,568 + 7,168 + 6,272 + 4,736; the 13,568 is the GPU-visible heap) | **measured** (run 2) |
| GPU-visible plugin memory, the biggest block | **13.25 MiB** (13,568 KiB); the source gives about 14.7 MB | **measured** (runs 1, 2) |
| Plugin memory the DMA engine can reach | **none found**: the plugin heaps (physical 0x28000000 - 0x32000000), Aroma's GPU-visible heap (0x1A020000, 13.25 MiB) and the plugin's `.bss`: every DMA into them wrote nothing (runs 2, 3). Coreinit's system heap (in the app's own range, a few KiB free) is v0.4's test | runs 2 and 3; v0.4 tests the app's range |
| The game's own free MEM2 (its MEM2 base heap) | **0 KiB** (vanilla): the game takes its whole base heap at start | **measured** (run 1) |
| The game's MEM2 arena | 0x11275000 + 941 MiB | **measured** (run 1) |
| A console game's memory | 1 GiB | Wii U hardware (copetti.org) |
| Cemu's snapshot regions | data 10 MiB, root 137.8, fm 2, nu 14, cave, eft 60, anim 46: about 270 MiB without the Extended Memory pack, 778 MiB with it | `cemu/README.md` 0151 |
| Pages changed a frame | 168 (F6's PCs) to about 1074 (F4's host): 0.66 to 4.2 MiB | `cemu/README.md` 0202 |
| Pages a battle ever changes (their union) | unknown | P0-Cemu |

What follows:
- **A full mirror is out.** 270 MiB doesn't fit in 49 MiB, nor in the game's own spare memory (none: measured).
- **An undo log fits only at its low end.** Keep, for each of the last 8 frames, the old contents of the pages it
  changed: 0.66 to 4.2 MiB a frame, so 5 to 34 MiB for 8 frames (estimate). Plugin memory has 45 MiB free in all, its biggest
  block 14 MiB (measured), shared with every Aroma module: 8 frames fit up to about 1.7 MiB a frame in one block, about 4 MiB a
  frame across all of them. A ring the DMA engine fills would have to be in memory it reaches: run 3 found none a plugin has
  (if it is only the game's own range, the memory would have to come from the game; "Run 3 results"). And at the CPU's copy
  speed the size a frame can afford is far below that anyway (section 2.4: 0.18 MiB for depth 2). Restoring frame t means copying back, newest first,
  the old pages of every frame after t. No mirror is needed if the old contents are caught **before** each page's first write in a
  frame, which is what copy-on-write does.
- **Two ways to find the changed pages** (both research, neither tried):
  - **Copy-on-write through the page table.** At each save, write-protect the snapshot's pages. The first write to a page faults
    (a DSI exception); the handler copies the page into the undo log and unprotects it. Pros: no mirror; only changed pages are
    touched. Cons: one fault a changed page (168 to 1074 a frame), at a cost that is unknown on the Espresso (estimate: 2 to 10 µs
    each, so 0.3 to 10 ms a frame); a handler that every core's threads can hit; protecting about 69,000 pages (270 MiB) a frame
    is itself expensive unless only the pages written last time are protected again.
  - **The page table's changed bits.** Read and clear the PowerPC hashed page table's C bit for the snapshot's pages through
    libkernel (`KernelReadPTE` / `KernelWritePTE`) or a custom syscall. Cons: it needs a mirror of every page that might change, to
    have the old contents; a mirror of the battle's union of changed pages might fit, if that union is small (unknown; P0-Cemu).
    Every cleared bit needs its TLB entry invalidated on all three cores.
- **A game-aware save** (copy only the fighters, items and other known objects) avoids page tracking, but would need every piece
  of state found and kept in step. Cemu's region list took dozens of patches to make complete; this was not recommended. **After
  runs 1 to 3 it may be the only route**: at about 150 MB/s a save of about 0.65 MiB a frame or less leaves one re-run frame and
  0.18 MiB two (the average frame; "Run 3 results"), unless the DMA engine works on memory a plugin can have (v0.4).

### 2.2 Time per frame

The console's live frame has to fit 16.67 ms (60 fps). The game already does that. What matters is how much of the game's main
thread's frame is left over for rollback.

Measured on Cemu (a PC host's time for guest code):

| | ms | source |
|---|---|---|
| The logic (main) thread, a frame | 1.4 - 1.9 | phase 0 (`docs/rollback-netplay.md`) |
| All guest threads, a step | 2.89 | phase 0 |
| A re-run frame (step 0.75, kick / display lists 0.86, save 0.32), before 0228's skips | about 1.9 | run 88 (`docs/rollback-phase3.md`) |
| A restore | about 1.5 | run 88 |
| Write watch, a save | 0.45 - 0.76 | 0202 |

**The console's speed against Cemu's host (k), measured (run 2).** The guess was 2.5 to 5 (the Espresso is a 1.24 GHz three-core
chip with a 2 MiB L2 on core 1 and 512 KiB on the other two, copetti.org). **Measured: the game's own work on the main thread
is 3.86 ms a frame mid-match (p99 5.72), so k = 2.03 - 2.76 on the average and 3.0 - 4.1 at p99** against Cemu's 1.4 - 1.9 ms.
Two independent measures agree: the pass less its waits (4.03 ms with the G line) and the system's core-time counters (3.69
ms). The rest of the frame, 12.65 ms, the main thread waits for the scene render's done event, paced by the vsync.

**Copy speed, measured (runs 1 and 2).** The estimate was at most about 1 GB/s for a CPU copy, realistically 0.4 - 0.8 GB/s.
**Measured: about 150 MB/s for the best CPU copy of 1 - 4 MiB** (a `dcbz` copy, 118 - 160 MB/s over the two runs, 133 - 154
from the game's MEM2; memcpy 65 - 75; a read alone 175 - 207; in the cache 1.17 GB/s), on every core: **6.5 - 7.4 ms a MiB**.
Software prefetch (`dcbt` 2 - 16 lines ahead) makes copies and reads slower (82 - 96 / 103 - 116 MB/s). The DMA engine's run 2
and run 3 (v0.3) copies and fills wrote nothing, so its speed is unknown (v0.4 tests the app's own range); the locked cache's
DMA wasn't measured (the game holds it in the menus).

Console figures built from those (average and p99 of the measured frames; each row says what is measured and what is an
estimate; a save of 1 MiB of pages a frame, as before):

| | average | p99 | status |
|---|---|---|---|
| The frame (the display's period) | 16.683 | 16.683 (a pass's p99: 17.45) | **measured** (59.94 Hz) |
| The live main thread, a frame (busy: the pass less its waits, the G line included) | 4.03 | 5.92 | **measured** (run 2; was k x 1.65: 3.3 / 5.8 / 8.3) |
| The main thread's wait for the vsync (the render's done event) | 12.65 | 13.42 (of the wait) | **measured** |
| A re-run frame's step and display lists (taken as the live frame's own work, 3.86 / 5.72) | 3.9 | 5.7 | estimate from a measured figure (0228's skips may cut it; was k x 1.6) |
| A save, 1 MiB of pages, CPU copy | 6.8 | 6.8 | **measured** copy (about 150 MB/s); the tracking's cost not included (P2) |
| A save, 4 MiB of pages, CPU copy | 27 - 30 | | **measured** copy |
| A restore (the same pages copied back; 1 MiB, CPU) | 6.8 | 6.8 | **measured** copy |
| A save / a restore of 1 MiB by the DMA engine, on the main thread | 0.3 - 0.6 / 0.8 - 1.3 | | **unknown**: the cache work measured (on clean lines), the engine's ~3 GB/s from runs 2 and 3's jobs, which wrote nothing; conditional on v0.4 and on memory in the app's range |
| **A re-run frame with its save (1 MiB, CPU)** | **10.7** | **12.5** | estimate + measured copy (before: 9.7 / 12.1 / 14.5) |
| Room left in the frame for restore + re-runs (16.68 - live - live save, 1 MiB, CPU) | 5.9 | 4.0 | |
| **Re-run frames that fit a frame (CPU, 1 MiB)** | **0** | **0** | the restore alone (6.8) takes the room |

With CPU copies nothing fits at 1 MiB a frame, as after run 1, and k doesn't change that: **the copies are the cost, not the
simulation.** The main thread's 12.65 ms wait is the room; section 2.4 works out what fits in it for each save method.

### 2.3 Delay 2: how deep the console must roll back

A rollback's depth is how many frames have to be re-run when a late input arrives. At delay D, with a one-way trip of L frames, a
remote input arrives about L - D frames after its frame was played on a guess. Late inputs (jitter: a packet that takes longer than
usual) add more. Cemu's fit to runs 87 / 88 (0145, `cemu/README.md`): **average depth = 0.705 x (one-way frames - D) + 1.80**, fitted
on round trips of 100 and 200 ms.

At D = 2 (one frame = 16.67 ms):

| round trip | one way (frames) | average depth | worst depth | source |
|---|---|---|---|---|
| 30 ms or less (LAN, same city) | 0.9 or less | under 1: rollbacks only from late inputs | 1 - 2 | estimate |
| 60 ms | 1.8 | about 1.7 or less (the fit, used below its range) | 3 | estimate |
| 100 ms | 3.0 | 2.5 by the fit; **2.59 measured** | **5 measured** | run 88 N12C |
| 146.7 ms (the highest round trip at which Cemu's auto delay picks 2) | 4.4 | 3.5 by the fit | about 6 | estimate (the fit; run 88's worst was 1.3 - 2.4 above the average) |
| 200 ms (Cemu's auto delay picks 4 here) | 6.0 | 4.6 by the fit; 4.68 / 4.64 measured | 6 / 8 measured | run 88 N12A / N12B |

The worst depth is what matters for jitter: one frame that misses the vsync is shown twice, and the user sees a hitch. Even on Cemu,
run 88's 4- to 6-frame batches took 16 ms or more (N12B: 21 of 64 batches) with both Cemus on one PC.

### 2.4 Can a console afford it at 60 fps?

**Runs 1 and 2 change this section's numbers**: the main thread's time is measured (section 2.2), and so is the CPU's copy
speed. A frame with a rollback of depth N costs, on the main thread: the live frame (L), its save (S), and for each of the N
re-run frames a restore of its pages, the re-run (F) and its save again: **L + S + N x (restore + F + S)**. It has to fit what
the main thread has: the frame less the live frame, i.e. **its 12.65 ms wait** (10.76 at p99). That is an upper bound: the
render's own work after the step (about 3.2 ms a frame on core 0: `core0_scene_render` 1.44 + `NU::CommandManager` 1.77 ms)
may have to fit in the same frame, which would leave 9.45 ms (7.56 at p99); the GPU's own time is unknown. Both bounds below
(estimate; F = the live frame's own work, 3.86 ms / 5.72 at p99):

| save method, pages a frame | per re-run frame (restore + F + save) | re-run frames that fit, average | at p99 | status |
|---|---|---|---|---|
| none (if saving and restoring cost nothing) | 3.86 / 5.72 | **3** (2 if the render must follow) | **1** | measured figures; the ceiling resimulation sets |
| CPU copy, 1 MiB (6.8 ms a MiB) | 17.5 / 19.3 | **0** | **0** | measured copy; even with the live save moved off the main thread |
| CPU copy, 4 MiB | 58 | **0** | **0** | measured copy |
| CPU copy, 0.25 MiB (a game-aware save: the size an estimate) | 7.3 / 9.1 | **1** | **0 - 1** (1 only with the live save moved to another core during the wait, at the upper bound) | size estimate |
| DMA engine, 1 MiB (the main thread pays the cache work and waits for the transfer of a restore or a re-run's save; the live save runs during the wait) | 5.3 - 6.1 / 7.2 - 7.9 | **1 - 2** | **0 - 1** | **conditional**: run 3's engine wrote nothing a plugin has; only if v0.4 shows it writes the app's range and memory there can be had; the flush of dirty state unmeasured |
| DMA engine, 4 MiB | 9.6 - 12.7 | **0 - 1** | **0** | conditional, as above |

**With CPU saves only** (the one measured route after run 3), the biggest save a frame for each depth is in "Run 3 results":
0.65 MiB for depth 1 and 0.18 MiB for depth 2 on the average frame, 0.37 MiB for depth 1 at p99 and nothing for depth 2 (a
third of that if the render's work must follow).

What that means, against the depths of section 2.3 at delay 2:
- **The CPU is not the limit; the copies are.** With free saves the idle main thread holds about 3 re-run frames (2 with the
  render's work after it), 1 at p99, and the other cores (75 % idle) could take work that doesn't need the game's state to
  stand still. But no CPU-copied save of 1 MiB or more leaves a single re-run frame.
- **On LAN and same-city links** (worst depth 1 - 2): fits only with a small save (0.25 MiB: depth 1, not 2; depth 2 needs
  0.18 MiB or less) or a working DMA engine (depth 1 - 2 on the average, 0 - 1 at p99, so the worst frames still hitch now and
  then).
- **On a 100 ms link at delay 2** (2.6 on the average, 5 at worst): out of reach with any save method above, even resimulation
  alone (3 at best, 1 at p99). It needs the skew (section 2.5): the console's own rollbacks then come only from late inputs (1 -
  2 frames), what the DMA case could hold.
- The save can run while the main thread waits (the game's state stands still then): the DMA engine copies it in the
  background, or another core copies it (a CPU copy on core 2 at 150 MB/s moves about 1.9 MiB in 12.65 ms; whether that
  holds while the game's other threads use the bus is unmeasured). That takes the live save off the main thread. The restore
  and the re-runs' saves stay on it: they are what the depths above pay for.
- Still unknown: whether the DMA engine writes the app's own range (v0.4) and memory there for saves, a frame's save size on
  the console, what finding the changed pages costs (P2), and the cache flush of a frame's dirty state (measured only on clean
  lines).

The tables below are the study's earlier versions, kept for comparison. After run 1 (k still estimated, 152 MB/s CPU copies,
1 MiB of pages a frame):

| depth N | optimistic (k = 2) | central (k = 3.5) | pessimistic (k = 5) |
|---|---|---|---|
| 0 (the live frame and its save only) | 3.3 + 6.5 = **9.8 ms** | **12.3 ms** | **14.8 ms** |
| 1 | 3.3 + 6.5 + 6.5 + 9.7 = **26 ms** | **31 ms** | **36 ms** |
| 2 | **42 ms** | **50 ms** | **57 ms** |
| 5 | **91 ms** | **105 ms** | **120 ms** |

The first version, with the estimated copy speed (0.5 - 1 GB/s): a frame with a rollback of depth N costs the live frame, its
save, one restore and N re-run frames with their saves (all estimates, before run 1):

| depth N | optimistic | central | pessimistic |
|---|---|---|---|
| 1 | 4.3 + 1 + 4.2 = **9.5 ms** | 7.3 - 8.3 + 1.5 - 2.5 + 7.1 - 8.1 = **16 - 19 ms** | 13.3 + 5 + 13 = **31 ms** |
| 2 | **13.7 ms** | **23 - 27 ms** | **44 ms** |
| 5 (100 ms worst) | **26 ms** | **44 - 51 ms** | **83 ms** |
| 6 (146.7 ms worst) | **31 ms** | **51 - 59 ms** | **96 ms** |

Its verdict then was: the optimistic end fits LAN links, nothing fits delay 2 past 30 - 60 ms round trips. The measured
numbers above keep the second half and make the first conditional on a cheap save.

### 2.5 Ways to make it fit, without more delay

- **Skew the rollback towards the PC.** The total guessing in a match is fixed by the link and the delay. Each side's share is set
  by how far ahead in time it runs. If the console runs X frames behind the Cemu side, its rollbacks get X frames shallower and the
  Cemu side's X frames deeper. **Nobody's input delay changes.** On a 100 ms link at delay 2, with X = 1, the console rolls back only
  on late inputs (1 to 2 frames), and the Cemu side about 3.2 on average (the fit) and about 6 at worst (estimate). The PC can
  afford that (run 88's N12C held 59.4 - 59.9 fps at a worst depth of 5, with both Cemus on one PC). Costs:
  - the Cemu player sees more corrections of the console player's fighter (more teleporting after late inputs);
  - it isn't evenly fair: the console player sees the opponent's actions sooner;
  - GekkoNet's frame-advantage balance aims at an even share, so it would aim at X instead (0186 already balances it).
  This is the one route that keeps delay 2 on mid-range links. It needs measuring in P3.
- **Copy with a DMA.** If `DMAECopyMem` or the locked cache's DMA runs much faster than the CPU's 150 MB/s, or alongside the game
  (while the main thread waits for the render, or steps), the save's cost on the main thread falls to its cache work. After
  runs 1 and 2 this is no longer an optimization: without it, or a much smaller save, nothing fits (section 2.4). **Run 2:**
  every DMA engine copy was wrong, into the plugin's heap (physical 0x2F954000 / 0x31001000), where Aroma's source says the GPU
  can't reach; its times (21 µs a 64 KiB request, "3 GB/s") are no speed; the locked cache's DMA was never free to measure.
  **Run 3 (v0.3):** the engine wrote nothing anywhere a plugin has either: Aroma's GPU-visible heap (physical 0x1A12C000), the
  plugin heap and `.bss`, fills and copies, on every core, though every job was reported done ("Run 3 results"). **v0.4**
  tries the one place left, the app's own physical range (a few KiB of coreinit's system heap). The game copies by DMA too,
  inside its own MEM2 heap (found in the vanilla v288 executable, read as data): 0x034007A0, called only by its movable-block
  heap's move (0x032D35F8, from the compaction at 0x032D47B8), copies 64 KiB and up with one `DMAECopyMem` (0x03400814) after
  flushing both ranges, and submits again while `DMAEWaitDone` returns 0; and it uses
  the locked cache on every core. 0x036F754C takes 14 KiB of each
  core's 16 KiB (`LCAlloc(0x3800)`, a trap if that fails) and turns on its DMA; 0x036F75FC gives it back; its jobs
  (0x0333D880 -> 0x033744AC) take whatever is left, and `LCLoadDMABlocks` / `LCStoreDMABlocks` are called from many places. So an
  LC-DMA save would share the locked cache with the game: 2 KiB a core is free while the game holds its 14 KiB, the rest only
  between its uses, and taking more at the wrong moment crashes the game. rb_probe v0.2 takes 2 KiB only while nobody holds any
  of it (section 8); in run 2's menus that never happened (the game held its 14 KiB throughout), so the LC DMA is unmeasured. The DMA engine has no such sharing problem that the executable shows, beyond its queue.
- **Prefetch: no.** Run 1's reads are latency-bound (200 MB/s, about 160 ns a 32-byte line); run 2 measured `dcbt` 2, 4, 8 and 16
  lines ahead: it makes copies and reads slower (about 90 and 110 MB/s against 150 and 190), whatever the distance.
- **Smaller re-run frames.** 0228's skips (section 4) cut the display-list half of a re-run frame. The console benefits more than
  Cemu does, because the console pays for every display list in real CPU time.
- **Use another core.** A re-run step can't run alongside the live step: they share the game's state. But every core is about
  75 % idle (run 2: about 4 ms busy of 16.68 on each), so the live frame's save (and the desync hash) could run on core 2 or 0
  while the main thread waits for the vsync, when the game's state stands still: at 150 MB/s about 1.9 MiB in the 12.65 ms
  wait (estimate). That takes the live save off the main thread; the restore and the re-runs' saves stay on it. Whether two
  cores copying at once each keep 150 MB/s is unmeasured (the copy tests ran one core at a time), and so is whether nothing
  else writes the game's state during that wait (the sound thread runs on core 2).
- **A depth cap** stops the console from re-running more than N frames by waiting instead. That's a stall, i.e. also jitter: no
  better than a dropped frame.

## 3. Cross-compatibility with Cemu

### 3.1 What must match bit for bit

Both sides simulate the same match from the same inputs, and only inputs cross the link. So every bit of game state that affects
the match must come out the same on both: the fighters, the items and articles, the stage, the RNG, and the timers. The checksum
compares exactly those. Memory addresses don't match (section 1), so only the G line, which hashes values and not addresses, can be
compared. The memory checksum (F lines) can't.

### 3.2 Floating point

- **Cemu's multiply-add isn't fused.** Its recompiler computes `fmadd` as a multiply rounded to double, then an add. The console's
  `fmadd` rounds once (Cemu source: `src/Cafe/HW/Espresso/Recompiler/PPCRecompilerImlGenFPU.cpp`, `PPCRecompilerImlGen_FMADD` /
  `_FMADDS`). The last bit can differ.
- **Cemu doesn't round the 25-bit operand** that the console's single-precision multiplies use (the "todo - round fprC to 25bit
  accuracy" comments in the same file). That matters only when an operand holds more than single precision.
- **For true single-precision operands, the risk is small.** Two 24-bit mantissas multiply exactly in a double, so Cemu's product
  is exact. A difference can only come from a double rounding in the add (rare; whether the console rounds the same way there is
  unknown). Paired-singles code (`ps_madd`) loads singles, so it is in this safe case. Plain `fmadd` on doubles isn't.
- `fres` / `frsqrte` use the console's tables in both of Cemu's CPU backends.
- **History says it can matter.** Dolphin's replays only matched a GameCube / Wii console after fused multiply-add was made exact
  (Dolphin's 4.0-2729 and progress report 65, TASVideos). Smash 4's physics uses a lot of floating point.
- **Cemu with Cemu agrees** (our rollback has run thousands of frames with no desync, e.g. run 88). That shows Cemu is consistent
  with itself, not that it matches the console.
- **If P1 shows a difference:** it would have to be fixed in Cemu (a fused multiply-add, the 25-bit rounding). That changes Cemu's
  own results, so every Cemu build in a match would need the fix: a new hello key.

### 3.3 Pretendo's evidence

Smash 4's own online battle is lockstep on inputs with no prediction: every console simulates every frame, and a desync disconnects
(`docs/online-menus-research.md`). Pretendo has run Smash for Wii U publicly since April 2025. If console and Cemu players routinely
played Smash matches together there without desyncs, that would be strong evidence that the simulations agree. **No public report
that confirms it was found** (unknown). It isn't something to test ourselves: our rule is never to connect to Pretendo. P1 is the
test.

### 3.4 Every determinism hook needs a console twin

| Cemu hook (0003 and later) | What it does | On a console |
|---|---|---|
| Seeds | Writes the match's RNG state at the battle's set-up | The plugin writes the same 64 bytes (rb_probe's `rng_frame` does it in its test form), at the same point in the match: a FunctionPatcher hook on the seed hook's caller |
| The virtual clock on the logic thread | Replaces `OSGetTime` / `OSGetSystemTime` / `OSGetTick` / `OSGetSystemTick` and the CPU's timebase reads (`mftb`) with a frame-based clock | The four calls: WUPS function replacement. The `mftb` reads: **821 inline sites** in the game's code (34 + 17 + 1 direct ones in the hot paths); Cemu changes them in its recompiler. On a console each would need a patch (a branch to a stub), or P1 has to show that the sites that matter are only the hot ones, or none. |
| One scene step a pass | 0x033F3AA8 made to return 0 | A FunctionPatcher hook at its console address |
| The input tape (S4TAPE01) | Records and replays every pad read, keyed by session, frame and read index, at the post-call sites 0x03370888, 0x03371D88 and 0x03458680 | Replace `VPADRead` / `KPADReadEx` / `HPADRead` (rb_probe does VPAD; its tape format is its own, RBPTAPE1). For P1 both sides need one tape format they can both replay: rb_probe's can be read on the Cemu side with a converter, or both adopt S4TAPE01. |
| The room's rules, the match set-up | Written by host-side code | The plugin writes the same words |
| 0182, 0142 and the other restore-time repairs | Fix state a restore leaves behind | Plugin code (section 1) |

Every one of these has to be applied on both sides, at the same frames. The hello has to show both sides run the same set.

### 3.5 Transport

- **GekkoNet** (our rollback core on Cemu) is C++ with a transport adapter, and ASIO is optional (`GEKKONET_NO_ASIO`). It could be
  built with devkitPPC (unknown whether it compiles as is). Its serialization (zpp_bits) writes in the machine's own byte order by
  default: a big-endian console and a little-endian PC wouldn't understand each other's packets. Both sides would need explicit
  little-endian archives, and the input records a fixed byte order. That is a GekkoNet change on the Cemu side too, and a
  wire-format change (a new hello key).
- **iroh** (0162; hole punching and relays) is Rust on tokio with QUIC and TLS. It has no Cafe OS target. Not available.
- **Plain UDP** (Cemu's `udp` transport) is available on both sides. It needs a reachable address: port forwarding, a VPN on the PC
  side only (the console can't run one), or hole punching through a STUN server of our own choosing (never Nintendo's or
  Pretendo's). The console side would need the hole punching written for nsysnet.
- **The hello** has to be one format both sides speak, with the console's fields (no graphic packs) defined.
- **Codes:** typing a room code on a console needs an on-screen entry (WUPS config menu or a game overlay).

## 4. 0228 and 0229 on a console

The user asked for both to be kept portable. They carry over; the parts that were host code become plugin code.

**0228 (skip four draw-only sub-calls on re-run passes that aren't a batch's last).**
- Guest-side as written: a flag "re-run, not the last" checked at four function entries (the 2D layers' draws 0x02919E48, two
  overlays 0x03023DC8 / 0x0287E96C, the UI's second pass 0x0309BF60).
- On a console: four FunctionPatcher hooks (addresses + 0x0A000000) returning early while the plugin's flag is set. Cheap.
- It saves more on a console than on Cemu, because the console pays for every display list it builds.
- The abort of a restore's abandoned GPU draws (Cemu-Poyo's, planned once as 0230) was found not needed under 0229
  (`docs/rollback-phase3.md`) and isn't made. A console couldn't do it anyway: work sent to its GPU can't be called back, so the
  only saving there is not to build it.

**0229 (the loop-top order: kick, wait for the render, hand over, wait for the vsync, then step).**
- The kick-site cave (0x033FA7BC) becomes plugin code behind a FunctionPatcher hook: no executable change.
- The swap thread's skipped vsync wait and early flush are Cemu's GX2 code. On a console, GX2 is the real library inside the game's
  process, so WUPS can replace `GX2WaitForVsync` / `GX2SwapScanBuffers` / `GX2Flush` for the game.
- The gate on BattleUiManager::update (the wrapped vtable slot 0x100B1D74, moved by 0x00503000) becomes a word the plugin writes,
  with its flag in plugin memory: outside the snapshot, as the rule requires.
- **A cost Cemu doesn't show.** 0229 makes the step wait for the render. On Cemu the render is about 0.28 ms of host time (phase
  0); on a console it's real GPU and core 0 work. Run 2 measured its CPU side: `core0_scene_render` 1.44 ms and
  `NU::CommandManager` 1.77 ms a frame on core 0, and the main thread waits 12.65 ms a frame for the render's done event in the
  game's order (paced by the vsync). The GPU's own time is still unknown. If 0229's wait takes several milliseconds, it comes
  out of the rollback's budget (section 2.4's lower bound assumes about 3.2 ms).
- **Cross-play:** 0229's hello refuses a mix of on and off. Both sides would run it, or the key is relaxed once P1 shows that a mix
  stays in step (0229 changes timing, not game state).

## 5. Blockers that have nothing to do with speed

- **The modpack's executable is built for Cemu.** `tools/exe_chain.py` adds caves at fixed addresses (0x04B78000 to past
  0x04C3D000), keeps data in `.text`, grows the text section, and writes absolute self-references with no relocations. On a
  console the code moves by 0x0A000000, so those references break, and data in code pages faults when written. Sm4shCloneTool found
  both (`docs/sm4shclonetool.md`, `tools/sm4shclonetool/aroma/README.md`). A console build needs one of:
  - the whole chain re-delivered as a plugin (patches written at start-up, cave data in plugin memory). Every step of the chain,
    and the many patches in its base executable, would need porting and re-testing;
  - or relocations added for every cave reference, with the data moved out of code.
  The rollback rule "no hooked or read word moves" then has to hold across both builds.

  Zenith-Team's Telkin loader (with its Tachyon build tool) was evaluated as a third route in `docs/telkin-evaluation.md`. It
  doesn't give one binary: Tachyon builds a separate module per platform. Its hooks are direct branches only, and on Cemu the
  game's code below about 0x02C4xxxx is out of their reach. Mod data lands in MEM2's default heap, outside the rollback
  snapshot, and the hello's exe key doesn't see the mods. The recommendation is the Sm4shCloneTool-style plugin, after a tool that
  classifies every cave word that needs relocating. Telkin stays an optional proof, starting with `yuya_stats` on Cemu.
- **The Extended Memory pack.** The modpack needs MEM2 up to 0x80000000 (1792 MiB; 0151): its resource heap alone is 704 MiB with
  the pack, and its default 463.8 MiB is more than a console game gets without it (`docs/kind-expansion.md`). A console has 1 GiB
  in all. So a console modpack would need a smaller profile (fewer added fighters or assets loaded at once), and the Cemu players in
  a cross-play match would have to use the same profile, without the pack.
- **With Friends rooms (0180 and later) rely on host-emulated `nn_fp` and Pia.** On a console those need Nintendo's or Pretendo's
  servers, which we don't use. Only the Smash-mode netplay path (the match set up locally on both sides) carries over.
- **The console's game files.** A console on update v304 runs the same executable as v288 (rb_probe's locate step checks it). Whether
  any content file differs between the two updates is unknown, and every file has to match on both sides.

## 6. The plan, with go / no-go gates

Each phase costs little next to the one after it. Stop at the first gate that fails.

**P0: measure the console (the plugin is built: `tools/wiiu_rb_probe/`).**
- Runs 1 to 3 in the plugin's README: memory, copy speeds (CPU, `dcbz`, from the game's own data), the frame times and the
  main thread's core time a frame (average, 99th percentile and worst), the thread table, the G line's cost, and the console replaying
  its own tape with the same seed. Runs 1 to 3 are done (run 3: the v0.3 DMA rerun); v0.4's test of the app's range (a
  minute and a half in the menu) and the replay run are left.
- It works on the vanilla game: the words it checks (0x033FA7D4, 0x02FFFB5C, 0x03370860) are the same in vanilla v288's
  `cross_f.rpx` and the modpack's (checked here).
- **Gate** (status after run 3):
  - k (the console's main thread against Cemu's, same game) at 2.5 or less: **2.03 - 2.76 on the average, 3.0 - 4.1 at p99**
    (run 2): at the line on the average, above it at p99. Not a stop (below 3.5), but no margin at p99;
  - a 4 MiB copy (CPU or DMA) under 4 ms: **fails on the CPU** (27 - 30 ms at about 150 MB/s, runs 1 and 2; prefetching is
    slower); **the DMA engine wrote nothing** into any memory a plugin has (runs 2 and 3); v0.4 tests the app's own range.
    If it fails there too, the gate becomes "a frame's CPU save small enough": about 0.18 MiB for depth 2 on the average
    frame, 0.65 MiB for depth 1 ("Run 3 results");
  - room in plugin memory (or the game's free MEM2) for the undo log's ring: 5 to 34 MiB for 8 frames (section 2.1): **the game
    has none free; plugin memory has 45 MiB free in all, its biggest block 14 MiB** (runs 1, 2); memory the DMA engine reaches:
    none a plugin has (run 3); if only the app's own range (v0.4), it would have to be taken from the game at boot;
  - core time left on core 1, or room on core 2: **yes**: the main thread waits 12.65 ms a frame, every core is about 75 %
    idle (run 2);
  - the console's own replay (the replay run) gives the same G lines both times.
  If k is above about 3.5, stop: the console can't afford delay 2 on more than LAN links, even with the skew. (Measured: not
  above it on the average.)

**P0-Cemu (on a PC, no console needed).** Measure on Cemu what the console design needs: the union of pages a battle changes (the
mirror the page-table design would need), the pages changed a frame on the vanilla game, the logic thread's time on the same
matches as P0 (for k), and the current re-run frame's cost with 0228. Cemu probe additions; no change to play.

**P1: does a console agree with Cemu? (no network)**
- The same match on both: the same tape, the same seed, the same rules, played on the vanilla game, with the virtual clock or
  evidence that it isn't needed.
- Compare the G lines frame by frame (`tools/wiiu_rb_probe/align_frames.py`, then `tools/rollback/compare_checksums.py`).
- Needs: the tape replayed on Cemu (a converter from RBPTAPE1 or a shared format), the seeds written at the same point on both, and
  the clock hook on the console (the four calls at least).
- **Gate: identical G lines for whole matches, on several stages and fighters.** If not, find the first field that differs. If it
  is floating point, the fix is in Cemu (section 3.2), and the user decides whether Cemu's own rollback may change for it.

**P2: save and restore on a console (no network).**
- A prototype of the changed-page tracking (copy-on-write or the page-table bits; section 2.1), saving every frame in a CPU match.
- A test that restores and re-runs a few frames now and then, and checks the G lines against a run without restores (Cemu's
  rollback tests, ported).
- **Gate:** a save under about 2 ms on a real battle frame, re-runs that reproduce the G lines, and no crash over whole matches.

**P3: rollback on a console against a console replay, then against Cemu on a LAN.**
- Port GekkoNet (little-endian archives on both sides), the input hooks, sound and rumble drops, 0228's skips and 0229's order.
- Measure the **worst** frame time during rollbacks at delay 2, not the average, and try the skew (section 2.5).
- **Gate:** 60 fps held at delay 2 on a LAN, the worst frame under 16.7 ms, no desync.

**P4: over the internet.**
- Plain UDP with hole punching on the console, the shared hello, a code entry on the console.
- **Gate:** delay 2 held on the user's real links, with the skew if needed; the frame-time histogram's worst frames checked.

## 7. What the user provides

| phase | what |
|---|---|
| P0 | A Wii U with Aroma (as for Sm4shCloneTool's plugin) and an SD card. The runs of the plugin's README, on the vanilla game, offline, and the `sd:/wiiu/rb_probe/` folder from each. The user's other Aroma plugins in use (they share its memory). |
| P0-Cemu | Nothing new beyond a Cemu run of the same matches. |
| P1 | One recorded match on the console (the replay run's tape) and its replay on Cemu, both logs. |
| P2 - P4 | Console test sessions; for P3 a console and a PC on the same network; for P4 a link they really play on. |
| Any phase | A decision: whether cross-play may change Cemu's own results (section 3.2), and whether the console version may play a smaller modpack (section 5). |

## 8. The P0 plugin

`tools/wiiu_rb_probe/` (its README has the install and run steps). v0.1 (`rb_probe.wps`, 76,385 bytes, sha256
`c3dc24ee59130fb39dec9160da3ed2c3d7e38782f8596a84849caf8411fc1598`) ran run 1. **v0.2** (93,818 bytes, sha256
`4744c9ecdbedd53382afd293b7f625ae4beff69983adead8133c14cac2637a42`) ran run 2. **v0.3** (103,239 bytes, sha256
`5f75c9944e45ad52d99043a5973d7f883f23fe6f351f7ff826b7e6b051e3ee49`) ran run 3 (the DMA rerun). **v0.4** (105,367 bytes, sha256
`4452a265e0663dea4e679cb1309aaf08159b39423b910f18f23a665e59590ed8`) is for the test of the app's range and the replay run.
All: WUPS 0.8.1 (the toolchain of Sm4shCloneTool's plugin, May 2024), no warnings; v0.3's build is reproducible (the same file
twice from a clean tree). The plugin file isn't committed (an executable).

- **No network, no saves.** It has no socket code (its imports are `coreinit`, `dmae` and Aroma's memory mapping module only),
  writes only under `sd:/wiiu/rb_probe/`, and changes none of the game's code. It writes game memory only if its ini asks (64 bytes
  of RNG state, once a battle).
- **How it finds the game.** It checks six words of the scene step at 0x033FA7D4, at the console offset (+0x0A000000) or none, and
  reads the data offset from two `lis` / `lwzu` pairs (0x02FFFB5C and 0x03370860) that must agree. Run 1 found it.
- **The tick.** The game's pad wrapper (0x03370848) reads the GamePad once a pass into 0x10574160 on the main thread. The plugin's
  `VPADRead` replacement recognises that call by its buffer and measures there.
- **The G line** is `src/ghash.c`, 0105's checksum made independent of byte order. `tests/ghash_test.cpp` runs 0105's own code over
  a synthetic big-endian game image: 2000 hash inputs and 200 random battles (half with broken pointers) give the same hashes and
  lines. `tests/run_tests.sh` runs it, the statistics' test (`tests/fstats_test.c`), the DMA checks' test
  (`tests/dcheck_test.c`, v0.3), and the `align_frames.py` and `summarize.py` tests (all passed here).
- **v0.2's changes** (from run 1, "Run 1 results"):
  - the main thread's core time from the system's context counters, after a calibration (v0.1's counter never moved), and the
    `[threads]` table that depended on it;
  - the main thread's waits, by call site (`OSWaitEvent` / `OSWaitEventWithTimeout` / `GX2WaitForVsync` / `GX2WaitForFlip`
    replaced for the game, pass-throughs for every other thread): busy = the pass less its waits, in the CSV and the
    `[frames]` lines, and the core the main thread runs on;
  - the copy tests: prefetching copies and reads (`dcbt` 2 / 4 / 8 / 16 lines ahead), a write-only pass, the locked cache's DMA
    (memory -> LC, memory -> LC -> CPU, memory -> LC -> memory, 1 KiB chunks, double-buffered in 2 KiB, only while nobody
    holds any of the core's locked cache: the game takes 14 KiB of it per core at times, see 2.5), the DMA engine on by default (in
    64 KiB requests); every result checked against its source; DMA only on buffers whose every page the system translates to
    one contiguous physical range; each buffer's "cached" check; plugin memory's free space in all; the "first" column's units
    fixed;
  - less in the game's way: the copy tests wait for a calm menu and pause during loads and battles; the SD card is written only
    after a second of normal passes, in 64 KiB writes, the big files flushed every 10 s; no G line hashing outside a battle;
    `[stall]` lines time every pass over 50 ms (the loads);
  - `summarize.py` prints a run's key numbers (it gives run 1's above).
- **v0.3's changes** (from run 2, "Run 2 results"):
  - the DMA engine's tests are a suite of their own (`[dmae]` lines): every buffer a plugin may use without taking it from the
    game, each with its physical address and where that lands (the plugin heap; Aroma's GPU-visible heap, two buffers only
    while 4 MiB of it stay free; 64 KiB of coreinit's system heap, only if 512 KiB are free, for a few milliseconds; 64 KiB of
    the plugin's `.bss`; the game's `.data` read only); `DMAEFillMem` and `DMAEFillMemPhys` first, then copies between every
    pair, in 64 KiB requests and in one; `DMAEWaitDone`'s result, the timestamps, the time to submit apart from the wait, the
    first words of source and destination, what the destination holds (`src/dcheck.c`: right, the poison, zeros, byte-swapped,
    partly written, other data and where it came from); the verdict first on each line, no speed for a wrong result; a
    restore into a buffer standing in for the game's memory; a verdict a buffer kind;
  - `bench=dma` in `rb_probe.ini`: the DMA engine's tests only (no CPU copy, no locked cache), a minute in the menu;
  - `summarize.py`: the `[dmae]` lines and a DMA verdict a buffer kind; a wrong result shows `WRONG` in place of a speed and
    is never "the fastest"; a copy from the game's data that differs in more than 1 % of the words is wrong (run 2's DMA
    copies, which v0.2's summary wrongly called the fastest at 3 GB/s). It still gives runs 1's and 2's CPU numbers.
- **v0.4's changes** (from run 3, "Run 3 results"):
  - first on each core, the app's own physical range: a 4 or 16 KiB block of coreinit's system heap (only while three
    quarters of its biggest free block stay free; held a few ms, the tests in between don't wait), a fill, a fill by physical
    address and copies into it; `[dmae] the answer, core N` (does the engine write the app's range, and outside it);
  - every wrong DMA result read again, 2 ms later after a second `DCInvalidateRange` and on another core;
  - the app's memory's physical places logged (MEM1, the foreground bucket and its free area, the game's data; read only);
  - `rb_probe.log`'s second line: whether `rb_probe.ini` was read and which keys weren't taken; the ini parser takes spaces
    around `=` and a byte order mark;
  - `summarize.py`: the re-reads, the answer lines, the engine's time on wrong DMAs (run 3: about 336 µs a MiB), and "can't
    tell" for a buffer's reads when no DMA anywhere was right.
- Measured on the console so far: the place of the game, the frame pacing, the G line's cost, the CPU copy speeds, the memory
  (runs 1, 2); k, the main thread's waits, the threads' load (run 2); the DMA engine writes nothing a plugin has (run 3). Not
  yet: the DMA engine in the app's own range (v0.4), the replay (the replay run).

## Unknowns, in one list

- **Whether the DMA engine writes the app's own physical range** (v0.4), and if so whether memory there can be had for saves
  (the game takes all of it at boot): runs 2 and 3 found it writes nothing a plugin has, though it reports every job done and
  takes time in step with the size. Measured in runs 1 to 3: the frame rate (59.94 Hz), k (2.03 - 2.76, 3.0 - 4.1 at p99), the
  main thread's wait (12.65 ms a frame), the per-core load (about 4 ms of 16.68 each), the CPU copy speeds (about 150 MB/s at
  best; prefetch slower), plugin memory (45 MiB free in all, 14 MiB in its biggest block), the game's free MEM2 (none), the G
  line's cost (0.17 - 0.19 ms).
- **The size of a frame's save on a console**: the page-granular undo log's 0.66 - 4.2 MiB is Cemu's; a game-aware save's size
  is unmeasured (P0-Cemu could measure it). It decides whether CPU copies can work at all (0.65 MiB a frame or less for one
  re-run frame, 0.18 MiB for two, on the average frame).
- The cache flush of a frame's dirty state before a DMA (run 2 measured it only on clean lines: 0.32 - 0.58 ms a MiB).
- Whether two cores copying at once each keep 150 MB/s, and whether anything writes the game's state while the main thread
  waits (a save copied by another core during the wait).
- How much of its 12.65 ms wait the main thread can give rollback: the render's work after the step (about 3.2 ms on core 0)
  and the GPU's time per frame (unknown) may have to fit in the same frame.
- The cost of copy-on-write faults or page-table scans on the Espresso: P2.
- The union of pages a battle changes: P0-Cemu.
- Whether Smash 4 hits Cemu's floating-point differences: P1.
- Whether Pretendo's console-to-Cemu Smash matches stay in step: no public report found; not ours to test.
- Whether the game's heaps sit at the same addresses on a console and on Cemu: P0's `[mem]` lines against Cemu's.
- Whether the 821 inline timebase reads matter to the simulation: P1.
- Whether GekkoNet builds with devkitPPC; how the Wii U system behaves on a network with Nintendo's hosts blocked.
- Whether update v304's content files differ from v288's.
- What 0229's render wait costs on a console (v0.2's `[waits]` lines give the game order's render wait).
- How much of each core's locked cache the game leaves free in a match (it takes 14 KiB a core at times, and its jobs take the
  rest): in run 2's menus it held 14 KiB of each core's 16 KiB the whole time, so the LC DMA couldn't be measured; an LC-DMA
  save would need it during battles.
- Why loads felt slightly longer in run 1: run 2's loads measured the same as run 1's (423.7 / 421.8 ms at a match's start, 973
  / 994 ms after it), so if anything was slower it wasn't the match loads.

## Sources

- Our own: `docs/rollback-netplay.md` (phase 0, the console section), `docs/rollback-phase3.md` (run 88), `cemu/README.md` (0003 - 0005,
  0105, 0142, 0145, 0151, 0162, 0182, 0186, 0202, 0228, 0229, 0233), `docs/online-menus-research.md` (Pretendo, Smash 4's lockstep),
  `docs/manifold-notes.md` (the console's code and data offsets), `docs/sm4shclonetool.md` and `tools/sm4shclonetool/aroma/` (the
  console loader, the plugin toolchain), `docs/kind-expansion.md` (the modpack's heaps), `tools/exe_chain.py`.
- The game: vanilla v288's `cross_f.rpx` and the user's modded one, read with `tools/rollback/rpx_disasm.py`.
- Wii U hardware: Rodrigo Copetti, "Wii U Architecture" (copetti.org).
- The user's console: rb_probe runs 1 to 3 (2026-12-19; `rb_probe.log`, `rb_frames.csv`, `rb_checksums.log`), read with
  `tools/wiiu_rb_probe/summarize.py`.
- Aroma: wiiu-env's MemoryMappingModule (heap sizes, mapped addresses; `source/memory_mapping.h`'s note that the GPU has no
  access to physical 0x28000000 - 0x32000000, and its GPU-visible heap at physical 0x1A020000 + 14,720 KiB), libkernel (`KernelCopyData`, `KernelReadPTE` /
  `KernelWritePTE`), FunctionPatcherModule, WiiUPluginSystem 0.8.1; devkitPro's wut (`coreinit`, `dmae`, `OSThread`,
  `OSSetExceptionCallbackEx`; May 2024's `dmae/mem.h` declares `DMAECopyMem`, `DMAEFillMem`, `DMAEFillMemPhys`, and its stub
  library also links `DMAEGetLastSubmittedTimeStamp`, `DMAEGetRetiredTimeStamp`, `DMAEGetTimeout`); decaf-emu's and Cemu's
  dmae (high-level emulations: they tell the signatures, not the hardware's reach); Cemu's `coreinit_FG.cpp` (the foreground
  bucket's areas), `coreinit_MEM.cpp` (the foreground heap on the bucket's free area) and GX2 (the GPU given CPU physical
  addresses).
- Cemu's source: `src/Cafe/HW/Espresso/Recompiler/PPCRecompilerImlGenFPU.cpp` and `src/Cafe/HW/Espresso/Interpreter/PPCInterpreterPS.cpp`
  / `PPCInterpreterFPU.cpp`.
- Dolphin: the 4.0-2729 fused multiply-add change and its effect on console-matching replays (TASVideos forum; Dolphin progress
  report 65).
- GekkoNet's source (its adapter, `GEKKONET_NO_ASIO`, zpp_bits); iroh's source (Rust, QUIC).
