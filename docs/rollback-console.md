# Rollback on a real Wii U, cross-compatible with Cemu (a study)

2026-12-19. This is research and design only. Nothing here changes the shipped executable chain or the Cemu build. One tool came out
of it: the P0 measurement plugin, `tools/wiiu_rb_probe/` (section 8).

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

**Feasible with conditions, and on today's estimates only on short links.** Nothing found makes it impossible. But four things
stand in the way, and the first one is about the delay the user asked for:

1. **Speed, at delay 2.** A console has much less CPU than a PC running Cemu. On the estimates in section 2, its spare time in a
   frame covers about **0 to 2 re-run frames** (central estimate: 0 to 1). At delay 2, the rollbacks Cemu measured on a ~100 ms
   round trip were 2.6 frames deep on average and **5 at worst** (run 88, N12C). On those links, a console's worst frames would
   take 26 to 50 ms instead of 16.7 (estimate): one to three missed vsyncs each time, which is the jitter the user sees. **So, with
   symmetric rollback, a console holds delay 2 smoothly only on LAN and same-city links (round trips up to about 30 ms, maybe 60),
   and only if it is at the fast end of the estimates.** Beyond that it would drop frames, or need a delay of 3 or more, which the
   user rejects.
   - One way around this keeps delay 2: let the Cemu side take most of the rollback (a skewed frame advantage, section 2.5). The
     PC has the power to spare. The cost is that the Cemu player sees more corrections of the console player's fighter. It needs
     testing (P3).
2. **Saving state.** Our snapshot relies on Cemu-only tools: Windows' write watch to find the changed pages, and a 270 MiB mirror
   in PC memory (778 MiB with the Extended Memory pack). A console has neither: no write watch, and about 49 MiB of plugin memory,
   shared by every Aroma module. A new way to find changed pages has to be built (page-table bits or copy-on-write faults). That is
   research-grade kernel work (section 2.1).
