# Rollback approaches compared: Cemu patch, static recompilation, Ember-style injection, Brawl Online (2026-11-30)

Research behind the "Approaches compared (2026-11-30)" section of `docs/rollback-netplay.md`. Sources were read on
2026-11-30: GitHub pages and API metadata through WebFetch, and shallow clones (blobs under 200-300 KB, `.git` and
images deleted after reading) of the repos named below at these commits:

| repo | commit read |
|---|---|
| [Denkishi/ssbu-recomp](https://github.com/Denkishi/ssbu-recomp) | `73b09238416f9dd23427ab813bc1eb84d95269ef` (2026-11-13) |
| [OpenSmash-Ultimate/OpenSmash-Ultimate](https://github.com/OpenSmash-Ultimate/OpenSmash-Ultimate) | `cab62fe5004d698aa87bec9cd88b3358be19f8a5` (2026-11-27) |
| [Confetti3/SF4-Ember-Netplay](https://github.com/Confetti3/SF4-Ember-Netplay) | `992b28078987cfa73029b33017149a925806306a` (2026-11-25) |
| [josiahg2502-glitch/Smash4PC](https://github.com/josiahg2502-glitch/Smash4PC) | `f145e7fc14d0be2caf712cc4080f9deb3e7ab6aa` (2026-11-03) |
| [sarahkittyy/brawlonline.net](https://github.com/sarahkittyy/brawlonline.net) | `0fbd33dfef77a6565fe0d8d200bf49f8d12b8080` (2026-11-29), sparse: docs, `core/`, `game-code/Brawlback-Online/`, rollback parts of `dolphin/` |

File links below point at the default branch; line contents were checked at the commits above. "Not verified" marks
anything a page or file did not show. Estimates are marked as such.

Assumption set by the user for this round: **rollback does not need to run on a console.** PC-only paths (patched Cemu,
a native recompiled build, injection into a PC build) are all acceptable, and console compatibility is not a cost.

---

## 1. ssbu-recomp / OpenSmash-Ultimate (the user's "OpenSmash")

### What it is

- A **static recompilation** of Smash Ultimate's AArch64 code to C, compiled with clang into a native Windows program,
  plus a runtime that stands in for the Switch's OS, GPU and audio. Not a decompilation (the C is "a mechanical
  translation, complete and exact, but not readable source"), not an emulator: "recompiled, not emulated", no
  interpreter or JIT during play. A separate tool decompiles fighter status scripts to readable C++.
  — [ssbu-recomp README](https://github.com/Denkishi/ssbu-recomp/blob/main/README.md);
  [OpenSmash README](https://github.com/OpenSmash-Ultimate/OpenSmash-Ultimate/blob/main/README.md)
- `Denkishi/ssbu-recomp` (created 2026-10-12, GPL-3.0, 636 stars per the API) says it "has moved" and is kept for its
  history. Work continues in `OpenSmash-Ultimate/OpenSmash-Ultimate` (created 2026-10-21, GPL-3.0-or-later), "the merge
  of WindowSmash and ssbu-recomp". — [API: ssbu-recomp](https://api.github.com/repos/Denkishi/ssbu-recomp);
  [API: OpenSmash-Ultimate](https://api.github.com/repos/OpenSmash-Ultimate/OpenSmash-Ultimate)
- Built mostly by AI agents: "Almost all of the code here was written by AI coding agents (Claude) that I direct." It
  calls itself "a study project". — [ssbu-recomp README](https://github.com/Denkishi/ssbu-recomp/blob/main/README.md)
- Not verified: when work started. The public repos date from October 2026; the code may be older.

### Toolchain and runtime

- Python tools read the user's NCA/NSO/RomFS with locally supplied keys, find function entries (exception-frame tables,
  exports, relocations, call targets), and `lift.py` / `lift_simd.py` emit one C function per guest function taking a
  `Cpu *`. Indirect calls go through a guest-address to host-function lookup. The lifter is checked "against Unicorn on
  32,043 instruction cases". Floating-point contraction and fast-math are disabled.
  — [TECHNICAL.md §1](https://github.com/OpenSmash-Ultimate/OpenSmash-Ultimate/blob/main/docs/TECHNICAL.md)
- Runtime: about 1,100 system-library entry points re-implemented "the way Wine re-implements Windows calls"; NVN
  translated to Vulkan (OpenGL / D3D11 fallbacks), GPU shader code to GLSL / SPIR-V; SDL3 input; audio through the same
  `nn*` layer. — [ssbu-recomp README](https://github.com/Denkishi/ssbu-recomp/blob/main/README.md)
- Not stated: which recompiler it derives from. It credits "the N64 static-recompilation projects" for techniques.

### Status

- ssbu-recomp README: boot to results of a whole 1v1 match "works"; Classic, Training, Home-Run "start and play
  (scripted input only)"; rollback "In progress" (input queues, wire format, time sync and a 7-frame snapshot ring done,
  "not available yet"). — [ssbu-recomp README](https://github.com/Denkishi/ssbu-recomp/blob/main/README.md)
- OpenSmash README (two weeks later): "Rollback netplay for fights, with no router setup", lobby servers by region,
  GSP ranked. — [OpenSmash README](https://github.com/OpenSmash-Ultimate/OpenSmash-Ultimate/blob/main/README.md)
- Its own caveat: Online mode was "Tested on one PC (two games, a lobby of their own) ... Not tested yet: two PCs, more
  than two players." Elsewhere it reports "a live two-PC match at a 40 ms round trip", so some two-PC testing happened.
  Rollback on by default again since 2026-11-11; Windows only.
  — [MULTIPLAYER.md](https://github.com/OpenSmash-Ultimate/OpenSmash-Ultimate/blob/main/docs/MULTIPLAYER.md)
- Licence: GPL-3.0-or-later. No game code, assets, keys or firmware in the repo; the user dumps their own copy, and the
  install builds locally ("30 minutes to a few hours"). — [OpenSmash README](https://github.com/OpenSmash-Ultimate/OpenSmash-Ultimate/blob/main/README.md)

### How its rollback works (the useful part for us)

From [TECHNICAL.md "Rollback netplay (SSBU_RB)"](https://github.com/OpenSmash-Ultimate/OpenSmash-Ultimate/blob/main/docs/TECHNICAL.md#rollback-netplay-ssbu_rb):

- A port of WindowSmash PR #103 (Piaka11), whose design follows ssbu-recomp PR #116 (Rsoto95), reimplemented on this
  runtime; compared afterwards with GGPO and with SSBU Arena's rollback. Its own netcode, not GGPO or GekkoNet.
- **Snapshot = whole guest state, not a game-specific region list.** "A guest call is a host call, so the game's state
  is guest memory plus the host stacks of every guest thread and fiber." A state is taken at one fixed safe point in the
  main loop (right after the call that kicks the task workers); every other guest thread is parked at its next wait
  (`rb_hold`). A save copies the pages written since the last save (Windows write watch), every parked thread's
  registers and host stack, fiber stacks, setjmp records, the kernel's tables, and the host state the game reads (vsync
  queue, audio buffers).
- Pages are tracked as hot or cold: the fight's first save makes cold pages read-only, a write faults the 64 KB group
  hot; saves and loads ask only about hot pages ("a fight's ~20-50 MB"). Shadow copies of cold pages are shared with
  memory (saving ~1.86 GB of the ~1.9 GB shadow).
- GPU memory could not simply be excluded: with it out, "3 fights of 7 hung after a rollback ... the CPU's own data in
  the GPU's memory is game state too". Only allocations proven presentation-only (the graphics module's 16 MB buffers,
  found by an allocator census) are left out.
- Re-running: in a fight "the game runs on logic frames with a fixed clock" (tick and GPU timer advance exactly one
  60 Hz frame per safe point), inputs come from an input tape keyed by logic frame, and re-run frames are "unpaced and
  unseen": the vsync thread neither waits nor presents, and 19 presentation callees are left out (`SSBU_RB_LITE`). "The
  audio output drops what was queued since the save and skips what was already heard."
- Both games hash the fight state and compare; on a desync they roll back to a state both hashed alike and re-run
  ("resync").
- Measured costs: saves 5.7-7.4 ms and loads 3.7-5.1 ms in the GPU-memory experiments; "a catch-up costs about 3 ms
  plus 1.8 ms a frame re-run" (since 2026-11-24). Input delay rule: one-way trip in frames minus two, floor 2 online.
  Table (two games on one PC, simulated round trip): at ~65 ms, 800-1200 rollbacks per 3-minute match, 2-3 frames each,
  11-12 ms mean (27 ms worst) to re-run, fight hashes identical at the end.
  — [MULTIPLAYER.md](https://github.com/OpenSmash-Ultimate/OpenSmash-Ultimate/blob/main/docs/MULTIPLAYER.md)
- Mods: Skyline plugins, ARCropolis mods, native mods against `hook.h`, new fighter kinds.
  — [OpenSmash README](https://github.com/OpenSmash-Ultimate/OpenSmash-Ultimate/blob/main/README.md)

### Wii U / PowerPC static recompilers (does the same route exist for Smash 4?)

It already exists for Smash 4 itself.

- **Smash4PC** ([repo](https://github.com/josiahg2502-glitch/Smash4PC)): "A native Windows port of Super Smash Bros.
  for Wii U, statically recompiled from the game's PowerPC code ... No emulator." MIT. Built "on Tekken Tag 2 Ultimate
  Edition's cafe-recomp and Wii U runtime by Petexy (MIT)"; Nintendo Network code from Cemu (MPL 2.0). Releases
  v0.1.0 (25 Oct), v0.1.1 (29 Oct), v0.1.2 (4 Nov); 6 commits on `main`.
  — [README](https://github.com/josiahg2502-glitch/Smash4PC/blob/main/README.md);
  [releases](https://github.com/josiahg2502-glitch/Smash4PC/releases)
  - Claims: plays Smash, 8-Player Smash and other modes; 4K/5K; Pretendo online; `content\` mods (Sm4shExplorer
    packs, SDCafiine mods, Cemu graphic packs); a launcher. Windows 10/11 and Vulkan 1.3. Building needs Windows,
    Python, ~16 GB RAM and an llvm-mingw toolchain; the build recompiles the user's own `cross_f.rpx`
    (`build-smash.ps1 -Rpx <update>\code\cross_f.rpx`).
  - Its netplay is **streaming** (like Remote Play Together: only the host runs the game), not lockstep or rollback:
    [`runtime/src/host/netplay.h`](https://github.com/josiahg2502-glitch/Smash4PC/blob/main/runtime/src/host/netplay.h).
  - Open issues include crashes and hangs entering a match (#8, #9, #13) and a missing `third_party/stb` breaking a fresh
    build (#11). — [issues](https://github.com/josiahg2502-glitch/Smash4PC/issues)
  - **Version:** Smash4PC targets the update it calls v304 (`kTitleVersion = 304` in
    `runtime/src/os/nn_services.cpp`; "Mods are made for v304"). This repo's docs call the modpack's executable v288. Resolved
    (2026-11-30, main session): the v304 title update's `cross_f.rpx` is byte-identical to the v288 file (sha1 a4cc56d8...),
    so it is the same executable.
    **Not resolved:** whether these are the same update under two numbering schemes or two different executables.
    Check the title version of the user's update folder before any spike.
  - Recompiler details ([docs/ARCHITECTURE.md](https://github.com/josiahg2502-glitch/Smash4PC/blob/main/docs/ARCHITECTURE.md),
    inherited from the Tekken port): function-level output (XenonRecomp / N64Recomp model), one C++ function per guest
    function, emitted as a weak alias so any function can be overridden in C++; guest memory one 4 GiB reservation,
    big-endian data; every guest load/store volatile; paired singles and GQRs supported.
  - **Modded executables:** [`recomp/src/program.cpp`](https://github.com/josiahg2502-glitch/Smash4PC/blob/main/recomp/src/program.cpp)
    lifts "every sized function symbol, plus code found in the gaps between them", splits gaps where other code enters
    them, turns branches between bodies into tail calls, and emits **alternate entries** for branch targets inside
    another function. So code caves (no symbols, in grown `.text`) and hook branches into / back out of the middle of
    game functions are handled by design. Not tested with this modpack's RPX: data tables and writable state that live
    in the grown `.text` region (e.g. `ACC_CACHE` / `THREADS`, docs/native-notes.md) may be lifted as junk functions
    (harmless unless called) or break the census's "0 undecodable words" assumption.
  - The loader refuses an RPX whose SHA-256 differs from the one the program was built from
    ([`runtime/src/loader.cpp`](https://github.com/josiahg2502-glitch/Smash4PC/blob/main/runtime/src/loader.cpp)): every
    new modpack executable means a rebuild on each player's PC.
  - Threads: "guest thread = host thread", every kernel object under one kernel lock
    ([ARCHITECTURE.md](https://github.com/josiahg2502-glitch/Smash4PC/blob/main/docs/ARCHITECTURE.md)). Time and audio
    are paced from the host's `steady_clock` (`runtime/src/os/ax.cpp`). Rollback would need OpenSmash-style thread
    parking and a virtual clock.
- **Tekken Tag 2 / cafe-recomp** ([repo](https://github.com/Petexy/Tekken-Tag-2-Ultimate-Edition)): native Linux port,
  MIT, 456 commits; playable boot through arcade mode; no online. Its milestone table (copied into Smash4PC's
  ARCHITECTURE.md) records loader, full-ISA codegen, boot, GX2 → Vulkan, input / audio / saves and a played arcade match
  all on 2026-10-01 / 02. Not verified how much earlier work preceded those dates.
- **nWiiURecomp** ([repo](https://github.com/BlackLineInteractive/nWiiURecomp)): block-level lifting with an interpreter
  fallback, hosted inside Cemu; Wind Waker HD only; archived; GPL-3.0. Smash4PC's notes say it was evaluated and not
  used because a port wants function-level output.
- **Wind Waker HD Recomp** ([how-it-works](https://github.com/ZeldaWWHDRecomp/ZeldaWWHDRecomp/blob/main/docs/how-it-works.md)):
  its own recompiler; GX2 on Metal with Cemu's Latte shader decompiler and addrlib vendored; guest threads are host
  threads that run guest code only while holding an emulated core: "Letting same-core threads run truly in parallel
  corrupted shared data."
- Others found by search, not read: windfall (WWHD, uses Cemu's Vulkan renderer), mh3u-port (Rust runtime, wgpu),
  CafeRecomp (BotW, in progress), DolRecomp (GameCube/Wii recompiler with an Espresso profile, Wii U "work in progress").
  — [search result links](https://github.com/odinong/windfall), [mh3u-port](https://github.com/glinesbdev/mh3u-port),
  [CafeRecomp](https://github.com/hardkiller2565123123/CafeRecomp), [DolRecomp](https://github.com/AH64-dll/DolRecomp)
- **XenonRecomp** ([repo](https://github.com/hedge-dev/XenonRecomp)): Xbox 360 PowerPC → C++, MIT, function-level,
  mid-asm hooks, no runtime; paired singles not mentioned. Useful as a reference, not needed now that cafe-recomp
  exists.
- Cemu's own recompiler is a JIT (PPC → IML → x86-64) inside the emulator, not a static recompiler. decaf-emu was not
  re-checked this round.

So the question "how much work would a Wii U recompiler be" is moot: a Smash-4-specific one exists, MIT, built on a
general Wii U one.

### What recompilation buys for rollback, and costs

- Speed: native code. OpenSmash re-runs an Ultimate fight frame in ~1.8 ms; Smash 4 does less work per frame (estimate:
  similar or less).
- Control: every guest function is a C++ function that can be overridden, so the battle update can be called directly
  in a re-run loop and presentation callees skipped by symbol, the way Ember calls the undetoured `BattleUpdate`.
- Costs: Smash4PC is young (v0.1.2, one author, open crash reports); its renderer is new and the modpack relies on many
  custom effects, shaders and models verified only on Cemu; each executable release must be rebuilt on each player's PC
  (toolchain, ~16 GB RAM); and it runs guest threads truly in parallel, which rollback has to tame (thread parking, as
  OpenSmash does).
- Legal / distribution: both projects ship tools only and say the translated code is the game's ("don't upload them or
  attach them to issues", Smash4PC README). Users already supply their own dump for Cemu; the extra step is a local
  build. This is a community convention, not legal advice.

---

## 2. SF4 Ember Netplay (Confetti3) and sf4e

### What it is

- "Private rollback rooms and a controller-first overlay for Ultra Street Fighter IV. An unofficial experimental port of
  Anthony Danducci's sf4e." MIT. Created 2026-05-27; v1.6.5 current per the README. — [README](https://github.com/Confetti3/SF4-Ember-Netplay);
  [API](https://api.github.com/repos/Confetti3/SF4-Ember-Netplay)
- Upstream [sf4e](https://codeberg.org/adanducci/sf4e) (MIT): "GGPO, used to provide rollback"; "Detours is used to
  install custom netplay hooks at runtime"; GameNetworkingSockets for transport; targets the 32-bit Steam USF4.
- Ember's own scope note: "**Not production-ready software**", for "a small friends group".
  — [ATTRIBUTION.md](https://github.com/Confetti3/SF4-Ember-Netplay/blob/release/ATTRIBUTION.md)

### The technique (read from source)

- **Injection:** the launcher starts the game suspended and injects `Sidecar.dll` with Microsoft Detours
  (`src/launcher/launcher.cxx`, `src/sidecar/sidecar.cxx` include `detours/detours.h`;
  [EMBER_IMPLEMENTATION.md](https://github.com/Confetti3/SF4-Ember-Netplay/blob/release/docs/design/EMBER_IMPLEMENTATION.md)).
- **Game loop:** detour of the engine's `Battle::System::BattleUpdate`; a live frame adds local input to GGPO,
  synchronizes inputs, runs the original `BattleUpdate`, calls `ggpo_advance_frame`. Re-simulation calls the
  **undetoured** `rSystem::BattleUpdate` from GGPO's advance callback. Everything runs on the game's main thread; GGPO's
  fork has no threads. — [GGPO_LIFECYCLE.md](https://github.com/Confetti3/SF4-Ember-Netplay/blob/release/docs/design/GGPO_LIFECYCLE.md);
  [NETPLAY_INVARIANTS.md](https://github.com/Confetti3/SF4-Ember-Netplay/blob/release/docs/design/NETPLAY_INVARIANTS.md)
- **Inputs:** replaced through the pad system's playback mode (`fPadSystem::playbackData`) while a session exists; "An
  online match is a native offline Versus whose pad reads are replaced only while a session exists."
- **State: the engine's own memento system, not raw memory.** USF4's Dimps engine has `GameMementoKey` objects
  (`{mementoableObject, metadata, numMementos, mementos, sizeAllocated, nextMementoIndex}`) that record and restore
  each "mementoable" object; `RestoreAllFromInternalMementos` restores System, Chara, Effect, VFX, Command, HUD, Camera
  and Training. A save state holds ~90 memento keys, a `GameManager` memcpy, ten battle-flow globals, sound records and
  the replay recorder's position. — [`sf4e__Game__Battle__System__SaveState.cxx`](https://github.com/Confetti3/SF4-Ember-Netplay/blob/release/src/sf4e/sf4e__Game__Battle__System__SaveState.cxx);
  [SAVESTATE_FREE.md](https://github.com/Confetti3/SF4-Ember-Netplay/blob/release/docs/design/SAVESTATE_FREE.md);
  [`Dimps__Game.hxx`](https://github.com/Confetti3/SF4-Ember-Netplay/blob/release/src/Dimps/Dimps__Game.hxx)
  - Not verified: what the memento system was built for in the shipped game (a training-mode or replay feature is
    likely but not stated).
- **Library:** a pinned GGPO fork (`adanducci/ggpo@c88b667`) with Ember's patches (spectator handles, input-gap
  disconnect). — [GGPO_LIFECYCLE.md](https://github.com/Confetti3/SF4-Ember-Netplay/blob/release/docs/design/GGPO_LIFECYCLE.md)
- **Rendering:** nothing special: SF4's battle update is separate from rendering, so a re-simulated frame never renders;
  the engine renders once per outer tick.
- **Sound:** a shadow sound-player manager ("pure sounds") reconciles sound around each live step; queued stops of an
  abandoned timeline are cleared on load. — [SaveState.cxx](https://github.com/Confetti3/SF4-Ember-Netplay/blob/release/src/sf4e/sf4e__Game__Battle__System__SaveState.cxx)
- **Desync detection:** a 60-frame state snapshot exchange plus "Desync v2" semantic hashes (per-character status,
  position bits, health, meters, action frame). — [DESYNC_V2.md](https://github.com/Confetti3/SF4-Ember-Netplay/blob/release/docs/design/DESYNC_V2.md)
- **Size and speed: not stated.** An internal code review estimates "one Free (~90 engine ClearKey) and one Save (~90
  engine Initialize + record, 90 x 48 B key copies, ~64 sound records, GameManager memcpy ...) per simulated frame" and
  says "real timings (no diagnostics run, all costs estimated from code)".
  — [findings/game-sf4e.md](https://github.com/Confetti3/SF4-Ember-Netplay/blob/release/docs/reviews/2026-10-26-nightly-thermo-nuclear/findings/game-sf4e.md)

### Why it was feasible for SF4

A native x86 PC build (inject a DLL, no emulator), a deterministic fighting-game simulation with one battle update
separate from rendering, and an engine that already knows how to record and restore every battle object. Smash 4 has
none of the three on PC: it only exists under Cemu or Smash4PC, its battle runs across several threads (scene render,
ACMD threads), and no record/restore facility is known in `cross_f.rpx` (none in this repo's reverse-engineering notes;
not searched for specifically). Writing per-object serializers for every BattleObject module, ACMD and MSC state, stage
and item would be the MKX-style retrofit the older report warned against, and every new fighter would extend it.

What transfers: the **loop design** (detour the battle update; re-run by calling the undetoured update; all session
work on one thread; never close the session inside a callback; an abort latch; a pacing controller instead of sleeps),
the GGPO-style callback set, the sound shadowing idea, and the two-level desync check.

---

## 3. Brawl Online (brawlonline.net): rollback for Brawl / Project+ in Dolphin

The closest precedent: a Smash game, under emulation, with rollback, documented phase by phase.

### What it is

- "P+ Rollback + servers": a Dolphin fork, Brawl-side game code (a REL plugin), a launcher forked from Slippi Launcher,
  and a Rust server. "Started as a fork of Brawlback"; credits Nyx's Brawlback P+ Dolphin fork "its rollback work",
  GekkoNet (HeatXD), EmissaryRecomp / BrawlRecompiled (a Brawl static recompilation by the same author as Smash4PC).
  — [README](https://github.com/sarahkittyy/brawlonline.net/blob/main/README.md)
- Licences ([NOTICE](https://github.com/sarahkittyy/brawlonline.net/blob/main/NOTICE)): `dolphin/` GPL-2.0-or-later,
  `launcher/` GPL-3.0, `game-code/` MIT (fork of brawlback-asm), `server/` GPL-2.0-or-later.
- Live: the docs cite production bug reports by number (#27, #109, #174, #183 ...), client versions (0.1.28 ... 0.1.69),
  staging and prod servers. Development is by AI agents directed by the maintainer ("other agents' Dolphins", "the
  user's decisions" throughout the status docs). 4,309 commits on `main`.
  — [gameplay-rollback-status.md](https://github.com/sarahkittyy/brawlonline.net/blob/main/docs/gameplay-rollback-status.md);
  [backend-design.md](https://github.com/sarahkittyy/brawlonline.net/blob/main/docs/backend-design.md)

### Two rollback modes

1. **Gameplay-only (region) rollback for P+ matches** — the default online backend.
   - Session model: each player boots and uses the menus alone; they connect at character select, exchange selections,
     start the same match, and only gameplay state is saved and restored.
     — [gameplay-rollback-feasibility.md](https://github.com/sarahkittyy/brawlonline.net/blob/main/docs/gameplay-rollback-feasibility.md)
   - **Snapshot:** a *region set* (data files `Data/Sys/Rollback/gp-v*.json`): heaps resolved by name from the live heap
     table, every loaded REL's .data/.bss, plus listed static ranges, with an `exclude` list. Saved in 64-byte granules
     with Brawlback's incremental dirty tracking (`DeltaSaveSlot`), plus the main thread's registers taken at the loop
     top. Device, timing, CPU and OS state are **not** restored: "emulated time keeps running forward through a
     rollback, as in Slippi." gp-v8 = 45.4 MB in 98 ranges; ~0.5 MB actually changes in a 600-frame window.
   - Getting the set right took versions gp-v1 to gp-v21, each found by a desync: the C stdio `FILE` table (must be
     excluded), WiiPad list heads, the task scheduler's list heads (in System FW, outside the heaps), input history and
     P+'s own input areas outside every heap (0x935F0000, 0x805A7400), the camera manager, the slow-motion manager in
     .bss, ground-collision list heads in .bss (a rolled-back node relinked to itself), the camera-quake controller, and
     a GX FIFO ring tail sharing a granule with the System heap (restoring it replayed stale GPU commands: hangs and a
     crash). The feasibility spike also found the set must include fighter and stage *resource* heaps and must **not**
     restore OS, pad or audio state partially ("Doing that hangs the game").
   - Cost (one PC, Fox/Falco, distance 2): region save 0.55 ms / load 0.96 ms against whole-machine 0.90 / 1.57 ms;
     after the Phase 26 dirty-bitmap scan rewrite, save 0.15 ms, load 0.22 ms; a re-run frame 2.3-2.8 ms (game code
     1.3-1.6 ms); a depth-2 rollback ~6 ms. "The real gain of region mode is correctness: device, timing and OS state
     are never rewound."
   - **Frame hooks:** HLE hooks at the game loop's top, frame end and loop end; while a session drives the loop "every
     pass runs exactly one logic step" (Brawl's loop otherwise runs 0-3 logic steps per pass by elapsed VI fields).
   - **Input:** "frame-anchored". Brawl's pad thread writes the pad slots at a time not tied to the main loop, so which
     sample a frame consumes depended on emulated-time phase, which differs between machines with different menu
     histories (a rare desync at ~141 s). The fix writes the frame's input into the slots at every loop top and hooks
     the end of every pad-thread update to keep the fresh sample as the local input and put the frame's slots back.
   - **Non-determinism handled:** RNGs and frame counters synced at the simulation start (the first frame of the match
     simulation, not the first scene frame, because loading takes a different number of fields per machine); the
     host's task order copied at the barrier; dual core needs Dolphin's deterministic GPU thread
     (`fake-completion`) during sessions; P+'s Gecko code handler runs at VI retrace, not on the audio hook (an early
     wrong hypothesis); the countdown runs with neutral input and no rollback because the loader thread streams
     RNG-chosen Pokémon / Assist Trophy resources into set heaps then.
   - **Rendering:** the game's own render code runs in every re-run pass. Skipping `gfTaskScheduler::render` in re-runs
     "cannot be made deterministic" (it changed the effect heap), so it was not committed; Dolphin skips host GPU work
     only in whole-machine mode (Orca-style).
   - **Audio:** the audio clock waits during re-run passes (no audio DMA, no AX frame, no sound-thread wakeup), so
     sounds pause instead of being cut; Slippi-style bookkeeping de-duplicates sound starts by id, re-attaches the
     game's handle, ignores re-run stops of sounds not yet started, and fades out mispredicted sounds over 3 frames.
   - **Library:** GekkoNet, patched (one inputs packet and one ack per frame, bundling).
   - **Desync detection:** a GekkoNet checksum every frame (frame counter, three RNGs, per port: instance, damage,
     stocks, x, y, status); optional 4 KiB chunk hashes of the set.
   - **Testing:** a sync test (restore N frames back every frame), a misprediction sync test, and a no-rollback "ground
     truth" run: "with gp-v10 even a plain sync test drifted from the real game within seconds, and its own
     first-run-against-resimulation check stayed silent." Pass logs replay a real peer's session exactly; an
     instruction-trace diff of a frame's first run against its re-run finds missing state.
   — all from [gameplay-rollback-status.md](https://github.com/sarahkittyy/brawlonline.net/blob/main/docs/gameplay-rollback-status.md)
     and [gameplay-rollback-feasibility.md](https://github.com/sarahkittyy/brawlonline.net/blob/main/docs/gameplay-rollback-feasibility.md)
2. **Whole-machine rollback from boot ("Brawl Mods")** for any other Brawl build (vanilla, Brawl Minus, REX) and later
   other games: menus shared, "Nothing in the game is ours, so nothing in the game has to be ported per mod", built on
   Dolphin's whole-machine snapshots with dirty-granule saves; joiners receive the running machine. Rooms are keyed by
   a build hash (disc, launcher DOL, SD card). A desync is repaired by sending the host's machine.
   — [design/brawl-mods.md](https://github.com/sarahkittyy/brawlonline.net/blob/main/docs/design/brawl-mods.md)

### Mods and versions

- P+ matches require the shipped P+ release: the launcher manages the SD card; a replay plays only on the release it
  was recorded on (v3.2.1 changed 87 fighter files). — [design/pplus-versions.md](https://github.com/sarahkittyy/brawlonline.net/blob/main/docs/design/pplus-versions.md)
- Other mods use whole-machine sessions with a build hash. A Brawl Minus test showed why the P+ path can't follow every
  mod: "the WITH FRIENDS page crashes, and the P+-only state it reads does not exist".

### Matchmaking and NAT

Slippi-style: a matchmaking server, hole punching by reusing the port that talked to the server, plus UPnP mapping,
a connect token for NATs that change the address, punching ports 1024-1031 for carriers that remap, IPv6, a chosen
network (VPN) option, and a relay planned as a fallback. — [backend-design.md](https://github.com/sarahkittyy/brawlonline.net/blob/main/docs/backend-design.md)

### Dolphin vs Cemu: what transfers

| Brawl Online relies on | In Dolphin | In Cemu (commit 29f2f1f) | Consequence for a Cemu patch |
|---|---|---|---|
| Whole-machine savestates | mature | none (draft PR #953 since 2023, unmerged) | build our own guest-memory snapshot; region mode needs no device / OS serializers, which is why it fits Cemu better |
| Dirty tracking | JIT marks 64-byte granules (`JITDirtyBitmap`) | none known (not verified in source this round) | use OS write-watch / page protection on MEM2 (OpenSmash's method) or add marks to the recompiler's store paths |
| HLE hooks at fixed addresses | yes | yes (`GamePatch.cpp` HLE opcodes, already used by probe 0001) | same: loop top, frame end, pad reads |
| Deterministic CPU scheduling | single core, or dual core + deterministic GPU thread | single-core recompiler interleaves 3 guest cores on one host thread by cycle counts | single-core mode is the analogue of Dolphin single core; guest time must stop coming from the host clock |
| Emulated time | fake timebase, not rewound in region mode | host `rdtsc`-derived | a battle-only virtual clock (current phase 2) |
| GPU | GPU thread consumes FIFO; deterministic mode exists | Latte runs on its own host thread, asynchronously; writes back to guest memory (retire timestamps etc.) | need a deterministic completion mode during sessions, and the GX2 command-buffer ring must be excluded from the snapshot (Brawl's FIFO-tail lesson) |
| Audio clock pause during re-runs | AudioDMA callback held | AX frames driven by Cemu's HLE audio (`snd_core`) on host timing | hold Cemu's AX frame tick during re-runs; Smash 4's sound system is nus3, not nw4r, so the de-dup hooks are new work |
| Game render runs in re-runs | yes (skipping it broke determinism) | the same is likely: Smash 4 renders on `core0_scene_render` | let guest render code run; only skip host-side Latte draw work |

---

## 4. Other precedents (brief)

- **Slippi (Melee, Dolphin):** game-aware partial-RAM snapshots (~7.74 MiB), ASM-signalled frame boundary; already in
  `netcode_precedents.md` and `rollback_feasibility.md`.
- **Orca / YG Dolphin (Brawl, Project+ on YouGame):** "an exact whole-machine snapshot at each frame boundary ... re-run
  frames that skip host rendering, with per-game profiles". All 88 MB of Wii RAM plus CPU, timing, audio, disc and
  system tables; full copy ~2 ms on an M4 Pro, copy-on-write restores; a replayed frame ~2.2 ms (4.6 ms with drawing);
  the only game-specific item is the frame-loop address. "Skipping Brawl's draw call 7 times permanently changed 277
  memory blocks, which is why drawing runs during replay." A test rewinding 5 frames every frame reached 0 mismatches
  over ~70,000 frames after fixing restore gaps. Brawlback's snapshots "leave out CPU registers and stack, audio state,
  and Wii system software state, so its restore can't be exact." GPL-2.0-or-later.
  — [orca-netplay README](https://github.com/yougame-co/orca-netplay);
  [ORCA_ARCHITECTURE.md](https://raw.githubusercontent.com/yougame-co/orca-netplay/master/ORCA_ARCHITECTURE.md)
- **Brawlback:** the base of Brawl Online's region rollback; its Medium progress report could not be fetched (403).
- **Mainline Dolphin:** no rollback found; delay-based netplay (secondary source only this round).
- **N64:** RMG-K (an RMG emulator fork) added rollback through GekkoNet in May 2026; "GekkoNet did most of the lifting".
  No rollback found for N64Recomp-based ports. — [Time Extension](https://www.timeextension.com/news/2026/05/it-was-honestly-not-that-hard-this-nintendo-64-emulator-lets-you-play-online-with-rollback-netcode);
  [PC Gamer](https://www.pcgamer.com/software/nintendo-64-emulator-just-implemented-rollback-netcode-for-the-entire-library-it-was-honestly-not-that-hard/)
- **GekkoNet:** BSD-2-Clause, C/C++20; rollback, prediction, spectators, a stress (sync test) session, desync detection,
  replays; used by 3sx (SF3 3rd Strike port), bsnes netplay, RMG-K, Brawl Online.
  — [GekkoNet](https://github.com/HeatXD/GekkoNet)
- **Cemu:** still no savestates in mainline; draft PR #953 ("Add save states", Spegs21) has commits from 2023 and April
  2025, a checklist covering thread contexts, RAM, coreinit / IOSU modules, VRAM-only textures and caches, and no
  maintainer review on the page. A November 2026 fork only defines scope. No Cemu netplay found.
  — [PR #953](https://github.com/cemu-project/Cemu/pull/953);
  [Hu3eIn27864/loadstate_savestate_for_cemu PR #1](https://github.com/Hu3eIn27864/loadstate_savestate_for_cemu/pull/1)
- **Smash 4 / Wii U rollback:** none found. Smash4PC's netplay is streaming. (Searches: "Smash 4 Wii U rollback netcode
  mod Cemu", "Cemu savestates netplay 2026".)

---

## 5. What this means for our plan (inferences)

1. **Brawl Online is the best template for approach (A).** It is the same problem one console generation earlier: a
   Smash game under an emulator, independent menus, a match synced from its first simulation frame, HLE hooks at the
   loop, GekkoNet, and a gameplay region snapshot. Most of its lessons map directly onto Smash 4 in Cemu: start at the
   first simulation frame; frame-anchored input (check which thread calls `VPADRead` / `KPADReadEx` / `HPADRead`);
   one logic step per loop pass (check whether Smash 4's loop catches up by time); don't rewind OS / timing / device
   state; the game's render code runs in re-runs; hold the audio clock during re-runs; a per-frame gameplay checksum;
   sync test, misprediction test and a no-rollback ground truth; pass logs and trace diffs for desync hunting.
2. **Region set, sized generously.** Slippi's "exact ranges" took years of Melee mapping; Brawl Online needed 21
   versions; the modpack keeps adding fighters and caves that keep state in unusual places (grown `.text` data areas,
   `MEM_ARENA_2`, thread stacks outside MEM2 in Cemu). Start from the large end: every game heap by name, the RPX's
   .data/.bss, every cave data area the patch tools claim, the update thread's stack above the loop; exclude only what
   is proven harmful (GX2 rings, OS objects, stdio, sound). A cave that adds writable state must register it (a
   `port_check`-style rule). Whole guest memory with OS objects excluded is the fallback if the region approach keeps
   missing state.
3. **What Cemu lacks compared with Dolphin** (dirty tracking, a deterministic GPU-completion mode, an AX tick hold) is
   the Cemu-specific work; Dolphin had them ready for Brawl Online.
4. **Speed is the open question** for (A): Brawl's re-run frame costs ~2.8 ms in Dolphin; Smash 4 does more work per
   frame, and Cemu's single-core mode runs all three guest cores on one host thread. Probe 0001 measures it. If a re-run
   frame costs much more than ~4-5 ms on the user's PC (estimate), rollback in Cemu needs more input delay than players
   will want, and (B) through Smash4PC becomes the better host.
5. **Keep the rollback core host-agnostic** (session, input tape, GekkoNet, checksums, sync test, sound policy) behind a
   small interface (save, load, run one frame, present or not, read inputs), so it can move from Cemu to a recompiled
   build without a rewrite.

## 6. Not verified / gaps

- Smash4PC: whether it runs the modpack's executable at all; v288 vs v304; how its renderer handles the modpack's custom
  effects; whether its claims hold on other PCs (open crash issues).
- OpenSmash: real two-PC results beyond the one live test it mentions; when development started.
- Ember / sf4e: snapshot size and timing (not published); the original purpose of USF4's memento system.
- Brawl Online: player counts; the relay's status (designed as a fallback; not confirmed built).
- Cemu: whether its recompiler has any dirty tracking, where thread contexts live during a switch, and how Latte's
  writes to guest memory are ordered against the CPU in single-core mode. These need a read of Cemu's source at
  29f2f1f (no local clone this round; disk was too full).
- Smash 4: whether pad reads happen on the main loop's thread, whether the main loop runs more than one logic step per
  pass when behind, and what `core0_scene_render` touches. Probe 0001 can answer the first two with a small addition.
