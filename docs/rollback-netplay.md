# Rollback netplay

Goal: two-player rollback netplay for the modpack on PC. Research behind it: `reports/Smash 4 modpack netcode
upgrade.md` and `research_notes/Smash 4 modpack netcode upgrade/` (the 2026-11-30 comparison, with sources for every
claim below: `approaches_2026-11-30.md`). Cemu patches and build steps: `cemu/README.md`.

## Approaches compared (2026-11-30)

**Assumptions.**
- Rollback does **not** need to run on a Wii U (the user, 2026-11-30). PC-only paths are fine, and no work goes into
  console compatibility.
- Two players first. Both run the same modpack build.
- The work is done by a modder with AI help. Only the user's PC runs the game, so every test round goes through them.

Four entries: our current plan (A); a static recompilation (B, the ssbu-recomp / OpenSmash route); Ember-style injection
(C); and Brawl Online, a working Smash-under-emulation rollback that turns out to be the best template for (A).

### (A) Patch Cemu (the current plan)

- **How it works.** Cemu runs the game unchanged (with the modpack's executable). HLE hooks at fixed addresses mark the
  battle's frame boundary and feed agreed inputs at the pad reads. Cemu saves battle memory each frame, and on a wrong
  prediction restores it and re-runs the frames. The netcode lives in Cemu.
- **Builds on.**
  - [Cemu](https://github.com/cemu-project/Cemu) at 29f2f1f; our probe patch 0001; the GitHub Actions build.
  - [GekkoNet](https://github.com/HeatXD/GekkoNet) (BSD-2) or GGPO (MIT).
  - Brawl Online's design and tools (D).
  - Nothing Cemu-side: mainline has no savestates. Draft PR [#953](https://github.com/cemu-project/Cemu/pull/953) has
    sat unmerged since 2023, and no Cemu netplay exists.
- **Work.** About 15-29 person-weeks, i.e. 4-7 months of focused work (phase plan below). The large items are all
  Cemu-side things Dolphin already had for Brawl Online:
  - a battle snapshot with dirty tracking;
  - a deterministic guest clock;
  - deterministic GPU completion while re-running;
  - holding the audio tick;
  - a test harness.
- **Risks.**
  - **Speed:** Cemu's single-core recompiler runs all three guest cores on one host thread. A re-run frame has to fit
    several times into 16.7 ms. This is not measured yet.
  - Hidden state: Latte's writes back into guest memory, Cemu's host-side OS tables, and threads other than the main
    loop touching battle state.
  - Missing state in the snapshot only shows up as a desync, and finding it needs good tools.
- **Performance.**
  - Snapshot cost should be small. Brawl Online saves a 45 MB region in 0.15 ms and loads it in 0.22 ms with
    dirty-granule tracking.
  - Re-run cost is the unknown. Brawl in Dolphin costs ~2.8 ms per re-run frame. Smash 4 does more per frame, so
    estimate 3-10 ms in Cemu.
- **Executable patches and mods.**
  - Unchanged: Cemu recompiles caves like any other code. Players keep today's install.
  - New fighters need no rollback code.
  - A cave that keeps writable state in a new place has to declare it, so it lands in the snapshot (see the phase plan).
- **Legal / distribution.**
  - As today: players supply their own game and keys.
  - The patched Cemu is MPL-2.0, and we publish our patches (`cemu/patches/`).
- **Realistic?** Yes, if Cemu is fast enough. Everything runs in one codebase we already patch and build. Brawl Online
  shows the method works for a Smash game under emulation.

### (B) Static recompilation of `cross_f.rpx` (the ssbu-recomp / OpenSmash route)

- **How it works.** The executable's PowerPC code is translated ahead of time into C++, one function per guest function.
  It is compiled and linked with a runtime that re-implements Cafe OS:
  - coreinit;
  - GX2 → Vulkan, with Latte shaders translated;
  - AX audio;
  - the file system;
  - the nn libraries.
  Rollback then runs inside a native program we fully control.
- **What OpenSmash shows** ([OpenSmash-Ultimate](https://github.com/OpenSmash-Ultimate/OpenSmash-Ultimate),
  successor of [Denkishi/ssbu-recomp](https://github.com/Denkishi/ssbu-recomp); GPL-3.0; built mostly by AI agents):
  - A recompiled Smash Ultimate plays whole matches, with rollback on by default for online fights since 2026-11-11.
  - Its own netcode. The whole guest state is saved at one safe point in the main loop, with every other guest thread
    parked at a wait:
    - dirty pages of all writable guest memory (a fight touches ~20-50 MB);
    - every parked thread's registers and host stack;
    - the runtime's kernel tables.
  - Re-runs use a fixed clock and skip presentation; audio drops what was queued since the save.
  - Measured catch-up cost: ~3 ms plus 1.8 ms per re-run frame.
  - Caveat: it was tested mostly as two games on one PC.
- **Builds on: this already exists for Smash 4.**
  - [Smash4PC](https://github.com/josiahg2502-glitch/Smash4PC) (MIT) is a static recompilation of Smash for Wii U to
    native Windows.
  - It is built on Petexy's cafe-recomp and Wii U runtime
    ([Tekken Tag 2 port](https://github.com/Petexy/Tekken-Tag-2-Ultimate-Edition), MIT).
  - It claims Smash, 8-Player Smash, Pretendo online, `content\` mods and 4K.
  - Its netplay is streaming (Remote Play style), not rollback.
  - Its recompiler lifts code in symbol gaps and emits alternate entries for branches into a function's middle, so the
    modpack's caves and hooks should translate. This is not tested on our executable.
  - Other Wii U recompilers: [nWiiURecomp](https://github.com/BlackLineInteractive/nWiiURecomp) (archived, block-level,
    inside Cemu) and [Wind Waker HD Recomp](https://github.com/ZeldaWWHDRecomp/ZeldaWWHDRecomp).
    [XenonRecomp](https://github.com/hedge-dev/XenonRecomp) is the Xbox 360 equivalent.
  - So no recompiler has to be written.
- **Work, via Smash4PC.** About 15-30 person-weeks, plus keeping a fork of a young project:
  - 1-2 weeks: build it with the modpack's executable.
  - 3-8 weeks: make the whole modpack run correctly. This includes custom effects and shaders on a new renderer, the
    v288 / v304 question, memory layout, and data kept in grown `.text`.
  - 6-10 weeks: a rollback runtime ported from OpenSmash's design (thread parking, dirty pages, virtual clock,
    presentation skip).
  - 3-6 weeks: netplay.
  - 2-4 weeks: hardening.
  - Writing the recompiler and runtime ourselves instead would add months.
- **Risks.**
  - Smash4PC is v0.1.2 by one author, with open crash and hang reports on entering a match.
  - The modpack's visuals are verified on Cemu only.
  - Smash4PC runs guest threads truly in parallel, which rollback has to stop and park.
  - Smash4PC targets an update it calls v304, while our docs say v288. Resolved: v288 is the executable's own
    version and v304 the title update's; the v304 update's `cross_f.rpx` is byte-identical to the v288 file (sha1
    a4cc56d8..., checked for Sm4shCloneTool 2.2.1 against a real console's update), so both name the same executable.
  - Every executable release must be rebuilt on each player's PC.
- **Performance.** The best of the four. Native code should re-run a Smash 4 frame in about 1-2 ms (estimate from
  OpenSmash's Ultimate numbers).
- **Executable patches and mods.**
  - The patched RPX is recompiled per release. The loader refuses an RPX other than the one it was built from.
  - Caves could later be rewritten as C++ function overrides.
  - Players move from Cemu to a new program, and its renderer has to draw everything the modpack adds.
- **Legal / distribution.**
  - The translated code is the game's code, so it is built locally from the player's own dump and never distributed
    (both projects say so).
  - Players need a toolchain and ~16 GB RAM to build.
  - Smash4PC is MIT. Borrowing OpenSmash code makes the fork GPL-3.0.
- **Realistic?** Yes, only because Smash4PC exists. But it rests on a project we don't control, and it moves every
  player to a new platform. It is the right move if (A) turns out too slow, or if a native PC port is wanted for its own
  sake.

### (C) Ember-style injection ([SF4 Ember Netplay](https://github.com/Confetti3/SF4-Ember-Netplay), port of [sf4e](https://codeberg.org/adanducci/sf4e); MIT)

- **How it works for SF4.**
  - A launcher starts the Steam USF4 executable suspended and injects a DLL with Microsoft Detours.
  - The DLL detours `Battle::System::BattleUpdate`: a live frame adds local input to GGPO (a pinned fork) and runs the
    original update. Re-simulation calls the undetoured update from GGPO's advance callback, all on the game's main
    thread.
  - State is **the engine's own memento objects**: USF4's Dimps engine can record and restore every "mementoable" battle
    object (System, Chara, Effect, VFX, Command, HUD, Camera). About 90 keys are saved, plus a `GameManager` copy,
    battle-flow globals, sound records and the replay recorder.
  - Rendering needs nothing special, because SF4's battle update never renders.
  - Sound goes through a shadow sound manager.
  - Desyncs are caught by a 60-frame snapshot exchange plus semantic per-character hashes.
  - Snapshot size and speed are not published.
- **Why it worked:**
  - a native PC executable;
  - a battle update separate from rendering;
  - an engine that already serialises its battle objects.
  Smash 4 has none of these. It exists on PC only inside Cemu or Smash4PC. Its battle spans several threads (scene
  render, ACMD threads). And no record / restore facility is known in `cross_f.rpx`.
- **How it maps here.** "Inject into the game" means either a Cemu patch, which is (A), or overrides in a Smash4PC
  build, which is (B). Ember's *state* method would mean hand-written serialisers for every battle object, ACMD / MSC
  state, stage and item: 6-12+ months, extended for every new fighter. Not worth it.
  - What does transfer is its **loop design**:
    - detour the battle update and re-run by calling the undetoured one;
    - all session work on one thread;
    - never close the session inside a callback (an abort latch instead);
    - a pacing controller rather than sleeps;
    - two-level desync checks (cheap hashes always, a detailed snapshot for diagnosis).

### (D) Brawl Online's design ([sarahkittyy/brawlonline.net](https://github.com/sarahkittyy/brawlonline.net)), the template for (A)

- **What it is.** Rollback for Brawl / Project+ in a Dolphin fork, live with players. It forked from Brawlback and uses
  GekkoNet. The region-set design below is Brawl Online's P+ path; Brawlback itself now rewinds the whole machine (see
  "Brawlback today" at the end of this section).
- **Licences:** Dolphin part GPL-2.0+, game code MIT, launcher GPL-3.0, Rust server GPL-2.0+.
- **How a P+ match works:**
  - Each player uses the menus alone. The match is synced from the **first simulation frame**, not the first scene
    frame, because loading takes a different time on each PC. RNGs, frame counters and the task order are copied at a
    barrier.
  - Only a **region set** is saved and restored:
    - heaps by name from the live heap table;
    - every module's .data/.bss;
    - listed static ranges and exclusions;
    - the main thread's registers at the loop top.
    It is saved in 64-byte dirty granules: 45 MB of address space, ~0.15 ms per save, 0.22 ms per load.
  - Emulated time, devices and OS state are **never** rewound.
  - HLE hooks sit at the loop top, frame end and loop end. While a session runs, each loop pass runs exactly one logic
    step.
  - **Input is frame-anchored.** Brawl's pad thread raced the main loop, and that caused a rare desync.
  - The game's own render code runs in re-runs. Skipping it changed the effect heap and broke determinism.
  - The **audio clock is held** during re-runs, so sounds pause instead of being cut. Sound starts are de-duplicated by
    id, with the game's handles re-attached.
  - Desync checks: a GekkoNet checksum every frame (frame counter, RNGs, per-fighter state).
  - Tests: a sync test, a misprediction test, and a no-rollback ground truth. Pass logs replay a peer's session exactly,
    and an instruction-trace diff finds missing state.
  - A re-run frame costs ~2.8 ms.
- **Other mods.** Every other Brawl build uses **whole-machine** rollback from boot (Dolphin savestates), keyed by a
  build hash. The P+ path can't follow mods it doesn't know.
- **The lesson for us.** The region set took 21 versions, each found by a desync. Missing pieces included:
  - list heads in .bss whose nodes were rolled back (a node relinked to itself);
  - the task scheduler;
  - a camera-quake controller;
  - the stdio `FILE` table, which had to be *excluded*;
  - a GX FIFO tail sharing a granule with a heap (restoring it replayed stale GPU commands: hangs and a crash).
- **What maps to Cemu directly:** HLE hooks (Cemu has them); the session model; the region approach (it needs no OS or
  device serialisers, which Cemu lacks); frame-anchored input; one logic step per pass; holding the audio tick;
  GekkoNet; the test method.
- **What Cemu lacks that Dolphin had:**
  - dirty tracking, which Dolphin's JIT provides;
  - a deterministic GPU mode, where Cemu's Latte runs asynchronously on its own thread;
  - a deterministic timebase, where Cemu reads time from the host's `rdtsc`.
  Whole-machine rollback, Brawl Online's answer for unknown mods, would need Cemu savestates, which don't exist. We
  don't need it: the modpack is one known build.
- **Brawlback today (correction, 2026-12-03).** The paragraphs above describe Brawl Online's region set; the current
  Brawlback-Dolphin ([brawlback-team/brawlback-dolphin](https://github.com/brawlback-team/brawlback-dolphin), HEAD `abbe8f0`,
  GPL-2.0-or-later) is not a region-set design. It rewinds the **whole emulated machine** at the frame boundary:
  all of MEM1 / MEM2 (and ARAM and the locked L1 cache) as undo logs over a dirty-page bitmap, plus everything else through
  Dolphin's `DoState` with RAM excluded, so CPU, DSP, timing and devices come back exactly (`Source/Core/Core/Rollback/Rollback.h`
  lines 1-12). The GPU's registers and TMEM are kept per snapshot slot; re-run frames still parse the whole GX command stream
  and skip only host draws, copies, clears and presents (`Source/Core/VideoCommon/VideoState.h` lines 24-49). The mixer drops
  the samples re-run frames push, since they played the first time (`Source/Core/AudioCommon/Mixer.cpp` lines 261-268).
- **Brawlback lessons** for this port. Its code may be ported (Cemu is MPL-2.0 with no "Incompatible With Secondary Licenses"
  notice, so MPL 2.0 section 3.3 allows the combination; a build with ported code is then distributed under GPL-2.0-or-later
  as a whole, with its source, and the ported code keeps its copyright / SPDX lines and names its origin). Nothing is ported
  yet: 0050 is our own code.
  - **Drain before restore.** The GPU is synced and its command FIFO drained to the frame boundary, with buffered vertices
    flushed, before guest RAM is touched; a restored frame is never shown again ("showing the stale one first would flicker
    backward for a frame"). Our 0018 drain covered only what was submitted; 0050 now also waits for the command manager's
    present of the last render (run 43's one-frame flicker per rollback).
  - **Fast-drain fallback.** If waiting costs too much, the replaced frame's draws and present are dropped and the old picture
    stays on screen: a frame repeated instead of drawn wrong. It needs the frame's command buffers tagged when submitted.
  - **Skip flags positioned in the command stream**, not a global flag the GPU thread reads later (the lesson of our 0030 /
    0031 present rule).
  - **Rumble off** in sessions, since a re-run would repeat it. Smash 4 imports `VPADControlMotor`, `VPADStopMotor` and
    `WPADControlMotor`; whether it calls them in battle isn't known yet (a re-run pass's call would be dropped).

### Summary

| | (A) Cemu patch, built on (D) | (B) Smash4PC + rollback | (C) Ember-style objects |
|---|---|---|---|
| exists to build on | Cemu, GekkoNet, Brawl Online's method | Smash4PC, cafe-recomp, OpenSmash's rollback | nothing for Smash 4 |
| work (person-weeks) | 15-29 | 15-30, plus fork upkeep | 26-52+, plus per-fighter upkeep |
| main risk | Cemu re-run speed | young runtime, modpack visuals, players move platform | state coverage |
| re-run speed | ~3-10 ms a frame (estimate, to measure) | ~1-2 ms a frame (estimate) | n/a |
| exe patches / mods | unchanged | recompiled per release, built on each PC | n/a |
| players install | patched Cemu | a local build of a new program | n/a |

### Recommendation

**(A), redesigned on Brawl Online's model, with the rollback core kept host-agnostic, and an early measured gate
against (B).**

- **Why (A).**
  - Players stay on Cemu, where every modpack feature is verified.
  - The executable patches run unchanged.
  - Cemu's single-core mode gives one host thread and a natural frame boundary.
  - Brawl Online proves the method on a Smash game under emulation, with documented pitfalls and tools.
- **What changes from the current plan.**
  - Brawl Online's design replaces Slippi's as the template.
  - The snapshot is a **generous region set**: all game heaps by name, .data/.bss, cave data areas, and the update
    thread's stack. The old plan's minimal probe-found ranges are dropped, and OS / timing / device state is not
    rewound.
  - Input is frame-anchored.
  - Each loop pass runs one logic step.
  - The audio tick is held during re-runs. Rendering is not skipped in the game; host GPU work is skipped only where
    that is proven safe.
  - GekkoNet is the netcode.
  - The harness and the sync / misprediction / ground-truth tests come before netplay.
- **Borrow from Ember:** its loop rules and two-level desync checks.
- **Borrow from OpenSmash:** dirty pages through write watch, the input tape keyed by battle frame, and its input-delay
  rule.
- **Update (2026-11-30, phase 0): (B) is ruled out for now and (A) goes ahead.** Smash4PC only runs the
  executable it was built from (the user's test; "Phase 0 decision" below), so it can't host the modpack. The gate
  below is kept for the record.
- **The gate.** A cheap spike in phase 0 decides whether (B) should replace (A) as the host:
  - Measure Cemu's re-run cost per battle frame on the user's PC.
  - Try Smash4PC with the modpack's executable.
  - If Cemu's re-run frame costs more than ~8 ms (estimate: then fewer than 2 frames of rollback fit) and Smash4PC
    plays the modpack correctly, move the host-agnostic core to (B).

### Revised phase plan

| phase | what | size |
|---|---|---|
| 0 | **Measure and decide.** (1) Run probe 0001 on the user's PC (written, compile-checked). Add to it: CPU time per battle frame for each guest thread; which thread calls each pad read; whether the main loop ever runs two logic steps in one pass; Latte's writes into guest memory during a battle; snapshot save / restore timing (probe 2, patch 0002: written, compile-checked). (2) Smash4PC spike: **done, (B) ruled out for now** (it runs only the unmodified executable; "Phase 0 decision" below). (3) Measure whether (A) fits: the user's checklist `docs/rollback-phase0.md`. **Status: done** (2026-11-30): the gate passed (R about 3 ms, k = 3-4); "Phase 0 results: run 3". | 1-2 wk |
| 1 | **Determinism.** **Status: built** (patch 0003, 2026-11-30; "Phase 1" below); the user's test is `docs/rollback-phase1.md`. Forced battle seed and clock seed; the clock-based caves (biome, monsters) take the netplay seed; a battle-only virtual guest clock (`PPCInterpreter_getMainCoreCycleCounter` and alarms advance by frame count); one logic step per loop pass. Frame-anchored input at the three pad reads; the match starts at the first simulation frame behind a barrier. Test: the same input tape on two PCs, compared by a per-frame gameplay checksum, not just the RNG. | 2-4 wk |
| 2 | **Snapshot / restore and the harness.** **Status: built** (patch 0007, 2026-12-01; "Phase 2" below; run 1: the step-only re-run diverged and froze the GPU, so 0008 re-runs whole passes; run 2 hung at the first rollback, so 0009 parks the render threads; run 3 hung in the effect manager, so 0010 rewinds effects with the battle; run 4 played the first rollback through, with the match clock off by 2, and Cemu died at the second, so 0011 adds crash reports, a GX2R guard and a hunt for the clock's source; run 5 placed the clock's jump in the step and Cemu's death in its recompiled code, so 0012 adds the area after the effect heap to the snapshot, watchpoints and crash dumps; run 6 crashed on 0012's watchpoints before any rollback, so 0013 drops them, puts the whole animation heap in the snapshot and traces one step in the interpreter; run 7 fixed ground, but the trace never ran and the second rollback crashed on its draw side, so 0014 keeps the recompiler out of traced passes and traces the pass after each of the first two restores; run 8 named the clock's writer and crashed again in the untraced second re-run pass, so 0015 follows the clock's value back through the pass and traces the whole re-run batch; run 9 traced both to bytes left out as stale GPU command memory, so 0016 scopes GPU command memory to the battle and to the bytes a display list used; run 10 fixed the clock and crashed at the fourth rollback on a stale sound handle, so 0017 keeps sound handle references consistent across restores); the user's test is `docs/rollback-phase2.md`. Region set as data: heaps by name from `MEMCreateExpHeapEx`; RPX .data/.bss; cave data areas from the patch tools' claimed regions; the update thread's stack above the loop; the main thread's registers at the loop top. Exclusions only by proof: GX2 command-buffer rings, OS objects, stdio, sound. Dirty tracking through write watch / page protection on MEM2 (MEM1 compared in full). A headless harness mode the user can run: a sync test (restore N back every frame), a misprediction test, and a no-rollback ground truth, each logging checksums, pass logs and the first differing bytes. | 4-8 wk |
| 3 | **Re-run path.** Re-run frames run all guest code; Latte completes sync and timestamp work deterministically but skips draws for non-presented frames, if proven safe; Cemu's AX frame tick is held during re-runs; nus3 sound de-dup or stop hooks. Measure k frames per 16.7 ms. | 3-5 wk |
| 4 | **Netplay.** GekkoNet session; input tape keyed by battle frame; input delay from measured RTT (OpenSmash's rule as a start); per-frame checksum, desync report with a dump; executable and gameplay-file hash check before connecting; direct IP with hole punching, relay later; a small UI. | 3-6 wk |
| 5 | **Hardening.** Final Smash and item loads mid-match (Brawl Online ran the countdown without rollback for the same reason: the loader streams into the heaps); every stage, the Minecraft world; a sync test in the release checklist for every new fighter or cave (a `port_check`-style rule: a cave's writable state must be declared). | 2-4 wk |

If the gate picks (B), phases 1, 2 and 4 keep their tests and the core. The snapshot moves to OpenSmash's thread-parking
design, and phase 3 becomes skipping presentation callees by symbol.

## Design (Cemu, after the 2026-11-30 comparison)

The battle state is saved at the frame boundary as a region set of guest memory, with emulated time, devices and OS
state never rewound. This is Brawl Online's region mode, which descends from Slippi's partial-RAM snapshots. Frames are
re-run from it with corrected inputs:

1. **Same start.** Both sides load the match themselves; menus and loading aren't synced, so their timing can differ.
   The netplay layer forces the same battle seed, clock seed and match settings, and starts exchanging inputs at the
   battle's first *simulation* frame (Brawl Online: loading took 36-50 fields depending on the PC).
2. **Inputs.** Each side sends its pad state per frame with a few frames of input delay. Cemu writes the agreed inputs
   at the game's controller reads (`VPADRead`, `KPADReadEx`, `HPADRead`: each is called from one place in the game),
   anchored to the battle frame rather than to whenever the reading thread runs.
3. **Rollback.** At each frame boundary Cemu saves the region set's dirty pages. When a remote input differs from the
   prediction, Cemu restores that frame and re-runs the frames since, with the audio tick held and presentation skipped,
   then continues.
4. **Desync check.** Both sides hash the gameplay state every frame (GekkoNet checksum) and compare.
5. **Same files.** A hash of the executable and the gameplay files is exchanged before connecting.

## What the game gives us (cross_f.rpx: vanilla and the modpack's)

| thing | where | notes |
|---|---|---|
| RNG | `0x105759C0`: 4 x xorshift128 (16 bytes each) | instance 0 = the battle's, instance 1 = the clock-seeded one (menus, our biome / monster picks, and the battle too: run 1, re-seeded from the clock at each battle start); `0x024F6BE8(n)` = instance 1 `% n`; the battle code steps instance 0 inline in hundreds of places |
| battle seed | `0x02D87E00(r4 = seed)`: `lis r3, 0x1057; addi r3, r3, 0x59C0; b 0x0337413C` | seeds instance 0 (`0x0337413C`: sead-style init with `0x6C078965`) and re-seeds instance 1 from the clock; called from 4 places (`0x0285BD8C`, `0x02FB82E4`, `0x02FDA3B8`, `0x02FF6A0C`: the match setups of the different modes) with the seed from the match settings |
| clock seed | `0x033740D8()` | `OSGetTime` -> calendar -> a seed; used by `0x0337413C` and by the instance 1 re-seed `0x0337436C` (called from 6 places) |
| controller reads | `VPADRead` at `0x03370884` (in `0x03370848`), `KPADReadEx` at `0x03371D84` (in `0x03371CF4`), `HPADRead` at `0x0345867C` (in `0x03458640`) | each function is a virtual method (vtables `0x10199C1C`, `0x10199C94`, `0x101A5B24`); in Cemu all three are host functions (HPADRead has no Cemu implementation). Which thread calls them: probe 2 logs it (phase 0, `pad ...` lines) |
| threads | 13 `OSCreateThread` sites | named: `core0_scene_render`, `Audio output`, `MP4 TV Play`, `MP4 Manager`, `nus::AXInitThread`, `nus::DeviceUpdateThread`; 6 more named at run time. The update thread's stack is outside `0x10000000`-`0x8FFFFFFF` in Cemu (docs/native-notes.md, ACMD threads) |
| time | `OSGetTime` 36 call sites, `OSGetSystemTime` 17, `OSGetTick` 1; 821 inline `mftb` | in Cemu every one of these (and alarms, sleeps) reads `PPCInterpreter_getMainCoreCycleCounter()` = the host's clock |
| heaps | `MEMCreateExpHeapEx` 8 sites, `MEMAllocFromExpHeapEx` 62; MEM_ARENA_2 (`0x03374F38`) and its getters (docs/native-notes.md) | the region set takes the battle's heaps by name; the probe's map of memory written during battle sizes it |
| cave state | grown `.text` holds writable data (e.g. `ACC_CACHE` `0x04B97000`, `THREADS` `0x04B98000`), and caves use other claimed regions | has to be in the region set; new caves must declare theirs |
| other network | `nn_uds` (local wireless), `nsysnet`, `nlibcurl` imports | the game's own online (Pia) isn't used by this |

## What Cemu gives us (commit 29f2f1f)

- **Game hooks.** `GamePatch.cpp` already writes HLE opcodes (`(1 << 26) | index`) into some games' code at load. The
  recompiler ends a block at an HLE opcode and continues at whatever instruction pointer the host function leaves (the
  next instruction, or LR). The probe hooks the battle seed and the clock seed this way; the frame-boundary and
  snapshot hooks will too. This is Brawl Online's hook model in Dolphin.
- **Time.** One function, `PPCInterpreter_getMainCoreCycleCounter()`, is the source of all guest time (`mftb` in
  recompiled code calls `OSGetSystemTime`). A deterministic clock goes there.
- **Threads.** In single-core mode (Smash 4's default profile), all guest threads run on one host thread, switched by
  cycle counts. That makes a frame-boundary snapshot simpler, as Dolphin's single core did for Brawl Online.
- **Memory.** MEM2 is one committed 1 GiB block at guest `0x10000000` (`memory_base + addr`), so a snapshot is plain
  copies of guest ranges. There is no dirty tracking: we add it with OS write watch or page protection, as OpenSmash
  does on Windows. Not yet checked in Cemu's source: whether the recompiler's fast-memory path permits it.
- **Missing.** No savestates: draft PR #953, unmerged since 2023, is the only attempt. Nothing skips GPU work. Latte
  runs asynchronously on its own thread and writes back into guest memory. AX frames run on host timing. All of these
  are ours to add or tame.

## Phases

Replaced by the revised phase plan above.

### Phase 0 status (2026-11-30)

- **Probe 0001** (`cemu/patches/0001-smash4-rollback-probe.patch`): **run 1 done** (2026-11-30, two matches;
  "Phase 0 results: run 1" below). **The fixed-seed pair A2 / A3 is done** (2026-11-30, with 0002 switched off;
  "Phase 0 results: run 2" below): the match repeated.
- **Probe 2: run 3 done** (B1 / B2, 2026-11-30; "Phase 0 results: run 3" below). R = 2.9 ms in a match, 3.4 ms in
  Training: **the gate passes, (A) as planned, phase 1 starts.**
- **Probe 2** (`cemu/patches/0002-smash4-rollback-probe2.patch`, on top of 0001; `cemu/README.md` "Probe 2"):
  - What it adds: per battle logic step (HLE at `0x02BF2544`), the host CPU time and emulated cycles of every guest
    thread, from Cemu's scheduler; logic steps per `VPADRead(0)` and per `GX2SwapScanBuffers`; the threads calling the
    game's VPAD / KPAD / HPAD wrappers (HLE at their entries); every Latte (and vsync timer) write into guest memory,
    by kind; snapshot save / restore timings of the battle-written MEM2 blocks (restored into a scratch copy only),
    and the 4 KiB pages one frame writes.
  - Checked here: it applies after 0001 at 29f2f1f, also through the workflow's own apply step; all 13 changed files
    compile (g++ syntax check against Cemu's headers). The hook sites' first words were read in four of the modpack's
    executables (all `mflr r0`); the probe also accepts `stwu r1` and a cave's `b` there.
  - Its first version built on GitHub's Windows runner with MSVC (Actions run 46406230906: apply, configure, build,
    package and upload all passed). Not run yet.
  - Revised after run 1 (before anyone ran it):
    - RNG instance 0 / 1 change counts per step;
    - a census of who steps RNG instance 1 and who calls the two `OSGetTime` helpers;
    - write attribution by thread over one logic step every 1800;
    - frame / unit / user heap and large default-heap block logging.

    The revision is syntax-checked here and built with MSVC on Actions (run 46411401530, artifact
    `cemu-smash4-windows-x64`, all steps passed). Not run yet. Part B of the checklist runs it.
- **Smash4PC:** ruled out for now (below).

### Phase 0 decision (2026-11-30): (A), the Cemu patch

**(B) via Smash4PC is ruled out for now.** It can't host the modpack's executable changes. Re-opening it would mean
recompiling our own RPX with its toolchain: in effect a fork, and a project of its own.

- **The user's test.** The Smash4PC release refuses the modpack's `cross_f.rpx` and only runs the unmodified v304
  one.
- **Why (source read 2026-11-30, `main` at f145e7f, v0.1.2).** Smash4PC is ahead-of-time: the release's `smash.exe`
  *is* the vanilla executable's code, translated to C++ and compiled. At start-up `runtime/src/loader.cpp` hashes
  the RPX it finds (SHA-256). It stops with "this RPX is not the executable the port was generated from" unless the
  hash equals the one the translator stamped into the build (`cafe_program_info.rpx_sha256`). Bypassing the check
  would run the vanilla code over our data: our patched words and caves would never run. It is not a version or
  title check, and not a size check.
- **Its mods are data only.** `content\` mods (Sm4shExplorer packs, SDCafiine folders, Cemu graphic packs' content)
  are layered over the game's files (`--mod`). A mod's `code\cross_f.rpx` would only meet the same hash check. Its
  README says nothing about executable patches, and Cemu graphic packs' `patches.txt` code patches have no
  equivalent there.
- **The modpack's executable changes are all in its RPX.** The installed `cross_f.rpx` (`INSTALL_TO_code`) carries
  them:
  - the patched words;
  - `.text` grown to the code region's end, with the caves and their run-time data in it;
  - the raised `textSize`;
  - the moved relocations.

  Sm4shCloneTool's Aroma plugin and Cemu graphic pack are alternative deliveries of the same patch, not extra layers
  (`docs/sm4shclonetool.md` 1.5). No cave writes code at run time (no `icbi` / `ICInvalidateRange` in the tools).
- **What re-opening (B) would take.** A local recompile is mechanically possible: `tools/windows/build-smash.ps1
  -Rpx <our cross_f.rpx>` runs the translator with `--any-rpx`. That flag skips its own hash check, which names
  Tekken Tag 2's executable, and turns off the hooks keyed to it. The build needs a Windows toolchain (llvm-mingw,
  Ninja, CMake, Python) and ~16 GB RAM, and has to run again on every player's PC for every executable release. It
  is untried on a modified executable and has concrete risks:
  - **Stripped symbols.** Smash 4's RPX has 832 function symbols, only one of them sized. Every body is found from
    gaps, `bl` targets and relocations.
  - **Unreachable caves.** A cave reached only through a pointer we wrote into data (a vtable entry, e.g.
    `tools/trait_badge_test.py`'s panel hook) carries no relocation. The translator doesn't make it an entry, and an
    indirect call into it fails at run time.
  - **Data in the grown `.text`.** The marker block, `ACC_CACHE`, `THREADS` and the caves' tables sit among the
    code.
  - **Visuals.** A new renderer that has never drawn the modpack's custom effects.
  - **Rollback on top.** Rollback would still have to be added to a young runtime with truly parallel guest
    threads.

  The earlier gate (R over ~8 ms *and* Smash4PC running the modpack) can't open (B) as it stands.

**Phase 0 goes ahead with (A).** Brawl Online's design, as planned above. The checklist keeps only the Cemu probe
sessions:
- part A, with the 0001 build the user already has;
- part B, with the new 0001 + 0002 build.

### Phase 0: what the results decide

With (B) off the table, the measurements decide whether (A) proceeds as planned, needs changes, or needs a rethink.

**R**, the re-run cost of one battle frame in Cemu, is B1's `[step N] 60 steps: ... guest threads C / D ms` line:
- Average C over the match, leaving out the first 600 steps (Cemu's recompiler is still translating new code then).
- Also note D, the worst single step.
- C is all guest threads' host CPU time per logic step. It's what re-running a frame costs, since a re-run runs all
  the game's code. Host GPU work (Latte's thread) isn't in it; re-runs can skip draws.
- A rollback of k frames also restores memory: S, from the `1-frame dirty` copy time times k, or the `snapshot
  timing` restore time as an upper bound.

**Frames of rollback that fit in one 16.7 ms frame:** k = floor((16.7 - R - S) / R). With S around 0.5 ms:

| R | k |
|---|---|
| 3 ms | 4 |
| 4 ms | 3 |
| 5 ms | 2 |
| 8 ms | 1 |

**What R decides.**
- **R up to ~5 ms (k >= 2):** (A) as planned; phase 1 starts.
- **5-8 ms:** (A) works with 1-2 frames of rollback and more input delay online. Before phase 1, look for savings:
  - which threads the re-run really needs (the per-thread lines);
  - restoring only the dirty pages;
  - skipping host GPU work in re-runs.
- **Over ~8 ms (k <= 1), or B1's average wall time per step over 16.7 ms in single-core mode (the game slows
  down):** stop and rethink with the user (below).

**What each line tells us.**

| line | what it shows | how it changes the plan |
|---|---|---|
| `[step N] 60 steps: ... guest threads C / D` | R (above) | how much rollback fits |
| `per thread over the last 600 steps` | which threads cost time each frame | if threads other than the logic step's (`core0_scene_render`, the ACMD threads, sound) take a large share, all of them must be in the re-run and the snapshot; with one dominant thread, Brawl Online's one-thread model fits |
| `steps per VPADRead(0) / per swap` histograms and `K logic steps since the last ...` | whether a main-loop pass ever runs 0 or 2+ logic steps | all in the `1:` column: phase 1's "one step per pass" is already true. 2+ under load: phase 1 must force one step per pass (Brawl Online did) |
| `pad VPADRead / KPADReadEx / HPADRead ... the logic step's thread / NOT` | whether input is read on the loop's thread | on it: inputs can be fed at the read. NOT on it: the read races the loop (Brawl Online's rare desync), and inputs must be anchored to the battle frame (phase 1) |
| `gpu writes KIND` | what Latte writes into guest memory during a battle, and where | timestamps, fences, semaphores, register shadows and the flip counter in GX2 / OS memory: kept out of the snapshot or made deterministic (phase 3). STRMOUT_DATA, TEX_READBACK or SURFACE_* inside the battle's written blocks: the GPU feeds game state, and re-runs must complete that GPU work deterministically (a larger phase 3) |
| `snapshot timing` | save / restore time of the whole written region on this PC | a few ms or less: plain copies are fine for phase 2's first cut. Tens of ms: dirty tracking is required from the start |
| `1-frame dirty` | how much memory one frame writes, and its copy time | this sets S. Over ~2 ms per frame: S eats the budget, so a finer region set or tracking is needed |
| 0001's `rng0 / rng1` in A2 vs A3 | whether a fixed-seed CPU match repeats | equal: a good start for phase 1. Different: note the first differing read and the `time reads` near it. This sizes phase 1 (virtual clock) |

**Stop and rethink** (with the user, before phase 1) when:
- R is over ~8 ms, or the game can't hold 60 in single-core mode. Options:
  - delay-based lockstep in Cemu instead of rollback;
  - rollback with a 1-frame window and more input delay;
  - making the re-run cheaper (fewer threads re-run, host GPU work skipped);
  - (B) re-opened as our own recompile of the modpack's RPX (above), knowing its cost.
- The GPU writes game state every frame (above) **and** R is borderline. (A)'s cost grows by a deterministic-GPU
  project.
- The battle-written region is most of MEM2 (over ~600 MiB), or one frame dirties more than ~32 MiB. The region-set
  design needs rethinking before phase 2.
- The probe's logic-step hook never fires in a battle (no `[step N]` lines), or the probe crashes the game. The
  probe gets fixed and re-run before anything is decided.

### Phase 0 results: run 1 (0001, 2026-11-30)

**The run.** Ryzen 7 9700X, RTX 3080, Windows 11; Smash 4 USA v304; single-core recompiler; graphic packs at 4K. Two
matches, DK vs Mario, 1 stock:
- Battlefield: seed `0x3238434a`, reads 3636-8436, about 80 s;
- the Minecraft World: seed `0xacd014ad`, reads 9106-12106, about 48 s.

Both seeds came through `0x02FF6A0C` (one of the four match set-ups). The log is the user's; nothing from it is
checked in.

**Frame time.** 16.6-16.7 ms average in battle. That's the 60 fps cap, so there's no reading of headroom. The maxima
(up to 100 ms) are loading and 0001's own 1 GiB hash every 10 s. R needs probe 2.

**Determinism sources found.**
- **RNG instance 1 is battle state.** At each battle start the battle seeding re-seeds it from the clock (`clock seed
  taken`, caller `0x033741B0`, inside `0x0337413C`). It then changed in 75 of 79 one-second samples (Battlefield) and
  42 of 48 (Minecraft World), against 19 of 83 in menus.
  - Phase 1 must force instance 1's seed at the battle start, with the battle seed. `CEMU_SMASH4_CLOCKSEED`
    already does it for tests.
  - The snapshot must include all four instances (`0x105759C0`-`0x105759FF`).
  - A static scan of the code found 93 inline steps of instance 1 (stores into `0x105759D0`-`DF` after `lis
    0x1057`; 40 of them in `0x0230xxxx`-`0x0239xxxx`) and 13 calls to its helper `0x024F6BE8` (instance 1 % n).
    Probe 2's census now hooks them all to find which run in battle and on which thread.
- **Time.** The same reads every frame, menus and battle alike:
  - about 45 `OSGetTime` per frame through `0x033FB734`, a helper that scales ticks by 32000 / 31250 (to
    microseconds or similar);
  - 4 per frame through the NU library's timer object (`0x04AE185C`; the read is the virtual call at `0x04AE1880`);
  - `OSGetSystemTime` from the sound device code (`0x03699D80`, `DC4`, `0x0369AB20`, `AB68`, `0x0369D404`:
    nus::DeviceUpdateThread's), and from `0x036F4F8C` / `FD4` once a frame.

  A constant ~45 per frame looks like timing / profiling, but whether battle logic reads any of it is open. Probe 2's
  census lists the callers of both helpers. A caller in the battle step means the deterministic clock of phase 1 is
  required, not just nice to have.
- **Threads at the battle start** (31):
  - Cafe OS's own;
  - ResourceSystem (2 reading, 2 dividing, check-modified, compaction);
  - NU::CommandManager and NU::CPUSkinningManager (`0x04AE1E20`);
  - `core0_scene_render` (`0x0330218C`);
  - 3 MultitaskEngine;
  - GsbResourceManager;
  - nus::DeviceUpdateThread and nuscFileAsyncRequest;
  - SaveStorage, NetConnect, nfp_thread, 2 lib::net::SubUpdater, GX2 event callback.

  MultitaskEngine and CPUSkinningManager may run battle-related work off the main thread; probe 2's per-thread times
  and write attribution will show it.

**Region-set candidates** (64 KiB blocks changed between the 10 s samples during the battles):
- 27 MB in all for the Battlefield match, 31 MB for the Minecraft World, 39 MB for both.
- 20 / 27 MB of it changed in every sample.
- Layout from the executable's sections and the heaps the probe logged.

| range | written in battle | what it is (best reading) | in the snapshot? |
|---|---|---|---|
| `.data` / `.bss` `0x102F6C00`-`0x10CFAAD4` | 0.6 MB: `0x10420000`-`0x104A0000`, `0x10550000`-`0x10580000` (the RNGs), `0x10CD0000`-`0x10D00000` | game globals, the RNGs, OS thread objects (`core0_scene_render` at `0x10490C78`) | yes (Brawl Online: every module's .data/.bss) |
| root heap `0x11039068`-`0x19A00000` (`0x03374518`, at boot) | 8.8-9.4 MB, including a solid 4.3 MB `0x111B0000`-`0x115F0000` (the ResourceSystem thread objects at `0x111B62C0`, NU::CommandManager at `0x115C6E20`, probably with their stacks) and `0x12D10000`-`0x12DC0000` (the battle sub-heap `0x12D2FF80`, `0x1C2000`) | the game's main heap: thread stacks, system objects, battle sub-heaps (8 MB `0x11A78500` and `0x12D2FF80`, made by the NU heap code `0x04A49AC4` at each battle start) | yes, by heap; the thread stacks above the loop are needed anyway |
| NU heaps `0x19A00000` (2 MB), `0x19C00000` (14 MB) | 0.6 MB | NU middleware (graphics) | probably rendering; decide after attribution |
| `0x36600000`-`0x42220000` | 11 MB (Battlefield) / 16 MB (Minecraft), much of it only in some samples | no logged heap; the NU::CPUSkinningManager thread object is at `0x3D2B2080`, so at least part is NU's | likely rendering (skinned vertices, effect buffers) that the game rewrites each frame from battle state. Re-runs regenerate it, if so. Probe 2 logs the frame / unit / user heaps and large blocks that would name it |
| battle heap `0x47E00000`-`0x4BA00000` (60 MB, `0x04A49AC4`, at each battle start and at the results) | 2.2-3.1 MB | battle objects (fighters, items, effects: to confirm) | yes |
| `0x4BA00000`-`0x4BD60000` | 1.6-1.8 MB | right after the battle heap; unknown | to identify |
| `0x4E800000`-`0x4E970000` (`nuscFileAsyncRequest` at `0x4E822550`; heap `0x4EB00000` from boot after it) | 1.1-1.4 MB | nus sound | **no**: sound is held and de-duplicated, not rewound (Brawl Online) |

Even the generous set (everything written) is ~40 MB, the size Brawl Online saves in 0.15 ms with dirty granules.
Plain copies of it should take a few ms on this PC (probe 2's `snapshot timing` measures it). The per-frame dirty set
decides S.

**What the 0002 build must now confirm** (checklist part B):
1. R: the `guest threads` time per step, and which threads it's in.
2. Which of the 93 + 13 instance-1 steps run in battle, and on which thread (`census RNG1`).
3. Who calls `0x033FB734` and `0x04AE185C` during a battle (`census time helper` / `NU timer`), and whether any
   caller is battle logic.
4. Who writes the 4.3 MB block, `0x36600000`-`0x42220000` and `0x4BA00000`+ (`write attribution`), and what
   allocated them (`heap create kind 1-4`).
5. Pad threads, steps per pass, Latte's writes, snapshot and 1-frame dirty timings (as before).

### Phase 0 results: run 2, A2 / A3 (2026-11-30)

**The runs.** The same PC and settings as run 1. The new build with `CEMU_SMASH4_PROBE2_OFF=1` (so 0001 alone),
`CEMU_SMASH4_SEED=0x12345678`, `CEMU_SMASH4_CLOCKSEED=0x9ABCDEF0`. Smash, 1 minute, items off, Battlefield, CPU 9
Mario vs CPU 9 Link, no inputs, the modpack installed. Both runs logged the same game seed (`0xf4cd4f26`, from
`0x02FF6A10`) before the probe forced it, and both clock-seed reads were forced. The user watched both: the CPUs did
the same things.

**How they were compared.** The probe prints RNG instances 0 and 1 every 60 pad reads. The values are the raw
xorshift128 state (four words; standard Marsaglia step `t = x ^ x<<11; w' = w ^ w>>19 ^ t ^ t>>8`, checked on the
logs), not a hash. Each sample was turned into its draw count since the battle start by stepping the generator. The
two runs' samples fall on different battle frames (the battle started 11 reads apart in the 60-read cycle), so
their draw counts were merged by battle frame and checked for order.

**Result: the battle repeated.**
- RNG instance 0 (the battle RNG): every sample of both runs lies on the same stream, in a consistent order (204
  samples, no conflict). Both runs drew **25,524** numbers by the match end, which is at the same battle frame
  (about 4,010 frames after the seed) in both.
- RNG instance 1 (re-seeded from the forced clock seed at the battle start): also consistent, and **2,942** draws by
  the match end in both.
- Different counts would have meant different decisions. The same count over a whole CPU match, with every
  intermediate sample consistent, means the CPU match took the same path. So with both seeds forced, the ~45
  `OSGetTime` reads per frame and the other time reads don't change a CPU battle's course, at least here.

**What this doesn't show yet.**
- It's draw counts, not a full memory compare. 0001 samples on absolute read counts, so its `MEM2 changed` figures
  land on different battle frames in the two runs and can't be compared. Phase 1's checker should snapshot
  relative to the battle start and compare the battle region byte for byte.
- No human inputs: input timing (the pad-read race) is phase 1's.
- Times between frames vary (one run had a longer menu), so the time reads' callers still need probe 2's census
  before phase 1 decides how much of the virtual clock it needs.

**For the plan.** Phase 1's determinism work starts from a good place: forcing the battle seed and the clock seed at
the battle start is enough for a repeated CPU match. Part B (probe 2) still decides R and the rest.

### Phase 0 results: run 3, B1 / B2 (2026-11-30): the gate passes

**The runs.**
- The same PC and settings as the earlier runs.
- The new build with 0001 + 0002 both on: all hooks `on`, census 3 of 3, 92 inline RNG1 steps hooked.
- B1: a 2-minute timed match, DK (the user) vs a CPU Mario, about 7,440 logic steps. It ran on Battlefield because
  the Minecraft World picks a random layout.
- B2: about a minute of Training as DK on Battlefield (3,840 steps).
- Neither run needed `CEMU_SMASH4_SNAP=0` or `ATTRIB=0`.

**R, the re-run cost of one battle frame** (`guest threads`, all 60-step blocks after the first 600 steps):

| run | R average | median | 60-step averages (min - max) | worst single step |
|---|---|---|---|---|
| B1 match | **2.89 ms** | 2.88 | 2.16 - 3.71 | 4-6 ms in play; 25-50 ms only at the match end and in the probe's own pauses |
| B2 Training | **3.41 ms** | 3.38 | 3.05 - 3.86 | 6.2 ms |

The game holds 60 in single-core mode (wall time 16.5-16.7 ms per step).

**Per thread** (host CPU ms per step, averages of the 600-step reports, B1 / B2):
- `Default Core 1` (runs the logic step and all three pad reads): 1.39 / 1.91;
- `nus::DeviceUpdateThread` (sound): 0.85 / 0.82. Phase 3 holds sound during re-runs, so this probably drops out of
  R;
- `NU::CommandManager` (does the `GX2SwapScanBuffers`): 0.36 / 0.38;
- `core0_scene_render`: 0.28 / 0.29;
- everything else: under 0.03.

The logic step's own thread is about half of R. Without the sound thread R is about 2.0-2.6 ms.

**Memory.**
- **The battle-written region:**
  - 21-30 MiB in 120-160 ranges (the results screen writes 95 MiB, outside the battle);
  - once warm, saving it takes 1.1-1.4 ms and restoring it 0.9-1.6 ms (2-4.5 ms on the first pass), at 21-30
    GB/s.
- **One frame's writes:**
  - 880-980 4 KiB pages (3.5-3.9 MB in about 320 runs);
  - copying them takes 0.13-0.16 ms to save and 0.14-0.18 ms to restore.
- So **S is about 0.15 ms per frame rolled back.** Plain copies would already fit; dirty tracking only makes it
  cheaper.

**Frames of rollback per 16.7 ms frame**, k = floor((16.7 - R - S) / R), with S = 0.5 ms as a margin:
- R = 2.9 ms (the match): **k = 4**;
- R = 3.4 ms (Training): **k = 3**;
- R about 2.3 ms with sound held: k = 6.

**The rule says: (A) as planned. Phase 1 starts.**

**The other lines.**
- **Pads.** `VPADRead`, `KPADReadEx` and `HPADRead` are all called on the logic step's thread, each from one caller
  (`0x03372138`, `0x03371210`, `0x03458454`). That's about 1, 7 and 8 calls per step. Inputs can be fed at the
  reads, and Brawl Online's input race doesn't apply.
- **Steps per pass.** Almost always 1. Passes of 2 (rarely 3) logic steps come only right after a stall: the
  probe's own pauses and loading. The game catches up after a long frame. Phase 1's "one step per pass" is needed
  so a slow frame can't change the frame count.
- **What the GPU writes into guest memory.**
  - Timestamps (`EOP` / `BOP`), `MEM_WRITE` fences / semaphores in GX2 / OS memory (`0x0E46xxxx`, `0x0E4Exxxx`) and
    `FLIP_COUNT` (`0x0ED2xxxx`).
  - Register shadows at `0x36600000`-`0x3660FFFF`.
  - Stream-out: `STRMOUT_SIG`, about 400 KB per step, into `0x36E30000`-`0x38EBFFFF`, plus `STRMOUT_OFFSET`.
  - No `TEX_READBACK`. One `SURFACE_RAMCOPY` in each run: at the results screen in B1 (72 KB at `0x41CE0000` /
    `0x41D30000`), once in B2 (16 KB at `0x42510000`).
  - So the GPU doesn't feed battle state every frame. Its writes land in the `0x366xxxxx`-`0x42xxxxxx` area that
    run 1 couldn't name. The write attribution agrees: there, the writers are `core0_scene_render` and
    `NU::CommandManager`. That area is rendering output, to keep out of the snapshot (phase 2 proves it by sync
    test). The fences / timestamps stay out too (phase 3).
- **Who writes what** (one step every 1800):
  - `Default Core 1`: about 3 MB per step: `.data` / `.bss`, the root heap, the battle heaps;
  - `core0_scene_render`: 1.2 MB, and `NU::CommandManager`: 0.85 MB, mostly in the rendering area above, plus
    `0x113B0000`-`0x113E1FFF` (CommandManager's, in the root heap);
  - Cemu's host threads: 32 KB.
- **RNG instance 1.** None of the 92 inline steps ran in a battle, and the census helper `0x024F6BE8` logged no
  calls. Yet the state changed in 1-8 of every 60 steps. Something else steps it: code through a pointer to the
  instance, or a generic `rand(instance)`. Forcing its seed at the battle start (as in A2 / A3) is still enough for
  determinism. Phase 1's checksum catches it if not.
- **Time reads.** About 45 per step, all on the logic step's thread, through `0x033FB734`, which turns `OSGetTime`
  ticks into microseconds (`* 32000 / 31250`; phase 1's reading: nanoseconds, see "Phase 1"):
  - `0x0336FD3C`-`0x033700C0` (12 + 12 + 12 + about 2.3 x 4 per step) and `0x0337023C`: the pad layer. It compares
    each pad's button masks with the last ones and stores the time a change happened, then divides the elapsed time
    by 1000 into ms (`0x04AE0C1C` is a 64-bit divide). **Button hold times are measured in real time.**
  - `0x033FA71C` / `0x033FA774`: the main loop timing its own frame. It times the step (the virtual call before it)
    in ms and stores it at `-0x4570(r28)`. That is very likely what makes the loop run 2 steps after a stall.
    (Phase 1's reading: it isn't. The value is in microseconds and feeds a frame-time switch at `0x0208F744`; the
    2-step passes come from a vsync counter. See "Phase 1".)
  - The NU timer (`0x04AE185C`): 4 per step, from `core0_scene_render` / `NU::CommandManager` (render).
  - Phase 1's virtual clock must cover the logic thread's `OSGetTime` during a battle: hold times and the loop's
    frame timing then come from the frame count. A2 / A3 (no inputs) couldn't exercise the hold times. Phase 1's
    input-tape test does.

## Phase 1: determinism (patch 0003, 2026-11-30)

**Status:** written, compile-checked here, built with MSVC on Actions (run in "Phase 1 status" below). Not run yet.
The user's test is `docs/rollback-phase1.md`: record a match (DK vs a CPU Mario, Battlefield) to an input tape,
replay it twice, compare the per-frame checksums. The patch's settings and log lines: `cemu/README.md`,
"Determinism (0003)".

### What the code reading showed (2026-11-30)

Read in the vanilla v288 executable; the modpack's installed `cross_f.rpx` has the same bytes in every function
below (the main loop, the frame pacer, the pad wrappers, the time helper, the pad layer), and the same `.data` /
`.bss` layout.

**The main loop** (`0x033FA64C`, on 'Default Core 1'). One pass:
1. `0x033FA718`: the frame's end time (`0x033FB734`); end - start through the stopwatch's vtable (`0x1019E458`,
   +0x24 returns the elapsed ns) / 1000 into `0x1042BA90` (so microseconds, not ms).
2. `0x033FA770`: the next frame's start time, into `8(r1)`.
3. `0x033F3868`: the frame pacer's update (below).
4. The framework's virtual +0x2C (probably the drawing side).
5. `0x033F3BAC` (steps for this pass, `0x1042B9A4`), then that many scene steps: the framework's virtual +0x14 at
   `0x033FA7E4`. The battle logic step `0x02BF2544` runs inside one (called from `0x02FF4F50`, gated by
   `0x02FEFDD0(8)`, probably the pause flag).
6. While `0x033F3AA8()` returns 1: one more scene step (`0x033FA850`), counted at `0x1042B9A8`.
7. ProcUI messages, then back to 1.

**What decides the steps per pass** (the frame pacer, globals `0x1042B994`-`0x1042B9CA`):
- The planned steps `0x1042B9A4` come from an accumulator against the mode's rate (`0x033F3758` sets the rate
  `0x1042B998` and the vsync interval `0x1042B9B0` for 7 modes: rate 60, 60, 40, 90, 120, 180, 240, interval 1 except
  mode 1's 2; on average rate x interval / 60 steps per pass). That's arithmetic only, no clock: in the normal mode
  it's 1 every pass.
- The extra steps: `0x033F3AA8` returns 1 while catch-up is on (byte `0x1042B9C9`, set through `0x033F3840` by the
  match set-ups among others), the pass has run fewer than 2 steps, and the **vsync counter** `0x1042B9C4` is at
  least the planned steps. `0x033F3B24` takes one off the counter per extra step.
- The vsync counter is raised by `0x033F3B78`, which counts only event 2 (GX2's vsync event). Its address goes
  into the framework's init parameters at `0x0332BD5C`, and `GX2SetEventCallback(2, ...)` at `0x036F5264` registers
  the vsync callback from such parameters (the link between the two wasn't traced). `0x033F3868` resets it each pass
  (to vsyncs - interval; to -interval past 5; to 0 when passes keep running 2 steps and stay behind for more than 10
  in a row). In Cemu the vsync event comes from the host's vsync timer: real time.
- So **the catch-up after a stall comes from vsyncs, not from `OSGetTime`**. Run 3's guess (the loop's frame time
  at `-0x4570(r28)`) was wrong, and the virtual clock alone would not stop the 2-step passes. 0003 makes
  `0x033F3AA8` return 0 during a battle; the planned steps stay 1 without help.
- Other readers of the pacer, all constant once each pass runs one step: the steps per pass (`0x033F3BAC`, read by
  `0x028801D0`, `0x028D57CC`, `0x028F98B4`, `0x028F9980`, `0x028F9CB0`), the "catching up" flag (`0x033F3BC4`, read by
  `0x023A7DDC`), planned + extra (`0x033F3BB8`, read by `0x02483A24`, `0x025B01CC`, `0x03422F80`).

**What the time reads on the logic thread do** (run 3's ~45 per step through `0x033FB734`):
- `0x033FB734` returns **nanoseconds**: `OSGetTime x 32000 / (bus clock / 4 / 31250)` (= 1989). The 64-bit product
  wraps for real dates (every ~107 days of clock); that's the game's own quirk.
- **The pad layer** (`0x0336FD00`-`0x03370084`, `0x0337020C`): per button group, a stopwatch (`{s64 start; s64
  elapsed; vtable}`) restarted when the group's buttons change, its elapsed ms compared with a first delay (+0x74)
  and a repeat interval (+0x78) to set a key-repeat mask (+0x70). Menu-style key repeat, measured in real time.
- **The main loop's frame time** `0x1042BA90` (µs) has one reader, `0x0208F744` (through `0x033FB600`): a
  frame-time switch in some object (flag +0xB23 toggled by `0x0208BD50`, a counter at +0xB24, thresholds at
  [+0xB48]+0x104 / +0x108 / +0x10C). Real frame times can flip it at different moments in different runs; what it
  switches isn't known yet. With the virtual clock every frame takes exactly 16,666 µs.
- `0x1042BA94` counts passes since boot; `0x02A48DF8` / `0x02A49908` read it only to notice a new pass (they flip a
  double-buffer bit).
- The clock seed `0x033740D8` reads `OSGetTime` directly (forced by the seed settings).
- The NU timer `0x04AE185C` (`OSGetTime` through a virtual call at `0x04AE1880`) runs on `core0_scene_render` /
  `NU::CommandManager`: rendering, not the logic thread.
- The executable has 34 `OSGetTime` call sites, 17 `OSGetSystemTime`, 1 `OSGetTick` and 821 inline `mftb`; which of
  the direct ones run on the logic thread in a battle isn't known, which is one reason for the choice below.

### Where the virtual clock goes, and why

At Cemu's coreinit level, gated on the logic step's thread, not at the game helper `0x033FB734` (nor the NU timer):
- The exports `OSGetTime`, `OSGetSystemTime`, `OSGetTick`, `OSGetSystemTick` (0001 already wraps them) and `mftb`
  (Cemu's recompiler turns it into a call to `PPCRecompiler_GetTBL` / `GetTBU`, which read `OSGetSystemTime`) cover
  every way the game reads the clock: the helper's callers, the 34 + 17 + 1 direct call sites and the 821 inline
  `mftb`. A hook at the helper would miss all the direct reads, and any cave or mod that reads the time itself.
- The thread gate keeps everything else on the real clock: rendering (the NU timer), the sound thread's
  `OSGetSystemTime`, Cemu's scheduler, alarms and GX2. The NU timer needs no hook: its reads are on render threads.
- Cemu's own internal reads stay real: `VPADRead`'s DRC delay and `KPADRead`'s 1 ms throttle. What they change (a
  read that returns no sample) is on the tape.
- The plan's row named `PPCInterpreter_getMainCoreCycleCounter()` and alarms. That counter also drives Cemu's
  scheduler and every other thread, so 0003 leaves it alone and changes only what the guest reads on the logic
  thread. Alarms and sleeps keep host time; one that changed battle state would show up in the test.
- The value: `600 s + frame x 62,156,250 / 60` ticks (+ 2000-01-01 to 2026-01-01 for `OSGetTime`), the same for every
  read in a frame. A fixed base, not the real time at the battle start: the pad layer stores absolute start times,
  and those have to match between runs and between the two PCs.
- The jump at each switch (real to virtual at the battle start, back at the end) would make one frame time
  garbage, and that value feeds `0x0208F744`. 0003 re-bases the main loop's stopwatch at the first end read after
  each switch (`0x033FA71C`), so that frame time is one frame too.
- Pre-battle stopwatches (pad layer hold timers whose buttons don't change in the battle) keep a real start time,
  so their elapsed values differ between runs until a button in their group changes. They're left out of the
  checksum (found by their vtable at the session start). Whether one ever changes what happens in a battle (a key
  repeat at the start) is for the test to show.

### What 0003 does

Details, settings and log lines: `cemu/README.md`, "Determinism (0003)". In short, during a battle session (from the
first battle logic step after a battle seed until the battle world idles for a minute):
1. **Seeds** from the environment or `smash4_rollback.ini` next to `Cemu.exe` (every probe switch can live there too).
2. **The virtual clock** on the logic step's thread (above).
3. **One scene step per main-loop pass**: `0x033F3AA8` returns 0. The `[det]` lines count passes by the scene steps
   they ran and the catch-up steps suppressed (the proof in the log that it holds).
4. **The input tape**: right after each of the three pad calls (`0x03370888`, `0x03371D88`, `0x03458680`), record
   or replay the return value, `VPADRead`'s error word and the buffer Cemu writes, by (session, frame, read index).
   A tape that ends, or a read that doesn't match, is logged and the pads go live.
5. **Checksums** per frame of `.data` / `.bss`, the battle heap and its two sub-heaps (placed by size at each
   session start), the RNGs and the caves' data, with the host-timed fields left out (the frame pacer's words, the
   pass count, stopwatches, thread objects and stacks); 64 KiB block hashes for locating a difference; a dump on the
   first mismatch with a reference log. `tools/rollback/compare_checksums.py` compares two logs or two dumps.

### Checked here

- 0001 + 0002 + 0003 apply cleanly at `29f2f1f` with the workflow's own apply loop; the result is identical to the
  tree the patch was made from.
- Every changed file compiles (g++ 13 `-fsyntax-only -std=c++20`, Cemu's precompiled header, fmt 12.1, Boost 1.83,
  glm, pugixml, EGL headers): `Smash4Probe.cpp` (also `-Wall -Wextra`, clean), `coreinit_Time.cpp`,
  `PPCRecompilerImlGen.cpp`.
- Every hook site's word read in the vanilla executable and three of the modpack's (the latest installed
  `cross_f.rpx` among them): all as expected (the new ones: `0x033FA7D4` `lwz r11,0x160(r31)`, `0x033FA840`
  `lwz r6,0x160(r31)`, `0x033F3AA8` `mflr r0`, `0x033FA71C` `lwz r10,0xC(r1)`, `0x03370888` `mr r0,r3`,
  `0x03371D88` `or. r5,r3,r3`, `0x03458680` `cmpwi r3,0`). The patch checks each word again at install.
- `tools/rollback/compare_checksums_test.py`: 16 tests (log parsing, first difference, block ranges, healed
  differences, after-the-match differences, dumps, left-out ranges, bad input).

### Phase 1 status

- MSVC build on Actions: **run 46507325659** (commit 7304795), artifact `cemu-smash4-windows-x64`: apply,
  configure, build, package and upload all passed; `Smash4Probe.cpp` compiled without a warning. Its first attempt
  stopped before compiling (vcpkg.exe download, HTTP 618); the re-run passed.
- **Unproven until the user runs it:**
  - that the replays match (that's the test);
  - that nothing on the logic thread breaks on a clock that only moves once a frame (a wait loop on the clock
    gets the 20,000-read creep);
  - that suppressing the catch-up step has no side effect beyond slowing down after a stall;
  - that the battle heaps are where the defaults say (the log shows the placement), and that the left-out
    fields are the only host-timed ones in the regions;
  - that frame 0's pad reads before the session start (in the countdown) don't matter;
  - that the tape covers the user's controller (VPAD for the GamePad, KPAD for Wii remotes / Pro Controller);
  - `mftb` in code Cemu interprets is not covered.
- Not in 0003 (later phases): the barrier at the battle start between two PCs, the snapshot, the audio hold.

### Phase 1 results: run 1, C1 / C2 / C3 (2026-11-30)

**The runs.**
- C1 recorded DK (the user) vs a level 9 CPU Mario on Battlefield, 1 minute timed, with the seeds fixed. C2 and C3
  replayed its tape, each with a checksum every frame. Same PC as phase 0.
- The tape played to its end in both replays (96,768 pad reads), with no input mismatch.
- Every pass ran exactly one scene step: 0 catch-up steps suppressed, 0 extra steps.
- Checksums cost 2.8 ms a frame (2.95 max).
- Each session ran 8,065 frames: 4,465 of battle (the world stepped on 4,438 of them), then the results and menus.

**The battle repeated.**
- **RNG instances (0x105759C0, all four):** equal in all three sessions on every frame from 0 to 3,949, which is the
  whole match up to its end. With a level 9 CPU, any change in position or timing would have changed its draws
  within frames. So the recording and both replays played the same match.
- **Battle steps:** the frames where the world doesn't step are the same in all three: 3826-3831 and the
  match-end freeze 3935-3955. The one exception is C3, where the freeze lasted one frame longer (to 3956). C3's RNG
  then shows the same change one frame later (frame 3950). That's the match-end freeze's length, after the last
  battle frame: see below.
- **After the battle (from frame 4,465):** RNG differs in short stretches on the results screen. That's menus, not
  battle.

**The memory checksum doesn't match, from frame 0.**
- In every pair of sessions, every region except the RNG differs from frame 0: `.data`, the battle heap, the two
  sub-heaps, and the caves' data.
- The 64 KiB blocks (`compare_checksums.py`, B lines) are of two kinds:
  - Blocks that differ at frame 0 and never change in the battle. All 75 blocks of the 8 MB sub-heap
    `0x11A78500` are like this, and so are some of `.data`. This is what was loaded or built before the battle.
  - Blocks that change every frame and differ every frame. In the battle heap this is about 50 blocks
    (`0x47E00000`-`0x49470000`, most around `0x48500000`-`0x48650000`). In `.data` it's 10 blocks
    (`0x10416C00`-`0x10586C00`). Also one cave block (`0x04BD8000`).
- Since the RNG and the step pattern agree over the whole match, the most likely reading is addresses, not
  play: the same objects at different addresses. That gives different pointers, list links and handles, so the
  memory differs everywhere while the game plays the same. The menus and loading before the battle differ between
  sessions; the user navigates them by hand, and loading threads run on the real clock. That would change where
  things are allocated, including what the battle-start heaps get.
- **Not yet shown.** Only one dump came back: C3's frame 0 overwrote C2's, since they share a file name. With no
  two dumps of the same frame, the bytes can't be compared yet.

**The match-end freeze.**
- 21 frames in C1 / C2, 22 in C3. It starts on the same frame and comes after the last battle frame.
- Something outside the battle sets its length. Likely candidates: the announcer's "Time!" voice or loading the
  results on threads that keep the real clock.
- For rollback it doesn't matter: netplay ends with the battle. For a synced results screen, the end should be
  agreed by message, not by the game's timing.

**Next (run 2).**
- C4 and C5 replay the same tape with dumps at frames 0 and 1800, named per session (the .bat files now do this).
  `compare_checksums.py` then lists the bytes that differ.
- If they're pointers (both values heap addresses at a steady offset), there are two parts to the fix:
  - a **gameplay checksum** for desync detection, made of the values that are play: fighter position, speed,
    damage, status, motion and frame, shields, items, the RNG, the timer;
  - for rollback itself, nothing to fix. Each PC restores its own snapshots, so its own addresses stay its own.
- If they're game values, the first differing frame and field name the next thing to control.
- Not yet tested: two different PCs, other stages and fighters, items.

### Phase 1 results: run 2, C4 / C5 dumps (2026-11-30)

**The runs.** Two more replays of C1's tape, each with region dumps at battle frames 0 and 1800.
- **RNG:** equal in both on every battle frame. The only differences are on the results screen (4,476-4,500).
- **Steps:** the battle stepped on the same frames in both, and this time the match-end freeze had the same length
  too.

**What the differing memory is** (word by word, `$S/p1cls.py` / `p1flt.py` over the dumps):
- **Mostly addresses.**
  - Pointers differ by constant amounts: in the battle heap mostly 0xC000 or 0x2C000, in the 8 MB sub-heap
    `0x11A78500` 0x24000. Those are the same objects at shifted addresses.
  - The sub-heap's contents are laid out differently as a whole: it's filled before the battle, in a different
    order each time.
- **Some real values.** About 3,200 float words in the battle heap at frame 1800 hold values found nowhere in the
  other run's heap. Two examples:
  - 3x4 matrices at `0x47F8D854` and in pages `0x48167000`-`0x48169000`, `0x4807B000`, `0x48635000`: a rotation of
    about 3.5 degrees, translation -6.72 vs -6.87. These pages differ at frame 0 too.
  - Sequences in sub-heap 2 (`0x12E28000`-`0x12E54000`): 371 vs 247, 0.64 vs 0.40, stepping by 0.02.

  The RNG and the step pattern agree over the whole match, so none of this changed the play. It looks like
  pre-battle history: things that have been running since the stage loaded, or effects, the camera, the UI.
- **Identified:** see the next section. None of it is battle state, and the battle state isn't in the checksum's
  regions at all.

### Phase 1, run 2: what differs, and what the checksum missed (2026-11-30)

Read from C4's and C5's dumps (frames 0 and 1800) with the heaps' own block lists, the vtables and the code that
references each address (vanilla v288). Scripts: `$S/p1g/` (`heapwalk.py`, `blkdiff.py`, `datadiff.py`, `exe.py`).

**The battle objects are not in the region set.** No vtable of any battle-object module (fighter PostureModule
`0x10129264`, StatusModule `0x1012D42C`, KineticModule `0x1012C5C0`, ControlModule `0x1012B30C`, HitModule `0x10107774`,
the one MotionModule class `0x1010A3EC`, the DamageModule classes) occurs anywhere in the dumped regions. The managers are
outside them, at the same addresses in both runs (boot allocations):

| global | value | what |
|---|---|---|
| `[0x1035184C]` | `0x12B15040` | the object holder: fighter, weapon, category 2 / 3 and item managers |
| `[0x102F7024]` | `0x19A72540` | FighterManager (in the 2 MiB heap `0x19A00000`, which phase 0 took for NU graphics) |
| `[0x102F7DB4]` | `0x12B14340` | the ground manager (stage collision) |
| `[0x102F7020]` | `0x12B153C0` | the stage manager |
| `[0x10352470]` / `[0x10353CA4]` | `0x12B14580` / `0x1169A000` | the camera manager / the effect manager |

So 0003's memory checksum never saw a fighter. The only battle state it held was the RNG (and the game speed in
`.data`), which is why the RNG, not the checksum, proved that the runs repeated. Phase 2's snapshot set has to add the
root heap's object memory (to measure: where the managers' entries live).

**What each differing range is.**

| region | what differs | what it is | evidence |
|---|---|---|---|
| `sub1` `0x11A78500` (8 MiB) | 925,688 words, all of it | **free memory**: the heap has no used block during the battle (EXPH header, one free block of 0x7FFF98); the bytes are from before the battle | MEMExpHeap block list (header `+0x40` free list, `+0x48` used list; blocks `{attr, size, prev, next, 'UD' / 'FR'}`, data at `+0x14`) |
| `sub2` `0x12D2FF80` (0x1C2000) | 387 words | **free memory**: every differing word is in the heap's free block; all 209 (frame 0) / 213 (1800) used blocks are equal, at the same addresses | same |
| `heap` `0x47E00000` (60 MiB) | 77,916 / 63,520 words in 26 of 5,172 used blocks | **the effect heap (eft particles)**, not a battle heap: 60 MiB is the modpack's effect heap size (`tools/effect_heap_patch.py`, getter `0x02010B08`), it's created by the effect manager's `0x032EF7D4` (call at `0x032EF824`), and its allocator object (`0x486FD380`) points at the effect manager `+0x20` | the 5,172 used blocks have the same addresses and sizes in both runs; only these differ: |
| | `0x47E45A80`, `0x47F71580` (0x280 each) | eft's two views (TV and GamePad, it seems): a view and projection matrix, a buffer index, three buffers | the matrices are equal at frame 1800; at frame 0 one differs (the camera before the battle: rotation 3.5 degrees, x -6.72 vs -6.87) |
| | `0x47E45F00` / `0x47EA9C00` / `0x47F0D900` (0x63C00 each) and `0x47F71A00` / `0x48055300` / `0x48138C00` (0xE3800 each) | eft's per-frame draw buffers, three of each: little-endian floats (GPU uniform blocks) and big-endian (the CPU side) | the current buffer is index 1 in C4 and 2 in C5 (`+0x224` of the view object): it counts frames drawn since the heap was made, before the battle. The parent's matrix at `0x47F8D854` is a stale copy in one of these |
| | `0x48511880` (500 x 0x158), `0x485C9380` (500 x 0x80), `0x485B9880` / `0x485C1600` (500 x 0x10) | eft's emitter records, each pointing into the current draw buffer | the pointers differ by the buffer index; the values by the particles' history |
| | `0x485E7300` (0x115580) | eft's particle array (positions, ages) | particles and emitters from before frame 0 (likely the stage's ambient effects and the entry), and eft's own random state |
| | `0x48F5A300`, `0x486FD380` and 4 more 0x40-byte objects | eft's GPU command buffers and their allocator | pointers into the eft heap's other blocks, shifted by 0xC000 / 0x2C000: its allocations before the battle |
| `data` | 62 ranges, 207 words (frame 0; 57 / 200 at 1800) | 0x1033BDAC, 0x1054DCC0, 0x1054E740, 0x1054F190 UI layout (`0x0288xxxx`-`0x0292xxxx`: portraits, stock icons, BGM info); 0x10423114, 0x1056E2DC flx UI runtime (`0x032CBxxx`); 0x10341094 the menu scene sequence (`TitleSequenceScene` / `MenuSequenceScene`, `0x02ABAxxx`); 0x10446610-0x10446B24, 0x1057B624-0x1057B9A8 sound (NUSound2, `0x0367xxxx`-`0x0369xxxx`: counters at 3 a frame since boot) and 0x10491AE4 (after `nus::DeviceUpdateThread`'s thread object); 0x1042E718 lens flare, 0x10578660-0x1057898C, 0x1042F188 the post-process / refraction renderer (`0x0345xxxx`); 0x105014B0-0x1050197C statics of other stages' classes (Halberd, Corneria, Galaxy, Jungle code, `0x023Cxxxx` / `0x0257Dxxx`); 0x1041D21C the stage loader's allocations (`0x03165xxx`); 0x1057691C-0x10577120 heap pointers set at boot (`0x033FA318`); 0x105A4E64, 0x105A58B4 Pia (network library); 0x1048C258 the UI script runtime (`0x03221628`, the Key object's code) | 45 of the 65 ranges don't change during the battle in either run (pre-battle residue); the ones that do are sound, UI, render and the singleton below |
| `data` | 0x10470D0C, 0x10470D20 | the **battle singleton** `0x10470D00` (returned by `0x02FFFB4C`; .bss from 0x10470D00 on): `+0x14` counts battle frames (4 at session frame 0 in both), `+0x1C` the game speed (1.0), `+0x20` counts frames too but started one frame earlier in C5 (9 vs 10 at frame 0), `+0xC` a constant that differs | the stage's update rate comes from `+0x1C` (`0x02FFA104`). What `+0x20` and `+0xC` feed isn't known |
| `cave` | 7 words in `0x04BE0C38`-`0x04BE5D24` | the modpack's frame ticks of the camera-effect, screen-colour, outline, mesh-visibility and outline-shell caves (`tools/camera_effect_cave.py` and the others' spaces): +1800 in 1800 frames in both runs, 627 apart | counted from before the battle, ticked from the effect manager's update (`0x032EFB78`); presentation |

**So: no gameplay state differs in the dumps**, and none could have, since none is in them. Every differing word is free
memory, presentation (eft, UI, sound, render, the modpack's visual caves) or a counter that started before the battle.
The one open item is the battle singleton's `+0x20` / `+0xC`: they are battle-module globals whose users weren't traced.

**Pre-battle history, and what it means for netplay.**
- *The effect heap* (eft) keeps particles, emitters and a buffer index from before the battle, so it differs from frame
  0 and stays different. It's presentation: nothing in the battle reads particle state (hitboxes, positions and the
  RNG agree). For phase 2: **leave it out of snapshots**, and suppress (or re-issue only once) effect requests during
  re-simulated frames, as rollback games do with particles. The effect manager's instance pool and handle serial
  (`+0x1540`, `+0xB4`) are a separate question: fighters keep effect handles in their variables, so they may need to be
  in the snapshot or normalised at the battle start (to check in phase 2).
- *The camera* before the battle differs (frame 0); at frame 1800 it's equal. Presentation either way.
- *The stage.* A stage part's animation frame is `[[player + 0xC] + 0x24]` of each model's motion player (`model + 0xF4`),
  set to 0.0 when the stage loads (`0x0315A970` from the stage's init, `docs/sm4sheasystageeditor.md` "Keyframes") and
  advanced only by the stage's update: stage vt `+0x2C` (`0x03164E24`, vtable at stage `+0x111C`), called once per
  battle step from `0x02FF4EDC` (`0x03164B80`) with the rate `[0x10470D00 + 0x1C] x [singleton 0x104D162C + 0x1910] x
  [+0x1914] x [stage manager + 0xFC]`, stored at `[stage manager + 0xF8]`. No clock is involved. Rigged collision
  follows the parts' joints, and the ground manager carries it. So moving platforms are deterministic **if** the
  number of stage updates between the stage's load and the session's first frame is the same on both PCs. The battle
  singleton's `+0x20` (one frame apart in C4 / C5) shows that something before the session can be off by a frame, so
  this needs the test: run 3 plays Kongo Jungle 64 (moving platforms, the barrel) and the G line's `ground` field
  compares every collision vertex from frame 0. If it differs, the fix is to normalise at the battle start (both sides
  run the countdown in lock step, or the stage's frames are set from the session frame), not to snapshot it.
- *Free heap memory* (`sub1`, `sub2`'s tail) needs nothing: a snapshot can leave it out, or include it and restore it,
  since nothing reads it.

**The gameplay checksum (patch 0004).** `cemu/README.md`, "Gameplay checksum (0004)": a G line per checksum with the
RNG, the game speed, each fighter (kind, status, motion kind and frame, position, facing, kinetic energies, damage,
shield), the weapons, items and category 2 / 3 objects, and the stage's collision (grounds on, vertices, handles), read
through `[0x1035184C]` and `[0x102F7DB4]`; no addresses in it. V lines decode it. `compare_checksums.py` compares G
lines and treats F differences as expected when both logs have them. **Not shown yet: that the G lines are equal in
C4 / C5**: those runs had no 0004, and their dumps don't hold the fighters. Run 3 shows it.
- Not in it yet: **stocks / score and the match timer.** They're not in `.data` (searched: no word changes by 1800 or
  30.0 over frames 0-1800), so they're in the FighterManager / FighterEntry (`[0x102F7024]`, `+0x24 + 4 x entry`) or
  another root-heap object; run 3's dumps (`g_fightermgr`, `g_fighterentry<i>`, at frames 0, 1800 and 3600) give the
  bytes to find them. A desync in either would show in the fighters' fields first.

**Built:** MSVC on Actions, run 46530566456 (commit 2772c7c), artifact `cemu-smash4-windows-x64`; every step passed and
`Smash4Probe.cpp` compiled without a warning. Checked here: 0001-0004 apply at `29f2f1f` as the workflow applies them;
g++ 13 syntax check clean with `-Wall -Wextra`; `tools/rollback/check_gameplay_sites.py` finds its 57 sites in the
vanilla executable and two of the modpack's.

**Run 3** (`docs/rollback-phase1.md`): C6 / C7 replay the Battlefield tape with 0004 (C7 against C6), C8 records a match
on Kongo Jungle 64 and C9 replays it against C8. Gameplay-only dumps at frames 0, 1800 and 3600.

**Unproven:** that every field 0004 reads is the right one in a running game (read from code, not yet seen in memory:
the dumps had no fighter); that the categories 2 / 3 are what they seem; that nothing outside the G fields (stocks, the
timer, a fighter's WorkModule variables, hit records, the effect handles) diverges without moving a G field; that the
stage's frame restarts the same way on two PCs.

### Phase 1 results: run 3, C6-C9 with the gameplay checksum (2026-11-30)

**The runs.** All four used the 0004 build (Actions run 46530566456):
- C6: replay of the Battlefield tape;
- C7: replay again, checked against C6 as it ran;
- C8: a new recording on Kongo Jungle 64 (the moving platform, the barrels);
- C9: replay of C8, checked against it.

Each session took gameplay dumps at frames 0, 1800 and 3600. The replays also took one at their first G mismatch:
C7 at frame 4358, C9 at 3950.

**Result: the battles are identical on every gameplay field** up to the match-end freeze. The fields are the
fighters, weapons / projectiles, the category 2 / 3 objects, items, the stage's grounds (moving collision included),
the RNG and the game speed.
- **Battlefield (C6 vs C7).** G is equal on every frame of the battle. The only difference is in the RNG, at 4358
  and later. That's after the battle's last world step, on the results.
- **Kongo Jungle 64 (C8 vs C9).**
  - G is equal through frame 3949. That covers the whole match, including the moving platform's collision every
    frame (`ground`).
  - The first difference is at 3950. It's the match-end freeze again: frames 3935-3955 in C8 and 3935-3956 in C9.
    C3 showed the same one-frame difference.
  - Every later difference (`f0`, `f1`, `speed`, `rng`) follows from that one-frame shift: the end-of-match zoom
    and the fighters' victory moves run a frame apart.

**What's left for phase 1.**
1. **The match-end freeze's length.** It starts on the same frame but lasts 21 or 22 frames. Something outside
   the battle sets it: a real-time wait, sound or loading. For netplay that is after the result, but it should
   still be found and made deterministic (or the session ended at its start), so the end and the results agree on
   both PCs.
2. **Stocks and the match timer**, missing from the G fields. They can be located from run 3's dumps (FighterManager
   / FighterEntry at frames 0, 1800 and 3600).

**Then phase 2** (snapshot / restore and the sync test). The snapshot set:
- the root-heap object memory (fighters, managers, grounds), the RNG and `.data`'s battle state;
- but not the effect heap (re-made, with effect requests held during re-runs), free heap memory, sound or UI.

### Phase 1, after run 3: the match-end freeze and the match records (patch 0005, 2026-12-01)

Read in the vanilla v288 executable, with run 3's checksum logs and gameplay dumps (C6-C9); every site below has the same
word in the modpack's installed `cross_f.rpx` (`tools/rollback/check_gameplay_sites.py`, 77 sites).

**What the freeze is, frame by frame** (C8 vs C9, G fields per frame; C6 / C7 the same):
- 3822: the world goes to quarter speed (`speed`); 3826-3831: the world stops; 3832-3854: full speed; 3855-3934: quarter
  speed. That's the time-up sequence: the match clock (below) reaches 3600 frames at 3820. Identical in all nine sessions.
- 3935: the world stops (the match-end freeze). Things still change in it: an RNG draw at 3936; at 3938 the fighters are
  taken down (`fighters` 0) and the stage's collision is swapped for the victory screen's (`ground`), again at 3948; all
  of that on the same frames in every run.
- 3950 (C6, C7, C8) or 3951 (C9, and C3 in run 1): both fighters come back (state 255, the victory poses, at z = 10000)
  with an RNG draw. The world resumes 6 frames later (3956 / 3957). **That one frame is the whole difference**: everything
  after it (the victory moves, `speed`, the RNG) follows from it.

**What sets that frame.**
- The world doesn't step in the freeze because the scene's update skips the battle (`0x02FF4B18`: the battle part runs only
  when `vt +0x40C` says ready, `0x02FF8510`). That gate isn't what varies: in a local match its sync manager
  (`[0x102FDCFC]`, `0x02A4A6A8`; requests registered with `0x02A4AF64`, committed with `0x02A4B100`) only blocks when byte
  `+1` is set, which happens online (`0x02FC2654`).
- The victory controller (`0x02FCECB8`, per player: state `+0xA0`, sub-state `+0xC0`) takes each player through: wait for
  the entry (`0x02E46594`), register a sync id, **request the player's new portraits from the two damage-panel UIs**
  (`0x028FA678` on `[0x1033BCB4]`: panel A `+0x754`, panel B `+0x7B8`), then **poll them every frame** (`0x02FCEF68` ->
  `0x028FA85C` = panel A's ready byte (slot x 0x30C0 + 0x2FF4, `0x0266348C`) and panel B's (slot x 0x3240 + 0x3240,
  `0x0266FCB8`)); when both are ready it commits the id (`0x02A4B100`), and `0x02FCE1B8` re-makes the fighter
  (`0x02E45C04`, the object goes 3 -> 4 through `0x02BF21FC`).
- A panel's slot update (A `0x026610B8`, B `0x0266DBB4`; called by the controller through `0x028FA800` and by the panel's
  own per-frame update) polls "are the slot's 3 textures loaded" (A `0x0266100C`, B `0x0266DB08` -> `0x02900D84` on the UI
  texture manager `[0x102FC7C0]` -> `0x032D9A30` -> the ResourceSystem's file state under its lock), swaps the new
  textures in when they are, and sets the ready byte 5 updates later (countdown `+0x2F30` / `+0x317C`).
- The textures are read by the ResourceSystem threads (`ResourceSystem:Reading` / `Dividing`, prio 65 / 93), which run in
  real time. So **the first "loaded" lands on a host-dependent frame**, and with it the fighters' return and the freeze's
  end. In run 3 the whole chain (request, load, swap, the 5-update countdown, the commit) took 12 or 13 frames from the
  fighters' removal; the loads themselves a few frames.
- Ruled out: sound (nus3 has its own thread but nothing in the freeze waits on it), vsync (one step per pass in every
  frame), the results scene's loading (that's after the victory screen, at 4465).

**The fix: the load hold (0005).** The choice was between holding the battle's portrait loads to a fixed frame and ending
the netplay session at the freeze's start. Holding is safe:
- The hooks are on the two polls' answers (A `0x02661114`, B `0x0266DC10`, `cmpwi r3, 0`); nothing else reads them, and
  the panels' readiness has one reader (`0x028FA85C`, the victory controller). So the battle's outcome can't change, and
  what players see changes only in the freeze's length (up to about 20 frames longer) and when the portraits swap.
- A slot's wait starts at its first poll (a frame the battle decides); the answer is "not loaded" for 20 frames
  (`CEMU_SMASH4_LOAD_HOLD`), then the real one; if the load is still running, the logic thread sleeps in 1 ms steps and
  asks again (the loaders keep running), so a slow PC freezes longer in real time but on the same frames. Past 10 s
  (`CEMU_SMASH4_LOAD_WAIT_MS`) it gives up and logs it.
- Ending the session at the freeze's start would also do for rollback (the result is decided by then), but the victory
  screen and the results would then run unsynchronised on the two PCs, and the freeze's length would stay host-timed. It
  remains the fallback if run 4 shows another host-timed step in the freeze (the stage swap at 3948 is the candidate: it
  matched in all runs so far).

**Stocks, score and the match timer** (new G fields; `cemu/README.md`, "Match-end freeze and match records (0005)"):
- `timer`: the match clock, `.bss` `0x104881F0`, frames of match time since "GO". Found in run 2's `.data` dumps (C4 and
  C5: 0 at frame 0, 1580 at frame 1800, i.e. counting from frame 220); 220 + 3600 = 3820 is the time-up seen at 3822. No
  instruction addresses it or the 32 KB of `.bss` around it, in either executable: it's reached through a pointer, so its
  code wasn't found. Run 4's V lines (`timer=`, every 10 frames) confirm or refute it.
- `fm`: the FighterManager's `+0x70`-`+0xC0` (no pointers): `+0x7C` 0 / 6 / 5 at frames 0 / 1800 / 3600 in C8, the match-end
  flags `+0xA0`-`+0xBB` change in the freeze.
- `e<i>`: each FighterEntry's `+0x80`-`+0x9EC`, the fighter's match record. In every run 3 dump it has no pointer and is
  byte-identical between the paired runs. In C8, between frames 1800 and 3600 DK KO'd Mario: Mario's `+0xC0` and DK's
  `+0xCC` and `+0x130` went 0 -> 1 (the KO and fall tallies), `+0xB4` is the damage, `+0x830`-`+0x9E8` the results screen's
  statistics (damage dealt and taken, hits, counts). The stock count is a byte or word in the entry too (the stock icons and
  the results read it), but every match so far was timed, so which one isn't confirmed; the V lines print every non-zero word
  of `+0x80`-`+0x150` so a stock match shows it.
- The whole FighterManager and both entries (0x200 + 2 x 0x1600 bytes) were byte-identical between C6 / C7 and C8 / C9 at
  frames 0, 1800 and 3600, pointers included (the same allocations in both runs).

**Checked here:** 0001-0005 apply at `29f2f1f` with the workflow's apply loop (the result is the tree the patch was made
from); `Smash4Probe.cpp` compiles (g++ 13 `-fsyntax-only -std=c++20 -Wall -Wextra`, no warning in it); the field
comparison's helpers in a stand-alone test; `check_gameplay_sites.py`: 77 of 77 sites in the vanilla executable and two of
the modpack's; `compare_checksums_test.py`: 31 tests. On run 3's logs the tool now prints `battle world paused: DIFFERENT, A
3826-3831 (6), 3935-3955 (21); B 3826-3831 (6), 3935-3956 (22)` for C8 / C9 and `same in both` for C6 / C7.

**Built:** MSVC on Actions, run 46543827746 (commit 49068ec), artifact `cemu-smash4-windows-x64`: 0001-0005 applied, configure,
build, package and upload passed; `Smash4Probe.cpp` compiled without a warning.

**Run 4** (`docs/rollback-phase1.md`, "Run 4"): three replays of run 3's Kongo Jungle 64 tape (`tape_C8.bin`) with 0005:
C10 (compared with C8 if its log is still there: another build, so on the fields both have), C11 against C10, C12 against
C11. Gameplay dumps at frames 0, 1800, 3600 and 3990, V lines every 10 frames.
- Proof wanted: C10, C11 and C12 have the same pauses (the match-end freeze now about 3935-3970) and equal G lines on every
  frame to the end of the victory screen; the L lines show different "really loaded" frames but the same "released" frames.
- C10 against C8: equal until the freeze (expected to differ from there: C8's freeze was the short one).
- The `timer` V values: 1580 at 1800, 3380 at 3600, 3600 from the time-up on (if it's the clock).

**Unproven:** that the hold covers every host-timed step in the freeze (run 4 shows it); that `0x104881F0` is the match
clock (run 4's V lines); which entry word is the stock count (needs a stock match); that the real-time wait never deadlocks
(the loads run on their own threads; the 10 s limit bounds it); that the panels' slot updates run on the logic thread (the
log says if one doesn't); a second PC.

### Phase 1 results: run 4, C10-C12 (2026-12-01)

**The runs.** Three replays of run 3's Kongo Jungle 64 tape (`tape_C8.bin`) on the 0005 build (Actions run 46543827746), the
modpack's executable `exe_v46z_gkb21_cem16` (the RPX hash in `log.txt`, `f86510a2`, is that file's): C10 (against C8's log,
on the fields both builds have), C11 against C10, C12 against C11. Dumps at frames 0, 1800, 3600 and 3990, V lines every 10
frames. The user saw nothing odd.

**Results.**
- **The battle is identical**: G lines equal on every frame of the battle in all three, and C12 equal to C11 on every frame
  up to the results screens (4508; the tape's menu presses then land differently).
- **The match clock is confirmed**: `timer` 0 / 1580 / 3380 at frames 0 / 1800 / 3600 and 3600 from 3820 on.
- **The freeze is still host-timed**: C10 paused 3935-3956 (22 frames), C11 and C12 3935-3955 (21). The fighters came back
  at 3951 in C10, 3950 in the others.
- **0005's load hold never ran.** Every probe log has its install line with both hooks on, but no `load hold: panel ...`
  line, and no checksum log has an L line.
- The battle singleton's `counter20` starts at a different value in each run (16, 10, 11 frames ahead of the session's
  frame) and keeps that offset: it counts from before the session and isn't in G.

### Phase 1, after run 4: what decides the re-make, and the re-make hold (patch 0006, 2026-12-01)

Read in the vanilla v288 executable and in the one run 4 ran (`exe_v46z_gkb21_cem16`), with run 4's checksum logs and dumps.

**Why the hold never ran.**
- Not the site: the hooked polls and everything around them (the victory controller `0x02FCECB8`, `0x028FA678`,
  `0x028FA800`, `0x028FA85C`, the panels' slot updates `0x026610B8` / `0x0266DBB4`, the polls `0x0266100C` / `0x0266DB08`,
  the ready bytes, the request `0x02663DD8`) are byte-identical in both executables, and the hook words are the ones 0005
  checks for (`check_gameplay_sites.py`).
- Not the modpack's HUD path: its cave hooks panel A's per-frame update (vtable word `0x10087214`, vt `+0x3C`: `0x04BFC3F4`,
  the Greninja gauge, then the trait badge cave, then the original `0x02661808`), but the victory controller calls the
  slot update directly (`0x02FCEF5C` -> `0x028FA800` -> `0x02664428` -> `0x026610B8`), not through the vtable.
- Not the gate: a poll on any thread would have been logged (the first part of the hold doesn't look at the thread), and
  the session was on.
- So the polls were never made. A slot update polls only while its ready byte is 0 (`0x026610EC`), and the portrait
  request clears it (`0x026643A8`) only after the panel's `vt +0x34` says yes (`0x02663E00`). In the freeze the requests
  evidently returned before that (the panel inactive at the match's end, for example), or there was no panel to ask
  (`0x028FA85C` answers "ready" for a missing one), so the controller's sub-state 3 found "ready" at once. Run 3's reading
  took the load for granted; it was never seen.

**What decides 3950 vs 3951.**
- G fields per frame (C10 vs C11): identical through 3949, including the freeze's fixed events (the world stops at 3935, an
  RNG draw at 3936, the fighters taken down and the stage's collision swapped at 3938, the collision again at 3948). At
  3950 C11 re-makes the fighters (`f0`, `f1`, `fighters`, `rng`), C10 one frame later.
- **C10 at frame f equals C11 at f - 1 on every G line from 3951 to 4490** (the whole victory screen; the battle world's
  last step is at 4491). The re-make's frame is the only host-timed decision in the freeze and the victory screen; the
  world's resume (6 frames after the re-make in every run) and the victory moves follow it.
- The dumps at 3950: FighterManager identical; each FighterEntry differs only where the re-make writes (`+0xD04`, `+0xD08`,
  `+0xE04`, `+0x14EB` the slot's mode 1 / 3 -> 6, `+0x14EF` 0 -> 6). In C10 (one frame before its re-make) the entries'
  busy byte `+0x14F5` was already clear.
- The 64 KiB blocks changing per frame (B lines): between the anchor (3938) and the re-make, besides the blocks that
  change every frame and the stage swap's at 3948, only `.data` block 18 (`0x10416C00`-`0x10426C00`) changes: at 3944, 3948
  and 3949 in every run, on the re-make's frame, and in C10 once more (3950) before it. So C10 took one more step of
  something there before the re-make.
- The re-make: the controller's per-frame step `0x02FCE1B4` (called by `0x02FCE644`) takes a player in state 3 / sub-state 4
  through the sync manager's wait for the player's sync id (`0x02A4B6B4`: the id still in its request ring, read under a
  mutex) to state 4, and re-makes a player in state 4 (`0x02E45C04`, `0x02E45B98`, `0x02E48A60`, then state 0) on its next
  step. Before that, the controller's sync task `0x02FCECB8` (a task of the sync manager `[0x102FDCFC]`, registered at
  `0x02FCC610` with the member pointer to `0x02FCECB8`, run by its update `0x02A4A6A8` from `0x02910EB0`, `0x02913DB4` and
  `0x030BA044`) takes the player through state 2 (wait for the FighterEntry, `0x02E46594`: `+0x14F5` clear) and state 3's
  sub-states 1-3 (register the sync id `0x02A4AF64`, request the portraits, wait for the panels, commit `0x02A4B100`).
- Which of these waits took the extra frame in C10 isn't decided by the data: the controller and the sync manager aren't in
  the dumps, and the panel polls never ran. The candidates are the sync manager's request ring (its mutex suggests another
  thread works on it) and the sync task's own schedule. 0006 traces each player's steps (frame and thread) and dumps both
  objects, so run 5 names it. The fix below doesn't depend on it.

**The fix (0006): hold the re-make itself** (`cemu/README.md`, "Match end and the re-make hold (0006)"):
- the match's end: the first frame that ends with the FighterManager's game-set byte (`+0xA8`) set (run 4: 3820), logged
  and written as an E line;
- the anchor: the first frame after it that ends with no live fighter (3938 in every run so far);
- the gate (`0x02FCE284`): after the match's end, a player in state 4 isn't re-made before anchor + 30 frames
  (`CEMU_SMASH4_REMAKE_HOLD`); the player stays in state 4 and is re-made on the release frame (run 4's tape: 3968, so the
  world resumes at 3974 and the freeze lasts 3935-3973, 39 frames). A player reaching state 4 after the release frame is
  let through when it does and logged as late.
- Since everything after the re-make followed it frame for frame in run 4, the victory screen is then the same in every
  run, whatever the earlier waits take, as long as they take less than the hold (run 4: 12-13 frames of 30).
- 0005's load hold is now off by default (its polls are only logged).

**Checked here:** 0001-0006 apply at `29f2f1f` with the workflow's apply loop (the result is the tree the patch was made
from); `Smash4Probe.cpp` compiles (g++ 13 `-fsyntax-only -std=c++20 -Wall -Wextra`, no warning in it);
`check_gameplay_sites.py`: 93 of 93 sites in the vanilla executable and in `exe_v46z_gkb21_cem16`;
`compare_checksums_test.py`: 41 tests (10 new: the E and H lines, `--to-end`).

**Built:** MSVC on Actions, run 46553686319 (commit e8be9f9), artifact `cemu-smash4-windows-x64`: 0001-0006 applied, configure,
build, package and upload passed; `Smash4Probe.cpp` compiled without a warning.

**Unproven:** that the re-make is the freeze's only host-timed step on other stages and modes (run 4 shows it for this
tape); that every player always reaches state 4 within 30 frames of the anchor (a slow PC may not: it's logged as late);
that the game-set byte is set at the end of a stock match too (`0x02E4FC4C` is the match's one "game set"; every run so far
was timed); that the anchor (no live fighter) happens in every mode; which wait varies (run 5's trace).

### The end of a netplay session (0006)

The netplay session ends at the **match's end**: the first battle frame that ends with the FighterManager's game-set byte
(`[0x102F7024] +0xA8`) set. That is the frame the game decides the match is over (time up: the match clock reaching the
limit, 3820 in run 4's 60 s match; the last stock lost: the same function, `0x02E4FC4C`). It's read from the game's state,
not from a frame number, and both sides reach it on the same frame because everything before it is deterministic (runs 3
and 4). From there:
- rollback stops: no more snapshots, restores or re-runs; a pending misprediction can't be corrected after it, so the frame
  is confirmed only when both sides' inputs up to it are confirmed (the session waits for them, as at any confirmation);
- input exchange stops: the frames after it (the time-up or game-set slow motion, the freeze, the victory screen, the
  results) run on each PC with its own local input;
- the result (the FighterEntries' match records, `e<i>` in the G lines) is already final at that frame, so it can't differ
  between the PCs, and the checksum comparison ends there too (`compare_checksums.py --to-end`).

The match-end freeze can therefore never desync a match, with or without 0006's re-make hold; the hold makes the victory
screen the same on both PCs as well, as long as the local inputs after the end don't change it (whether a held button picks
the victory pose in Smash 4 isn't checked). The checksum log marks the frame with `E session frame match_end game_set
timer=.. fighters=.. last_world_frame=..`.

### Phase 1 results: run 5, C13-C15 (2026-12-01)

Three replays of `tape_C8.bin` (Kongo Jungle 64) on the 0006 build (Actions run 46553686319).

- **The match end is deterministic.** The E line is at frame 3820 in all three (game set, timer 3600, 2 fighters).
  `compare_checksums.py --to-end` finds **every G field identical on all 3,821 frames (0-3820)** in each pair (C13/C14,
  C14/C15, C13/C15).
- **The victory screen still isn't.** The match-end freeze ran 3935-3955 in C13 / C14 and 3935-3956 in C15. The
  fighters were re-made at 3950 vs 3951, as in runs 3 and 4.
- **0006's re-make gate and its victory trace never fired.**
  - The anchor line is there in every run: frame 3938, release 3968.
  - But there is no `re-made` line, no `[det] victory:` line and no `H` line, and the freeze didn't lengthen to 3973.
  - So the re-make doesn't go through `0x02FCE284` / `0x02FCED68` on this setup either. This is the second hook
    pair on that path read from the code that never ran (0005's polls were the first). The real path has to be found
    from execution, for example by logging every function entry the victory sequence reaches on the logic thread in a
    probe run, not from reading code.
- **Decision.** Netplay stops rollback and input exchange at the E line (frame 3820 here), where the result is final
  ("The end of a netplay session (0006)"). Up to there the battle is deterministic on every field the G lines cover,
  on Battlefield and Kongo Jungle 64. The victory screen's one-frame difference is after that. It's presentation (the
  pose sequence a frame later), and each PC shows its own. **Phase 1 is done for netplay's purposes.**
  - Finding the real re-make path stays open as a low-priority item, for a fully synced victory screen.
- **Still unproven:** a stock match's end (every run was timed; `+0xA8` at a final KO), other modes, a second PC.

## Phase 2: snapshot / restore and the harness (patch 0007, 2026-12-01)

**Status:** written, checked here, built with MSVC on Actions: **run 46567681859** (commit b0aac3a), artifact
`cemu-smash4-windows-x64`: 0001-0007 applied, configure, build, package (with `cemu/phase2/*.bat` and this checklist) and upload
passed; `Smash4Probe.cpp` and `MemMapperWin.cpp` compiled without a warning. Its first attempt stopped before compiling (vcpkg.exe
download); the re-run passed. Not run yet: the user's test is `docs/rollback-phase2.md`
(run 1, P1-P5). Settings and log lines: `cemu/README.md`, "Rollback harness (0007)".

### How a rollback runs (read in the vanilla v288 executable; the same words in `exe_v46z_gkb21_cem16`)

- **The frame boundary** is 0003's scene-step hook, `0x033FA7D4` in the main loop `0x033FA64C`: the state there is the state at
  the start of frame F. The pass before it has already run the frame timing, the frame pacer's update (`0x033F3868`) and the draw
  side (the framework's vt `+0x2C`), all on the logic thread.
- **The re-run calls the scene step inside that hook**, the way the main loop calls it: `0x033FA7D4`-`0x033FA7E4` are `lwz r11,
  0x160(r31)` (the framework's vtable), `lwz r12, 0x14(r11)`, `mtctr r12`, `mr r3, r31`, `bctrl`. 0007 sets the same registers
  (the frame's own, saved at its hook in the first run, so even the volatile ones match), keeps the main loop's stack pointer and
  sets LR to `0x033FA7E8`, the call's return address, where a hook (`cmpwi r18, 1`) ends the re-run. So the step sees the same
  stack addresses and return address as live. The execution loop is Cemu's `PPCCore_executeCallbackInternal`'s (a quantum, then
  `OSYieldThread`), so other guest threads keep running in between, as they do during a live step.
- **Why not re-run whole passes.** A pass draws, swaps and waits for the vsync, so a re-run frame would present and cost 16.7 ms.
  Re-running only the step is what Ember does (it calls the undetoured battle update from GGPO's advance callback).
- **Steps back to back are a path the game has.** After a stall the main loop runs a second scene step in the same pass with no
  draw between (the catch-up loop `0x033FA838`-`0x033FA860`, phase 1). Only the frame pacer's words differ on that path:
  `0x033F3B24` / `0x033F3B54` / `0x033F3B64` count the extra step and set the "catching up" flag (`0x1042B9CA`, read by
  `0x023A7DDC`).
- **The main loop's own words** are therefore not restored but set per re-run frame to the first run's values at that frame's
  hook, then put back: the frame pacer `0x1042B994`-`0x1042B9CC` (steps run in the pass `0x1042B9BC`, written at `0x033F3B70`, reset
  each pass at `0x033F3990`; the catching-up flag; the vsync counter), the frame time `0x1042BA90` (`0x033FA754`) and the pass count
  `0x1042BA94` (`0x033FAA7C`, once a pass). The pass count matters: `0x02A48B58` (11 callers in the battle code) flips a
  double-buffer bit (`+0x50`) whenever it sees a new pass (`0x02A48DF8`); with the first run's count every re-run frame sees a new
  pass, as live.
- **What a re-run doesn't repeat** is the draw side between two re-run steps. Whatever it writes that the next step reads would
  show as a re-run mismatch on the second re-run frame of a batch (the first one starts from the snapshot, taken after the draw
  side). That's the sync test's first question.
- **Inputs.** A re-run frame gets the pad results its frame had (sync: what the first run got, the tape included; mispredict: the
  tape's), at the same three post-call sites as 0003's tape. The tape isn't read again. Cemu's own `VPADRead` still runs in
  re-runs and its host-side state (the previous buttons, for trigger / release) moves on; with the tape that's overwritten, but
  netplay (phase 4) has to skip the HLE call in re-runs.
- **Rollbacks stop at the match's end** (0006's E line), where netplay's session ends.

### The region set, and why

Built at the session's first frame, from the expanded heaps seen since the game started (0001 logs each `MEMCreateExpHeapEx`, with
its caller). Rounded out to 4 KiB pages; an edge page's bytes outside the region are left out.

| region | where | why it's in |
|---|---|---|
| `data` | the executable's `.data` / `.bss`, `0x102F6C00`-`0x10CFAAD4` (10 MiB) | the RNGs, the match clock `0x104881F0`, the battle singleton `0x10470D00`, the object holder `[0x1035184C]`, the managers' pointers, the category 3 objects (their modules are in `.bss`: `0x10496788`, run 5's layout line), game globals. Brawl Online takes every module's `.data` / `.bss` too |
| `root` | the root heap: the expanded heap MEM_ARENA_2's set-up makes at boot (caller `0x03374518`; `0x11039068`, 137.8 MiB) | the object holder's managers and every fighter, weapon, item and object entry with its modules (`0x12C1E4C8`, `0x137Fxxxx`), the ground manager `0x12B14340`, the stage manager `0x12B153C0`, the camera manager `0x12B14580`, the battle sub-heaps (`0x11A78500`, `0x12D2FF80`): run 2's analysis |
| `fm` | the expanded heap holding the FighterManager `[0x102F7024]` (`0x19A00000`, 2 MiB, made at boot by NU's heap code `0x04A49AC4`) | the FighterManager and its FighterEntries (stocks, KOs, the results' tallies: 0005's `fm` / `e<i>` fields) |
| `nu` | the expanded heap right after it from the same creator (`0x19C00000`, 14 MiB) | phase 0's write map: 0.6 MB written in a battle across these two heaps, and the attribution put the render threads' writes elsewhere. Kept in until attribution shows otherwise |
| `cave` | the modpack's grown `.text`, from `0x04B77E20` (vanilla's `.text` ends at `0x04B77E1C`) to the executable's text end | the caves' data (`ACC_CACHE`, `THREADS`, the position variables, Smash Run's state, the visual caves' frame ticks): the patch tools put their writable data among their code there |

The pages a frame writes are what's saved, so the size of the set costs only memory (a mirror of it, about 165 MiB), not time.

**Left out**, each for a reason:

| left out | why |
|---|---|
| the effect heap `0x47E00000` (60 MiB, eft) | presentation: particles, emitters, eft's GPU buffers and command buffers (run 2). Restoring GPU command buffers under the GPU is how Brawl Online hung. Effect requests are de-duplicated instead (below) |
| sound: nus3 `0x4E800000`-`0x4E970000`, the sound heap `0x4EB00000` | sound is held during re-runs, not rewound (Brawl Online); the sound thread owns it |
| the rendering area `0x36600000`-`0x42220000` | GPU output: register shadows, stream-out (phase 0, run 3), written by `core0_scene_render`, `NU::CommandManager` and Latte |
| MEM1, the foreground bucket | render targets and NU's frame heaps; the attribution reports any logic-thread write there |
| the resource heap (the MEM2 space between the NU heaps and the effect heap, with the 18 MiB heap at `0x228249C0`) | loaded files, read-only in a battle; the 18 MiB heap and the 9 MiB one inside it are made at boot by code outside `cross_f.rpx` (another module at `0x04C1xxxx`) |
| `0x4BA00000`-`0x4BD60000` (right after the effect heap; 1.6-1.8 MB written per battle in phase 0) | not known; the attribution says whether the logic thread writes it |
| other modules' data, Cemu's own area (`0x0E000000`), GX2 / OS memory | OS and library state, never rewound |

**Left out inside the set** (kept live on a restore, not compared):

| left out | why |
|---|---|
| every OS thread object and stack (read again at each rollback) | each thread's own; the logic thread's stack holds only the main loop's frame (its stopwatch) above the hook |
| every OS sync object, found by its tag: mutex, event, cond, semaphore, fast mutex / cond, message queue and its message array, alarm (at the session's start, then in the saved pages every 60 frames) | owner and waiter links belong to the OS and other threads: an old copy of a mutex held by the render thread would deadlock. The effect manager's mutex (`+0xC444`) is one |
| the main loop's words (above) | host-timed, and each re-run frame gets its first run's |
| the effect manager `[0x10353CA4]` (its heap block, 0xC490 bytes in vanilla, 0x2B00 more in the modpack: `tools/effect_slots_patch.py`) | its instance pool (`+0x1540`, 100 x 0x1C0: handle, effect id, owner, follow target) and handle serial (`+0xB4`) follow eft's emitter sets, which aren't rewound |
| bytes another thread changes (write attribution, below) | render, sound, loader or host writes into the set; restoring them would turn another thread's data back under it |
| bytes Latte writes into the set (0002's GPU-write sites, on during sessions) | the GPU's |

**Write attribution** makes the last two rows data rather than guesses. For 3 frames at frame 230 (the fight has started: the match
clock starts at about 220) and every 600 frames after, every guest thread switch (0002's scheduler load / store hooks) reads and
resets the write watch of MEM2, MEM1 and the foreground bucket. Each changed byte of the set goes to the thread that just ran (or to
"between threads": the host); each page outside the set to its writer. The bytes only other threads changed are left out from then
on, and so are those the logic thread changed too ("shared": a lock word, a queue index), with each range logged by thread and by
heap block. The logic thread's writes outside the set are listed by heap: that's state the snapshot would miss. Rollbacks wait for
the first sample (they start at frame 240).

**Other threads' heap operations.** Cemu's `MEMAllocFromExpHeapEx` / `MEMFreeToExpHeap` (HLE: atomic for the guest) now report to the
probe. A restore puts a heap's lists back; if another thread allocated or freed in a restored heap since the target frame, its block
would be freed under it. Such a rollback is skipped and logged (the thread, the heap, the caller).

### Effects: what the code shows, and the choice

*Superseded by 0010 ("Phase 2, after run 3" below): effects are now rewound with the snapshot. The de-duplication described here is
kept behind `CEMU_SMASH4_RB_EFFECTS=dedupe`, and it hangs as run 3 did.*

The effect manager (`[0x10353CA4]`, 0xC490 bytes, `docs/native-notes.md` "Effect manager: bank slots"):
- **The request** `0x032F00A0(mgr, r4 bank << 16 | id, r5-r10, two stack words)` (from the facades `0x0334C5C0` / `0x0334C634`, its
  only callers, called from EffectModule and the rest of the game): locks the manager's mutex (`+0xC444`), refuses while `+0xB1` (not
  ready) or without the bank's slot (`0x032F0174`, returns 0), finds a free record in the pool (`+0x1540`, 100 x 0x1C0, `+0` handle 0
  when free), increments the serial (`+0xB4`), makes the handle `(index << 24) | serial` (`0x032F01E0`), sets the record up with eft
  (`0x0334D8D8`: the emitter set lives in the effect heap) and returns the handle (`0x032F0250`), or 0 when the pool is full.
- **The kill** `0x032F0268(mgr, handle, flag)` (facade `0x0334C6A8(handle, flag)`, 95 callers, all with flag 0) acts only if the
  record at `handle >> 24` still holds exactly that handle. So a stale handle is harmless.
- **The per-frame update** `0x032EFAE4` updates every live record (`0x0334E080`: follow targets, bones), the screen-effect manager
  and the camera block. It's reached through a function pointer (the facade `0x0334C57C`, called from `0x02D88A08`, itself called
  through a table); whether it runs inside the scene step wasn't settled from the code.
- Fighters keep handles: EffectModule's lists, WorkModule variables (`EFFECT_FOLLOW`'s handle), MSC.

Options:
- *Restore the manager with the battle* (but not eft's heap): its records would point at emitter sets eft has since freed or
  reused, and emitters made since would be orphaned. Restoring eft's heap as well means restoring GPU buffers under the GPU.
- *Suppress requests in re-runs* (return 0): the fighters would keep 0 where the ground truth has a handle: the state differs.
- *Let re-runs make them again*: every re-run frame's effects doubled; the serial drifts from the ground truth, so the handles the
  fighters keep do too; looping effects from the first run orphaned; and in a misprediction an orphan following an object the
  restore erased would follow freed memory.
- **De-duplicate (chosen)**, as Brawl Online does with sound starts: in a re-run frame, the k-th request that matches the k-th
  request of that frame's previous run (r4-r10, 32 bytes at each of them that points into MEM2, the two stack words) gets the
  previous run's handle back and makes nothing; a request that doesn't match is made. After the batch, the previous run's requests
  that nothing matched (a misprediction's) are killed through the facade. Only requests inside a scene step count (the draw side
  isn't re-run).
- So in the sync test the manager's pool and serial move exactly as in the ground truth, and the fighters keep the ground truth's
  handles. In a misprediction, the wrong timeline's effects are killed and the right one's made, so the serial (and the handles)
  then differ from the ground truth by the extra effects: values nothing in the battle compares, as far as known.
- **Not covered:** an effect the wrong timeline *killed* stays dead in the corrected one (a visual loss, unless something reads an
  effect's existence: not seen); effects made without the manager's request (sword trails, any cave calling eft directly) are made
  again in re-runs; if the manager's update runs inside the step, re-runs advance live effects one extra frame each.

**Sound** is held, not de-duplicated yet (phase 3's nus3 work): Cemu's AX frame tick (`AXOut_update`, called from the scheduler)
returns at once during a batch, so the sound thread gets no AX frame while frames are re-run; sounds the re-run frames request play
again.

### Costs (estimates from phase 0's measurements; run 1 measures them)

- **Save, every frame:** the write watch's query over the set's 42,000 pages, then two 4 KiB copies per page the frame wrote (the
  pre-image out of the mirror, the page into it). Phase 0: 880-980 pages a frame, 0.13-0.16 ms per copy pass, so about 0.3 ms plus
  the query.
- **Restore, k frames back:** the union of those frames' pages (many pages are written every frame, so about 1,000-2,000 pages for
  k = 2-7), 0.15-0.3 ms.
- **Re-run, a frame:** R, phase 0's 2.9 ms (all guest threads per step in a match; the logic thread alone 1.4-1.9 ms), plus its save.
  With the sound thread's AX frames held during a batch, somewhat less.
- **Sync test, depth 2:** about 2 x 3.2 + 0.3 + the byte check (comparing about 2,000 pages, ~0.5 ms) = about 7 ms extra a frame: the
  match should keep 60. Depth 7: about 25 ms extra, so the match runs at about half speed. Mispredict: a batch of 4 frames every
  12 or more, about 13 ms then.
- **Memory:** the mirror (about 165 MiB), the ring (depth + 3 frames of about 4 MB), the byte check's copies.
- **Attribution:** a few hundred write-watch reads per sampled frame, over 1.1 GiB each; a pause of roughly a second each time.

### Checked here

- 0001-0007 apply at `29f2f1f` with the workflow's apply loop; the result is the tree the patch was made from.
- g++ 13 syntax check (`-std=c++20 -Wall -Wextra`, Cemu's precompiled header, fmt, Boost): `Smash4Probe.cpp` (no warning in it),
  `MMU.cpp`, `MemMapperUnix.cpp`, `ax_out.cpp`, `coreinit_MEM_ExpHeap.cpp`. `MemMapperWin.cpp` (the write watch) builds only on
  Windows: the MSVC build is its check.
- `cemu/tests/rollback_store_test.cpp`: `Smash4Probe.cpp` itself, compiled with stubs for the Cemu functions it calls, on a lazily
  mapped 4 GiB guest space. The store (deltas and full copies) restores every kept byte to the target frame and leaves every
  left-out byte live; a re-run of the same frames passes the byte check; a re-run with one frame changed fails it by exactly the
  changed bytes; a later rollback over re-run frames restores the re-run timeline; OS objects are found by tag (both byte orders,
  the message queue's array, a bad queue pointer rejected).
- `tools/rollback/check_gameplay_sites.py`: 118 of 118 sites (0007's: the step call and its return, the main loop's words' writers,
  the effect request with its serial, handle and returns, the kill facade, the root heap's creator) in the vanilla executable and in
  `exe_v46z_gkb21_cem16`.
- `tools/rollback/rollback_report.py` (summarises K / Q / Y / RB lines, compares G lines with a ground truth up to the match's end):
  `rollback_report_test.py`, 10 tests; `compare_checksums_test.py`: 41.

### Unproven until run 1

- That the write watch works on Cemu's 4 GiB reservation and is cheap (P1 verifies it against comparisons every 30 frames).
- That re-running only the scene step gives the first run's state: the draw side's writes, the effect manager's update, the
  render threads reading half-restored data, other threads' writes the attribution's samples miss.
- That the region set holds the whole battle (the sync test's byte check and G lines say; the attribution lists the logic
  thread's writes outside it).
- That nothing restored belongs to another thread (a crash or freeze would say so: Brawl Online's FIFO and `FILE` table).
- That no other thread allocates in the root heap during a battle (else every rollback is skipped, and the log says by whom).
- The costs above.
- Effects: whether a re-run's requests match the first run's (the `[rb]` lines count re-attached and made), whether a
  misprediction's kills look right.
- Cemu's VPAD host state moving on in re-runs (harmless with the tape).
- A second PC.

### Phase 2 results: run 1, P1 / P2 (2026-12-01)

The 0007 build (Actions run 46567681859), the Kongo Jungle 64 tape `tape_C8.bin`. The user ran P1 and P2 and stopped there.

- **P1 (snapshots every frame, no rollback) ran normally**, apart from the attribution's pauses. Its G lines equal phase 1's C15 on
  every frame it was compared (`0 mismatches with the reference` in every 600-frame line; the match's end at 3820 again). So the
  hooks, the write watch and saving every frame change nothing in the game.
  - Saves: 0.53 ms a frame on average (6.6-8.8 ms worst, the first frames after the attribution), 380-440 pages a frame (930-1,780 on
    the results screen), the write watch's query 0.19 ms of that. Verified against comparisons every 30 frames: **0 pages missed**
    in 270 checks.
  - Attribution: 0.75-0.89 s per sample of 3 frames (1,260-1,480 thread switches). In the snapshot the logic thread changed 20-33 KB
    per sample; other threads 300-350 KB (almost all `NU::CommandManager`), the sound thread's globals in `.data`, 68 bytes both.
    Outside the snapshot the logic thread writes 3.6-4.3 MiB per sample in the rendering area (`0x366xxxxx`-`0x3Axxxxxx`), and
    allocates in the effect heap (`0x032F2014`, eft).
  - Other threads' heap operations in the restored heaps: one free at frame 2, then only after the match's end (3854-3855, a
    loader-like thread allocating in the root heap): none in the fight.
- **P2 (sync test, depth 2) froze at its first rollback** (frame 240, re-running 238-239), right after "GO!", the music still
  playing. `log.txt`: "Detected error in GPU command buffer", errors at `0x136D19AC` / `0x136D19B0` (a display list: `c0016f00 ...`,
  PM4 type-3 packets). The checksum log's last lines (frames 234-240) were lost with the freeze (not flushed).
  - **The re-run frames differed**: frame 238's G (`7370f568...`) wasn't its first run's (`99ca228e...`), nor was 239's. Which fields
    wasn't logged (0007 kept the first run's G total only).
  - **The byte check after re-running 238-239: 145,330 bytes in 552 ranges.** 132,000 of them in one 4 MiB root-heap block,
    `0x111C6E00`: PM4 packets, i.e. GX2's command pool (Cemu's default pool is 4 MiB; 0007's attribution had only caught the parts
    `NU::CommandManager` wrote in the sampled frames). About 4,500 more in display lists at `0x135D1xxx` / `0x136D1xxx`. The rest is
    plain data written by the logic thread: joint and model matrices (`0x1384C000`, `0x13927000`, copies in the FighterManager's heap
    `0x19A8E000`), and positions such as (12.19, 44.23) vs (12.18, 44.83) at `0x12CDE0F0` / `0x137EE5F4`: the stage's moving platform
    and the camera, one step apart.
- **Reading.** The restore changed GPU command memory the GPU was executing (the crash), and re-running only the scene step can't
  reproduce a frame: the step reads what's computed between two steps, by the main loop's draw side (vt `+0x2C`: the managers'
  draws, the scene's draw with the object world's draw phase and the effects' update) and the render threads it kicks. 0007's
  design (Ember's) doesn't fit this engine; Brawl Online's lesson ("the game's own render code runs in re-runs") does.

### Phase 2, after run 1: whole passes (patch 0008, 2026-12-01)

Details: `cemu/README.md`, "Whole passes (0008)".
- **Re-runs are whole main-loop passes.** The snapshot moves to the step's return (`0x033FA7E8`): save point k + 1 is the state
  after step k. A rollback restores the state after step f - 1 there and lets the main loop run on: each re-run frame gets its own
  frame timing, frame pacer update, draw side (and the render threads' work), and step, as the first run had. Nothing is called from
  the probe any more; the frame counter just goes back. The cost: re-run frames are presented and take a pass each (vsync-paced), so
  a depth-2 sync test plays at a third of the speed; phase 3's job is to make re-run passes skip presentation and run unpaced.
- **GPU command memory is never restored or compared**, from Cemu's own GX2: the command pool given to (or made by) `GX2Init`, and
  every display list built or called. GX2 work is counted by phase, so run 2 says whether the step itself builds GPU commands.
- **Diagnosis for the next difference:** Q lines name the G fields that differ and are flushed at once, W lines hold the re-run's
  values, the first run's are V lines every frame (`CEMU_SMASH4_GAMEPLAY_VALUES=1` in run 2); attribution splits the logic thread's
  writes into its step and the draw side, every range an A line with its heap block.
- The AX hold is off by default now (a re-run spans real passes).
- Checked here: 0001-0008 apply at `29f2f1f`; syntax checks; `check_gameplay_sites.py` 127/127 in both executables;
  `rollback_store_test.cpp` (whole-pass rollbacks: the byte check passes on the same frames and fails on a changed one; GPU command
  memory left out of the restore); `rollback_report_test.py` 12 tests.
- **Built** with MSVC on Actions: run 46576713463 (commit 19a4925; apply, configure, build, package and upload passed; no warning in
  `Smash4Probe.cpp` or `GX2_Command.cpp`).
- **Run 2** (`docs/rollback-phase2.md`): one session, P6, the sync test at depth 2 on the Kongo Jungle 64 tape against P1.
- **Unproven:** that whole passes give the first run's state (run 2); that excluding GPU command memory is enough for the GPU (other
  GPU-read data in the snapshot, vertex and uniform buffers, is still restored: a wrong picture at worst); that restoring the
  snapshot while the render threads are mid-frame is safe; presentation of re-run frames; the costs of re-run passes.

### Phase 2 results: run 2, P6 (2026-12-01)

The 0008 build (Actions run 46576713463), the sync test at depth 2 on the Kongo Jungle 64 tape.
- **The GPU error is gone** (`log.txt` has nothing unusual): leaving GPU command memory out of the snapshot fixed it. The build saw
  GX2's command pool at `0x111C6E00`-`0x115C6E00` (the 4 MiB block of run 1) and display lists in the root heap (three of 512 KiB at
  `0x12B0B5A0`-`0x12C8B5E0`), in the effect heap, the rendering area and Cemu's area: 821 ranges, 6.2 MB.
- **The game hung at the first rollback** (frame 240), right after "GO!". The probe log stops at frame 235 (the attribution, two eft
  allocations), the checksum log mid-line at frame 236: the tail wasn't flushed, so nothing says whether the restore ran.
- The attribution (A lines, frames 230-232): other threads changed 337 KB in the snapshot, 334 KB of it `NU::CommandManager` in GX2's
  pool, the rest thread objects, stacks and sound globals; the logic thread outside its step (the draw side) 12 KB (joint matrices,
  display-list buffers, FighterManager-heap copies, the effect manager's `+0x74`).
- **Reading.** A handover between the logic thread and a render thread was rewound on one side only. 0008 saved at the step's
  return whatever the render threads were doing (they work on the frame the draw side kicked while the step runs), restored the logic
  thread's side, and kept theirs (the attribution had seen only them write it).

### Phase 2, after run 2: parking and the watchdog (patch 0009, 2026-12-01)

Details: `cemu/README.md`, "Parking and the watchdog (0009)".
- **Saves and restores happen with the render threads parked**: at the step's return the logic thread sleeps until
  core0_scene_render, NU::CommandManager, NU::CPUSkinningManager and the MultitaskEngine threads all wait (not for a mutex), up to 100
  ms; rollbacks only go between parked save points. Brawl Online parks its threads the same way. core0_scene_render's handover,
  read in the code, is two OS events (wait on `+0x2618`, signal `+0x263C`), which the snapshot leaves out; with the thread parked
  at both ends, its memory can go back with the logic thread's, so the bytes only render threads write are now kept in the snapshot.
  NU::CommandManager's handover wasn't found in the code (its thread is created through NU's own tables); the watchdog names it if
  it's the one that waits.
- **A watchdog** logs every guest thread (state, pc, callers, the object it waits on and whether that's in the snapshot or was just
  restored) when the game stops progressing for 3 s after a rollback; **KB / KR lines** bracket each restore; the checksum log is
  flushed every frame once rollbacks start.
- Checked here: 0001-0009 apply; syntax checks; `check_gameplay_sites.py` 133/133 in both executables; `rollback_store_test.cpp`
  with a fake render thread for the park and the watchdog; `rollback_report_test.py` 13 tests.
- **Built** with MSVC on Actions: run 46580093412 (commit 28c7d2d; every step passed; no warning in `Smash4Probe.cpp`).
- **Run 3** (`docs/rollback-phase2.md`): P7, the same session as P6 on this build. If it hangs again, the watchdog's lines are the
  data for the next fix.
- **Unproven:** that parked means idle (a thread waiting on the GPU or on Cemu's own object counts as parked by default); that
  NU::CommandManager's handover is in its memory, or in OS objects; that a render thread's stack locals don't carry frame state; the
  cost of parking every frame (the logic thread now waits for the render threads to finish each frame before going on).

### Phase 2 results: run 3, P7 (2026-12-01)

The 0009 build (Actions run 46580093412), the same session as P6.
- **The first rollback restored** (KB / KR lines: frame 240's step return back to save point 238, 480 pages in 0.256 ms) and the
  main loop went on with frame 238. Then nothing more: the watchdog fired at 3.2 s and 12.2 s.
- **The logic thread was running, not waiting**: pc `0x032F42F8` / `0x032F42A8`, callers `0x032F3380 0x032EE314 0x0371F3F8
  0x033FA770`. Every other thread waited normally; the parked ones at their usual objects.
- The parks at the attribution frames (230-232) timed out (core0_scene_render ready: the attribution reads the write watch at every
  thread switch, which slows those frames); every other park took microseconds. Those save points are only refused for rollbacks.

What the code says (the same addresses in vanilla v288 and `exe_v46z_gkb21_cem16`; `check_gameplay_sites.py` checks them):
- `0x033FA770` is the main loop's pass, before the step; `0x0371F334` calls through `[r30 + 0x1C0]` the effect manager's per-frame
  release `0x032EE2E0` (r3 = the manager), which calls `0x032F3090` on the manager's `+0x44` object (`addi r3, r31, 0x44` at
  `0x032EE30C`).
- `+0x44` is a resource manager made by `0x032F2DD8` in the manager's set-up (`0x032EF8F0`, with eft's system `[+0x38]`, 200
  entries, 512 KiB): three `std::list`s at `+0x1C`, `+0x28`, `+0x34` (each `{?, sentinel, count}`; 12-byte nodes `{next, prev,
  value}`), with a 3-frame counter at `+0x40`. `0x032F3090` walks `+0x34`, moves each ready entry to `+0x28` or `+0x1C` (a new node
  from `0x032F3EDC`, the old one freed with `0x03376198`), then sorts `+0x28` (`0x032F4190`).
- `0x032F4190` is `std::list::sort`: a carry list and a 26-entry bucket array on the stack, and a loop that runs **while the list's
  count (`[+0x30]`) is non-zero**, splicing its first node into the carry (`0x032F416C`). When the ring is empty (`sentinel->next ==
  sentinel`) nothing is spliced and the count never drops: the spin at `0x032F42A8` / `0x032F42F8`.
- The nodes come from `0x03376098` -> `0x03375FB8` on the game's small-object allocator at `0x10575A54` (in `.data`; size classes
  of 8 bytes up to 0x40, pools of 0x38-byte headers at `+0x30`; larger requests go to the allocator `[+0]`). The `+0x44` object's
  other allocations go to the effect heap (`0x032F2014`: run 3's "the logic thread allocated ... in heap 0x47e00000").
- So 0007-0009's split (the manager's heap block left out, `.data` and the root heap restored) rewound the list nodes and the
  allocator's free lists and kept the lists' counts and heads: a restore after frames that moved an entry leaves a count without
  nodes (this spin), or a node the allocator thinks is free (later handed out again: a corrupted ring).

**Can the de-duplication or kill hooks loop?** Not by themselves:
- a de-duplicated request returns the previous run's handle at the request's entry, before the manager's mutex, the pool scan or any
  list; nothing is allocated or freed;
- the kill (`0x0334C6A8(handle, 0)` -> `0x032F0268`) locks the mutex, and acts only if the pool record at `handle >> 24` (100 fixed
  records at `+0x4040` in the modpack, `+0x1540` in vanilla; no free list) still holds exactly that handle, so a handle from the
  wrong timeline is a no-op; otherwise it calls `0x0334F308`, which kills the record's eft emitter set (in the effect heap, left out
  with the manager, so consistent with it);
- but both run effect code that allocates from rewound allocators (a made request sets up resources; eft's kill path reaches
  `operator new` `0x03374578` in `0x03308174` / `0x03352BD4`), so under the old split they could add to the same inconsistency;
- run 3's spin wasn't theirs: the kills run only after a rollback's last re-run frame, and the hang came in the first re-run pass,
  before the step, from the restore itself.

**The treatment, decided** (options were: snapshot the manager and eft's state together; quiesce / reset effects at the restore;
keep them consistent some other way):
- **The effect manager and the effect heap are rewound with the battle** (0010). The manager, eft and the allocators they share then
  go back together, as one system; a re-run makes its effects again from the same state, as the first run did, and the hooks check
  that it does (the same k-th request, the same handle).
- Size isn't a cost: the store copies only the pages a frame writes, and the snapshot's mirror grows by 60 MiB (to about 225 MiB).
  eft's per-frame writes (its draw buffers, particle array, emitters: phase 1's dump) add a few hundred pages a frame.
- What made this unsafe in 0007 is gone: eft's GPU command memory (display lists in the effect heap, run 2's log) is left out by
  0008, Latte's writes by 0002, and the render threads are parked at both ends by 0009 (eft's draw buffers are written on the draw
  side and by core0_scene_render). What's left is GPU-read data (eft's uniform blocks and vertex data) restored while the GPU may
  still be reading the previous frame's: a wrong picture for a frame at worst, not a hang.
- Quiescing (killing every effect made after the save point, then letting de-duplication re-match) was rejected: the kill and the
  re-made requests still allocate from rewound allocators under a live manager, the same hazard, and eft would advance its live
  effects once per re-run pass anyway (the manager's update is on the draw side, which re-runs).
- Brawl Online is the reference for keeping GPU command memory out of a snapshot (it hung restoring a GX FIFO tail); how it treats
  Brawl's own effect system wasn't checked here.

### Phase 2, after run 3: effects rewound (patch 0010, 2026-12-01)

Details: `cemu/README.md`, "Effects rewound (0010)".
- **Region `eft`**: the effect heap, `[effect manager + 0]` / `[+ 4]` (the arguments `0x032EF7D4` gives NU's heap code at
  `0x032EF824` at each battle's start; `0x47E00000` + 60 MiB). The effect manager's heap block is no longer left out.
- **Re-runs make their effects again**; the request hooks only check them (the K line's new last field: the re-run's requests
  that differ from the first run's, by arguments or handle; the session line's totals; the first 8 logged). Nothing is killed.
  `CEMU_SMASH4_RB_EFFECTS=dedupe` keeps the old way (it hangs as run 3 did), `duplicate` makes them again unchecked.
- **Parked threads' heap operations** in the snapshot's heaps no longer skip rollbacks (they go back with those threads, as their
  bytes have since 0009): eft's heap is now in the snapshot and core0_scene_render may allocate there.
- **The watchdog** reads a waiting thread's saved lr and r1 big-endian (Cemu stores them so); run 3's lines had them byte-swapped,
  hence no callers for the waiting threads.
- Checked here: 0001-0010 apply at `29f2f1f`; syntax check; `check_gameplay_sites.py` 141/141 in both executables (0010 adds the
  effect heap's set-up and the list code above); `rollback_store_test.cpp` (the effect heap found from the manager, the saved
  context read big-endian, re-run requests checked in rewind mode and de-duplicated / killed in dedupe mode);
  `rollback_report_test.py` 15 tests.
- **Built** with MSVC on Actions: run 46583925905 (commit c287277; every step passed; no warning in `Smash4Probe.cpp`).
- **Run 4** (`docs/rollback-phase2.md`): P8, the same session on this build.
- **Unproven:** that eft is deterministic from its own state (its random state is in its heap; run 4's byte check covers the heap);
  that restoring eft's GPU-read buffers only costs a frame's picture; that nothing else outside the snapshot holds a pointer to an
  effect (the screen-effect and camera blocks the manager's update touches are in the root heap); the extra save cost.

### Phase 2 results: run 4, P8 (2026-12-01)

The 0010 build (Actions run 46583925905), the same session as P7.
- **The first rollback went through**: frame 240's step return back to save point 238, 503 pages restored in 0.33 ms, frames 238
  and 239 re-run (about 1 ms of step each, 31 ms from the restore to the check in real time: three vsync-paced passes). No hang:
  effects rewound with the battle fixed run 3's. The re-run's effect requests were the first run's, handles and all (`K ... 0`).
- **The fight came back right**: the fighters, the weapons, the RNG and the FighterManager matched. The G check differed only in
  `ground,timer`; the byte check found 3,992 bytes in 193 ranges: 2,876 in the effect heap (16 pages: eft's view matrices, draw
  buffers and emitter records), 915 in the root heap (35 pages of floats: the moving platforms, the camera), 191 in `.data`
  (the match clock, sound state, a block of camera-like floats at `0x10573CE1`), 12 in the FighterManager's heap.
- **The match clock wasn't rewound in effect.** `0x104881F0`: 16 / 17 / 18 after steps 236 / 237 / 238 in the first run; the re-run
  of 238 gave 20 and of 239 gave 21 (the first run's 239 was 19, P1's 240 is 20). The byte check compares the restored pages, and
  the clock's page was one of them, so the restore did put back 17: the re-run then went to 20, i.e. the clock is recomputed in
  the step from something the snapshot doesn't rewind. 17 + 3 = 20, then + 1, fits "the clock adds the main-loop passes since its
  last update" (three passes ran between step 237's and the re-run of 238): the pass counter (`0x1042BA94`) and the frame
  pacer's words are left out of the snapshot as host-timed. But the only code that reads the pass counter directly is the replay
  input recorder (`0x02A48B58`, through `0x033FB60C`), and nothing addresses the clock directly, so the source isn't found in the
  code yet; 0011's hunt finds it in run 5. `ground` most likely follows the clock (Kongo Jungle 64's platforms move with time), and
  so do the camera floats and eft's view matrices.
- **Cemu died at the second rollback** (frame 241's step return back to 239, whose save point a re-run took): `KR` was written
  (501 pages restored), then nothing; no crash log in `log.txt`, so not an access violation through Cemu's own handler (an
  `abort()`, which is where an uncaught C++ exception ends, or a fail-fast). `log.txt` did have 25 lines "GX2RSetAttributeBuffer():
  Offset exceeds buffer size" at 00:52:35.7-.9, three per pass, seconds after the session started: during the rollbacks.
  Cemu's GX2RSetAttributeBuffer then passes `size - offset` (wrapped to about 4 GiB) and an address past the buffer to Latte.
  The game's only call is NU's attribute-buffer setter `0x036F3CE4` (the offsets come from its caller's draw data). Whether this
  is the crash isn't proven; it is the one host-side anomaly logged.
- The store's bookkeeping for that second rollback (its save point taken in a re-run, depth 2 every frame) is now in the unit test,
  also under AddressSanitizer and UBSan: clean. Found while checking: 0009's probe-log lock was one per argument list (a static in
  the `Log` template), so the watchdog and the logic thread could write the log at once; fixed in 0011.

### Phase 2, after run 4: crash reports, the GX2R guard and the clock hunt (patch 0011, 2026-12-01)

Details: `cemu/README.md`, "Crash reports and the clock hunt (0011)".
- **Crash reports** into the probe log (and the checksum log, `#` lines), flushed: an unhandled exception (chained in front of
  Cemu's own handler, which still writes its crash log), `abort()`, C++ exceptions thrown on any thread while rollbacks run (first
  chance: the type and `what()`), invalid C runtime parameters. Each names the host thread (the CPU thread, Latte, another), the
  host address with its module offset, a host stack and the rollback state (frame, re-running or not, step or draw side, the last
  restore, the logic thread's pc / lr).
- **GX2RSetAttributeBuffer** with an offset past its buffer uses offset 0 (a valid range: a frame's wrong vertices at worst) and
  the probe logs the GX2RBuffer, where it and its data live (in the snapshot or not), the caller, the frame and the phase.
- **The clock hunt**: over the pass of frame 235 (after the first attribution, before rollbacks), every 32-bit word that changes
  in the pages the logic thread writes outside the snapshot (the attribution now splits those by step and draw side) and in the
  bytes left out inside it: the ones that go up by 1 and the ones equal to the clock afterwards (`H` lines). **Watched words**
  (the clock and the battle frame count, `CEMU_SMASH4_RB_WATCH`): live, restored, after each re-run pass's draw side and step
  (`WW` lines), for the first 4 rollbacks: where the clock jumps.
- Checked here: 0001-0011 apply at `29f2f1f`; syntax checks (the Windows-only code also against the mingw-w64 headers with clang);
  `check_gameplay_sites.py` 144/144 in both executables; `rollback_store_test.cpp` (the second rollback, the hunt's compare, the
  GX2R report) also with AddressSanitizer / UBSan; `rollback_report_test.py` 17 tests.
- **Built** with MSVC on Actions: run 46588760938 (commit 564fea0, attempt 3; the first two failed downloading ninja in vcpkg; no
  warning in `Smash4Probe.cpp` or `GX2_Resource.cpp`).
- **Run 5** (`docs/rollback-phase2.md`): P9, the same session on this build. It decides: the clock's source (H / WW lines) and
  what kills Cemu (a CRASH REPORT line), or that the GX2R guard was enough.

### Phase 2 results: run 5, P9 (2026-12-01)

The 0011 build (Actions run 46588760938), the same session.
- **Where the clock jumps** (the WW line): live 19 (battle frames 243), restored 17 (241), after the re-run pass's draw side
  still 17, after the re-run step of 238 20 (242), then 20 and 21. The restore is right, the draw side leaves the clock alone, and
  the step adds 3 where the battle frame count adds 1: the step derives the clock from something the snapshot leaves out.
- **The hunt** (frame 235, 393 H lines): three words equal to the clock afterwards (`0x3A04E190` / `E310` / `E530`, outside the
  snapshot: HUD digits, it seems); among the counters that went up by 1, the pass counter's copies (`0x366222C0`, `0x39E400A4`,
  `0x3A2412A0`, `0x3B049860` ...: 1833 -> 1834, and the main loop's own `0x1042BA94`) and, in an area no region covered, right after
  the effect heap, counters that follow the battle: `0x4BA02368` 235 -> 236, `0x4BAF30F4` 233 -> 234, `0x4BC70EA0` 13 -> 14, ...
- **The logic thread writes that area in its step**: the attribution's new split lists 50 pages of `0x4BA01000`-`0x4BD1D000`
  written in the step (phase 0 saw 1.6-1.8 MB a battle written in `0x4BA00000`-`0x4BD60000` and left it as "not known"); no heap
  creation for it was logged (the probe logs expanded heaps; a frame heap or NU's own allocator wouldn't show). Battle state the
  restore leaves live there is the likeliest source of both the clock (a stage-side frame count) and `ground` (the platforms'
  motion). The pass-counter copies fit the clock's +3 equally well; 0012's watchpoints decide.
- In the byte check, the one word holding a pass-counter value is the replay input recorder's last-seen pass (`0x127A6CCC`, its
  object `+0x4C`, written by `0x02A49918` / `0x02A48E10` from `0x033FB60C`): it flips the recorder's double buffer once per pass in
  both runs, so it isn't the clock's source.
- **The crash**: the second rollback restored (501 pages), then Cemu died with no CRASH REPORT. Windows' error report (the user's
  Event Viewer): APPCRASH, exception c0000005, module "StackHash", offset `PCH_45_FROM_unknown`: an access violation with the
  instruction pointer in no module, i.e. in Cemu's recompiled code. 0011's vectored handler only reported C++ throws, stack
  overflows and heap corruption, not access violations; and recompiled code has no unwind data, so the frame-based dispatch can't
  get past its frame and neither Cemu's filter nor 0011's ever ran.
- The GX2R past-the-end warnings come in every run, even without rollbacks: not the crash (0011's guard stays).

### Phase 2, after run 5: the area after the effect heap, watchpoints and crash dumps (patch 0012, 2026-12-01)

Details: `cemu/README.md`, "The area after the effect heap, watchpoints and crash dumps (0012)".
- **Region `aft`**: `[the effect heap's end, + 0x360000)` (`0x4BA00000`-`0x4BD60000`, phase 0's range; `CEMU_SMASH4_RB_AFTER_EFT`).
  The battle state the logic thread writes there in its step now goes back with the rest. Also the likeliest cause of the crash:
  objects in the snapshot pointing into an area the restore didn't touch (or the reverse) give the game a bad pointer, and a bad
  guest pointer is an access violation in recompiled code.
- **Watchpoints** for frames 236 and 237 (Windows): the CPU thread's debug registers watch writes to the clock (DR0) and accesses to
  `0x4BA02368`, `0x366222C0`, `0x39E400A4`. Each hit records the guest thread, the phase, the guest LR and the word before it (the
  `bl` to the code that wrote or read it) and whether recompiled or Cemu code did it; DR lines when the window closes. If the clock
  still jumps, these name the code to hook.
- **Watched words** add the three counters, so the WW line shows which of them goes back with the restore and which runs on.
- **Crash dumps**: a first-chance access violation once rollbacks have run is reported (the host address and module or recompiled
  code, the address read or written and its guest address, the guest pc / lr / ctr and GPRs as the recompiler last stored them, a
  host stack) and a minidump goes to Cemu's folder (`smash4_crash_s<session>_f<frame>.dmp`; P10's .bat renames it with the logs).
- **Not changed, and why**: the cave region (`0x04B77E20`-`0x04C10000`, the modpack's grown `.text`) holds code as well as the
  caves' data, and the restore writes back whole dirty pages there; the code bytes in them are the same in every snapshot (nothing
  writes code during a battle; the probe's hooks are in vanilla `.text`, set before the session), so the recompiler's cache stays
  valid. The recompiler keeps no per-guest-memory state the restore could break other than the code it compiled.
- Checked here: 0001-0012 apply at `29f2f1f`; syntax checks (the Windows-only code also with clang against mingw-w64's headers);
  `check_gameplay_sites.py` 144/144 in both executables; `rollback_store_test.cpp` (also under ASan / UBSan); `rollback_report_test.py`
  18 tests.
- **Built** with MSVC on Actions: run 46593865781 (commit 838eac3; every step passed; no warning in `Smash4Probe.cpp`).
- **Run 6** (`docs/rollback-phase2.md`): P10, the same session on this build.

### Phase 2 results: run 6, P10 (2026-12-01)

The 0012 build (Actions run 46593865781), the same session.
- **Cemu crashed at frame 236, before any rollback** (they start at 240): the frame 0012's hardware watchpoints were armed. Its
  report (0012's handler and Cemu's own crash log both caught it this time): an access violation at `Cemu.exe+0x22ACCE`, in
  `PPCRecompiler_getJumpTableBase` (the recompiler's dispatch), reading `0xFFFFFFFFFFFFFFFF`, on the CPU thread, behind
  `KiUserExceptionDispatcher`; the guest in a model's animation code (pc `0x036D1058`, lr `0x03309B70`, r3 = `0x4BA02380`) under
  Kongo Jungle 64's barrel update (`0x023EE700`) and the stage's update (`0x03164E60`) in the step. So the debug-register traps,
  resumed into recompiled code, broke the dispatcher's state: the watchpoints were the bug, and P10 tested them, not the rollback.
- **What region aft is**: r3 and the frames around it are a barrel's motion objects, 0x340 apart (`0x4BA02380`, `0x4BA026C0`). The
  model animation heap (`tools/effect_heap_patch.py`, "the animation heap": every model instance's motion objects, 0x340 each from
  `0x0332637C`, and their per-bone arrays) is a block MEM_ARENA_2's bump allocator (`0x033746FC`) hands out at `0x03326314` right
  after the effect heap's block; its start is kept at `[0x1042428C]`, its size comes from the call at `0x03326310` (vanilla's getter
  `0x02010B18`, 22 MiB; the modpack's cave `0x04BAF024`, 46 MiB, or 160 MiB with its flag word set), and the heap made over it
  (`0x03326328`) keeps its allocator at `[0x1057DBD8]`, in `.data`. So in the modpack it is `0x4BA00000`-`0x4E800000`, right up to
  nus3's area. Not a per-frame scratch: the objects stay (their counters ran on across frames in run 5), and it isn't a MEM heap,
  which is why no heap creation was logged. Since 0007 its allocator (in `.data`) went back with every restore while its contents
  didn't; 0012's 3.4 MiB covered only the part the attribution had seen written.
- The attribution in P10 (aft in the snapshot): only the logic thread writes it, in its step and on its draw side; no other thread.

### Phase 2, after run 6: the animation heap and the traced step (patch 0013, 2026-12-01)

Details: `cemu/README.md`, "The animation heap and the traced step (0013)".
- **The hardware watchpoints are gone.**
- **Region `anim`**: the whole animation heap, `[0x1042428C]` for the size the call at `0x03326310` reaches (decoded at run time),
  replacing `aft` (`CEMU_SMASH4_RB_ANIM=0` leaves it out). The models' motion state goes back with the allocator that hands it out.
- **The traced step**: once (`CEMU_SMASH4_RB_TRACE_AT`, default 236; 0 turns it off) a live frame's scene step runs in Cemu's own
  interpreter, from the scene-step hook to the step's return, a quantum at a time with the other threads in between, as
  `PPCCore_executeCallbackInternal` runs a callback; `mftb` gets the virtual clock as in the recompiler. It records every
  instruction that changed the match clock (pc, lr, old -> new) and every instruction that loaded from outside the snapshot or
  from bytes left out of it (the logic thread's stack aside): the step's inputs a rollback doesn't put back. T lines; the first 80
  outside loads and the clock writes in the probe log. That frame runs slowly (a second or so).
- Checked here: 0001-0013 apply at `29f2f1f`; syntax checks; `check_gameplay_sites.py` 149/149 in both executables (0013's: the
  animation heap's set-up); `rollback_store_test.cpp` (the heap's size from vanilla's getter and the modpack's cave with and without
  its flag, the load-address decoder, a traced fake step writing T lines) also under ASan / UBSan; `rollback_report_test.py` 19 tests.
- **Built** with MSVC on Actions: run 46598772175 (commit 62dcb76; every step passed; no warning in `Smash4Probe.cpp`).
- **Run 7** (`docs/rollback-phase2.md`): P11, the same session on this build.
- **Unproven:** that the interpreter computes the step bit for bit as the recompiler does (if the G lines leave P1's from frame 236
  on with nothing else wrong, it doesn't; `CEMU_SMASH4_RB_TRACE_AT=0` then); that the animation heap was the clock's source (the
  traced step says either way); that the crash of run 5 was the animation heap (run 7's rollbacks say).

### Phase 2 results: run 7, P11 (2026-12-01)

The 0013 build (Actions run 46598772175), the same session.
- **`ground` is fixed**: the first rollback's re-run of frame 238 now differs from the first run only in `timer`, and the byte check
  fell to 3,116 bytes in 143 ranges. The animation heap was the stage motion's missing state (and, since 0007, its allocator in
  `.data` went back while its contents didn't).
- **The clock still jumps +3 in the re-run step** (WW: restored 17, after the draw side 17, after step 238 20; the animation heap's
  `0x4BA02368` restored to 238 and stepped to 239 like the battle frame count; the render counters `0x366222C0` / `0x39E400A4`, not
  in the snapshot, ran on by one a pass).
- **0013's traced step logged nothing** (the "tracing" line, then no result; no T lines), yet the G lines stayed P1's: Cemu's
  interpreter enters recompiled code at every `bl` / `blr` / `bctr` (`PPCRecompiler_attemptEnter`), so the probe's loop ran a few
  straight-line instructions at a time between whole recompiled stretches, never saw the instruction pointer at the step's return,
  and the logic thread stayed inside it from frame 236 on.
- **The second rollback crashed on its draw side** (restored 553 pages; then, re-running 239 .. 240, outside the step): a first-chance
  access violation reading guest `0x0000001C` in recompiled code; 0012's handler logged it and wrote the minidump. The minidump's
  exception context: the faulting instruction is `movbe eax, [r13 + rbp + 0x1C]` with r13 the guest memory base and rbp 0, i.e. a
  guest `lwz rX, 0x1C(rY)` with rY = 0. The guest lr (`0x032CD650`) is in `0x032CCFFC`'s walk over an object's children (the list
  at `+0x94`, next at `+0x24`), each called through its vtable (at `+0x18`) slot `+0x8C` with (child, owner + 0x44); ctr
  `0x03092728`, that slot for vtable `0x1015547C`, loads the child's `+0x5BC` and reads `+0x1C` from it (`0x03092828` /
  `0x0309282C`): a child whose `+0x5BC` was null after the second restore. The minidump holds only small pieces of guest memory
  (the registers' neighbourhoods), not those objects, so which pointer the restore nulled isn't readable from it. This rollback's
  save point was taken in a re-run, and the logic thread had been running inside 0013's loop since frame 236, so the crash may
  belong to that; 0014 traces exactly this pass in the interpreter, so a repeat comes with the exact guest pc and registers.

### Phase 2, after run 7: traced passes (patch 0014, 2026-12-01)

Details: `cemu/README.md`, "Traced passes (0014)".
- **The recompiler stays out of a traced pass**: `PPCRecompiler_attemptEnter` and `attemptEnterWithoutRecompile` return at once for
  the traced thread's `PPCInterpreter_t` (`Smash4Probe::InterpretOnly`); the other threads keep the recompiler.
- **What's traced**: the first re-run pass after each of the first two restores, its draw side and then the re-run step, from the
  step-return hook to the next step's return (`CEMU_SMASH4_RB_TRACE=0` turns it off): the first is where the clock jumps, the
  second where run 7 crashed. The live step only with `CEMU_SMASH4_RB_TRACE_AT=N`.
- **T lines** now say whether each clock write and each outside load came on the draw side or in the step; during a traced pass a
  crash report adds the last 64 guest pcs and the interpreter's exact pc / lr / ctr / GPRs.
- The interpreter may not compute floats bit for bit as the recompiler does; if the traced rollbacks' byte checks show small
  float differences that the untraced ones don't, that's why.
- Checked here: 0001-0014 apply at `29f2f1f`; syntax checks (`PPCRecompiler.cpp` too); `check_gameplay_sites.py` 153/153 in both
  executables (0014's: the draw-side code run 7 crashed in); `rollback_store_test.cpp` (the stub interpreter sees `InterpretOnly`
  while traced, not after) also under ASan / UBSan; `rollback_report_test.py` 19 tests.
- **Built** with MSVC on Actions: run 46602354364 (commit 98e8d00; every step passed; no warning in `Smash4Probe.cpp` or
  `PPCRecompiler.cpp`).
- **Run 8** (`docs/rollback-phase2.md`): P12, the same session on this build.

### Phase 2 results: run 8, P12 (2026-12-01)

The 0014 build (Actions run 46602354364), the same session.
- **The traced passes worked**: 1.37 million instructions each (0.71 million on the draw side), 57-65 ms, wholly in the interpreter.
- **The clock's writer**: `stw r0, 0x150(r12)` at `0x02FD348C` in `0x02FD3454` (called at `0x02FD4A5C` from `0x02FD4A48`): it copies its
  object's `+0x314` into `[[obj + 0x14] + 0x12688 + 0x150]`, the match clock; 17 -> 20 in the first rollback's re-run step, 20 -> 23
  in the second's. So the +3 is in `obj + 0x314`. The only direct store to `+0x314` in the code is a setter (`0x02FD7CC4`, slot
  `+0xD8` of vtable `0x1014C730`), reached through vtables, so its callers aren't found statically; 0015 follows the value back
  at run time.
- **The step's loads from outside the snapshot** are almost all read-only data (`.rodata` / vtables at `0x101xxxxx`, below the `data`
  region) and resource files (`0x1EC0xxxx`-`0x2216xxxx`); the step reads the pass counter `0x1042BA94` once (the replay recorder,
  `0x033FB610`) and the frame pacer's catch-up flag.
- **The re-run G also differs in `wp`** now (with `timer`); the printed weapon fields match, so it's a field the hash covers but the
  V line doesn't show; not traced yet (likely time-driven like the clock).
- **The crash recurred at run 7's site** (same guest registers, so deterministic): second rollback, re-running 239 .. 240, on the
  draw side of the second re-run pass (re-run frame 240's), after the traced pass (frame 239's) had finished normally: not 0013's
  loop.

### Phase 2, after run 8: the clock's source and the whole batch traced (patch 0015, 2026-12-01)

Details: `cemu/README.md`, "The clock's source and the whole batch traced (0015)".
- **The clock write followed back**: in a traced pass each GPR carries the load addresses its value came from (taint through the
  common integer ops: add / subf / mullw / divw / and / or / xor / shifts / rlwinm / addi / ori / ...), and every store is kept
  (address -> pc, lr, value, sources). A change of the match clock is followed back up to 6 steps: each source word, whether it's in
  the snapshot, left out or outside, its value, and the store in this pass that wrote it and from what. TC lines and the probe log.
  So run 9 says which object `+0x314` belongs to and where its +3 comes from.
- **The whole re-run batch is traced**: the trace of a rollback runs on through the intermediate step-return hooks (executed by the
  interpreter) until the last re-run step's return, so run 8's crash pass is inside it.
- **A crash report during a traced pass** adds the pass's last 32 loads (pc: address = value) and where the GPRs point (region,
  heap block), so the null `+0x5BC` and its object are named.
- Checked here: 0001-0015 apply at `29f2f1f`; syntax checks; `check_gameplay_sites.py` 159/159 in both executables (0015's: the
  clock's writer and the `+0x314` setter); `rollback_store_test.cpp` (the store and taint decoders; a fake pass whose clock write is
  followed back to an outside load) also under ASan / UBSan; `rollback_report_test.py` 19 tests.
- **Built** with MSVC on Actions: run 46607394616 (commit 10afd46; every step passed; no warning in `Smash4Probe.cpp`).
- **Run 9** (`docs/rollback-phase2.md`): P13, the same session on this build.

### Phase 2 results: run 9, P13 (2026-12-01)

The 0015 build (Actions run 46607394616), the same session.
- **The clock's source**: followed back, the clock's value is its object's `+0x314` at `0x12B60A94` (an 0x838-byte block at
  `0x12B60780` in the root heap, vtable `0x1014C724`), stored in the step at `0x02FCF640`, and **left out of the snapshot**: the
  restore never put it back, so every re-run step added to the live value.
- **The crash chain** (the crash report's last loads and GPRs, during the traced batch): the draw-side walk's child `0x12B639C0`
  (vtable `0x101554DC`, an 0x5CC block) -> `+0x5BC` = `0x12C89A80` (an 0x140 block) -> `+0x1C` = `0x13A4F488` (an 0x68 block) ->
  `0xFFFFFFFF` at `0x13A4F800`, `+0x20` = `0x13A4F500` -> `0xFFFFFFFF` at `0x13A4F878`: an index of -1 read as a pointer (guest
  `0x00000003`).
- **Why they were left out**: GPU command memory. Three 512 KiB display lists, `0x12B0B5A0`-`0x12B8B5A0`, `0x12B8B5C0`-`0x12C0B5C0`,
  `0x12C0B5E0`-`0x12C8B5E0`, were reported by `GX2BeginDisplayList` in the menus, long before the battle, with their capacity;
  0008 kept every range seen since boot left out, so after the menus freed those blocks and the battle reused them, the clock's
  object, the crash chain's child and its `+0x5BC` object (and, likely, the weapon state behind `wp`) all sat in "GPU command
  memory": their bytes ran on live while the structures around them went back. Run 8's step loads from "left out" root ranges
  (`0x12B64190`..`0x12BB8FCC`) were the same thing.

### Phase 2, after run 9: GPU command memory per battle (patch 0016, 2026-12-01)

Details: `cemu/README.md`, "GPU command memory per battle (0016)".
- **A display list counts only for the bytes it used**: `GX2BeginDisplayList` / `Ex` record the list as being built; `GX2EndDisplayList`
  (now reported by Cemu's GX2, kind 3) gives its used size, and only that range is left out. Lists only called are counted with
  the size they're called with, as before.
- **Per battle**: the battle's seed forgets every display list seen before it; GX2's command pool stays. Lists built or called in
  the battle are left out as they appear.
- **A check**: the attribution now lists the bytes the logic thread changed in its step that the snapshot leaves out, by why
  (LX lines; the loop's words, threads' own objects and stacks, and OS objects only counted). Anything else there is battle state
  wrongly left out.
- Not changed: ranges written by the logic thread and a non-parked thread (sound, GX2's event thread, the host) stay out; the LX
  lines will show if the logic thread writes any of them in its step.
- Checked here: 0001-0016 apply at `29f2f1f`; syntax checks (`GX2_Command.cpp` too); `check_gameplay_sites.py` 161/161 in both
  executables; `rollback_store_test.cpp` (a display list counted only when ended, with its used size; a battle's start keeping
  only the pool) also under ASan / UBSan; `rollback_report_test.py` 20 tests.
- **Built** with MSVC on Actions: run 46611314869 (commit cbeef49; every step passed; no warning in `Smash4Probe.cpp` or
  `GX2_Command.cpp`).
- **Run 10** (`docs/rollback-phase2.md`): P14, the same session on this build, the traced batches still on.

### Phase 2 results: run 10, P14 (2026-12-01)

The 0016 build (Actions run 46611314869), the same session.
- **The match clock is right**: its source `0x12B60A94` is in the snapshot now and the re-run goes 17 -> 18 -> 19, as the first run.
- **Three rollbacks completed** (K lines at 240, 241, 242): past the old second-rollback crash. Byte checks: 7,061 / 3,982 / 2,688 bytes.
- **The re-run G still differs in `wp`** (every rollback) and in `ground` at the third. The V line printed the weapon's status, motion,
  frame, position, direction and summed speed, all equal: the difference is in a field the hash covers and the line didn't print
  (each energy's values, the id's high half). 0017 prints them, and the ground pools' own hashes.
- **The fourth rollback crashed in its step** on a sound handle: 0x03678D80 asks 0x03673234 whether the handle is still good, then
  calls its object's vtable slot +0x6C; the object (`0x4E9101E0`, nus3's memory) had been freed and reused, so the slot held
  `0x6D617000` ("map\0") and the recompiler jumped to it.
- **Sound handles, read in the code**: `{ +0 object, +4 the sound system's generation [0x10446614], +8 magic 0x00876500, +0xC flag }`,
  in battle memory; each holds a reference on its object (refcount at `+0x18`, atomic inc `0x0369945C` / dec `0x03699478`); attach
  (`0x03673424`) releases the old object and takes the new one, release (`0x036733C0`) drops it; the sound thread frees an object at 0.
  The handles go back with a restore, the refcounts don't: a handle released after the save point comes back holding an object
  the sound thread may have freed (this crash), and one attached after it leaves an extra reference.
- The LX lines (bytes the step writes but the snapshot leaves out) list the sound system's globals (`0x10446xxx`: its generation
  among them, `0x10490C64`, `0x1057B867`), shared with nus::DeviceUpdateThread: the live sound system's own state, rightly left out.

### Phase 2, after run 10: sound handles (patch 0017, 2026-12-01)

Details: `cemu/README.md`, "Sound handles (0017)".
- **Release** (`0x036733C0`, on the logic thread while rollbacks run): the handle is cleared as the game's code would, but the
  refcount decrement is held back, tagged with the latest save point, until no rollback can reach before it (the ring's size + 1
  save points later), then applied; a restore drops the held ones after its save point (the restored handle holds that reference
  again).
- **Attach** (`0x03673424`): runs as usual and is recorded; a restore takes back the references taken after its save point.
- **Check** (`0x03673234`): a handle whose object doesn't look alive (its vtable outside the executable's data, the vtable's +0x24 /
  +0x6C not code, its refcount 0 or absurd) is reported finished, so its caller doesn't use it (counted, the first 8 logged).
- The session's end applies every held decrement. `CEMU_SMASH4_RB_SOUND=0` turns it all off.
- Sound starts aren't de-duplicated yet: a re-run starts its sounds again (heard twice) and its handles point at new objects, so
  handle values in battle memory can differ from the first run's in the byte check.
- **V lines**: non-fighter objects (weapons, items, ...) also print each energy's two values and flag and the id's high half; the
  world line prints the ground pools' hashes.
- Checked here: 0001-0017 apply at `29f2f1f`; syntax checks; `check_gameplay_sites.py` 173/173 in both executables (0017's: the sound
  handle code); `rollback_store_test.cpp` (a release held and dropped by a restore, held and applied out of reach, an attach undone,
  a dead object reported finished, the flush at the end) also under ASan / UBSan; `rollback_report_test.py` 20 tests.
- **Built** with MSVC on Actions: run 46616311167 (commit 827851b; every step passed; no warning in `Smash4Probe.cpp`).
- **Run 11** (`docs/rollback-phase2.md`): P15, the same session on this build.

### Phase 2 results: run 11, P15 (2026-12-01)

The 0017 build (Actions run 46616311167), the same session.
- **Rollbacks hold up**: 361 rollbacks in the first 600 frames (one every frame, 2 frames deep), the re-run G equal to the first
  run's in all but the first two; Cemu ran to session 1 frame 966. Restores 0.34 ms avg (556 pages), re-run passes 16.9 ms avg.
  Sound handles: 5,994 releases held (2,692 applied, 3,275 dropped by a restore), 6,181 references taken (3,402 undone), no stale
  handle. The byte check still differs at every rollback (re-run sound starts make new voices, so handle words differ).
- **The wp / ground differences** (frames 238 and 240) came only in the first two rollbacks, the traced ones (their passes run in
  Cemu's interpreter); every untraced rollback after them matched. The V line's 4 decimals showed nothing: the bits differ.
- **The crash** (frame 966, re-running 966 .. 967, in the draw side): the model teardown `0x0341EE14` runs `0x034786D4` on
  `[model + 0x6E4]` (at `0x0341F154`); it calls each of 3 entries' vtable slot `+0x14` (stride 0x14; lr `0x03478718`). The entry
  `0x417DD040` is in the rendering area `0x36600000`-`0x42220000`, outside the snapshot: the first run's draw side had torn it
  down, the restore brought the model back but not it, and its slot read 0 (pc 0). The host faults that followed (`+0x27C89F` on
  the CPU thread, `+0x223BFC`, `+0x501726` reading `0x48`) are Cemu following that null.
- **"Detected error in GPU command buffer"** at `0x136D1A20` (the root heap): an effect draw list (packets reference eft memory
  `0x47F753xx` and `0x48EDC1C0`), 0x600 bytes, its first word not a packet header: the GPU read it while a restore was rewriting it.
- `0x36EBE000`-`0x36EC6000`: written only by Latte (host) in the rendering area: GPU output, left out by the attribution.
  The GX2RSetAttributeBuffer lines (caller `0x036F3DAC`, offsets past the buffer) start at frame 0, live, before any rollback:
  the game's own, as in a vanilla run.
- **No sound effects**: each restore dropped the references the rewound frames' starts had taken, the sound thread let those
  voices go, and the re-run started them again only to lose them a frame later.
- **Effects staying on screen** (landing, dash, shield hit) with no effect request differing (96 the same, 0 different): the effect
  manager and its heap went back, so what stayed was drawn from memory the GPU had cached on the host or written itself.
- **"Constantly rolled back" and lock-ups**: re-run passes were presented and waited for vsyncs; the only failed parks (100 ms each,
  frames 230-232 and 830-832) came while the attribution was sampling, and two rollbacks were skipped after them for an unparked
  save point.

### Phase 2, after run 11: sound starts, the rendering area, presents (patch 0018, 2026-12-01)

Details: `cemu/README.md`, "Sound starts, rendering area, presents (0018)".
- **Sound starts de-duplicated** (Brawl Online's way): the SoundModule's two starts (`0x03673854`, `0x03673974`) make a voice with
  a NUS command (`bl 0x036768F0` at `0x03673934`, `bl 0x03676FA0` at `0x03673A54`) and attach the handle to it. Those calls are
  hooked: each first-run start is recorded by frame and order (player, sound and its first 0x20 bytes, handle or not) with the
  voice its attach got; a restore keeps the references after its save point waiting; a re-run start that matches keeps the first
  run's voice (the maker isn't called; the waiting reference goes to the game's attach), one that doesn't makes its own, and at the
  batch's end the references no re-run took back are dropped, so only the sounds the corrected timeline doesn't ask for stop.
- **The rendering area** `0x36600000`-`0x42220000` is a snapshot region (the crash's render objects); the attribution leaves out
  what only other threads or the GPU write and keeps the parked render threads' own.
- **The GPU drained before a restore** (host-side wait on the retire timestamp, nothing added to the command stream) and the
  restored pages reported to Latte's buffer cache as a DCFlush would (the effects that stayed, if they came from cached buffers).
- **Re-run passes present nothing** and don't wait for vsyncs or flips; the pass after the batch presents.
- **No park while the attribution samples** (no rollback runs then; it had cost 3 x 100 ms each time).
- Traced passes off unless `CEMU_SMASH4_RB_TRACE=1`; V lines print `posx=` / `speedx=` (the float bits).
- Each has a switch: `CEMU_SMASH4_RB_SOUND_DEDUPE`, `_RENDER`, `_GPU_DRAIN`, `_GPU_FLUSH`, `_SKIP_PRESENT` (`=0` turns it off).
- Not done: effects drawn from GPU-written memory (particles the GPU simulates, stream-out) aren't rewound; if P16 still shows
  effects staying, that's next. Start sounds without a handle that a re-run no longer asks for play on (nothing holds them).
- Checked here: 0001-0018 apply at `29f2f1f`; syntax checks (`Smash4Probe.cpp`, `GX2.cpp`, `GX2_Event.cpp`); `check_gameplay_sites.py`
  183/183 in both executables (0018's: the voice makers' calls, the present and vsync calls, the crash site);
  `rollback_store_test.cpp` (starts kept with and without a handle, dropped at the batch's end, made again; the drain; restored
  pages in runs; presents skipped only in re-runs; no park while sampling) also under ASan / UBSan; `rollback_report_test.py` and
  `compare_checksums_test.py`.
- **Built** with MSVC on Actions: run 46624083956 (commit 31e8383; every step passed; no warning in the changed files).
- **Run 12** (`docs/rollback-phase2.md`): P16, the same session on this build.

### Phase 2 results: run 12, P16 (2026-12-01)

The 0018 build (Actions run 46624083956), the same session.
- **A freeze at session 1 frame 269**, after 29 rollbacks (240 .. 268), re-running 267 .. 268 after the restore at 269 (1,619
  pages). The watchdog: the logic thread (pc `0x00E09AB8`, lr `0x036D512C`, callers `0x0371F364` `0x033FA770`: the draw side) and
  NU::CommandManager (parked, caller `0x036ED4D8`) both waited on the cond at `0x39E40960`, in the rendering area.
- **Why** (read in the code): the manager and the draw side hand work over through `{ +0 cond, +0x1C mutex, +0x48 a 64-bit state }`
  at manager `+ 0x120`; `0x036D50D8` waits on the cond until the state equals a wanted value: 0 (idle) for the draw side
  (`0x036ECDF4`), 1 (work) for the manager (`0x036ED4D4`). The state's word `0x39E409AC` is written only by `core0_scene_render` and
  the manager (attribution `r`), both parked, so 0018 kept it in the snapshot under the 0009 rule; the restore wrote it back with
  both threads waiting and nobody signalled. The watched counters agree: `0x39E400A4` (also `r`) went back from 1714 to 1712 with
  the restore, while `0x366222C0` (written by other threads too: left out) did not.
- **164 "Detected error in GPU command buffer" dumps**, first at 0x136D1C40 (then 0x136D2800), each walking +4: eft data
  (`000000bf 00060000 ...`, not a packet) run as a display list. The bytes are the draw side's (attribution `d`, root heap block
  `0x136D0F20` of 512 KiB). The GPU drain didn't stop them, so a call to that address comes after the restore: a list address
  brought back by the restore (in 0018, NU's queue in the rendering area among them), or a call queued in a command buffer.
- The good: a restore 1.07 ms, a re-run 1.5 ms a frame, a rollback 22 ms from restore to check (33 in run 11); no G mismatch in
  29 rollbacks; byte-check differences now 56-84 KB a rollback (1,500-2,300 ranges), most in the rendering area. Too short to tell
  about sound, effects and jitter.

### Phase 2, after run 12: render threads' bytes, condition wake-ups (patch 0019, 2026-12-01)

Details: `cemu/README.md`, "Render threads' bytes, condition wake-ups (0019)".
- **In the rendering area the render threads' own bytes stay out**: the attribution leaves them out there like any other
  thread's, so the area goes back only where the logic thread wrote it (the draw side's render objects, run 11's crash). Chosen over
  taking the area back out and deferring the draw side's teardowns (as 0017 defers sound releases): run 11's crash showed one
  teardown path (`0x034786D4`), but the draw side writes thousands of ranges there from many paths, and holding each of their frees would
  need every path found; restoring what the logic thread wrote covers them all, and leaves the render threads' state (which stayed
  live through 966 frames in run 11) as it was.
- **Conditions woken after each restore**: each cond a parked thread waits on gets one wake-up with no reschedule, so a predicate
  a restore changed under a waiting thread is seen (a cond's waiter re-checks its predicate anyway; events and the rest are left
  alone). `CEMU_SMASH4_RB_COND_WAKE=0` turns it off.
- **Display list calls checked**: a call whose first word isn't a PM4 packet header is counted and the first 16 logged with the
  calling thread and its lr, to find who still holds the stale list address if the errors remain.
- Checked here: 0001-0019 apply at `29f2f1f`; syntax checks; `check_gameplay_sites.py` 187/187 in both executables (0019's: the
  handshake wait and its two callers); `rollback_store_test.cpp` (a parked thread's cond woken, not an event or an unparked thread;
  the area's bounds; a bad list call counted) also under ASan / UBSan; `rollback_report_test.py`, `compare_checksums_test.py`.
- **Built** with MSVC on Actions: run 46629162905 (commit 21ab105; every step passed; no warning in `Smash4Probe.cpp`).
- **Run 13** (`docs/rollback-phase2.md`): P17, the same session on this build.

### Phase 2 results: run 13, P17 (2026-12-01)

The 0019 build (Actions run 46629162905), the same session.
- **A crash at the first rollback**: the restore at frame 240 (back to 238, 1,555 pages), then 227 ms later, while re-running
  238 .. 239 outside the step, an access violation in guest code reading `0xC`: guest pc `0x03729378` (entered from `0x036F4600`,
  a command the manager runs through its ctr), sp `0x115D6DB0`, NU::CommandManager's stack. The logic thread was waiting (lr
  `0x033026F0`).
- With 0019, in the rendering area only the logic thread's bytes went back: the producer side of NU's command queue was rewound,
  the manager's own side (its positions, written only by it) stayed live, and the manager read an entry that wasn't there.
  0018 (the whole area) had deadlocked it, run 11 (the area out) ran 966 frames.
- No "display list called" line and no GPU command buffer error before the crash.

### Phase 2, after run 13: teardowns held, rendering area out (patch 0020, 2026-12-01)

Details: `cemu/README.md`, "Teardowns held, rendering area out (0020)".
- **The choice**: the rendering area goes back out of the snapshot (run 11's rule, which held up for about 700 rollbacks), and run
  11's crash is fixed where it happens: the model render data's teardown (`0x034786D4`, called only at `0x0341F154` from the model
  teardown `0x0341EE14`) is held while a rollback can reach it, like 0017's sound releases. A restore before it drops it (the
  restored model finds its render data intact and the re-run tears it down again); once out of reach it is made, before the save.
- Why not restore the area coherently (save and restore only with NU's command manager idle and its queue empty): the manager's
  queue and positions, its handshake state and its waiting thread's stack would all have to agree at every save point and every
  restore; runs 12 and 13 broke on two different halves of that, and parking already waits for the manager to be idle without
  making its state restorable. Holding one teardown is narrow and was the only crash in 966 frames of run 11.
- Why not every free in the area: its blocks are NU's own (no heap the probe saw made), freed through many paths (thousands of
  draw-side ranges); the teardown is the one path seen failing. The release loops in it now also skip entries whose vtable isn't
  live, as a guard.
- Kept from 0019: the conds parked threads wait on are woken after a restore; display list calls are checked.
- Checked here: 0001-0020 apply at `29f2f1f`; syntax checks; `check_gameplay_sites.py` 194/194 in both executables;
  `rollback_store_test.cpp` (a teardown held, dropped by a restore, let go out of reach, made outside rollbacks; the guard) also
  under ASan / UBSan; `rollback_report_test.py`, `compare_checksums_test.py`.
- **Built** with MSVC on Actions: run 46633394354 (commit aab33b2; every step passed).
- **Run 14** (`docs/rollback-phase2.md`): P18, the same session on this build.

### Phase 2 results: run 14, P18 (2026-12-01)

The 0020 build (Actions run 46633394354), the same session.
- **724 sync rollbacks** (240 .. 968) with no G mismatch: the first two rollbacks' wp / ground differences went with the traced
  passes. Restore 0.36 ms, a re-run step 1.15 ms, a rollback 15.0 ms from restore to check (22.6 max; 33.5 in run 11). Effect
  requests in re-runs: 96 the same, 0 different. The user heard the sound and it matched the play.
- **Byte-check differences** about 1 KB in about 35 ranges a rollback. By where (the probe log's first ranges): the effect heap
  (eft, 194 of 288 ranges: particles' floats; effects aren't in the G checksum), one byte in the root heap's 1.2 MiB block
  `0x1107F080` (68), 7 bytes of .bss at `0x1057B725` (22; next to the sound system's globals the LX lines showed), the
  FighterManager's heap (3, 2 bytes) and NU's heap (1, 3 bytes). None is gameplay state the G checksum covers; not fixed yet.
- **The crash at frame 966 again** (as in run 11: the same tape, so the same frame), re-running 967 .. 968 in the draw side:
  guest pc `0x0341F158` (entered after 0020's held call), lr `0x0341F178`, ctr 2. The model teardown went on to release
  `[model + 0x790]` through its vtable (`0x0341F174`), another render object the first run had destroyed. What is torn down then:
  at frame 967 Mario (f1), shielding (status 22) since before 962, is hit by DK (status 37: damage 0 -> 4.2, status 70); the model
  is most likely his shield's, ending with the hit.
- **3 "Detected error in GPU command buffer"**, all matched by 0019's check: NU::CommandManager (lr `0x032F2338`) calling a list at
  `0x13651A00` (block `0x13650F00` of 512 KiB in the root heap) whose first word was `0x05040504`, at frames 577 - 578, re-running.
- **The frame rate**: with a rollback every frame each frame costs about 15 ms more, so the game can't keep 60.

### Phase 2, after run 14: destructor releases held, display-list blocks, rollback time (patch 0021, 2026-12-01)

Details: `cemu/README.md`, "Destructor releases held, display-list blocks, rollback time (0021)".
- **All the model destructors' releases through a vtable are held** like 0020's teardown (15 sites in `0x0341EE14`, the base
  destructor `0x0341F2EC` and its four derived destructors): the next one after 0020's was run 14's crash.
- **A display list's whole heap block (64 KiB - 2 MiB) is left out**, so NU's display-list arenas aren't put back under the
  command manager.
- **KT lines** split each rollback's 15 ms by guest thread, for the next step on speed (real netplay needs 2 - 7 frame rollbacks in
  16.7 ms).
- **Built** with MSVC on Actions: run 46638084785 (commit 7ce8532; every step passed; no warning in `Smash4Probe.cpp`).
- **Run 15** (`docs/rollback-phase2.md`): P19 with a rollback every 4th frame (`CEMU_SMASH4_RB_EVERY=4`, full speed: to judge effects
  and the picture), then P20 with one every frame.

### Phase 2 results: run 15, P19 (2026-12-01)

The 0021 build (Actions run 46638084785). P19: the same session with a rollback every 4th frame; P20 (every frame) wasn't run.
- **570 rollbacks** (240 .. 2528) with no G mismatch; frame 966 passed (15 of 15 destructor sites held). The byte check still differs
  (the first: 1,061 bytes in 41 ranges from `0x1057B627`), as in run 14. 40 - 45 fps.
- **A freeze at frame 2528**, after the restore (588 pages) and the batch 2526 .. 2527: the logic thread running (state 2) at a Cemu
  export stub, lr `0x04A58D08`, callers `0x04A56048 0x032EFD54 0x02D88C44 ...`: inside a free from the effect library's deferred-free
  flush (`0x04A58C8C`: frees the list of three frames back through the allocator `[0x1045581C]`'s slot `+0x1C`). The audio stopped
  with it (the logic thread never yields again). NU::CommandManager was ready, not waiting: not the cause.
- **Sounds sometimes repeated**: the session lines say "sound starts 0": 0018's two hooked start paths make no start in a battle.
- **Effects still stay on screen** (dust clouds, shield hits), with every re-run effect request the same as the first run's.
- **2 + 1 "Detected error in GPU command buffer"** at `0x135D19E0` and `0x135D24A0`, both inside the block `0x135D0EE0` that 0021 leaves
  out: NU::CommandManager called lists whose first words the draw side had since overwritten.
- **Time**: a rollback 20.0 ms from restore to check (24.8 max): the logic thread 3.93 (re-run steps 2.51), the render threads 1.81,
  other threads 1.08, and 13.19 with no guest thread running.

### Phase 2, after run 15: deferred frees, all sound starts, waits (patch 0022, 2026-12-01)

Details: `cemu/README.md`, "Deferred frees, all sound starts, waits (0022)".
- **The deferred frees are held** like 0021's releases, and the three deferred-free lists go into the snapshot when they're outside
  it, so a pointer the first run freed isn't freed again by the re-run.
- **The sound de-dup covers all nine start paths**, in the step and after it.
- **The logic thread's waits** during rollbacks are summed by object and lr and logged, to find the 13 ms.
- Not done: the effects that stay (the requests match, so it's the drawing side: the next step is to find what draws them); the
  display-list errors (a list address in NU's live queue whose memory the re-run's draw side reuses: the arena's offset goes back
  with the snapshot, the queue doesn't).
- **Built** with MSVC on Actions: run 46707876212 (commit 9953b57; every step passed; no warning in `Smash4Probe.cpp`).
- **Run 16** (`docs/rollback-phase2.md`): P21 (every 4th frame) and P22 (every frame).

### Phase 2 results: run 16, P21 (2026-12-01)

The 0022 build (Actions run 46707876212). P21: a rollback every 4th frame; P22 wasn't run.
- **553 rollbacks** with no G mismatch; all 16 held sites and all 9 sound start paths hooked; the three deferred-free lists are in the
  eft region (`0x47E00080`, `0x47E00D00`, `0x47E01980`, 0xC00 bytes each). Fewer effects stayed near the start; the sound was about
  the same.
- **A freeze at frame 2463**, after the batch 2458 .. 2459 (restore at 2460, 585 pages): the logic thread running at a Cemu export
  stub (pc `0x00E0934C`), lr `0x032F2014`, callers `0x04A5BF80 0x04A55BA4 0x04A55F78 0x0334DC34 0x032F0234 ...`: an effect being made
  (`0x032F0234` -> `0x0334D8D8` -> `0x04A55BF0` ...) allocates through the effect library (`0x04A58AE0`: `[0x1045581C]`'s slot `+0x14`
  -> `0x032F1FE0`, which calls its heap's slot `+0x1C`) and never comes back: the heap's lists (or lock) were already broken.
- **Where a rollback's time goes**: 0022's wait log puts the logic thread on queue `0x10491328` (core0_scene_render's done event)
  from lr `0x033026F0` for about 2,150 ms in 149 waits per 600 frames: 14.4 ms a rollback, waiting for the scene to be drawn.
- **Sound**: 600 starts per 600 frames, 298 re-run starts given the first run's voice, none made again; quick repeats are still heard,
  so they don't come from new starts.
- One "Detected error in GPU command buffer" at `0x13651A00` (block `0x13650F00`), 10 s before the freeze.

### Phase 2, after run 16: scene renders skipped, heaps checked (patch 0023, 2026-12-01)

Details: `cemu/README.md`, "Scene renders skipped, heaps checked (0023)".
- **Re-run passes aren't drawn**: the scene render thread skips its draw in them (they were never shown since 0018), which should
  take the 14 ms wait out of each rollback.
- **The snapshot's heaps are walked** around every restore and held operation, so the next freeze of this kind names the heap, the
  frame and the step where its lists first went wrong (and rollbacks stop there instead of the game freezing later).
- Not done: the freeze's cause itself (what breaks the heap), the sounds' quick repeats (not new starts: something else the re-run
  passes send to the sound system), the effects that stay, the display-list errors.
- **Built** with MSVC on Actions: run 46712819705 (commit fea778a; every step passed).
- **Run 17** (`docs/rollback-phase2.md`): P23 (every 4th frame) and P24 (every frame).

### Phase 2 results: run 17, P23 (2026-12-01)

The 0023 build (Actions run 46712819705). P23: a rollback every 4th frame; P24 wasn't run.
- The user: sound much better, far fewer effects staying; landing dust, dash dust and some wind effects always stay, a shield-hit
  effect stayed past a point; a desync about 40 s in (DK fell, and the audio and music stopped), a crash about 50 s in.
- **The heap check found the damage**: right after the restore at frame 2239, the effect heap's free chain was broken (block
  `0x49489D00`'s back link `0x49488780`, not `0x49488D00`). `0x49489D00`-`0x49489D50` was among 86 ranges in the effect heap left out as
  GPU-written (0x100-byte blocks); the heap had reused the address for a free block, whose header the restore kept live.
- Rollbacks stopped right there, in the middle of the batch 2238 .. 2239: the tape stopped at frame 2240 ("live pads from here")
  and G mismatched from 2240: the desync. The crash at frame 3233: an access violation in the deferred free (lr `0x04A58D08`) on
  the broken heap.
- **Time**: 19.4 ms a rollback, 12.5 with no guest thread; the wait on the scene render's done event was still 13.3 ms a rollback,
  once each, though 0023 skipped all 298 re-run draws per 600 frames.

### Phase 2, after run 17: GPU writes in heaps, heap repair, clean stops (patch 0024, 2026-12-01)

Details: `cemu/README.md`, "GPU writes in heaps, heap repair, clean stops (0024)".
- **GPU-written ranges inside heap regions stay in the snapshot** (only .data's and the caves' are left out): the cause of run 17's
  damage. These were the effect heap's GPU particle blocks: going back with the rest may also be why some effects stayed.
- **A heap a restore leaves damaged is restored again whole** and checked again; the rollback goes on if it's whole.
- **Rollbacks stop only at a batch's end**, and a stop settles the held sound releases and references, the held teardowns, and
  wakes waiting conditions, with the sound state logged (run 17's audio died at the stop).
- **The draw side's wait for the scene render is skipped in re-run passes** (it waited for the live frame's GPU render).
- Still open: the effects that stay if 0024 doesn't change them; the left-out display-list blocks and other threads' ranges in the
  root heap could hold a reused block's header the same way (the repair now catches that after a restore).
- **Built** with MSVC on Actions: run 46719655071 (commit 08d4157; every step passed).
- **Run 18** (`docs/rollback-phase2.md`): P25 (every 4th frame) and P26 (every frame).

### Phase 2 results: run 18, P25 and P26 (2026-12-01)

The 0024 build (Actions run 46719655071).
- **P25 (every 4th frame) played the whole match**: 891 rollbacks (240 .. 3820), no G mismatch, no heap damage, no repair needed;
  back to the menus normally. The audio ran right all match (0024's sound handling stays). But every dust effect, many wind effects
  and the shield-hit effect stayed on screen for good from a few seconds in, even on the results screen and in the menus: 0024 had
  put the GPU-written effect blocks back with the rest.
- P25's wait log: the logic thread now waits on NU::CommandManager's handshake (cond `0x39E40960`, lr `0x036D512C`), 12.6 ms a
  rollback (1,876.6 ms in 149 waits): the command manager finishing the live frame before the batch's passes can hand it theirs.
  A rollback still takes 19.6 ms, 12.6 of them with no guest thread: the live frame's GPU work, at the user's 4K.
- **P26 (every frame) hung at frame 346**, after the batch 345 .. 346 (restore at 347, 520 pages): the logic thread waiting on that
  handshake (from `0x0371F364`), NU::CommandManager ready, not waiting, in its command-list walk `0x037313C0` (lr `0x03731420`), its
  saved sp `0x115C6D58` under its own thread object at `0x115C6E20` (its stack apparently run past its end; the thread's name read
  as garbage).

### Phase 2, after run 18: left-out heap ranges tied to their block (patch 0025, 2026-12-01)

Details: `cemu/README.md`, "Left-out heap ranges tied to their block (0025)".
- **GPU-written ranges in heaps are left out again** (as before 0024), and every range left out inside a heap is tied to its heap
  block: once the block is freed or reused, the range goes back in the snapshot, so a block header can't be kept live (run 17).
- **The draw side's wait for the scene render is made again** in re-run passes: skipping it (0024) let the draw side build into
  what NU's command manager was still walking (P26's hang). The scene render's draws stay skipped.
- Not done: the 12.6 ms a rollback spent waiting for the live frame's GPU work (handing re-run passes' work around NU's command
  manager is what P26 broke on; at a lower resolution than 4K it would be shorter); the effects the GPU blocks drew, if they stay.
- **Built** with MSVC on Actions: run 46725509372 (commit f3d24ef; every step passed).
- **Run 19** (`docs/rollback-phase2.md`): P27 (every 4th frame) and P28 (every frame).

### Phase 2 results: run 19, P27 and P28 (2026-12-01)

The 0025 build (Actions run 46725509372).
- **P28 (every frame, 4K) played the whole match**: 3557 rollbacks (240 .. 3821), no G mismatch, no heap damage, no watchdog, to
  the session's end (frame 8091); the audio right. 15.0 ms a rollback, 8.74 with no guest thread: a very low frame rate.
- **P27 (every 4th frame, 4K)**: 891 rollbacks, no G mismatch, to the end; dust and wind effects still stayed on screen. Restores
  1.87 ms on average (0023's heap walks and 0025's block checks).
- **P27 at 1080p died** right after a restore (the checksum log ends `KB 1 2164 2162 begin` / `KR 1 2164 2162 restored 587 1.973`),
  with no crash report and no watchdog, 10 s after a "Detected error in GPU command buffer" at `0x135D19E0` (NU's display-list
  block `0x135D0EE0`, error at `+4`).
- **The wait isn't the GPU**: at 1080p the logic thread still waited 12.8 ms a rollback on the scene render's done event (queue
  `0x10491328`, lr `0x033026F0`, 1,908 ms in 149 waits), as at 4K: about one display frame.

### Phase 2, after run 19: bad display lists, display waiters, all waits (patch 0026, 2026-12-01)

Details: `cemu/README.md`, "Bad display lists, display waiters, all waits (0026)".
- **A display list call that doesn't start with a packet isn't sent to the GPU** (run 19's 1080p death followed one).
- **Threads already waiting for a vsync or a flip are released when a rollback starts**: the live pass's render was waiting for the
  next display frame, so every batch did (the 12.8 ms).
- **Every thread's waits during rollbacks are logged**, and a breadcrumb at each re-run step shows how far a rollback got.
- Not done: the effects that stay (dust, wind, shield hits) in every run since 15, into the menus: the likeliest holder is a
  draw-side registration outside the snapshot (the effect library or NU's render lists, in the rendering area): an effect the
  first run made and the restore forgot stays registered and drawn; finding that registration is next.
- **Built** with MSVC on Actions: run 46732423405 (commit 69d4fb2; every step passed; no warning in the changed files).
- **Run 20** (`docs/rollback-phase2.md`): P29 (every 4th frame) and P30 (every frame).

### Phase 2 results: run 20, P29 and P30 (2026-12-01)

The 0026 build (Actions run 46732423405).
- **The display-waiter release worked**: a rollback 7.3 ms (P29) / 6.8 ms (P30) from restore to check, down from 19.4; no guest
  thread running 1.5 / 1.0 ms, down from 12.5. P30 ran visibly faster than P28.
- **P29 (every 4th frame)**: 891 rollbacks, no G mismatch, to the end; dust and wind effects still stay.
- **P30 (every frame)**: the audio stopped early and never came back, and the game hung going back to the menus after the results
  (watchdog at frame 4491, the last restore at 3821): nus::DeviceUpdateThread running at `0x036759E4` (lr `0x036759A0`, from
  `0x0368C51C 0x03694024 0x03699DC0`) in its voice-list walk, the logic thread in `OSSleepTicks` (lr `0x033FCC04`, from
  `0x03210BE4`). The render, command manager and MultitaskEngine threads were only waiting as usual ("(parked)" in the dump names
  the park list, not a state). Sound counts per 600 frames: releases held 9,132 (applied 3,085, dropped by a restore 6,047),
  references taken 9,196 (undone 4,924).

### Phase 2, after run 20: untracked sound handles (patch 0027, 2026-12-01)

Details: `cemu/README.md`, "Untracked sound handles (0027)".
- **A sound handle the snapshot leaves out isn't tracked**: 0017's held releases and undone attaches assume the restore puts the
  handle back; for the sound system's own handles (left out) it doesn't, and with a restore every frame the reference counts
  drifted until the sound thread freed a voice still in a list (the endless walk). Their release and attach now run as without
  rollbacks.
- **No refcount below 0** from a held or undone decrement.
- The menu hang should go with it (the spinning audio thread starved the logic thread).
- Not done: the effects that stay.
- **Built** with MSVC on Actions: run 46738338533 (commit bda6afd; every step passed; no warning in `Smash4Probe.cpp`).
- **Run 21** (`docs/rollback-phase2.md`): P31 (every 4th frame) and P32 (every frame).

### Phase 2 results: run 21, P31 and P32 (2026-12-01)

The 0027 build (Actions run 46738338533).
- **The sound and the menus held**: P32 (every frame) 3557 rollbacks, no G mismatch, no watchdog, the audio the whole match and
  back to the menus; P31 (every 4th frame) 891 rollbacks to the end. A rollback 7.4 ms (P31) / 6.5 ms (P32).
- **The game ran too fast once rollbacks ran**: the probe's per-pass times went from 16.67 ms to 8.33 (P31) and 2.3 - 2.7 ms (P32)
  from the first rollbacks to the battle's end, then back to 16.68: 0026 released the live pass's own display wait at every
  restore, with nothing to make up for it; the user's display runs at 160 Hz.
- Dust, wind and shield-hit effects still stayed on screen.

### Phase 2, after run 21: live pacing, effects killed before a restore (patch 0028, 2026-12-01)

Details: `cemu/README.md`, "Live pacing, effects killed before a restore (0028)".
- **Live frames stay at the emulated 60 Hz**: a batch whose restore released a display waiter waits at its end for the next
  emulated vsync, so the re-runs use the live frame's display wait instead of cutting it. The session line gives live game frames
  and presents per wall second.
- **The effects a restore takes back are killed first, through the game** (the effect library's immediate emitter-set kill), so
  the effect library and the draw side, which the snapshot doesn't cover, let go of them; the re-run makes them again.
- **Built** with MSVC on Actions: run 46745575377 (commit 910ab33; every step passed; no warning in the changed files).
- **Run 22** (`docs/rollback-phase2.md`): P33 (every 4th frame) and P34 (every frame).

### Phase 2 results: run 22, P33 (2026-12-01)

The 0028 build (Actions run 46745575377). P33 (every 4th frame) crashed at frame 369 after 33 rollbacks, 1 ms after the restore at
372 (re-running 370 .. 371, in the draw side): an access violation reading guest `0x8` in the draw side's walk of the list at
`0x10573F08` (`0x03306830`; lr `0x033068C4`: `0x03352E70` on a node's object, which read 2). The effect library's system turned out
to be in the snapshot (`0x12C811C0`, a root-heap block). The logic thread's rollback time rose to 11.6 ms (wall 14.6): 0028's wait for
the display slot, counted in its slice. P34 wasn't run.

### Phase 2, after run 22: kills undone in the snapshot (patch 0029, 2026-12-01)

Details: `cemu/README.md`, "Kills undone in the snapshot (0029)".
- 0028's effect kills ran after the save at the step's return, so the pages they wrote were in no delta and the restore left them
  half done (the crash). Now every region page written since that save is put back to the save's state before the restore; only
  what the snapshot doesn't cover keeps the kills.
- **Built** with MSVC on Actions: run 46749490462 (commit 7ea097e; every step passed; no warning in `Smash4Probe.cpp`).
- **Run 23** (`docs/rollback-phase2.md`): P35 (every 4th frame), P36 (every frame), and two bisect sessions, P37 (no effect kills) and
  P38 (no display wait), for if P35 or P36 fails.

### Phase 2 results: run 23, P35 and P36 (2026-12-01)

The 0029 build (Actions run 46749490462).
- **P35 (every 4th frame)**: 891 rollbacks, no G mismatch, to the end; 55.85 live game frames and 41.98 presents a wall second;
  41 effects killed before restores per 600 frames (440 pages put back).
- **P36 (every frame)**: 3557 rollbacks, no G mismatch, no crash; 55.23 live frames but **0.46 presents** a wall second: the user
  could rarely see anything. The logic thread's rollback time 11.5 ms (mostly 0028's display wait), wall 14.6 ms.
- Effects still stayed in both: dash dust, shield hit, up-special wind and other wind-gust effects.

### Phase 2, after run 23: presents follow the kicking pass (patch 0030, 2026-12-01)

Details: `cemu/README.md`, "Presents follow the kicking pass (0030)".
- **The live frame is presented again**: the render thread's draw and present skips now follow whether the pass that kicked the
  render was a re-run, not whether a batch happens to be running when the render thread gets to it.
- **ES lines** log the effect library's system and the manager's live slots, for the effects that stay.
- Not done: the effects. The effect library's system is in the snapshot, the kills fire, and the effects stay: what keeps drawing
  them is outside the snapshot (the rendering area, NU's draw lists) and isn't found yet.
- **Built** with MSVC on Actions: run 46755588354 (commit 89b23d1; every step passed; no warning in `Smash4Probe.cpp`).
- **Run 24** (`docs/rollback-phase2.md`): P39 (every 4th frame), P40 (every frame), and P41 (every frame with every pass drawn and
  presented) if P40 still shows almost nothing.

### Phase 2 results: run 24, P39 (2026-12-01)

The 0030 build (Actions run 46755588354). P39 (every 4th frame): 891 rollbacks, no G mismatch; the audio stopped at about 40 s;
the game froze after the time-out (watchdog at frame 3948: the logic thread in `OSSleepTicks`, lr `0x033FCC04`); effects not fixed,
the ones that went away looked choppier. Each rollback took 33.6 ms wall, 24.2 with no guest thread: the logic thread waited on NU's
command manager handshake (cond `0x39E40960`, about 14 ms a rollback) and on the scene render's done event (about 12.5 ms). The
sound lines: no re-run start given its first run's voice, 298 made again per 600 frames (as in run 23's P35, under 0029). P40
wasn't run.

### Phase 2, after run 24: handles by their words, waits by the state (patch 0031, 2026-12-01)

Details: `cemu/README.md`, "Handles by their words, waits by the state (0031)".
- **Sound handles are tracked when their object and generation words go back** (0027 untracked most of them over a left-out flag
  byte, so every re-run sound start made a new voice until the pool ran out).
- **The vsync / flip waits follow the current state again**; only the present follows the pass that kicked the render (0030), so
  the live frame is drawn and presented without the batch waiting for its display slot.
- **Built** with MSVC on Actions: run 46759929608 (commit 6856939; every step passed; no warning in `Smash4Probe.cpp`).
- **Run 25** (`docs/rollback-phase2.md`): P42 (every 4th frame) and P43 (every frame).

### Phase 2 results: run 25, P42 (2026-12-02)

The 0031 build (Actions run 46759929608). P42 (every 4th frame): 891 rollbacks, no Q; every rollback's byte check differed (750 -
890 bytes from the sound system's globals `0x1044694C` / `0x1057B6EA`). The sound effects died within seconds and all audio at
about 37 s; the play was choppy and slow (45.65 live frames, 56.99 presents a wall second); the game froze right after the match's
end (E at 3820; the last restore at 3820, back to 3818; watchdog at 3948 with the logic thread in `OSSleepTicks`, lr `0x033FCC04`,
and the loading threads waiting on objects whose pages that restore had put back). Sound lines: 4,457 untracked releases per 600
frames, no re-run start given its first run's voice (0031 didn't change that). A rollback 14.7 ms wall, the logic thread 11.15 of it
(7.3 of that the display wait at the batch's end). P43 wasn't run.

### Phase 2, after run 25: the live render first, no rollback past loading (patch 0032, 2026-12-02)

Details: `cemu/README.md`, "The live render first, no rollback past loading (0032)".
- **A restore first waits for the live frame's render** (0030 let it run during the batch on the rewound state; the sound died in
  every run since).
- **No rollback back past the game's loading threads' work** (the freeze after the match's end).
- **Untracked sound handles are logged**, to find why no re-run sound start finds its first run's voice.
- **Built** with MSVC on Actions: run 46861941044 (commit 10a9183; every step passed; no warning in `Smash4Probe.cpp`).
- **Run 26** (`docs/rollback-phase2.md`): P44 (every 4th frame) and P45 (every frame); P43 is replaced by P45.

### Phase 2 results: run 26, P44 and P45 (2026-12-02)

The 0032 build (Actions run 46861941044). **No rollback ran**: 0032's rule (no rollback back past a slice of the loading threads)
skipped every one from frame 239 on, 896 in P44 (every 4th frame) and 3582 in P45 (every frame): some of those threads run a slice
every frame or two in the battle too. As a baseline without rollbacks (saves still taken, 0.40 ms a frame):
- Full speed, the sound right all match, no effect stayed; both got through the results screen and back to the menu (the session ran
  to the tape's end, 8091). No Q, no watchdog, no crash. The first G mismatch with the reference, at 3950 (P44) / 3949 (P45), is the
  victory screen's known one-frame re-make offset (runs 3 and 4), not a rollback's.
- **A frame drop every 10 s**: the write attribution's repeat at frames 230 + 600n read the write watch at about 1,200 thread switches
  in its 3 frames (640 - 720 ms; a 230 - 280 ms frame in those windows). The battle ran 56.2 - 56.7 live frames a wall second over each
  600 frames, 60.1 after it.
- Against runs 24 and 25: run 25's P42 ran 45.65 live frames a wall second with a rollback every 4th frame at 14.7 ms wall each.
  The rollback's own work was about 4.6 ms (restore 2.0 ms, re-run 0.8 ms a frame and its save 0.34 ms a frame for 2 frames, the byte
  check 0.3 ms); the other 10 ms or so were waits (7.3 ms the display wait at the batch's end, the render). Without rollbacks, the
  same build family runs at 56.5 (60.1 without the attribution): the waits, not the re-runs, cost the speed.
- The untracked sound handles logged were two, every frame: `0x0E206E98` (lr `0x033EF380`, 3 a frame) and `0x0E2070B8` (lr
  `0x033EFCD8`, 1 a frame), outside the snapshot's regions (most likely the logic thread's stack).
- Runs 21 and 23 (0027, 0029) got back to the menus with rollbacks; runs 24 and 25 (0030, 0031) froze at 3948. The freeze goes with
  0030's live render during the batch (as the lost sound does), which 0032's render wait removes, rather than with the loading.

### Phase 2, after run 26: file commands stop a rollback, a cheaper attribution (patch 0033, 2026-12-02)

Details: `cemu/README.md`, "File commands stop a rollback, a cheaper attribution (0033)".
- **What stops a rollback is a file command** (an open, a read, a write, not the sound's streams) since its target frame, not a slice
  of the loading threads; 30 such skips in a row turn the rule off for the session (logged). The loading threads' slices, file
  commands and where they resumed are logged every 600 frames.
- **The attribution reads the write watch only where the writer's class changes**, and its repeats watch only the regions (the drop
  every 10 s).
- 0032's restore after the live frame's render stays, still to be judged.
- **Built** with MSVC on Actions: run 46868559093 (commit 4c3857d; every step passed; no warning in `Smash4Probe.cpp` or `coreinit_FS.cpp`).
- **Run 27** (`docs/rollback-phase2.md`): P46 (every 4th frame) and P47 (every frame).

### Phase 2 results: run 27, P46 and P47 (2026-12-02)

The 0033 build (Actions run 46868559093).
- **The rollbacks ran again**: P46 (every 4th frame) 891, P47 (every frame) 3557; no G mismatch in the battle, no Q, no watchdog or
  crash; the loading rule never tripped (ResourceSystem:CheckModified ran 2,900 - 6,800 slices per 600 frames, all resuming at
  `0x033FCC04`, with no file command; only the sound's stream thread read files). The sound lasted the whole match and both got back
  to the menus (0032's render-first restore: no lost sound and no freeze at 3948 any more), and the drop every 10 s was gone.
- **Half speed (P46) and a third (P47)**: 40.0 and 17.2 live frames a wall second. Every restore took 52.4 ms (P46) / 51.8 ms (P47):
  of a rollback's 57.8 ms wall, 51.6 ms had no guest thread running. 0032's wait for the live frame's render looked at the start
  event + 0xC (its state word) for the render thread instead of the event's thread queue at + 0x10, so it always ran its full 50 ms.
  Without it a rollback is about 6 ms (the logic thread's 5.4 ms, of it the restore's copy about 2).
- **Repeated sounds**: every re-run sound start made its sound again (P46 298, P47 1,190 per 600 frames). The starts' handles are on
  the logic thread's stack (`0x0E206C10`-`0x0E2070B8`, the stack `0x0E107340`-`0x0E207340`), outside the snapshot, so 0027 never
  recorded their voices.
- **Effects**: they still stayed, more with more rollbacks; shield effects popped in and out; some effects flashed red, green or blue
  as they started (P47). Every effect a restore took back was killed (0028) and asked for again the same by the re-run (P46 39 / 39,
  P47 up to 308 / 308 per 600 frames).

### Phase 2, after run 27: the render wait fixed, sound on stack handles (patch 0034, 2026-12-02)

Details: `cemu/README.md`, "The render wait fixed, sound on stack handles (0034)".
- **The render wait looks at the start event's thread queue** (+ 0x10), gives up after 20 ms and counts its time-outs.
- **Re-run sound starts on stack handles get their first run's voice back** while it plays.
- Effects not fixed; P50 (P48 without 0028's kills) separates the kills' part (pops, colour flashes) from the effects that stay.
- **Built** with MSVC on Actions: run 46874222302 (commit afa0c96; every step passed; no warning in `Smash4Probe.cpp`).
- **Run 28** (`docs/rollback-phase2.md`): P48 (every 4th frame), P49 (every frame), P50 (every 4th frame, effects not killed).

### Phase 2 results: run 28, P48, P49 and P50 (2026-12-02)

The 0034 build (Actions run 46874222302). P48 (every 4th frame) 891 rollbacks, P49 (every frame) 3557, P50 (every 4th frame, 0028's
effect kills off) 891; no G mismatch in the battle, no Q, no watchdog or crash; all three back to the menus.
- **Speed**: no render wait ran out, but each took 13.1 - 13.5 ms (P48; P49 20 ms at first, 8.6 ms late in the match), the restore
  15.5 ms (P48) / 12.9 ms (P49); of a P48 rollback's 20.5 ms wall, 14.9 ms had no guest thread running and the render thread ran
  0.4 ms: the render waited for the display before it got back to its start event. Live frames a wall second rose over the match,
  48 to 57 (P48, P50) and 37.5 to 59.7 (P49).
- **Sound**: every re-run start still made its sound again ("given the first run's voice 0", 298 per 600 frames in P48, 1,190 in
  P49), and 0034's stack-handle path never ran. The hooked start paths see one start a frame (600 per 600 frames, in the menus
  too), the same each frame: the fighters' sounds don't go through them.
- **Effects**: the same with and without the kills (P50 killed none): dust, landing, wind and shield-hit effects stay; colours flash
  as effects start (P49). The effect library's system read the same at each 600th frame in P48 and P49 and is replaced after the
  match.
- P48's dump is 5,710 bytes: its first gameplay mismatch came at 4503, after the battle world stopped (4491), with no fighter left
  to dump; P49 / P50 had the victory screen's known one-frame re-make offset at 3950.

### Phase 2, after run 28: the render wait at the present, repeated voices muted (patch 0035, 2026-12-02)

Details: `cemu/README.md`, "The render wait at the present, repeated voices muted (0035)".
- **The render wait ends once the render side has presented the kicked frame** and waits for the display; what the render thread
  does while the wait polls is counted.
- **An AX voice that a re-run starts again after a restore is muted** (same samples as one started before the restore, within
  150 ms, once per voice and restore); voice starts are counted by thread.
- **Display lists are followed** to find what keeps drawing the effects that stay (the effect library's own state doesn't).
- **Built** with MSVC on Actions: run 46883920421 (commit bad86a5; every step passed; no warning in the changed files).
- **Run 29** (`docs/rollback-phase2.md`): P51 (every 4th frame) and P52 (every frame).

### Phase 2 results: run 29, P51 and P52 (2026-12-02)

The 0035 build (Actions run 46883920421). P51 (every 4th frame) and P52 (every frame): no G mismatch in the battle, no Q, no watchdog
or crash, both back to the menus. P51 ran near full speed but not steadily (48 to 58 live frames a wall second over the match; a
restore 15.6 ms, 13.2 - 13.7 of it the render wait); P52 slow for about 20 s (37.5), then 57 - 60. Sounds repeated (sometimes in P51,
constantly in P52); effects stayed and changed colour.
- **0035's mechanisms never fired**: "AX voices started 0" on every line, menus too (the game doesn't start voices through
  `AXSetVoiceState`); the render wait never ended at a present ("after its present 0": the render thread doesn't present; "others"
  do, 781 - 898 per 600 frames); while it waited the render thread was blocked at lr `0x04AE1C18`, NU's semaphore wait `0x04AE1BEC`
  (a bounded queue's put `0x0373C204` or get `0x0373C514`).
- **Display lists ruled out** for the effects: none built in a re-run (or 300+ frames before) was still called; the 60 lists never
  begun in the session were built before it.

### Phase 2, after run 29: measure first (patch 0036, 2026-12-02)

Details: `cemu/README.md`, "Measure first: the calls, the sound commands, the render chain (0036)". Three patches in a row shipped
hooks that never fired (0034's stack-handle path, 0035's AX hook and present condition), so 0036 measures before the next fix, and
every new hook or count shows in the first 600-frame lines that it ran.
- **An HLE call census** (sound libraries, GX2 draws, the busiest calls), against a baseline without rollbacks (P54).
- **The sound engine's command allocator** counted by thread and pass; as a test (P55), failed in re-run passes.
- **The render chain**: the blocked render thread's callers and the presents' threads.
- **Effects**: left are NU's draw lists and the effect library's GPU-side buffers in the rendering area; the census's GX2 draws
  (P53 against P54) decide which.
- **Built** with MSVC on Actions: run 46890941420 (commit 34431bf; every step passed; no warning in the changed files).
- **Run 30** (`docs/rollback-phase2.md`): P53 (every 4th frame), P54 (no rollback), P55 (P53 with re-run frames sending no sound
  command).

### Phase 2 results: run 30, P53 and P54 (2026-12-02)

The 0036 build (Actions run 46890941420). P53 (every 4th frame) crashed during frame 853 (153 rollbacks, no G mismatch): no CRASH REPORT
line, nothing in Cemu's log; the last probe lines are the attribution's repeat at 830 - 832, and the rollback at 852 completed. P54
(the same build, no rollbacks) ran the whole tape at 60 frames a wall second with every count in place: the crash needs rollbacks.
P55 wasn't run. The first 600-frame lines had the measurements:
- **No call into Cemu's sound libraries** during the session: the sound engine mixes its own sounds (repeats have to be stopped in
  the engine); its command allocator `0x03674C00`: 196 calls live, 60 in re-run passes, all on the logic thread.
- **The render thread waits at the start of its frame** for a command buffer from NU's command manager (lr `0x04AE1C18` on
  `0x366015BC`, from `0x0371F540` < `0x03333A88` (the render function) < `0x033021D0` (the render loop)); NU's command manager presents.
- 64,151 `GX2DrawEx` and 5,022 `GX2DrawIndexedEx` in P53's first 600 frames (re-run passes included), 62,931 and 3,513 in P54's; P54's
  battle 62,900 - 77,900 and 2,900 - 6,200 per 600 frames, no sound library call either.

### Phase 2, after run 30's P53: 0036's measurements made safe, crashes reported (patch 0037, 2026-12-02)

Details: `cemu/README.md`, "0036's measurements made safe, crashes reported (0037)". The crash's cause isn't known (no handler saw it).
- **0036's per-frame code made safe**: the render chain's walk only inside the render thread's stack; per-thread and caller counts
  in fixed tables (no strings or maps built in the hooks); the census's names built on first use.
- **Crash reports**: fatal exceptions (stack overflow, failed `cemu_assert`, illegal instruction, heap corruption, stack buffer
  overrun) reported from a helper thread with a minidump; `std::terminate` and pure virtual calls; Windows Error Reporting's local
  dumps in `%LOCALAPPDATA%\CemuSmash4Dumps`; each report names where the probe last was.
- **GX2's draws counted by thread and pass** (live, re-run, render thread, others), to compare the live picture's draws with P54's.
- **Built** with MSVC on Actions: run 46897749533 (commit 71e520b; every step passed; no warning in the changed files).
- **Run 31** (`docs/rollback-phase2.md`): P56 (every 4th frame) and P57 (P56 with re-run frames sending no sound command); P54 stands
  as the baseline.

### Phase 2 results: run 31, P56 and P57 (2026-12-02)

The 0037 build (Actions run 46897749533). P56 (every 4th frame) and P57 (the same with every re-run sound command failed) ran the whole
match: 891 rollbacks each, no Q, no crash or watchdog (P53's crash didn't come back), a restore 15.3 - 15.5 ms. **P57's sound was right**:
nothing doubled, cut short or stuck. The draws by thread: the logic thread 4,542 - 13,860 per 600 frames in live passes and 1,672 -
6,890 in re-run passes, NU's command manager 126,692 - 229,821 (the render thread none). Against P54 the census's draws are higher by
exactly the re-run passes' draws; the picture's own draws are the same as without rollbacks.

### Phase 2, after run 31: re-run sound commands and GPU draws dropped (patch 0038, 2026-12-02)

Details: `cemu/README.md`, "Re-run sound commands and GPU draws dropped (0038)".
- **A re-run pass's sound command fails while it repeats the recorded run's** (default; a misprediction's corrected commands go
  through from the first difference).
- **A re-run pass's own GPU draws (outside display lists) are skipped**: the GPU work they did twice more per rollback isn't rewound;
  the effects that stay aren't extra draws of the picture.
- **Speed**: a rollback started after the next pass's wait for the render (proposed, with its costs and risks); a diagnostic first.
- **Built** with MSVC on Actions: run 46903353629 (commit f2eda5c; every step passed; no warning in the changed files).
- **Run 32** (`docs/rollback-phase2.md`): P58 (every 4th frame) and P59 (every frame).

### Phase 2 results: run 32, P58 and P59 (2026-12-02)

The 0038 build (Actions run 46903353629). P58 (every 4th frame): in sync to the end, sound right, effects as before; the matcher
failed 12 - 36 re-run sound commands per 600 frames and let 24 - 66 through. 0038's draw skip never fired: every re-run draw went into
a display list (2,641 of 2,641). P59 (every frame): sounds repeated, slow (a restore 21.2 ms, a rollback 30.8 ms wall), then a crash at
frame 852, as P53: a failed `cemu_assert` in Cemu's `__FSPrepareCmd` (a file command on a busy command block), while the logic thread
waited for the live render before a rollback.

### Phase 2, after run 32: the sound stream, sound commands matched forward, the draw side's wait (patch 0039, 2026-12-02)

Details: `cemu/README.md`, "The sound stream, sound commands matched forward, the draw side's wait (0039)".
- **No rollback back past the sound engine's streaming reads** (the crash: the stream's state went back while its read went on).
- **Re-run sound commands all fail in sync mode**; outside it they're matched forward through the recorded run.
- **The re-run passes' display lists and the GPU's writes are followed**, for the effects.
- **The draw side's wait for the render is timed** in live passes, for a later rollback point.
- **Built** with MSVC on Actions: run 46910573791 (commit 62f4d88; every step passed; no warning in `Smash4Probe.cpp`).
- **Run 33** (`docs/rollback-phase2.md`): P60 (every 4th frame) and P61 (every frame).

### Phase 2 results: run 33, P60 and P61 (2026-12-02)

The 0039 build (Actions run 46910573791). Both ran to the end: no crash (P61 passed frame 852), no doubled or cut sound, the effects
as before. Both were slow at first (P60 until about 39 s, P61 until about 16 s). Live fps was 60 x live frames / the command manager's
presents shown, within 0.3 fps in every 600-frame window (P60 48.5 rising to 58.2, P61 36.6 to 59.4): 0031's rule let through part
of the re-run passes' presents (P60 88 of 178 in the first window, P61 349 of 698), each taking a vsync. A restore took 2.0 ms (P60)
/ 1.5 ms (P61). P61's sound check counted 34 / 74 / 66 re-run commands "not in the recorded run" per 600 frames (P60: 0): the
second re-run of a frame compared against the first re-run's shorter list, and some commands' second argument is a logic-thread
stack address. Effects: P60 called no display list built in a re-run pass, yet its effects stuck as P61's; the GPU's stream-out
writes into the effect heap are once per live frame in both.

### Phase 2, after run 33: presents per scene render, sound lists merged, draws from the effect heap's free blocks (patch 0040, 2026-12-02)

Details: `cemu/README.md`, "Presents per scene render, sound lists merged, draws from the effect heap's free blocks (0040)".
- **A present is shown once per scene render made** during rollbacks (the slow start); `CEMU_SMASH4_RB_PRESENTS=kick`: 0031's rule.
- **Re-run sound commands match out of order** against a recorded list that keeps the live run's commands and adds the re-runs'
  (a union); a second argument on the logic thread's stack isn't compared.
- **The effects, tested directly:** GPU buffers bound into one of the effect heap's free blocks (as of the last save) are counted
  and logged, and the draw right after such a bind isn't made during rollbacks; `CEMU_SMASH4_RB_FX_ORPHAN=count`: counted only.
- **Built** with MSVC on Actions: run 46975399014 (commit 6138a9b; every step passed; no warning in the changed files).
- **Run 34** (`docs/rollback-phase2.md`): P62 (every 4th frame), P63 (every frame), P64 (P62 with the draws made).

### Phase 2 results: run 34, P62, P63 and P64 (2026-12-02)

The 0040 build (Actions run 46975399014). All three at full speed from the start (presents shown 599 / 600 a window, the live frames),
the sound right, no G mismatch in any window, through the results screen to the menu. The effects still stuck (P63 more: the blast-zone
KO effect too) and some flashed red, green or blue; P64 looked as P62. The user: the stuck effects light up a little at each turn of DK's
neutral-special charge and briefly when he rolls. 0040's free-block test never ran: "its free blocks not read", free blocks at the last
save 0 in every window (it read a block's type from the wrong word). P63's sound check still counts 25 - 89 re-run commands a window
not in the recorded run, all one command (caller `0x03677FEC`, r3 `0x1CC`) a re-run makes more often than the live run (P62 / P64: 0).
The first mismatch with the reference is after the match in all three (P62 / P64 at 3950: the known one-frame re-make offset; P63 at
4503 on the results screen, only the rng, hence its small dump).

### Phase 2, after run 34: the effect heap's free chain, the GPU's stream-out data (patch 0041, 2026-12-02)

Details: `cemu/README.md`, "The effect heap's free chain, the GPU's stream-out data (0041)".
- **0040's free-block test works now** (the block type at +0x10), and blocks freed since the save count as free too.
- **The GPU's stream-out data in the effect heap** (Cemu keeps it only on the host and marks guest memory with a signature): a
  restore's change to it is undone, and at a save it's zeroed in free blocks; `CEMU_SMASH4_RB_SO_KEEP` / `_SO_SCRUB=count`: counted only.
- **GPU particle draws counted**; `CEMU_SMASH4_RB_SO_DRAWS=skip` doesn't make them (a test of whether the stuck effects are GPU particles).
- **Built** with MSVC on Actions: run 46984040843 (commit 6854ce5; every step passed; no warning in `Smash4Probe.cpp`).
- **Run 35** (`docs/rollback-phase2.md`): P65 (every 4th frame), P66 (every frame), P67 (P65 with the three effect changes only
  counting), P68 (P65 without GPU particle draws).

### Phase 2 results: run 35, P65, P66, P67 and P68 (2026-12-02)

The 0041 build (Actions run 46984040843). All four at full speed, the sound right, no G mismatch, through the results screen to the
menu. The effects still stuck and flashed colours in all four (P66 more: the blast-zone KO effect too); P68, with the GPU particle
draws not made, looked like P65 and P67. 0041's free chain read worked (free blocks at a save 1 - 30, frees counted, no read failed)
and no GPU buffer was bound into a free block or one freed since the save in any window; the GPU's stream-out into the effect heap was
rare and no restore changed it. Both 0041 theories are ruled out. The byte check found the re-run's camera / view matrix (a root-heap
block) slightly different from the first run's at every check, and the effect library's view block and frame buffers, which copy it,
with it. The first mismatch with the reference is after the match in all four (the known re-make offset; P66 on the results screen).

### Phase 2, after run 35: memory dumps against a run without rollbacks, the locked caches (patch 0042, 2026-12-02)

Details: `cemu/README.md`, "Memory dumps against a run without rollbacks, the locked caches (0042)".
- **Memory dumps at fixed frames** (`CEMU_SMASH4_FXDUMP`): every 4 KB page of the snapshot and the locked caches hashed at the end of
  chosen frames' live passes (no rollback in flight); with `CEMU_SMASH4_FXDUMP_REF` an earlier run's hashes are compared and the
  differing pages written whole (the effect heap's first), so a run with rollbacks can be diffed against one without.
- **The locked caches** (outside the snapshot): their allocations counted at each live save.
- **Checked:** the write watch is the OS's, so Cemu's own writes for the game (HLE memcpy, DCZeroRange, LCStoreDMABlocks) are caught;
  Cemu's locked-cache DMA is synchronous, so none is in flight across a save or a restore.
- **Built** with MSVC on Actions: run 46991665136 (commit b77ccb0; every step passed; no warning in `Smash4Probe.cpp`).
- **Run 36** (`docs/rollback-phase2.md`): P69 (no rollback, hashes), P70 (every 4th frame, against P69), P71 (every frame, against
  P69), P72 (no rollback again, against P70; P69 against P72 offline shows what differs between two runs without rollbacks).

### Phase 2 results: run 36, P69, P70, P71 and P72 (2026-12-02)

The 0042 build (Actions run 46991665136), no comments from the user beyond the files. Both 0042 hooks fired (dumps at 302 / 1202 /
2402 / 3602 in every session; the locked caches allocated at every save, 45,056 bytes). The two runs without rollbacks (P69, P72)
differ from each other in about 3,500 pages, as many as a run with rollbacks differs from P69: most of the difference is noise.
The pages that differ only with rollbacks: 67 / 106 / 132 / 251 at the four frames in P70 (effect heap 20 / 55 / 78 / 151, growing).
An effect-library word (`0x48254aa4`) is 1 without rollbacks and 0 with them; the effect heap fragments with rollbacks (31 free
blocks at a save against 1 - 6, its top climbing); camera-dependent floats differ a little. P71 (every frame) made almost none of
its held model teardowns and effect deferred frees (4 - 20 a window against 139 - 403): a restore left them tagged with the newest
save, so the next restore dropped them for good. G mismatches 0 in all four.

### Phase 2, after run 36: the held teardowns' tag after a restore, the dumps' noise mask, a word trace (patch 0043, 2026-12-02)

Details: `cemu/README.md`, "The held teardowns' tag after a restore, the dumps' noise mask, a word trace (0043)".
- **Fix:** a restore sets the held teardowns' tag to its point, so a rollback every frame no longer loses the model teardowns and the
  effect library's deferred frees held in a re-run's first step.
- **Dumps without the noise** (`CEMU_SMASH4_FXDUMP_MASK`): pages that differ between two runs without rollbacks aren't counted as
  damage or written; the written pages are named.
- **A word trace** (`CEMU_SMASH4_FXWORDS`): the suspect words (the effect-library word, the effect heap's chains, the deferred-free
  lists, the camera) at every frame, to find when each first differs from a run without rollbacks.
- **Built** with MSVC on Actions: run 46998715681 (commit 821da77; every step passed; no warning in `Smash4Probe.cpp`).
- **Run 37** (`docs/rollback-phase2.md`): P73 (every 4th frame), P74 (every frame), P75 (no rollback, against P73).

### Phase 2 results: run 37, P73, P74 and P75 (2026-12-03)

The 0043 build (Actions run 46998715681). The user: "I didn't notice any differences in the effects between P74 and the other
rollback every frame tests". 0043's counters fired from the first window (held in a re-run's first step 24 / 122 in P73 / P74), but
the effect heap still leaked: its used tail climbs to `0x494d6c6c` (P73) / `0x4951a46c` (P74) by frame 4200 and stays at
`0x4945d2ec` - `0x4946d0ec` without rollbacks (P75); the blocks above `0x49468f80` hold particle arrays that never change again.
Damage against three runs without rollbacks (P69, P72, P75): 29 / 44 / 72 / 173 pages at 302 / 1202 / 2402 / 3602 in P73 (effect
heap 11 / 26 / 46 / 105). The cause: a held free made at a save is undone when the next rollback goes back past that save, and its
held entry is already gone (P74 frame 253: the free P75 makes is there, and gone at 254). The camera is one update ahead only in the
first live step after a batch and equal the step after (not the root); the effect-library word `0x48254aa4` never differed.
G mismatches 0 in all three.

### Phase 2, after run 37: held frees a restore undid, made again (patch 0044, 2026-12-03)

Details: `cemu/README.md`, "Held frees a restore undid, made again (0044)".
- **Fix:** a restore holds again the effect-library deferred frees that saves after its point made, and the re-run's saves make them
  again at the same save as the first time (`CEMU_SMASH4_RB_TD_REMAKE`, on); the model teardowns undone that way are counted.
- **Option:** `CEMU_SMASH4_RB_TD_SAFE=1` makes nothing at a save a coming rollback goes back past (the model teardowns included).
- **Built** with MSVC on Actions: run 47007280545 (commit 6028650; every step passed; no warning in `Smash4Probe.cpp`).
- **Run 38** (`docs/rollback-phase2.md`): P76 (every 4th frame), P77 (every frame), P78 (every 4th frame, `CEMU_SMASH4_RB_TD_SAFE=1`).

### Phase 2 results: run 38, P76, P77 and P78 (2026-12-03)

The 0044 build (Actions run 47007280545). The user: "I didn't notice any differences between P76 and P78. They both still have
the same effect issues previously mentioned. P77 is also the same as P74." The leak is fixed: the effect heap's used tail is the
run without rollbacks' at every frame (`0x4946b0ec` / `0x4945d2ec` / `0x49468dec` at 600 / 2400 / 3600); P76 / P77 made 20 / 74
undone frees again in the first window; P78's rule held 28 saves and undid nothing. The effect heap's pages that differ from P69
fell (P76 18 / 39 / 46 / 63 against P73's 69 / 71 / 91 / 136). The stuck effects didn't change, so they come neither from the leak
nor from the model teardowns. G mismatches 0.

### Phase 2, after run 38: the draws' buffers followed and recorded (patch 0045, 2026-12-03)

Details: `cemu/README.md`, "The draws' buffers followed and recorded (0045)".
- **Diagnostic:** every draw's effect-heap (and rendering-area) attribute buffers hashed across frames: buffers drawn with the same
  bytes for 60+ frames counted and named; one frame's draws written to a file at chosen frames, to compare with a run without
  rollbacks.
- **A/B:** `CEMU_SMASH4_RB_GPU_FLUSH=all` reports the whole memory to Latte's buffer cache after each restore.
- **Built** with MSVC on Actions: run 47014893893 (commit 688de6a; every step passed; no warning in the changed files).
- **Run 39** (`docs/rollback-phase2.md`): P79 (every 4th frame, draws recorded), P80 (no rollback, draws recorded), P81 (every 4th
  frame, the whole buffer cache read again after each rollback).

### Phase 2 results: run 39, P79, P80 and P81 (2026-12-03)

The 0045 build (Actions run 47014893893). The user: "About 4 seconds in, after DK lands from being hit by Mario's down throw the
first effect gets stuck." "P81 has stuck effects, and the same amount as in P78." "P81 has a consistently lower framerate and runs
slower." The answer is in the draws: the rollback run draws more and more than the run without rollbacks (per 600 frames P79
132897 -> 236971, P80 131499 -> 149542), and at frames 1202 / 2402 / 3602 P79's draw list is P80's plus 39 / 103 / 151 draws, all
by NU's command manager, all model instances' meshes with their own uniform block in the rendering area (9 / 22 / 37 instances),
the first just after the first rollback (frame 240, when the user saw the first stuck effect). Reading the whole memory into the GPU
cache again (P81) changed nothing: not stale GPU copies. 0038's "the picture draws the same" compared the first 600 frames only,
where the gap is about 1 %. G mismatches 0.

### Phase 2, after run 39: forgotten model render data torn down (patch 0046, 2026-12-03)

Details: `cemu/README.md`, "Forgotten model render data torn down (0046)".
- **The cause:** a model's render data (`[model + 0x6E4]`: the NU model instances the draw side draws, registered in the rendering
  area, outside the snapshot) made in frames a rollback takes back stays registered: the restored model doesn't know it, and when
  the first run had torn it down too, 0020's held teardown was dropped by the restore.
- **The fix:** right before a restore, render data made in the frames it takes back that the restored model won't hold is torn
  down the game's way, held teardowns of it are made instead of dropped (with a model made in those frames, its other held releases
  too), and the snapshot pages that writes are put back, so the restore stays exact.
- **Built** with MSVC on Actions: run 47029432432 (commit b6b534b; every step passed; no warning in the changed files).
- **Run 40** (`docs/rollback-phase2.md`): P82 (every 4th frame, draws recorded) and P83 (every frame, draws recorded), against
  run 39's P80.

### Phase 2 results: run 40, P82 and P83 (2026-12-03)

The 0046 build (Actions run 47029432432). The user: "I couldn't tell any difference from previous tests." 0046 tore down 11 - 28
render data a window (P82) from the first rollbacks on, and the draws didn't move: P82's per-window draws from frame 1800 on are
P79's to the draw, its records 297 / 103 / 151 draws over P80's (19 / 22 / 37 model instances), P83's 340 / 322 / 822. The extra
instances' own uniform block has the same bytes in all of them and never changes, and the run without rollbacks draws no block in
that range at the recorded frames. So the render data 0046 tears down isn't what's drawn extra (or its release doesn't stay).

### Phase 2, after run 40: the draws' owners searched for (patch 0047, 2026-12-03)

Details: `cemu/README.md`, "The draws' owners searched for (0047)".
- **Diagnostic:** each recorded draw gets the drawing thread's registers and return addresses; after each record the memory is
  searched for what points at its uniform blocks and objects, and at what holds those (two levels), and at the instances 0046 tore
  down; every render data store and teardown is logged.
- **Built** with MSVC on Actions: run 47035334576 (commit a1a7863; every step passed; no warning in the changed files).
- **Run 41** (`docs/rollback-phase2.md`): P84 (every 4th frame) and P85 (no rollback), both with the search.

### Phase 2 results: run 41, P84 and P85 (2026-12-03)

The 0047 build (Actions run 47035334576). The user sent the files without comments. P84 (every 4th frame) has the same 39 / 103
extra draws at 1202 / 2402 as P79. The reference search found who draws them: the instances 0046 tore down are still listed in NU's
scenes (12-byte list nodes `0x3B0B0778` - `0x3B0B0970` in the rendering area point at them), and the extra draws' uniform blocks
lie right behind those instances. The game takes a model's instances out of the scenes when it hides the model (a remove request
to NU's scene manager), before any teardown; render data shown in frames a rollback takes back is never hidden, and the scenes are
outside the snapshot, so its instances stay drawn (from freed bytes, after 0046's teardown). The uniform blocks' own first-level
owners are only the GPU command buffer (the search's cap was reached there in both runs). Model `0x13A5C380`'s new render data
every 20 frames is the game's own (the run without rollbacks has the same).

### Phase 2, after run 41: the forgotten instances taken out of the scenes (patch 0048, 2026-12-03)

Details: `cemu/README.md`, "The forgotten instances taken out of the scenes (0048)".
- **Fix:** right before each of 0046's render data teardowns, its instances (and its model's own instance when the restored model
  holds another) are taken out of every NU scene holding them, the way the game's remove request does; after the restore they're
  looked for again; every 600 frames the counts and the scenes' sizes.
- **Built** with MSVC on Actions: run 47046374581 (commit 82305c1; every step passed; no warning in the changed files).
- **Run 42** (`docs/rollback-phase2.md`): P86 (every 4th frame, the search on), P87 (no rollback, the scenes' sizes and draws), P88
  (every frame).

### Phase 2 results: run 42, P86 - P88 (2026-12-03)

The 0048 build (Actions run 47046374581). The user: "P86: The lingering effects are gone. The color issue and flickering on effects
still happens. The flickering issue seems to have gotten worse (ex. Shield starting effect or dust flickering). P87: Looks normal.
P88: Same as P86 but with worse flickering. Even Mario's fireball flickers now, when it hadn't been before." 0048 took the torn-down
instances out of the scenes from the first window (P86 3, P88 20 by frame 600; none back after a restore), the scenes' sizes match
the run without rollbacks at every window, and the draws per window are the baseline's (P86 131679 - 149604, P88 131691 - 149541,
P87 131499 - 149542). The draw records have the same draws in the same order; only their buffers' hashes differ. The effect
library's 3-way frame index (`0x10455824`) goes up by one per live frame through the battle in every run, so its per-frame GPU
buffers aren't taken out of turn after a rollback. Smash 4's GPU buffer cache in Cemu is never flushed at a present: a page is
read from memory again only when a cache flush reported it, and the effect library's GPU particles (about 17 stream-out writes a
frame, none in the effect heap) exist only in that cache. What the GPU draws for the flickering effects hasn't been looked at yet.

### Phase 2, after run 42: the buffer cache against memory (patch 0049, 2026-12-03)

Details: `cemu/README.md`, "The buffer cache against memory (0049)".
- **Measurement:** with `CEMU_SMASH4_GPUCHECK`, after each GPU draw's buffers are synced, every effect-heap / rendering-area buffer
  it reads is compared page by page with what Latte's buffer cache holds (stale pages counted and named; `=sync` uploads them
  again, a candidate fix); draws reading stream-out data are counted anywhere; `CEMU_SMASH4_GPUSEQ` writes a window of GPU frames
  (each effect / stream-out draw with its buffers' hashes, each stream-out write, a line per frame) to compare frame by frame.
- **Built** with MSVC on Actions: run 47054626505 (commit d06b33a; every step passed; no warning in the changed files).
- **Run 43** (`docs/rollback-phase2.md`): P89 (every 4th frame), P90 (no rollback), P91 (every frame), P92 (every 4th frame, stale
  pages uploaded again).

### Phase 2 results: run 43, P89 - P92 (2026-12-03)

The 0049 build (Actions run 47054626505). The user: in P89 effects still flicker and flash red / green / blue (the shield's start
often), look choppy and seem to replay their path on a delay (Mario's fireball); in P91 (every frame) effects look thinner and end
early (DK's forward air trail); P92 (stale pages uploaded again) looked like P89. The buffer cache isn't it: P90 without rollbacks
has as many stale pages as P89. 0049's GPU frames show what is: every GPU frame's effect bytes match the run without rollbacks
except the frame each restore falls in (P89: 121 of 145 differ there, the next three frames match in 144 / 144 / 143; P91: 492 of
585). In that frame the draws and buffer addresses are right but the bytes are the restore point's: frame 252's particle blocks at
`0x47F720C0` etc. hold what frame 249 wrote there (the effect library's per-frame buffers are used every third frame). The rollback
runs at the step return of frame K; frame K - 1, built into display lists in its pass, is presented by NU's command manager during
pass K, often after the restore: the GPU then draws it from restored memory. One frame drawn from three frames back per rollback.

### Phase 2, after run 43: the last render presented before a rollback (patch 0050, 2026-12-03)

Details: `cemu/README.md`, "The last render presented before a rollback (0050)".
- **Fix:** before a rollback changes memory, while a scene render made hasn't been presented, the logic thread waits (up to 50 ms)
  for the command manager's present of it; 0018's drain then lets the GPU finish drawing that frame before the restore.
- **Built** with MSVC on Actions: run 47061377705 (commit 3870f9f; every step passed; no warning in the changed files).
- **Run 44** (`docs/rollback-phase2.md`): P93 (every 4th frame, 0049's GPU frames), P94 (every frame, the same), P95 (every 4th
  frame without the check).

### Phase 2 results: run 44, P93 - P95 (2026-12-03)

The 0050 build (Actions run 47061377705). The user: effects still flicker and flash colours (most from DK's first shield on), still
replay and end early; P94 (every frame) looked like P91; no slowdown, nothing crashed. 0050's own count shows why it changed
nothing: at almost every rollback the last scene render had been presented already (P93 90 of 91, then 148 of 149; P94 360 of 361,
then 594 of 597), and the few waits (one per session at its first rollbacks) all ran out at 50 ms. Gameplay still matches P1 to
frame 3949 in all three. Read again draw by draw, run 43's P89 shows what is drawn wrong: the effect draws read two rings of three
per-frame blocks in the effect heap. The emitters' attribute / uniform blocks (used blocks of 0xE3800 at `0x47F71A00`,
`0x48055300`, `0x48138C00`) are written by the logic thread on its draw side (0033's attribution, every sample); the view blocks
(0x63C00 at `0x47E45F00`, `0x47EA9C00`, `0x47F0D900`) and the renderer block `0x47E45A80` (the view ring's pointer at +0x1C8) by
NU's command manager. In the restore frame the emitter draws use exactly P90's addresses for that frame, but the bytes there are the
save point's (704 buffers P90's three frames back, 2944 no frame's); the view is right but one ring slot on. The frame drawn after
the restore was recorded, its emitter data written, before it, and the restore put the save point's bytes back under it.

### Phase 2, after run 44: the effect library's per-frame buffers left out (patch 0051, 2026-12-03)

Details: `cemu/README.md`, "The effect library's per-frame buffers (0051)".
- **Fix:** both rings (three used blocks of 0xE3800 and three of 0x63C00 in the effect heap, found at a live save) are left out of
  the snapshot: they're output only (the GPU alone reads them, each draw side writes what it draws before recording it), so a
  restore no longer rewrites the frame recorded before it. Tied to their blocks (0025's check), looked for again if one changes.
  `CEMU_SMASH4_RB_EFT_FRAMEBUF=0`: kept, as before. 0050's wait is off by default.
- **Diagnostic:** just before each restore, what `NU::CommandManager` is doing and which of GX2's per-core command buffers hold
  commands not yet submitted, counted every 600 frames with the blocks found.
- **Built** with MSVC on Actions: run 47069772681 (commit 91e6c08; every step passed; no warning in the changed file).
- **Run 45** (`docs/rollback-phase2.md`): P96 (every 4th frame, 0049's GPU frames), P97 (the same with `=0`, to compare), P98
  (every frame, GPU frames), P99 (every 4th frame without the check).

### Phase 2 results: run 45, P96 - P99 (2026-12-03)

The 0051 build (Actions run 47069772681). 0051 found "6 of 0xe3800, 3 of 0x63c00" used blocks in the effect heap at frame 1 of
every session, so its three-of-a-size rule left only the view ring out (`0x47E45F00` / `0x47EA9C00` / `0x47F0D900`) and the
emitter ring (`0x47F71A00` / `0x48055300` / `0x48138C00`) still went back with every restore. The GPU frames agree: matched by
content against P90, P96's frames between restores match, its restore frames still hold about 2920 emitter buffers with no P90
frame's bytes (as P89); P97 (`=0`) drifts between restores too; P98 has about 13300. The other three 0xE3800 blocks are never named
in any run 45 log. 0051's counts at every restore: `NU::CommandManager` waiting on its handshake (queue `0x39E4096C`, lr
`0x036D512C`), no GX2 command buffer holding unsubmitted commands; 0018's drain (retired timestamp up to the last submitted) had
nothing to wait for. The wrong frame's commands reach the GPU after the restore, so a wait for Latte to retire can't help; leaving
the emitter ring out still should.

### Phase 2, after run 45: the effect library's per-frame buffers picked by the draws' binds (patch 0052, 2026-12-03)

Details: `cemu/README.md`, "The effect library's per-frame buffers by the draws' binds (0052)".
- **Fix:** every used block of 0xE3800 and 0x63C00 in the effect heap is a candidate; `OnGx2Bind` counts the GX2 attribute /
  uniform-block binds in each, and the candidates the draws bind leave the snapshot at the next live save (three of a size nobody
  binds after 60 live saves, as 0051; blocks named by data address in `CEMU_SMASH4_RB_EFT_FRAMEBUF` at once). Tied to their blocks
  (0025), looked for again if one changes.
- **Diagnostic:** each candidate logged with its binds (as what) and the words in the effect heap pointing at it (with the used
  block holding each), so the three 0xE3800 blocks the draws don't use are named; every 600 frames a `0052:` line.
- **Built** with MSVC on Actions: run 47077685965 (commit 52f1f6c; every step passed; no warning in the changed file).
- **Run 46** (`docs/rollback-phase2.md`): P100 (every 4th frame, 0049's GPU frames), P101 (the same with the emitter ring named by
  address), P102 (every frame, GPU frames), P103 (every 4th frame without the check).

### Phase 2 results: run 46, P100 - P103 (2026-12-03)

The 0052 build (Actions run 47077685965). The user: P100 "fixes the effect issues and they look correct except there's a thin
streak" now and then after rolls, DK's neutral special charge, throws and dashes (about 14 s, 16 s, 25 s and more), and "a large
white flash after about 36s"; P101, P102 and P103 like P100 (the flash maybe missed). 0052's candidates name three objects of one
0x280-byte class, each holding a ring of three blocks at +0x250 / +0x254 / +0x258: the emitter ring (`0x47F71A00` / `0x48055300` /
`0x48138C00`, owner `0x47F71580`), a second 0xE3800 ring (`0x4821C900` / `0x48300200` / `0x483E3B00`, owner `0x4821C480`) and the
view ring (owner `0x47E45A80`). The emitter and view rings went out by their binds at frames 25 - 29 and stayed out (lost 0); the
second ring was never bound in any session. Against P90, P100's restore frames now have 43 emitter buffers with no P90 frame's bytes
(P96: 2920). P101 / P102 differ from P90 in every frame alike (their particles took another random course from the start), and
P102 (a rollback every frame) matches P101 but for one or two attribute buffers per restore: 0x80 - 0x780 bytes in small used
blocks at `0x49468780` - `0x4946CB00` (trails: one address, the size growing), at P90's address with the save point's bytes. The
flash is past the GPU-frame window (240 - 840).

### Phase 2, after run 46: the effect buffers of the frame drawn after a rollback kept (patch 0053, 2026-12-03)

Details: `cemu/README.md`, "The effect buffers of the frame drawn after a rollback (0053)".
- **Fix:** every GX2 attribute / uniform-block bind into the effect heap is recorded (the last two live frames'); before a restore
  those ranges' bytes are copied (not the rings already out, not stream-out data, only inside used blocks), and after it each range
  the restore changed is written back if its block is the same one at the restored point or the range lies in a free block there.
  `CEMU_SMASH4_RB_EFT_KEEP=count`: counted only, `=0`: off.
- **Diagnostic:** per 600 frames the ranges, how many the restore changed (and where), written back (same block / free block), left
  as restored, and how many the batch's re-run passes rewrote.
- **Built** with MSVC on Actions: run 47085432905 (commit 141ffc0; every step passed; no warning in the changed file).
- **Run 47** (`docs/rollback-phase2.md`): P104 (every 4th frame), P105 (the same with `=count`), P106 (every frame), P107 (no
  rollback, the baseline), all with 0049's GPU frames of live frames 240 - 2640.

### Phase 2 results: run 47, P104 - P107 (2026-12-03): the sync tests look right

The 0053 build (Actions run 47085432905). The user: "P104: I noticed no effect problems whatsoever; no streaks, no white flash.
P105: Streaks and white flash after about 38s (same time as before). P106: Same as P104." P107 is the baseline (no rollback).

- **0053 did what it was meant to.** P104 (every 4th frame): the restores changed 30 - 202 of the next frame's ranges a window
  (52 in the first: 37888 bytes), all in the 64 KiB at `0x49460000` (and `0x49470000` later), all written back (most in the same
  block, 1 - 23 a window in a block free at the restored point), 0 left as restored, and 0 rewritten by the re-run passes before
  the batch's end. P106 (every frame): 59 - 491 a window, all written back, 0 left, 0 rewritten. P105 (`=count`): the same counts,
  nothing written back. About 60 effect-heap binds a frame are recorded; of the ~40 ranges a restore looks at, about two thirds are
  in the rings 0052 leaves out; none was outside a used block.
- **The pictures, by content against P107.** The particles' random course differs between sessions (below), so whole frames
  can't be compared; the test is whether restore frames are worse than the others. P104: the trail buffers (`0x49460000` -
  `0x49480000`) differ from P107 2.08 a frame in restore frames and 2.07 in the others, other effect-heap buffers 13.96 / 14.18: no
  restore-frame excess (its particles took another course from frame 241). P105 (counting only) kept P107's course to frame 579:
  trail buffers 0.51 a restore frame against 0.22 in the others: the excess 0053 removes. P106 has a restore in almost every frame.
- **The white flash.** In P105, the restore frame with the most wrong buffers outside the rings (after 579, where P105's draws
  drift a frame from P107's) is live frame 2084: 19 buffers from 8 effect draws that start at 2083 (pixel shaders
  `f9dfbe5ae100e044` / `f9dfbe5ae100df44`, attribute slots 1 - 3, all in `0x49468A80` - `0x4946C080`), each with bytes no P107
  frame has: a burst of effects created in the two frames the restore took back, drawn from the save point's bytes, whatever those
  blocks held before. No other restore frame in 1700 - 2640 has more than 5. That's the likely flash (2084 is 34.7 s into the
  session; the user's "about 36 / 38 s" is a stopwatch estimate). Those ranges are all in the area 0053 writes back, and P104 / P106
  showed no flash.
- **Gameplay.** No G mismatch during the match in any session (rollbacks 869 / 871 / 3496, g_mismatches 0). The first mismatch with
  P1 is after the match (it ends at 3820): P105 / P107 at 3949, P106 at 3950, where the results screen's fighters appear one frame
  apart from P1's (the known re-make offset, 0006). P104's re-make landed on P1's frame, so its first mismatch is the return to the
  menu at 4520 (the battle world gone, P1 one frame later): hence its dump at f4520. Only 2 G mismatches in all in P104.
- **Costs.** P104: save 0.38 ms, restore 2.21 ms, re-run 0.87 ms a frame; P106 (every frame): 0.34 / 1.56 / 0.76 ms; 27 / 86
  rollbacks skipped (file commands, streaming reads). All four ran at full speed.

### Phase 2 milestone: rollback looks right in the sync tests (2026-12-03)

With 0001 - 0053, a rollback every 4th frame and every frame, two frames deep, keeps the gameplay identical to the run without
rollbacks (the G checksum, every frame of the match) and now looks right: no stuck, replayed or flickering effects, no streaks,
no flashes, sound right, full speed. The effect fixes, in the order they were found:

- **0018 / 0041:** the restored pages are reported to Latte's buffer cache (else old vertex / uniform data stayed on the GPU); the
  GPU's stream-out particle data, which only the host holds, is kept across a restore and scrubbed from free blocks.
- **0020 - 0022, 0043, 0044:** teardowns and the effect library's deferred frees are held while a rollback can reach them; a
  restore retags them to its point (0043: with a rollback every frame they were made too early), and a held free a restore undid is
  held again and made again (0044: the effect heap leaked and effects ended early).
- **0028 / 0029:** effects a restore takes back are killed through the game first, and the kills' own writes undone.
- **0040:** a draw from a block the effect heap has freed isn't made during rollbacks.
- **0046 / 0048:** model render data made in the frames a restore takes back is torn down before it, and its instances taken out
  of NU's scenes first (the stuck "ghost" effects drawn from freed instances).
- **0052:** the effect library's two per-frame rings (emitter data, view data) are left out of the snapshot, picked by the draws'
  binds: the frame recorded before a restore no longer draws the save point's particles (the flicker at every rollback).
- **0053:** every other effect-heap buffer that frame reads (trails) is put back after the restore: the thin streaks and the flash.

**Must stay on** (all default): 0017 - 0022 / 0027 / 0031 (sound handles, teardowns, deferred frees), 0019 (condition wake-ups),
0023 / 0024 / 0025 (heap checks and repair, left-out ranges tied to blocks), 0026 / 0028 / 0030 / 0035 / 0040 (display waiters,
pacing, presents, the render wait), 0028 / 0029 (effect kills), 0032 / 0033 / 0039 (no rollback past loading, file commands,
streaming reads), 0038 (re-run sound commands and draws dropped), 0041 (`RB_SO_KEEP` / `RB_SO_SCRUB`), 0043 / 0044 (`RB_TD_RETAG` /
`RB_TD_REMAKE`), 0046 / 0048 (`RB_ORPHANS` / `RB_UNSCENE`), 0052 (`RB_EFT_FRAMEBUF`), 0053 (`RB_EFT_KEEP`), 0018's GPU flush.
**Diagnostics that can go off for play** (set in the test bats today): `CEMU_SMASH4_GPUCHECK` / `GPUSEQ` (off by default),
`CEMU_SMASH4_DRAWTRACK` (0045: on by default, should default to off), `CEMU_SMASH4_DRAWREC` / `DRAWREFS` / `FXDUMP` / `FXWORDS`
(off unless set), `CEMU_SMASH4_RB_CHECK` (the sync test's byte check: on by default, 0.3 ms a rollback, off for play),
`CEMU_SMASH4_GAMEPLAY_VALUES` and the per-block checksum lines (keep the G checksum itself as the desync digest), 0033's write
attribution samples, 0036's census, 0039's GPU-write log, 0051 / 0052 / 0053's 600-frame lines (cheap), 0050's present wait (off
already). Making those defaults is part of the cleanup below.

### Phase 2 results: run 48, P108 - P111 (2026-12-03): the first misprediction run

No new patch: the 0053 build (Actions run 47085432905). P108 / P109 / P111: misprediction mode, 2 / 4 / 2 frames on the wrong guess
at every input change of DK's (`RB_GAP=0`); P108 / P109 with the fight's values and 0049's GPU frames; P110: sync 4 frames back
every 4th frame (the control at depth 4); P111 with the play settings only. The user: "P108: Nothing played twice, cut short or
wrong. No incorrect effects. No snapping into place. P109: I noticed nothing wrong, looked the same as P108. P110: There are giant
flashes of light seemingly at random, shield effects recurring on a delay. The game crashed after a bit. P111: No issues noticed,
seemed the same as P108." And: "I have yet to notice rumble problems in any rollback test."

- **The misprediction sessions stopped rolling back almost at once.** P108 after 61 rollbacks (62 windows, at frame 433), P109 after
  12 (frame 294), P111 after 24 (frame 294): each time "rollback ... skipped: the game issued a file command since the target frame
  (0033)" and then "the window ... couldn't be corrected: ... rollbacks stop". The file command is the sound stream's
  (`nuscFileAsyncRequest`, the music: 4 - 5 reads a 600 frames, the only file commands in the battle), which 0039 made stop a
  rollback. In sync mode that skips one rollback (P110: 3 - 6 a 600 frames); a misprediction window that can't be corrected ends the
  session's rollbacks, its guessed input kept. So the sessions' saves stop there too (P108's 433 saves, 61 rollbacks: one window
  per 3 frames from 240 on, as the tape's input changes; P109 / P111's 294), P109 and P111 left P1's course at frame 294 (their first
  G mismatch, from the kept guess: the harness stopping, not a bad correction), and P108's kept guess at 432 - 433 changed nothing
  (its first G mismatch is the usual one after the match, 3950; P105 / P107 have it at 3949). The corrected windows before that
  matched P1 frame for frame (G mismatches 0, effect requests re-made as the first run's but 2, sound commands repeated in re-runs 5,
  all dropped). So "nothing wrong" covers 1 - 3 seconds of corrections; the rest of each match ran with no rollback.
- **No GPU frame files** in P108 / P109: 0049's window (live frames 240 - 2640) ends when the live frame passes 2640, and the live
  frame came from the rollback saves, which stopped (`sequence frames 7852, files written 0`). Not the user: the file was never
  written.
- **Depth 4 calls another frame's display list.** P110 had 113 "Detected error in GPU command buffer" dumps in Cemu's log, 16 display
  lists called not starting with a packet (0019), all by `NU::CommandManager` (lr `0x032F2338`) right after a restore, and crashed at
  frame 3136 (a failed `cemu_assert` on the GPU thread, `Cemu.exe+0x33B1AF`, re-running 3136 - 3139 after a 601-page restore; then
  an access violation on the UI thread and abort()). P109 (also 4 frames) had 23 dumps in its 12 rollbacks; no session 2 frames back
  has ever had one (runs 45 - 48: 0). The calls are pieces of NU's three 512 KiB display-list arenas (`0x135D0EE0`, `0x13650F00`,
  `0x136D0F20`, out of the snapshot since 0021), and the arena of each bad call follows the frame number mod 3. A restore puts the
  command manager's queue back to the save point, where it still holds pieces of the list built just before it; 3+ frames back, a
  later frame built into that arena again. The flashes and the late shield effects are those stale lists drawn. The byte check
  differed at every rollback, as in every sync run (known noise), and the G checksum matched P1 to the crash.
- **Rumble.** Nothing heard of it in any run. The logs can't say whether the battle calls a motor function at all (the HLE census
  only named the busiest calls); 0054 names them. Cemu plays `VPADControlMotor` patterns from a queue at 60 Hz (a re-run's call
  would add a pattern) and `WPADControlMotor` is start / stop (a repeat changes nothing). In netplay a guessed hit that didn't happen
  could buzz briefly and can't be taken back, as in any rollback game. Downgraded: look at 0054's count first.

### Phase 2, after run 48: display lists and the sound stream across deeper rollbacks (patch 0054, 2026-12-03)

Details: `cemu/README.md`, "Display lists and the sound stream across deeper rollbacks (0054)".
- **Display lists:** every display list ended in a session is copied with its frame; after a restore to point P the copies of
  frames P-2 and P-1 that differ from memory are written back in build order, the copies of P on dropped.
  `CEMU_SMASH4_RB_DL_KEEP=count`: compared only, `=0`: off.
- **The sound stream:** `CEMU_SMASH4_RB_SKIP_STREAM=wait` (the new default): its reads don't stop a rollback; its FS client, command
  block and result queue are left out of the snapshot, and a rollback first waits (at most 100 ms) for the stream thread's idle
  wait, else it's skipped. `=1`: 0039's rule.
- 0049's frame window goes on after rollbacks stop; the HLE census names the rumble calls.
- **Diagnostic:** per 600 frames the copies, how many differed from memory at the restores (by frame), written back; the stream's
  file commands, FS objects left out, waits, time-outs and rollbacks back past its work.
- **Built** with MSVC on Actions: run 47133251697 (commit 876e531; every step passed; no warning in the changed files).
- **Run 49** (`docs/rollback-phase2.md`): P112 (P110 again), P113 (misprediction 2 frames, play settings), P114 (misprediction
  4 frames, with the values and GPU frames), P115 (sync 7 frames back every 4th frame).

### Phase 2 results: run 49, P112 - P115 (2026-12-03): the music holds, deeper rollbacks still flash

0054's build (Actions run 47133251697). P112: sync 4 frames back every 4th frame (run 48's P110 again); P113: misprediction 2 frames
(play settings); P114: misprediction 4 frames (with recordings); P115: sync 7 frames back every 4th frame. The user: "P112: Occasional
flashes and late effects (ex. Mario fireball trailing its movement path from a short period beforehand after hitting DK). The music
didn't skip or stop and there was no crash. P113: No doubled or cut sounds, no effect popping, no DK snapping into place, the music
was unaffected and the game ran at full speed. P114: No doubled or cut sounds, no DK snapping into place, occasional flashes and
effect popping/late effects like in P112, ran at full speed with music unaffected. P115: Effects popping more often, flashes
happening more often, late effects, DK looks somewhat choppy but the movement is able to be followed, no music or audio
skipping/stopping, the UI seemed to flash its 'unadjusted form' in certain areas (ex. Damage hud showing for each character showing
the image used for %, numbers etc and timer showing the time number images briefly), game runs at full speed and didn't crash".

- **The sound stream's fix works.** Corrections now go past the music's reads: P114 corrected all match long (421 rollbacks, 0
  skipped), the stream thread was idle at every rollback (0 time-outs), 1 - 4 rollbacks a 600 frames went back past its work, and
  the music was right in every session. No crash (P110's depth-4 crash didn't come back in P112).
- **The flashes: the command manager draws the live frame's lists while the first re-run draw side rebuilds their arena.** Cemu's
  logs: 224 (P112), 0 (P113), 118 (P114) and 288 (P115) "Detected error in GPU command buffer" dumps. Every logged bad call (0019)
  was made by `NU::CommandManager` while the probe's frame was the rollback point's p0 - 1, i.e. right after the restore, while the
  draw side of p0 - 1 ran again (the snapshot is taken at the step's return, before that frame's draw side); run 48's P110 had the
  same without 0054. The list called is the live frame K - 1's (a rollback runs at the step return of frame K, and K - 1's lists are
  drawn during pass K): P112's bad call at `0x136518E0` (0x820 bytes) in the rollback at 239 back to 236 is exactly frame 238's
  second list, not frame 235's, whose bytes were there. The draw side of p0 - 1 = K - d builds into K - 1's arena when d (the frames
  re-run) is 1 more than a multiple of 3: 4 and 7, never 2. 0054's write-back of frames p0 - 2 / p0 - 1 put p0 - 1's lists into the
  same arena just before, so it didn't help. 0054's reading (the restored queue holding the save point's pieces) doesn't fit the call seen.
  Just before the restores the command manager waited on its condition (`0x39E4096C`, lr `0x036D512C`, 148 of 148 in a window):
  it calls K - 1's lists after it wakes; what wakes it (0019's wake of parked conditions, or the draw side's kick) isn't known.
- **P113 stopped correcting at frame 2034** (445 rollbacks before): its window began at 2033, a save point taken while 0033's
  attribution sampled (frames 2030 - 2032; no park is tried then), so the correction was skipped and the session's rollbacks ended.
  The harness's own sampling, not the game. P113's clean result covers 2034 of 8091 frames, P114's the whole match.
- **P112's 886 byte-check differences** (one per rollback) are the known noise of the sync byte check (run 47's P104: 869 of 869).
  No re-run's G checksum differed from its first run anywhere; the first gameplay mismatch with the reference run is after the match
  (3950, the fighters re-made for the victory poses; P115: 4508).
- **Speed:** full speed in all four (16.67 ms frames; P115 re-runs 6230 frames at 0.64 ms each, restores 2.27 ms). P115's choppy DK
  isn't dropped frames or presents (one present per scene render, 599 of 599 a 600 frames); most likely K - 1 drawn from rebuilt
  lists and data at every rollback (7 deep every 4th frame: half the frames), unconfirmed. The HUD's raw images fit the same cause
  (its draws are in the same lists), also unconfirmed.
- **Rumble:** the battle calls `WPADControlMotor` (tens to a few hundred times a 600 frames) and `VPADStopMotor` once at the end;
  never `VPADControlMotor`. The counts grow with the frames re-run (the first 600 frames: 48 at depth 2, 54 at misprediction depth 4,
  72 at sync depth 4, 99 at depth 7), so re-run passes call it again; the user felt nothing wrong (a repeated start / stop changes
  nothing). The census doesn't split live from re-run calls: the repeat is inferred.

### Phase 2, after run 49: a re-run pass's display lists kept off the pending ones (patch 0055, 2026-12-03)

Details: `cemu/README.md`, "Display lists kept off the pending frames' lists (0055)".
- **0054's write-back after the restore is gone;** display lists are copied in live passes only.
- **Redirect:** at a rollback (step return of K) the live lists of frames K - 2 and K - 1 are the pending ones; a list the logic
  thread begins in a re-run pass over one of them is built into a 512 KiB scratch buffer in Cemu's area instead, so the arenas keep
  the lists the command manager is drawing. At the batch's end the pending lists are compared with their copies and written back if
  they changed. `CEMU_SMASH4_RB_DL_REDIRECT=0`: off; `CEMU_SMASH4_RB_DL_KEEP=count`: compare only.
- **Misprediction windows start only at a parked save point** (the attribution's frames no longer end the corrections).
- **Diagnostic:** per 600 frames the rollbacks and pending lists, the re-run lists built in the scratch buffer, the command manager's
  calls during batches (into the pending lists, a whole pending list, elsewhere, a whole list a re-run built, not a packet), the
  pending lists at the batch's end, the windows put off. If the command manager ever calls a list a re-run pass built, the redirect
  is the wrong model and the count says so.
- **Built** with MSVC on Actions: run 47145851296 (commit 881adec; every step passed; no warning in the changed files).
- **Run 50** (`docs/rollback-phase2.md`): P116 (P112 again), P117 (P114 again), P118 (P115 again), P119 (P113 again, the whole match).

### Phase 2 results: run 50, P116 (2026-12-03): 0055's write-back crashed the GPU thread

**Corrected after run 51:** the write-back was not the cause (P120 crashed the same way without it; the lists don't change between
their end and the restore, so there is no fill after the end). See "Phase 2 results: run 51" below.

Only P116 was run (sync, 4 frames back every 4th frame): "P116 froze entirely after 5s." Details: `cemu/README.md`,
"Display-list write-back off, the first batches logged (0056)".
- **Crash:** right after the restore for a batch re-running 560 - 563: an access violation on the GPU thread in Latte's command
  processor (`Cemu.exe+0x34FE14`), then heap corruption on the CPU thread and a fault on a third host thread. No GPU command buffer
  error before it.
- **Cause, from the crash dump:** the GPU was reading a SET_RESOURCE packet in NU's third display-list arena whose payload was the
  game's `0xCAFEBEEF` placeholder; the game fills these words in after `GX2EndDisplayList`. 0054's copies are taken at the end, so
  0055's batch-end write-back (on in the run 50 bats) put the placeholders back into lists the command manager still called (the
  batch-end lines show about two packets' payloads, 64 bytes, put back per list, and 144 - 164 bytes of the per-frame list at
  `0x0E206260`).
- **Not implicated:** 0055's redirect (it moves a re-run pass's own list bytes into a scratch buffer; nothing from it is copied into
  an arena). Unconfirmed: which batch wrote the placeholders the GPU read, who fills the placeholders, and whether the command
  manager ever calls a list a re-run pass built (the 600-frame counters hadn't been logged yet).

### Phase 2, after run 50: the display-list write-back off (patch 0056, 2026-12-03)

- **`CEMU_SMASH4_RB_DL_KEEP` defaults to `count`:** the pending lists are compared at the batch's end, not written back. The
  comparison (and `=on`'s write-back) uses the lists' bytes just before the restore, not the end-time copies.
- **Logged early:** the first 12 batches get a line each (pending lists, re-run lists in the scratch buffer, the command manager's
  calls, the lists changed during the batch), and the threads ending display lists are named, so a crash in the first seconds
  still leaves the counts.
- **Built** with MSVC on Actions: run 47153104083 (commit 523115c; every step passed; no warning in the changed files).
- **Run 51** (`docs/rollback-phase2.md`): P120 (P116 again), P121 (P120 with the redirect off, the control), P122 (2 frames, the
  regression check: P113 was clean), P123 (P117 / P114 again). Depth 7 waits until depth 4 is clean.

### Phase 2 results: run 51, P120 - P122 (2026-12-03): both arms fail 4 frames back, 2 frames back clean

Details: `cemu/README.md`, "Calls given the pending lists' copies (0057)". P123 wasn't run.
- **P120** (0056, redirect on, sync 4 back every 4th frame) crashed at frame 301 as P116 did: the GPU thread executing a SET_RESOURCE
  packet holding `0xCAFEBEEF` in frame K - 1's list (same registers as P116's dump), 0.9 ms after the restore, during the first
  re-run draw side, which 4 frames back builds into K - 1's arena. During the batches K - 1's list changed by 64 bytes in half of
  them; between their end and the restore the pending lists never changed.
- **P121** (the same, redirect off): run 49's flashes, 265 GPU command errors, then Vulkan buffer memory ran out on the GPU thread at
  frame 3137 (where run 48's P110 stopped too). The re-runs rebuilt the pending lists byte for byte.
- **P122** (mispredict, 2 frames, redirect on): clean, 699 rollbacks to frame 4200, no G mismatch before the match's end at 3950.
- **Reading (unconfirmed):** the game writes its placeholder blocks through its own pointer, past the GX2 write pointer the redirect
  moves (H2), rather than filling them after the list's end (H1). Either way the GPU reads the live frame's lists from an arena the
  re-runs are writing.

### Phase 2, after run 51: the command manager's calls given copies (patch 0057, 2026-12-03)

- **Copies:** at the restore the pending lists (K - 2, K - 1) are copied into a ring in Cemu's area; during the batch the command
  manager's calls into them hand the GPU the copies (`CEMU_SMASH4_RB_DL_CALL`, on).
- **Redirect `auto`** (default): 0055's redirect below 4 frames (as P122), in place from 4.
- **Census** of `0xCAFEBEEF` words (as lists end, before the restore, in what calls hand the GPU, new at a batch's end, written past
  the redirect), to settle H1 / H2.
- **Built** with MSVC on Actions: run 47212251486 (commit 0c204dc; every step passed; no warning in the changed files).
- **Run 52** (`docs/rollback-phase2.md`): P124 (P120 with 0057), P125 (2 frames, the regression check), P126 (mispredict 4), P127 (the
  redirect forced on 4 frames back with the copies and the write-back: the H1 / H2 check).

### Phase 2 results: run 52, P124 - P127 (2026-12-04): no crash or flash 4 frames back, the effects choppy

Details: `cemu/README.md`, "The effect rings copied (0058)". All four played the whole match: no crash, no GPU command error, the
first G mismatch at the match's end (3949 / 3950), rollbacks to the end (886, 699, 421, 886 batches).
- **P124** (sync 4 back every 4th frame) and **P126** (mispredict 4): no crash, freeze, late effect, flash or HUD problem; the
  effects slightly choppy and the shield effect flashing again. **P127** (the same with the redirect forced on): the same, plus
  wrong effect colours now and then. **P125** (mispredict 2, the regression check): no issue at all.
- **H2 settled** by P127's census: no list ends with placeholder words and no call hands the GPU any, but while redirected re-run
  lists are built the pending K - 1 list gains 16-word placeholder blocks (191 lists, 432 words in the first 600 frames). The game
  writes them through its own pointer, past GX2's write pointer; nothing is filled after a list's end (H1 refuted).
- **Reading (unconfirmed):** the effect library's per-frame rings (three blocks of each size, used by frame in turn, out of the
  snapshot) repeat the arenas' problem: 4 (and 7) frames back the first re-run frame (K - 4) writes the block K - 1 is drawn from,
  so K - 1 can be drawn with effect data 3 frames old; 2 frames back each re-run rewrites its own frame's block. The binds into
  the rings follow frames built, not drawn, so they are most likely in the display lists.

### Phase 2, after run 52: the effect rings copied (patch 0058, 2026-12-04)

- **Copies:** from 3 frames back (`CEMU_SMASH4_RB_EFT_RINGCOPY=auto`) the six ring blocks are copied at the restore into a 4 MiB
  buffer in Cemu's area; the ring binds in 0057's copies of the pending lists point at it, and so do other threads' binds during
  the batch. The re-runs write the rings as before.
- **Counted:** binds into the rings by thread (logic live / re-running, others), moved binds and list words, copy time.
- **Built** with MSVC on Actions: run 47273405389 (commit 9545e79; every step passed; no warning in the changed files).
- **Run 53** (`docs/rollback-phase2.md`): P128 (P124 with 0058), P129 (2 frames, the regression check), P130 (mispredict 4), P131
  (7 frames back, not played since run 50).

### Phase 2 results: run 53, P128 - P131 (2026-12-04): 4 frames back clean but for one-frame effects; 7 frames too slow

Details: `cemu/README.md`, "Effect copies in corrections, sounds across the batch (0059)". All four played the whole match with no
GPU error or crash, the first G mismatch at the match's end.
- **P128** (sync 4 back every 4th frame), **P129** (mispredict 2), **P130** (mispredict 4): no flashing, streaks or choppy effects
  any more; at every depth an effect is black (the dust) or in a wrong place (DK's back-air trail, a hit ring) for the first frame
  or two after it appears. P130 played the fireball's hit sound twice.
- **The black dust lines up with 0046's teardowns:** each of P128's five shots (timer -> frame 220 + elapsed x 60) is one frame
  before an RT line (a model the rollback's window made, the dust's mesh, torn down before the restore while the pending frames
  still draw it). P129's misplaced ring has none near it: a correction 2 frames back rewriting the effect buffers K - 2 binds.
- **The doubled sound:** a correction moved the hit by a frame, so its sound command wasn't in its own frame's recorded list.
- **P131** (7 back): 55 fps, DK jittery, the HUD garbled, effects stretched. A batch takes 14.8 ms (restore 2.5, re-run steps 4.6,
  re-run saves 2.2, the rest 5.5; 0058's copy 0.18) against 10.7 ms at 4 frames: it doesn't fit in its frame, so every 4th frame
  misses its vsync. The HUD and the stretching aren't explained.

### Phase 2, after run 53: effect copies in corrections, sounds across the batch (patch 0059, 2026-12-04)

- **Copies in corrections:** 0058's copy now also runs in every correction (any depth), and copies the effect-heap ranges the pending
  frames bind (0053's list) with the rings; the binds into them move to the copy.
- **Sounds:** a re-run's sound command not in its own frame's list fails while the recorded run sent it as often in the batch's
  frames (`CEMU_SMASH4_RB_SND_WINDOW`, on).
- **RT lines** name the torn-down instances' classes and the call the teardown makes on them, for deferring their release past the
  pending frames (the dust's fix, not done yet).
- **Depth:** capped at 4 for now (see "What's left", item 3).
- **Built** with MSVC on Actions: run 47283083514 (commit 50ac45b; every step passed; no warning in the changed files).
- **Run 54** (`docs/rollback-phase2.md`): P132 (P128 with 0059), P133 (2 frames), P134 (mispredict 4: the sound), P135 (a check with
  0046's teardowns off: is the dust still black?).

### Phase 2 results: run 54, P132 - P135 (2026-12-04): the doubled sound fixed; one-frame effects left; 4 back at the speed edge

Details: `cemu/README.md`, "Torn-down instances released later, a rollback's parts timed (0060)". All four played to the end with
no crash or GPU command error, the first G mismatch at the match's end.
- **The doubled fireball sound is gone** (P134). 0059's window stopped 9 re-run commands as moved (P133: 4); sync is unchanged.
- **Misplaced effects remain at every depth:** run 54's shot (0:25.33, frame 2300, an attack trail on the ground left of DK) is one
  frame before 0046 teardowns at 2299 in P132, P133 and P134. The torn-down instances are NU's (class `0x10207B48`), deleted at the
  teardown when their count reaches 0, while the pending frames still draw them. P135 (teardowns off) showed no black dust but
  still a misplaced effect: one more cause, not found.
- **Speed:** P132 (sync 4 back every 4th frame, byte check on) at 54 - 59 fps, its batches 10.95 ms (median 10.67) against P128's
  10.66 (10.38): the same parts within 0.1 ms each; P134 against P130 (no byte check) shows 0059 costs nothing, so P132's 0.3 ms is
  run-to-run spread at the edge. Without the byte check (P134, P135, P130) the medians are 10.1 - 10.3 ms, the level that played
  at full speed.

### Phase 2, after run 54: torn-down instances released later, a rollback's parts timed (patch 0060, 2026-12-04)

- **Deferred release** (`CEMU_SMASH4_RB_RD_DEFER`, 4 frames): the NU instances of render data 0046 tears down are taken off it before
  the teardown and released the game's way 4 live frames after the rollback, once the pending frames are drawn.
- **Timing:** each part of a restore, every heap check, the batch's end and the saves (hooks and page copies, live and re-run) in a
  `0060:` line every 600 frames.
- **`CEMU_SMASH4_RB_HEAP_CHECK=restore`:** only the heap check before each restore (one walk a rollback instead of three or four).
- **Built** with MSVC on Actions: run 47292747784 (commit 0594118; every step passed; no warning in the changed files).
- **Run 55** (`docs/rollback-phase2.md`): P136 (sync 4 back every 4th frame, play settings), P137 / P138 (mispredict 2 / 4), P139
  (P136 with the light heap check, for the speed). No depth 7.

### Phase 2, after run 54: misplaced effects found by the logs (patch 0061, 2026-12-04)

The user can't reliably see a one-frame effect. `CEMU_SMASH4_FXJUMP=1` records the bytes (hashes) of every effect-heap and
rendering-area buffer each draw call binds, and on Latte's thread flags a draw that reads bytes none of that address's last 4 builds
had (0058 / 0059's copy mapped back), as FJ lines with the frame, match timer, rollback, nearest 0046 teardown, buffer, shaders and
the bytes as built and drawn. It finds draws from reused or rewritten memory; it can't see an effect the game itself builds in a
wrong place, buffers elsewhere, textures, or the GPU particles' stream-out data, and gives no screen position or effect name
(details: `cemu/README.md`, "Misplaced effects found by the logs (0061)").
- **Built** with MSVC on Actions: run 47334258827 (commit 171f2a8; every step passed; no warning in the changed files).
- **Run 56** replaces run 55 (not run): P140 - P143 (run 55's four sessions with the detector on) and P144 (a short check with 0060's
  wait off, where the 0:25.33 trail should be found).

### Phase 2 results: run 56, P140 - P144 (2026-12-04): 0060 ends the black dust; 0061's lines mostly noise

Details: `cemu/README.md`, "The detector's noise cut, released instances watched (0062)". All five ran with no crash or GPU command
error, the first G mismatch after the match's end (3949 / 3950; P143 4504, in the menu; P144 none).
- **The black dust is 0046's teardowns, and 0060 ends it:** none in P140 - P143 (`RB_RD_DEFER=4`), several times in P144
  (`RB_RD_DEFER=0`, re-run to frame 2700 at the coordinator's request). No flashes, normal HUD.
- **0061's FJ lines didn't see the dust and were mostly noise.** The same line at 0:25.35 (frame 2299: an effect-ring block read
  through 0058's copy) in P140, P143 and P144; the same share of teardown rollbacks with a line with the dust and without it (P144
  32 of 113, P140 51 of 182); in P141 more flags far from a rollback than right after one (458 to 65 in the match). Their built bytes
  are leftovers and their drawn bytes sane values: the game fills some effect buffers after the draw call. A record was also reset
  when a ring address came back with another size or kind. No line was in a torn-down instance (`0x4173xxxx - 0x4178xxxx` in P144):
  the detector never compared the released instances' memory with what it held before the release.
- **Speed:** P140 54 - 60 fps; P141 / P142 60 with single-frame dips; P143 (`RB_HEAP_CHECK=restore`) as P140. In the match the
  game's side waited about 9.3 ms a frame for the graphics side (P143 9.1); a 4-frame rollback is about 6.7 ms every 4th frame
  (restore 2.4, re-run frames about 1.07 each with their saves). 0061 cost about 0.5 ms a frame on the graphics thread and 0.7 ms
  on the GPU thread, recording about 700 buffers a frame (probably most in the rendering area: about 440 a frame are still recorded in the menus).
  Whether depth 4 holds 60 fps without the detector is not measured yet: run 57's P148.

### Phase 2, after run 56: the detector's noise cut, released instances watched (patch 0062, 2026-12-04)

- **Noise:** each address keeps its last 6 builds with their size and kind (no reset when a ring address is reused); at every live
  save the bytes the last frame's draw calls hashed are hashed again, and a change since the draw call is kept as the game left
  it (counted, not flagged); only the effect heap is recorded (`CEMU_SMASH4_FXJUMP=1`; `2` adds the rendering area); no FJ line
  before the match.
- **The dust's memory watched:** every instance 0046 releases at a restore or 0060 releases later is watched for 8 frames: its
  first 0x2000 bytes taken just before the release, every buffer the GPU reads over them compared with them; FR lines and a
  `0062:` line every 600 frames.
- **Built** with MSVC on Actions: run 47344583173 (commit 5b3c5e3; every step passed; no warning in the changed files).
- **Run 57** (`docs/rollback-phase2.md`): P145 (sync 4 back every 4th frame), P146 (mispredict 2), P147 (the dust check, 0060 off,
  to 0:20), P148 (P145 without the detector, the speed).

### Phase 2 results: run 57, P145 - P148 (2026-12-04): the dips aren't the detector; the dust one frame before each teardown

- **Speed:** sync 4 back every 4th frame at 57.1 - 58.9 live frames a second with the detector (P145), 57.8 - 59.6 without it
  (P148); mispredict 2 at 59.9 - 60.0 (P146). A sync batch is 10.5 ms on average (restore 2.4 ms, heap checks 1.1 in all, 0025's
  walk 0.6, four re-run passes of 1.9 with a 0.33 ms save each); the logic thread has about 9 ms of room in a frame.
- **Dust (P147, 0060 off):** the five times the user noted are each one frame before a 0046 teardown. 0062's watch counted no
  read of the released instances because Cemu's remapped uniforms (the models' shaders) never reached the GPU check.
- **Detector:** the remaining FJ lines are noise (attribute buffers in bursts at the same frames with and without rollbacks; none
  near the back-air trail at 0:04). Kept only as 0062's watch.
- **The user's new conditions:** holding 60 fps at sync depth 4 every 4th frame and in mispredict 2 / 4 is an exit condition of
  phase 2, before netplay; test runs should run unattended.

### Phase 2, after run 57: the frame rate cut, the draws written, unattended runs (patches 0063, 0064, 2026-12-04)

- **0063:** re-run saves no later rollback can land on merged into the batch's next made save (`CEMU_SMASH4_RB_RERUN_SAVES=reach`,
  the default); 0025 reuses 0023's walk; every present timed, late ones counted every 600 frames with the batches' wall time; the
  remapped uniform blocks (and, while watching, the textures) passed to the GPU check; `CEMU_SMASH4_FXJUMP=watch`;
  `CEMU_SMASH4_FXDRAWS` writes the draws of chosen frames with their bytes, `tools/rollback/compare_fxdraws.py` compares two runs.
- **0064:** the menus recorded once and replayed by scene (`CEMU_SMASH4_MENUTAPE`), `smash4_done.txt` when a run is over or has
  failed (`CEMU_SMASH4_AUTO_EXIT`); `RUN58.bat` runs the whole set and zips it.
- **Not done this round:** the effect barrier (waiting until the command manager has nothing queued costs up to two vsyncs at
  every rollback here, against the frame-rate condition: `cemu/README.md`, 0063), the particles' reseed, whole-frame visual
  checks.
- **Built** with MSVC on Actions: run 47356261085 (commit c2fff3d; every step passed; no warning in the changed files).
- **Run 58** (`docs/rollback-phase2.md`): P149 the reference (and, the first time, the menus recorded), P150 / P151 sync speed with
  and without 0063's cuts, P152 mispredict 4, P153 the draws against P149's, P154 the dust's reads; all unattended after P149.

### What's left before real netplay (plan, 2026-12-04)

In priority order; a "round" is a patch plus a test run by the user (about half a day of work each, plus the user's time).

1. **Misprediction mode (`CEMU_SMASH4_RB=mispredict`), 1 - 3 rounds.** Every fix so far was checked in sync mode, where the re-run
   repeats the recorded run. Real rollbacks correct a wrong guess, so the re-run differs. Run it first without a patch (P4-style:
   4 frames on a wrong guess at each input change), then fix what shows. Known suspects: sound (the re-run command from caller
   `0x03677FEC`, r3 `0x1CC`, that 0038 / 0039 match against the recorded run: a corrected run's sounds must go through and the
   guessed run's be cut); effects (0028's kills of effects the guess made, 0044's held frees); 0041's stream-out particles, which
   keep the guessed run's GPU motion; 0053, which writes back the guessed frame's buffers (right for the frame already recorded,
   but it must not outlive it); the gameplay checksum against the truth run.
   Run 48 (no patch): the corrections stopped at the first music read (0039's rule) and depth 4 broke NU's display lists; 0054 is meant
   to fix both, and run 49 tests the whole match at depths 2, 4 and 7. Run 49: the music's fix works (corrections all match long at
   depth 4); the display lists didn't (the command manager draws the live frame's lists while the first re-run draw side rebuilds
   their arena, 4 and 7 frames deep): 0055, run 50. Run 50: 0055's batch-end write-back put the game's placeholder packets back and
   crashed the GPU thread at depth 4 (0056's reading, wrong: run 51's P120 crashed the same way without it, and without the redirect
   P121 flashed and died on Vulkan memory); depth 2 is clean (P122). 0057 gives the command manager copies of the pending lists
   during a batch. Run 52: no crash, flash or HUD problem at depth 4 any more, the effects choppy (the effect rings, the same
   reuse as the arenas); 0058 copies them. Run 53: that's fixed; a one-frame black or misplaced effect stays at every depth (the
   dust lines up with 0046's teardowns before the restore) and a correction can play a moved sound twice: 0059 (copies in
   corrections, sounds across the batch), run 54. Run 54: the sound is fixed; the misplaced effects also line up with 0046's
   teardowns (the instances deleted while the pending frames draw them): 0060 releases them 4 frames later, run 55. One misplaced
   effect with the teardowns off (P135) says there is another cause. 0061 makes the logs find these effects (run 56, replacing run 55).
   Run 56: no black dust with 0060 (P140 - P143), the dust back without it (P144); 2 and 4 frames on wrong guesses at 60 fps with
   no sound or snapping problems. 0061's lines were noise; 0062 cuts it and watches the released instances (run 57).
   Run 57: the dust falls one frame before each teardown; the watch was blind to the models' uniforms (0063 fixes that); the
   misplaced first frames are checked directly by 0063's draw dumps against a run without rollbacks (run 58).
2. **The transport, 5 - 10 rounds.** GekkoNet (BSD-2, as Brawl Online uses) for input exchange, prediction, frame advantage and
   pacing; the session start at the first simulation frame (each side loads alone, as Brawl Online does); inputs through 0003's
   tape path (frame-anchored); the G checksum exchanged as the desync digest (cheap; the V lines and dumps on a mismatch for
   diagnosis). Brawlback's pacing after rollback bursts and its two-level desync check are the parts worth copying (GPL-2.0+:
   allowed with credit under MPL 2.0 section 3.3, the build then GPL-2.0-or-later).
3. **Performance headroom and the rollback depth.** Run 53 measured it: a batch takes 6.0 ms at 2 frames, 10.7 ms at 4 (full
   speed) and 14.8 ms at 7 (restore 2.5, re-run steps 4.6, re-run saves 2.2, the draw sides and waits 5.5), which doesn't fit in its
   frame on the user's PC (55 fps); 7 frames also still garbles the HUD and stretches effects. **Recommendation: cap rollbacks at 4
   frames for now** (with 1 - 2 frames of input delay that covers about 100 ms of one-way latency); going deeper needs the batch
   under about 10 ms (saves only where a later rollback can land, not every re-run frame; fewer restored pages) and the 7-frame
   visuals found. Before run 53: save 0.34 - 0.38 ms, restore 1.6 - 2.2 ms, a re-run frame 0.76 - 0.87 ms
   (draws skipped). Seven frames deep is about 2.5 + 7 x 1.2 = 11 ms of a 16.7 ms frame on the user's PC: tight on slower ones. A run
   at depths 4 and 7 measures it; if it's short, the cheapest cuts are the byte check off, fewer restored pages (the write watch
   per page) and the per-restore heap walks (0023, 0052 / 0053's used-chain walk). Run 54: 4 frames back every 4th frame with the
   byte check on fell to 54 - 59 fps (P132, batches 10.7 ms median); without it the batches are 10.1 - 10.3 ms median, the level
   that ran at full speed. So for play: the byte check off, depth at most 4. 0060 times every part of a rollback (run 55) to pick
   the next cut; the candidates are the heap walks (`CEMU_SMASH4_RB_HEAP_CHECK=restore` is measured in P139) and the re-run saves
   only a later rollback can need (about 1 ms of a 4-frame batch in sync). Run 56: the light heap check saves about 0.2 ms a
   rollback (P143), not visible to the user; with 0061 on, the game's side still waits about 9 ms a frame for the graphics side,
   so the dips more likely come from the graphics and GPU threads (the detector's 1.2 ms among them); P148 measures it.
   Run 57: P148 (no detector) still dips to 57.8 - 59.6: the 10.5 ms batch every 4th frame is past the frame's room (about 9 ms).
   **60 fps at depth 4 every 4th frame and in mispredict 2 / 4 is now an exit condition of phase 2.** 0063 merges the re-run
   saves no rollback can land on (about 0.9 ms a sync batch), shares 0023 / 0025's heap walk (up to 0.6 ms), and run 58 plays
   with the heap check before restores only (about 0.5 ms): about 8.5 - 9 ms a batch expected, unconfirmed; the logs now count
   late presents. If that isn't enough, the next cuts are the re-run passes' draw sides (about 0.8 ms each, but they keep the
   effects' state), fewer restored pages, and the restore's remaining walks.
4. **The particles' random course, 1 - 2 rounds.** Visual only (the gameplay checksum matches), but two peers would see different
   particles. P107 (no rollback) and P90 (no rollback) already differ at frame 241, and P105 kept P107's course until 579 and then
   drifted a little, inside the match: so it isn't only the menus, part of it follows host timing. The likely source is the
   effect library's own random generator (or a seed it takes from the clock) advanced outside the logic step. Find it and reseed it
   at the session's first frame from the session seed, or keep it in the logic step's order.
5. **Rumble, 1 small round (downgraded after run 48: nothing noticed; run 49: the battle calls only `WPADControlMotor` and one
   `VPADStopMotor`, and the re-runs call it again, harmlessly so far).** `VPADControlMotor` / `VPADStopMotor` from re-run passes would repeat or cut vibration: drop them in
   re-runs (as 0038 drops sound commands) and let the live pass's calls through.
6. **Cleanup, 2 - 3 rounds, after (1).** Fold 0001 - 0056 into a few patches (determinism; the snapshot store and restore; sound;
   render and effects; diagnostics), the diagnostics off by default and the dead experiments (0050's wait, 0051's size rule)
   removed, with the test suite kept. Until then: the recommended configuration above (`cemu/README.md`, "Where phase 2 stands").

## Risks (known now)

- **Speed.** A rollback of k frames re-runs k game frames inside one. Brawl in Dolphin costs ~2.8 ms per re-run frame;
  Smash 4 in Cemu's single-core mode is unmeasured. Phase 0 measures it. With (B) ruled out, too slow means a rethink (phase 0 decision).
- **Missing state.** It only shows up as a desync (Brawl Online: 21 versions of its region set). Mitigations: start
  generous, use the ground-truth and misprediction tests, keep pass logs, and require caves to declare their state.
- **Partial OS / GPU restores hang the game** (Brawl Online: OS, pad and audio state; a GX FIFO tail). GX2 rings and OS
  objects stay out of the set, and Latte's guest-memory writes need a deterministic completion mode during sessions.
- **Threads touching battle state** mid-frame (`core0_scene_render`, ACMD threads, the loader). The probe's thread list
  and memory map are the first check; Brawl Online ran the countdown without rollback for its loader.
- **Streaming loads during a battle** (Final Smash models, stage parts) finish at host-dependent times. They have to
  land on the same frame on both sides, or be preloaded.
- **Floating point.** Both sides run the same recompiler on x86-64, so results should match between PCs. To be
  confirmed by the phase 1 test. Orca (Dolphin, Brawl) found JIT floating-point edge cases between Macs and PCs; with
  Windows x86-64 players only, that case doesn't arise.
- **A player leaving (patch 0232, 2026-12-18).** The user: "When a player disconnects from a lobby or closes the game when connected
  to a host, the host's game freezes indefinitely until closed with Task Manager." The probe called the game's "a player left"
  (NETROOM's station left) holding its own lock, which Cemu's nn_fp answers need while the game's code waits for a game thread that
  waits for nn_fp: a deadlock read from the code (cemu/README.md "### 0232"). 0232 calls it with the lock released, logs a leave call
  that doesn't come back, and ends every netplay wait for the other side when its connection closes or after 8 s of nothing from it
  (`CEMU_SMASH4_NET_PEER_GONE_MS`); no wire change. The rule for later work: no wait for the other PC without a bound shorter than
  the user's patience and a way out on Cemu's shutdown, and no game code called while holding a lock another Cemu thread needs.

## A console version (future; the user, 2026-12-13)

**The feasibility study (2026-12-19): `docs/rollback-console.md`.** It covers what a console has in place of each Cemu patch, the
memory and time budget at delay 2, cross-play with Cemu, 0228 / 0229 on a console, and a phased plan with go / no-go gates. Its
first step, the measurement plugin, is `tools/wiiu_rb_probe/`. In short: feasible only with conditions, and on today's estimates
only on short links, unless the rollback is skewed towards the Cemu side. **Run 1 on the user's console (2026-12-19):** the display
runs at 59.94 Hz, and the best CPU copy of 1 - 4 MiB is 152 MB/s (6.5 ms a MiB, 5 - 10 times slower than estimated), so a
page-granular save fits only if it is done by DMA beside the game or shrinks to a few hundred KiB a frame; k and the DMA copies
are run 2 (plugin v0.2).

Not planned work: the assumption above (PC only) still holds. If a Wii U version is tried later:
- **1v1 only**, and **cross-compatible with Cemu**: a console player and a Cemu player in the same match.
- Pretendo's own online already works between Cemu and consoles. That is evidence that Cemu's game simulation
  matches the console closely enough for the game's input-synced netcode. It is not proof for rollback, which also
  needs every saved and restored state, and our own determinism hooks, to match bit for bit on both sides.
- First step: measure, with an Aroma plugin on a console, the cost of one re-run game frame and one ~4 MB memory copy
  (a frame's writes, "Memory" above). The rollback depth the console can afford follows from those two numbers.
- Every Cemu-side hook that changes game state in a session (seeds, the determinism fixes, the room's rules) would
  need a console twin, and both sides would have to agree on the patch set (the hello).

### Update (the user, 2026-12-18): wanted if rollback gets cheap enough

- The user: "If these optimizations make rollback cheap enough, I'd like real hardware Wii U rollback". So the console
  version becomes planned work once the Cemu-Poyo ports (Cemu patches 0228 onwards: fewer render calls on re-runs, the
  loop-top lag fix, aborting abandoned GPU draws; `docs/rollback-phase3.md`) are measured. The first step is still
  the console measurement above: one re-run frame and one save's copy, on a console.
- **A condition, not only a goal** (the user, 2026-12-18): "I'd want Wii U rollback only if we can make it cross compatible
  with Cemu". A console-only version isn't wanted. Before any console rollback work, show that a console and Cemu stay bit for bit
  in step: the same saved and restored state, and the same determinism hooks on both sides.
  - First check: record the same match's per-frame state hashes (our checksum log) on a console and on Cemu, from the same
    inputs, and compare them.
  - Only if they match frame for frame is the console version worth building.
- Our game-aware design (a known set of saved regions, re-run passes that skip the render) is the one that can carry
  over to a console. Cemu-Poyo's whole-machine snapshot (all RAM, threads, GPU state) needs an emulator.
- **Running core 0 and core 1 in parallel (deferred; keep for later).** Suggested by Cemu-Poyo's author: core 0's
  scene render and core 1's logic could run in parallel if they sync on the main loop. Checked 2026-12-18 and not worth
  it on Cemu for now, because:
  - phase 0 measured core 0's scene render at about 0.28 ms of host CPU a frame (core 1's logic 1.4 - 1.9 ms, sound
    0.85 ms, the command manager 0.36 ms);
  - re-run frames already skip the scene render (0023);
  - the loop-top order already makes the two cores take turns;
  - our rollback assumes Cemu's single-core mode throughout.
- On a console the cores run in parallel anyway. Any console rollback has to stop or sync the other cores around its
  saves and restores, and could use a free core's time. So revisit this there, and on Cemu if slower PCs or deeper
  rollbacks need it.
- **0229 (the loop-top order) may be needed on the console too** (the user, 2026-12-18: "Keep in mind we might need 0229
  for an eventual Wii U port. We'd need to optimize as much as possible in that case"). A console has far less CPU
  to spare for re-runs than a PC, so every optimization should be written so it can carry over:
  - **Prefer guest-side changes.** 0229's reorder is mostly a guest cave already: the kick, render wait, hand-over and
    vsync wait at the kick site 0x033FA7BC. On a console that cave would be an exe patch. The host-side parts have
    no console equivalent and need a guest-side version there:
    - the swap thread's token and early flush (Cemu's GX2 code);
    - the gate on BattleUiManager::update (a wrapped vtable slot plus a host flag).
  - **Keep its state outside the snapshot**, as 0229 does: the loop-top flag, gate and token describe real time, not
    the game. A console port has to keep that rule (state written by a guest cave goes in a region the snapshot
    leaves out).
  - **0228's re-run skips port the same way:** a guest flag "in a re-run pass, not the last" checked at the four
    draw calls' entries. Measure which skips save the most console time (R228's per-function counts show which are
    safe).
  - **Cross-play:** 0229's hello key refuses a mix of on and off. The reorder changes host timing, not game state, so
    for console-to-Cemu play either both sides run the reorder, or the key is relaxed once the state hashes show a
    mix stays in step.
  - **Budget:** on a console the step and the render already run on separate cores. Measure whether the reorder's
    lag gain holds without costing frames there before deciding it is needed.