3. **Bit-for-bit agreement with Cemu: unknown.** Cemu doesn't reproduce some of the console's floating-point rounding (its
   multiply-add isn't fused; section 3.2). Whether Smash 4's simulation ever hits that difference is unknown. A comparison of
   per-frame state hashes from the same inputs, console against Cemu (P1), decides it. If they differ, cross-play is off unless
   Cemu is changed to match, which would change Cemu's own rollback.
4. **The modpack doesn't run on a console today** (section 5). Its executable is built for Cemu: data in code caves, code that
   can't be moved, and the Extended Memory pack (a console has 1 GiB, the pack 1.75 GiB). A cross-play match needs the same game
   on both sides. So either the modpack gets a console build, or cross-play is played without it.

**Recommendation.** Run P0 (the plugin is built) and P1 before anything else. Both are cheap, need no network and decide most of
the unknowns. Go on only if P0 shows the console is at the fast end of the estimates, and P1 shows the console and Cemu agree
frame for frame.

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
| A hook once a frame | The game's pad read (rb_probe's tick, section 8), or a FunctionPatcher hook on the scene step | Proven in rb_probe (the pad read, built, not yet run on a console). |
| Clock (`OSGetSystemTime` and the rest) | coreinit's own calls; `OSGetSystemTime` for timing | Free. |
| Log files | SD card through wut's devoptab (`fs:/vol/external01/...`) | rb_probe writes from a thread of its own on core 2, so the game never waits for the SD card. |
| Host threads (the net thread, the log writer) | `OSCreateThread` with a core affinity and priority | Real CPU time on a real core: it competes with the game's own threads. rb_probe's `[threads]` lines show which core has room. |
| Sockets / UDP | nsysnet's BSD sockets (`socket`, `sendto`, `recvfrom`) | Works without an NNID (homebrew FTP servers use it). The Wii U system itself may contact Nintendo's hosts when it joins a network; that is the system, not our code (unknown what it does when those hosts are blocked). |
| Snapshot: find the changed pages (Windows' `GetWriteWatch`, 0.45 - 0.76 ms a save; `cemu/README.md` 0202) | **None ready.** Research: the page table's changed bits through libkernel (`KernelReadPTE` / `KernelWritePTE`), or write-protected pages with a DSI handler (`OSSetExceptionCallbackEx`) copying each page before its first write | Unknown cost. Kernel-level work on three cores: a cleared page-table bit needs a TLB invalidate on every core. Section 2.1. |
| Snapshot: the mirror (270 MiB of PC memory; 778 MiB with Extended Memory, 0151) | **No room.** A ring of the changed pages' old contents (an undo log), plus at most a mirror of the pages a battle ever writes (size unknown, P0-Cemu) | Section 2.1. |
| Single-core mode (guest threads take turns) | **None.** The console's three cores run truly in parallel. | The save, restore and re-runs must happen where the other cores don't touch the saved state: at the loop top, with 0229's order (section 4), and with Cemu's exclusion lists. Suspending threads (`OSSuspendThread`) can stop one holding a lock the main thread needs: avoid. |
| GPU: drain (RbGpuDrain), readback, knowing which memory the GPU wrote | `GX2DrawDone` / `GX2Flush` for the drain. Nothing tells a plugin what the GPU wrote. | The regions learned on Cemu (what the GPU writes, what the snapshot leaves out) have to be carried over as game-relative addresses: the same game code makes the same buffers. Heap addresses may differ between the two (unknown; rb_probe logs the console's MEM2 arena). |
| Sound (Cemu drops or holds re-run sound) | Hook the game's sound-request entries and drop them on re-run passes | The audio hardware runs in real time; there is no AX frame to hold. A guest-side drop. |
| Rumble | Replace `VPADControlMotor` (and the KPAD / HPAD ones) and drop it on re-runs | Cheap. |
| 0182's NU scene net (scene instances a restore leaves behind) and 0142's teardown quarantine | Port the host code to plugin C: both only read and write guest memory, and hook game functions | Their cost moves onto the console's CPU (unknown). |
| Pacing (0233: a 60.000 Hz timer or a phase lock to a 60 / 120 Hz display; 0186 balances the frame advantage by stretching frames 0.25 ms) | The console's vsync, which can't be changed. Its rate is commonly given as about 59.94 Hz (unknown for this console; rb_probe's frame period measures it). | **The Cemu side must follow the console's clock.** At 60.000 against 59.94 Hz, without it, one side stalls a frame about every 17 s (estimate). 0186's frame-advantage balance can do this from the Cemu side only. |
| Desync detection (0105's G checksum) | `tools/wiiu_rb_probe/src/ghash.c`: the same hash, made independent of byte order | Tested equal to 0105's code (section 8). Its cost on the console is measured in run 1. |
| The hello (both sides agree on the build and the patch set) | A shared hello; the console sends the fields it has | The console has no graphic packs; its game files come from SD loading. Hashing thousands of files on a console is slow (estimate): a file list's hash, made once, may have to do. |
| The pad remap and the stand-in pad | The console player's own pads (VPAD; KPAD and HPAD for a Pro Controller and the GameCube adapter) | Cheap. |
| The friend kit UI (bats, environment variables) | An ini file on the SD card (as rb_probe), or WUPS's config menu | A room code typed on a console needs an on-screen entry. |

### What only Cemu has, and what replaces it

- **GPU readback and write attribution:** nothing on a console. The lists Cemu learned are carried over by address.
- **Single-core mode:** nothing. The loop-top order (0229) and the exclusion lists have to make the cores' work safe instead.
- **Host threads that cost the game nothing:** nothing. On a console every helper thread costs a core's time. Core 2 looks the
  likeliest to have room (unknown; rb_probe's thread table measures it).
- **The mirror in PC memory:** nothing that size. An undo log in plugin memory instead (section 2.1).
- **0182's NU scene net and the other host-side repairs:** plugin code, on the console's CPU.
- **Write watch:** nothing ready (section 2.1).
- **iroh (0162):** not on a console (section 3.5).

## 2. Budget: memory and time

### 2.1 Memory

| item | size | source |
|---|---|---|
| Plugin memory (Aroma's memory mapping module) | about 49 MiB in all (heaps of 23296 + 14464 + 7296 + 4864 KiB), shared by every Aroma module and plugin; not GPU-visible | wiiu-env MemoryMappingModule source |
| GPU-visible plugin memory | about 14.7 MB | the same source |
| The game's own free MEM2 | unknown (vanilla and modpack) | rb_probe run 1 logs the base heap's free and allocatable sizes |
| A console game's memory | 1 GiB | Wii U hardware (copetti.org) |
| Cemu's snapshot regions | data 10 MiB, root 137.8, fm 2, nu 14, cave, eft 60, anim 46: about 270 MiB without the Extended Memory pack, 778 MiB with it | `cemu/README.md` 0151 |
| Pages changed a frame | 168 (F6's PCs) to about 1074 (F4's host): 0.66 to 4.2 MiB | `cemu/README.md` 0202 |
| Pages a battle ever changes (their union) | unknown | P0-Cemu |

What follows:
- **A full mirror is out.** 270 MiB doesn't fit in 49 MiB, nor in the game's own spare memory.
- **An undo log fits, if the other plugins leave room.** Keep, for each of the last 8 frames, the old contents of the pages it
  changed: 0.66 to 4.2 MiB a frame, so 5 to 34 MiB for 8 frames (estimate). Restoring frame t means copying back, newest first,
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
  of state found and kept in step. Cemu's region list took dozens of patches to make complete; this is not recommended.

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

**The console's speed against Cemu's host (k)** is unknown. A guess: one console core runs the game's code 2.5 to 5 times slower than
Cemu's recompiler on a modern PC (estimate; the Espresso is a 1.24 GHz three-core chip with a 2 MiB L2 on core 1 and 512 KiB on the
other two, copetti.org). rb_probe measures the main thread's real time a frame, which gives k against the same game on Cemu.

**Copy speed** is unknown. The estimate: at most about 1 GB/s for a CPU copy, realistically 0.4 - 0.8 GB/s (from the memory bus's
width and clock; the console's bus clock is 248.6 MHz). A DMA engine (`dmae.rpl`, `DMAECopyMem`) may copy faster and runs beside the
CPU (unknown). rb_probe's copy tests measure all of these.

Console estimates built from those (all **estimates**; the three columns are k = 2, 3.5, 5):

| | optimistic | central | pessimistic |
|---|---|---|---|
| The live main thread, a frame (k x 1.65 ms) | 3.3 | 5.8 | 8.3 |
| A re-run frame's step and display lists (k x 1.6 ms) | 3.2 | 5.6 | 8.0 |
| A save (1 to 4 MiB of pages at 0.5 - 1 GB/s, plus tracking) | 1.0 | 1.5 - 2.5 | 5 |
| A restore | 1.0 | 1.5 - 2.5 | 5 |
| **A re-run frame with its save** | **4.2** | **7.1 - 8.1** | **13** |
| Room left in the frame for restore + re-runs (16.67 - live - live save) | 12.4 | 8.4 - 9.4 | 3.4 |
| **Re-run frames that fit a frame** | **2** | **0 - 1** | **0** |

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

A frame with a rollback of depth N costs the live frame, its save, one restore and N re-run frames with their saves. From the
tables above (all estimates):

| depth N | optimistic | central | pessimistic |
|---|---|---|---|
| 1 | 4.3 + 1 + 4.2 = **9.5 ms** | 7.3 - 8.3 + 1.5 - 2.5 + 7.1 - 8.1 = **16 - 19 ms** | 13.3 + 5 + 13 = **31 ms** |
| 2 | **13.7 ms** | **23 - 27 ms** | **44 ms** |
| 5 (100 ms worst) | **26 ms** | **44 - 51 ms** | **83 ms** |
| 6 (146.7 ms worst) | **31 ms** | **51 - 59 ms** | **96 ms** |

So, plainly:
- **On LAN and same-city links** (worst depth 1 to 2), the console fits at the optimistic end. At the central one a depth of 1 is
  borderline and 2 misses the vsync.
- **On a 100 ms link at delay 2**, the worst frames take 26 to 50 ms: one to two missed vsyncs each time, a visible hitch. The
  average frame (depth 2.5) doesn't fit either, except at the optimistic end.
- **A console can't afford delay 2 with symmetric rollback past about 30 to 60 ms round trips** (estimate): at 60 ms the worst
  depth of about 3 already misses the vsync even at the optimistic end. To stay smooth on longer links it would need delay 3 to 5,
  which the user doesn't accept.
- These are estimates with a wide spread. P0 replaces k and the copy speeds with the console's own numbers. P0 must report the
  **worst** frame times (the 99th percentile and the maximum), not just the average: those are the hitches the user sees.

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
- **Copy with the DMA engine.** If `DMAECopyMem` runs much faster than a CPU copy, or alongside the next re-run step, the save's cost
  falls (P0 run 2).
- **Smaller re-run frames.** 0228's skips (section 4) cut the display-list half of a re-run frame. The console benefits more than
  Cemu does, because the console pays for every display list in real CPU time.
- **Use another core.** A re-run step can't run alongside the live step: they share the game's state. But the save's copy and the
  desync hash could run on core 2 while core 1 steps (unknown whether core 2 has room; P0's thread table).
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
  0); on a console it's real GPU and core 0 work, unknown. If it is several milliseconds, 0229 takes them out of the rollback's
  budget. Measure it on a console (rb_probe's thread table shows the render thread's time) before deciding.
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
  its own tape with the same seed.
- It works on the vanilla game: the words it checks (0x033FA7D4, 0x02FFFB5C, 0x03370860) are the same in vanilla v288's
  `cross_f.rpx` and the modpack's (checked here).
- **Gate:**
  - k (the console's main thread against Cemu's, same game) at 2.5 or less;
  - a 4 MiB copy (CPU or DMA) under 4 ms;
  - room in plugin memory (or the game's free MEM2) for the undo log's ring: 5 to 34 MiB for 8 frames (section 2.1);
  - core time left on core 1, or room on core 2;
  - the console's own replay (run 3) gives the same G lines both times.
  If k is above about 3.5, stop: the console can't afford delay 2 on more than LAN links, even with the skew.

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
| P0 | A Wii U with Aroma (as for Sm4shCloneTool's plugin) and an SD card. Runs 1 to 3 of the plugin's README, on the vanilla game, offline, and the `sd:/wiiu/rb_probe/` folder from each. The user's other Aroma plugins in use (they share its memory). |
| P0-Cemu | Nothing new beyond a Cemu run of the same matches. |
| P1 | One recorded match on the console (run 3's tape) and its replay on Cemu, both logs. |
| P2 - P4 | Console test sessions; for P3 a console and a PC on the same network; for P4 a link they really play on. |
| Any phase | A decision: whether cross-play may change Cemu's own results (section 3.2), and whether the console version may play a smaller modpack (section 5). |

## 8. The P0 plugin

`tools/wiiu_rb_probe/` (its README has the install and run steps). Built here: `rb_probe.wps`, 76,385 bytes, sha256
`c3dc24ee59130fb39dec9160da3ed2c3d7e38782f8596a84849caf8411fc1598`, WUPS 0.8.1 (the toolchain of Sm4shCloneTool's plugin, May 2024),
no warnings. The plugin file isn't committed (an executable).

- **No network, no saves.** It has no socket code (its imports are `coreinit`, `dmae` and Aroma's memory mapping module only),
  writes only under `sd:/wiiu/rb_probe/`, and changes none of the game's code. It writes game memory only if its ini asks (64 bytes
  of RNG state, once a battle).
- **How it finds the game.** It checks six words of the scene step at 0x033FA7D4, at the console offset (+0x0A000000) or none, and
  reads the data offset from two `lis` / `lwzu` pairs (0x02FFFB5C and 0x03370860) that must agree.
- **The tick.** The game's pad wrapper (0x03370848) reads the GamePad once a pass into 0x10574160 on the main thread. The plugin's
  `VPADRead` replacement recognises that call by its buffer and measures there.
- **The G line** is `src/ghash.c`, 0105's checksum made independent of byte order. `tests/ghash_test.cpp` runs 0105's own code over
  a synthetic big-endian game image: 2000 hash inputs and 200 random battles (half with broken pointers) give the same hashes and
  lines. `tests/run_tests.sh` runs it and the `align_frames.py` tests (all passed here).
- Not tested on a console yet: nobody has run it. That is P0.

## Unknowns, in one list

- The console's speed against Cemu's host (k), its copy speeds (CPU and DMA), its frame rate, free memory and per-core load: P0.
- The cost of copy-on-write faults or page-table scans on the Espresso: P2.
- The union of pages a battle changes: P0-Cemu.
- Whether Smash 4 hits Cemu's floating-point differences: P1.
- Whether Pretendo's console-to-Cemu Smash matches stay in step: no public report found; not ours to test.
- Whether the game's heaps sit at the same addresses on a console and on Cemu: P0's `[mem]` lines against Cemu's.
- Whether the 821 inline timebase reads matter to the simulation: P1.
- Whether GekkoNet builds with devkitPPC; how the Wii U system behaves on a network with Nintendo's hosts blocked.
- Whether update v304's content files differ from v288's.
- What 0229's render wait costs on a console.

## Sources

- Our own: `docs/rollback-netplay.md` (phase 0, the console section), `docs/rollback-phase3.md` (run 88), `cemu/README.md` (0003 - 0005,
  0105, 0142, 0145, 0151, 0162, 0182, 0186, 0202, 0228, 0229, 0233), `docs/online-menus-research.md` (Pretendo, Smash 4's lockstep),
  `docs/manifold-notes.md` (the console's code and data offsets), `docs/sm4shclonetool.md` and `tools/sm4shclonetool/aroma/` (the
  console loader, the plugin toolchain), `docs/kind-expansion.md` (the modpack's heaps), `tools/exe_chain.py`.
- The game: vanilla v288's `cross_f.rpx` and the user's modded one, read with `tools/rollback/rpx_disasm.py`.
- Wii U hardware: Rodrigo Copetti, "Wii U Architecture" (copetti.org).
- Aroma: wiiu-env's MemoryMappingModule (heap sizes, mapped addresses), libkernel (`KernelCopyData`, `KernelReadPTE` /
  `KernelWritePTE`), FunctionPatcherModule, WiiUPluginSystem 0.8.1; devkitPro's wut (`coreinit`, `dmae`, `OSThread`,
  `OSSetExceptionCallbackEx`).
- Cemu's source: `src/Cafe/HW/Espresso/Recompiler/PPCRecompilerImlGenFPU.cpp` and `src/Cafe/HW/Espresso/Interpreter/PPCInterpreterPS.cpp`
  / `PPCInterpreterFPU.cpp`.
- Dolphin: the 4.0-2729 fused multiply-add change and its effect on console-matching replays (TASVideos forum; Dolphin progress
  report 65).
- GekkoNet's source (its adapter, `GEKKONET_NO_ASIO`, zpp_bits); iroh's source (Rust, QUIC).
