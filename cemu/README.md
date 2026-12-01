# Cemu patches: Smash 4 rollback netplay

Rollback netplay for Smash 4 runs in Cemu (docs/rollback-netplay.md). The Cemu changes are kept here
as patches against one pinned Cemu commit; you build Cemu yourself.

- Base: `cemu-project/Cemu` commit `29f2f1fae4631e2317977debd9eacd55cc28dd7d` (2026-10-22).
- Patches, applied in order:

| patch | what |
|---|---|
| `patches/0001-smash4-rollback-probe.patch` | Probe: logs battle seeds, clock seeds, threads, time reads, heap creation, frame times and which memory a battle writes; can force the seeds |
| `patches/0002-smash4-rollback-probe2.patch` | Probe 2 (phase 0, on top of 0001): CPU time per battle logic step for every guest thread, logic steps per input read / per presented frame, which thread reads the pads, Latte's writes into guest memory, snapshot save / restore timings |
| `patches/0003-smash4-rollback-determinism.patch` | Determinism (phase 1, on top of 0001 + 0002): seeds from settings, a virtual clock on the battle's logic thread, one logic step per main-loop pass, an input tape (record / replay) of the three pad reads, per-frame checksums of the battle memory with dumps on a mismatch |
| `patches/0004-smash4-rollback-gameplay-checksum.patch` | Gameplay checksum (phase 1, on top of 0001 - 0003): with each checksum a G line hashing the battle itself (fighters, weapons, items, the RNG, the game speed, the stage's collision) through the game's pointers, with no addresses; V lines with the decoded values; dumps of those objects |
| `patches/0005-smash4-rollback-match-end-freeze.patch` | Match-end freeze and match records (phase 1, on top of 0001 - 0004): the load hold puts the victory screen's portrait loads, which set the match-end freeze's length, on a fixed frame; the G lines gain the match clock, the FighterManager's battle words and each FighterEntry's match record (stocks, KOs, falls); L lines log the held loads |
| `patches/0006-smash4-rollback-match-end-remake.patch` | Match end and the re-make hold (phase 1, on top of 0001 - 0005): the match's end from the game's own state (the FighterManager's game-set byte) as an `E ... match_end` line, where netplay's session ends; the victory screen's fighters re-made on a fixed frame (the re-make gate); the victory controller traced per player; 0005's load hold off by default (it never ran) |

The phase 0 checklist the user follows (which build, which sessions, what to send back) is
`docs/rollback-phase0.md`; phase 1's is `docs/rollback-phase1.md`.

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
git apply path\to\Smash4ModdingTests\cemu\patches\0003-smash4-rollback-determinism.patch
git apply path\to\Smash4ModdingTests\cemu\patches\0004-smash4-rollback-gameplay-checksum.patch
git apply path\to\Smash4ModdingTests\cemu\patches\0005-smash4-rollback-match-end-freeze.patch
git apply path\to\Smash4ModdingTests\cemu\patches\0006-smash4-rollback-match-end-remake.patch
```

Then open the `Cemu-smash4` folder in Visual Studio ("Open a local folder"), Project > Configure CMake
(the first time takes a long while: it builds the dependencies), choose the release configuration,
and Build All. The exe lands in `bin\`. It uses the same settings folder as your installed Cemu
(`%APPDATA%\Cemu`: game paths, keys, controllers, graphic packs) unless a folder named `portable`
sits next to the exe, in which case it keeps its own settings there.

Checked here: the patches apply to that commit in order (also with the workflow's own apply step), and
every file they change compiles (g++ 13 `-fsyntax-only -std=c++20` against Cemu's headers with
Cemu's precompiled header forced in, and fmt 12.1, Boost 1.83, glm, pugixml and the EGL headers;
the probe file (0001 + 0002 + 0003) also with `-Wall -Wextra`, clean). A full build wasn't possible here (no room for
the dependencies), and nothing could be run: no Windows build, no game. The MSVC build on Actions is the
compile check that counts.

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

## Determinism (0003)

Phase 1 of the rollback plan (`docs/rollback-netplay.md`, "Phase 1"). The user's test is
`docs/rollback-phase1.md`. It is off unless one of `CEMU_SMASH4_DET=1`, `CEMU_SMASH4_TAPE` or
`CEMU_SMASH4_CHECKSUM` is set; then it logs to the same `smash4_probe.log` (lines starting `[det]`, and a
`determinism (0003) on: ...` line listing its hooks). The probe's own switches stay as they were; with
`CEMU_SMASH4_PROBE_OFF=1` the probe's logging is off but the determinism features still work.

**Settings.** Every switch (0001's and 0002's too) is read from the environment first, then from
`smash4_rollback.ini` next to `Cemu.exe` (or the file `CEMU_SMASH4_INI` names): one `NAME=value` per line,
`#` or `;` for comments, a leading `set ` is ignored (so lines copied from a command prompt work). The log's
`settings file ...` line says which file was read. Example: `cemu/smash4_rollback.ini.example` (it's in the
build's artifact too).

| setting | what |
|---|---|
| `CEMU_SMASH4_SEED`, `CEMU_SMASH4_CLOCKSEED` | the battle seed (RNG instance 0) and the clock seed (RNG instance 1, our biome / monster picks), as 0001 |
| `CEMU_SMASH4_DET` | `1` turns the determinism features on without a tape or checksums; `0` keeps them off even with them |
| `CEMU_SMASH4_TAPE` | `record` or `replay` |
| `CEMU_SMASH4_TAPE_FILE` | the tape (default `smash4_tape.bin`; a relative path is in Cemu's user folder, next to `log.txt`) |
| `CEMU_SMASH4_CHECKSUM` | a checksum every N frames (default 1 with a tape, else 0 = off) |
| `CEMU_SMASH4_CHECKSUM_REF` | a checksum log to compare with as the game runs (relative: the user folder); the first mismatch dumps the regions |
| `CEMU_SMASH4_DUMP_AT` | frames to dump anyway (`600,1200`) |
| `CEMU_SMASH4_VCLOCK`, `CEMU_SMASH4_ONE_STEP` | `0` turns the virtual clock / one step per pass off (to see what each one fixes) |
| `CEMU_SMASH4_VOLATILE` | `0` hashes the fields normally left out (below) |
| `CEMU_SMASH4_REGIONS` | `name:start:size,...` replaces the checksum's region set |
| `CEMU_SMASH4_EXCLUDE` | `start-end` or `start+size`, comma-separated: more ranges to leave out |
| `CEMU_SMASH4_CHECKSUM_BLOCKS` | `0`: no per-block lines (smaller log, but the comparison can't say where) |
| `CEMU_SMASH4_IDLE_FRAMES` | frames without a battle step that end a session (default 3600, one minute) |

**The battle session.** It starts at the first battle logic step (`0x02BF2544`) after a battle seed (`0x02D87E00`),
and ends when the battle world hasn't stepped for `CEMU_SMASH4_IDLE_FRAMES` frames (the match is over: a pause
shorter than that doesn't end it) or at the next battle seed. A **frame** is one scene step of the game's main loop:
the hook at `0x033FA7D4` (and `0x033FA840` in its catch-up loop) runs before each one. Frame 0 is the rest of the scene
step the session started in. Pad reads earlier in that first scene step aren't on the tape (it's in the countdown).

**What it changes during a session** (hooks are HLE opcodes in place of one instruction, which the handler then
runs; every site's word is checked first, and the log says `no hook at ...` if it isn't the expected one):
- **Virtual clock.** On the logic step's thread only, `OSGetTime`, `OSGetSystemTime`, `OSGetTick`,
  `OSGetSystemTick` (the exports in `coreinit_Time.cpp`) and `mftb` (the recompiler's `PPCRecompiler_GetTBL` /
  `GetTBU`) return `600 s + frame x 62,156,250 / 60` timer ticks (plus 2000-01-01 to 2026-01-01 for `OSGetTime` /
  `OSGetTick`: frame 0 is 2026-01-01 00:10:00). The same value for every read in a frame; past 20,000 reads in one
  frame (a wait loop) it creeps 1 us per read. Other threads (render, sound, Cemu itself) keep the real clock. Not
  covered: `mftb` in code Cemu runs in its interpreter (the recompiler compiles nearly everything).
- **One logic step per main-loop pass.** The frame pacer's catch-up test `0x033F3AA8` returns 0, so the loop never
  runs an extra scene step after a stall (the game slows down instead). The `[det] every 600 frames` lines count the
  passes by the scene steps they ran (`passes by scene steps 0:.. 1:.. 2:.. 3+:..`) and the catch-up steps it
  suppressed.
- **The main loop's frame stopwatch** (start at `8(r1)` of the main loop, end read at `0x033FA718`) is re-based at
  the first end read after each clock switch (hook `0x033FA71C`), so the frame time it stores at `0x1042BA90`
  never spans the jump between the real and the virtual clock.
- **Input tape.** Right after each of the game's three pad calls (`0x03370888` after `VPADRead`, `0x03371D88`
  after `KPADReadEx`, `0x03458680` after `HPADRead`), on the logic step's thread: record writes the return value,
  `VPADRead`'s error word and the buffer Cemu fills (one `VPADStatus`, 0xAC bytes; one `KPADStatus`, 0xF0;
  `HPADRead` has no Cemu implementation and returns 0, so only that) keyed by (session, frame, read index in the
  frame); replay writes them back instead of the live result. A tape that ends early, or a read that doesn't match
  the tape's next one (another kind, more or fewer reads in a frame), is logged (`[det] tape: replay stopped ...`)
  and the pads are live from there. Format: `S4TAPE01` header (the forced seeds), then 28-byte records
  (`TapeRecord` in the patch) each followed by its buffer bytes.
- **Checksums** (`smash4_checksums.log` in the user folder, overwritten at each start like the probe log): after
  every Nth frame (taken before the next scene step), a 64-bit hash per region and one in all (`F` lines), plus the
  64 KiB blocks whose hash changed (`B` lines). Regions (`R` lines): `data` (.data / .bss `0x102F6C00`-`0x10CFAAD4`),
  `rng` (`0x105759C0`, 64 bytes, also inside `data`), `heap` (the 60 MiB battle heap `0x47E00000`), `sub1` / `sub2`
  (the battle sub-heaps `0x11A78500` 8 MiB and `0x12D2FF80` 0x1C2000), `cave` (the modpack's grown `.text` from
  `0x04B78000`: the caves' data). The heaps are placed at each session start on the newest expanded heap of that
  size created since the last session (logged when that moves them). Not in it: rendering (`0x36600000`-`0x42220000`),
  sound (`0x4E8xxxxx`), GX2 / OS fence and timestamp memory. Left out of the hashes (`X` lines; `CEMU_SMASH4_VOLATILE=0`
  hashes them): the frame pacer's host-timed words (`0x1042B9A0`, `0x1042B9B4`-`B9BB`, `0x1042B9C0`-`B9C7`), the
  main loop's pass count since boot (`0x1042BA94`), every stopwatch found in the regions at session start (the
  stopwatch class `{s64 start; s64 elapsed; vtable 0x1019E458}`: the pad layer's hold timers keep start times from
  the menus until a button changes), and every OS thread object and stack (looked up at each checksum). With
  `CEMU_SMASH4_CHECKSUM_REF` the first frame that differs from the reference is logged and the regions dumped to
  `smash4_dump_s<session>_f<frame>.bin` (a text header with the regions and left-out ranges, then the bytes).

**Built** with MSVC on Actions: run 46507325659 (all steps passed). Not run yet: `docs/rollback-phase1.md` is the test.

**Comparing runs.** `tools/rollback/compare_checksums.py A_smash4_checksums.log B_smash4_checksums.log` gives each
session's first differing frame, the regions and 64 KiB ranges that differ there, and whether it's after the match
ended; with two dumps it lists the differing byte ranges by region. Tests: `tools/rollback/compare_checksums_test.py`.

**Cost.** Hashing the regions (about 80 MB) takes a few ms per frame (the `checksums ... ms avg` figure in the
`[det]` lines); `CEMU_SMASH4_CHECKSUM=2` or more halves it. A tape grows about 2.3 KB per frame (17 MB for two
minutes); the checksum log a few KB per frame (its `B` lines list every 64 KiB block the frame changed), so tens of
MB for a match: zip it before sending.

## Gameplay checksum (0004)

Phase 1, run 2 (`docs/rollback-netplay.md`, "Phase 1 results: run 2") showed why 0003's memory checksum can't tell two
runs' battles apart: what differs in its regions is the effect heap (the "battle heap" `0x47E00000` is eft's), sound,
UI and free heap memory, all from before the battle or presentation, and the fighters, weapons, items and the stage's
collision live in the root heap, outside its regions. 0004 adds a **gameplay checksum**, read through the game's own
pointers each time a checksum is taken. It adds no hook and changes nothing the game sees.

**G lines** (in `smash4_checksums.log`, after each F line): `G session frame total field=hash ...`. No address goes into a
hash (two PCs place objects differently), and of an object id only its category and index (the low half is a serial).

| field | what is hashed |
|---|---|
| `rng` | the 4 RNG instances (`0x105759C0`, 64 bytes) |
| `speed` | the game speed: the battle singleton `0x10470D00` (`0x02FFFB4C`) `+0x1C`, the stage update's rate (`0x02FFA104`) |
| `f<i>` | each live fighter, by its index in the fighter table: kind, status kind, motion kind and frame, position x / y / z, facing, every kinetic energy (speed x / y, enabled), damage, shield |
| `fighters` | how many fighters are live |
| `wp`, `c2`, `c3`, `it` | every live weapon, object of categories 2 and 3, item: index, status, motion and frame, position, facing, kinetic energies |
| `ground` | the ground manager `[0x102F7DB4]`: every ground in use (on, masks), vertex (position) and handle (position, rotation, scale, on): moving and appearing collision |

Where each value is (read in the vanilla v288 executable; the modpack's has the same words, checked by
`tools/rollback/check_gameplay_sites.py`): objects `[0x1035184C] + 4 x category` = the managers (`+0` entries, `+8`
capacity), entry = entries + index x stride (fighters `0x76B0`, weapons `0x1E20`, category 2 `0x34D8`, category 3
`0x170`, items `0x3B88`; `0x02BF4A88`-`0x02BF4D08`), live when byte `+0x1E` >= 4, `+0xC` the module accessor;
accessor `+0x18` PostureModule (position `+0x10`, facing `+0x60`), `+0x20` StatusModule (kind `+0x48`), `+0x28`
WorkModule (the shield: float 3, `[[[+8] + 0] + 4] + 0xC`), `+0x34` KineticModule (`[+0xC]` energies of 0x10 at
`+0x18`; an energy: speed `+0` / `+4`, enabled `+0x18`), `+0x44` MotionModule (kind `+0x38`, frame `+0x3C`), `+0x54`
DamageModule (the damage `[[+0xC] + 0]`, `DamageModuleF(0)`); the ground manager's pools as `docs/runtime-collision.md`
(free elements: `+0x70` / `+0x30` / `+0x160` = 0xFFFF, `0x02D54430` / `0x02D545B8` / `0x02D49E68`). Every pointer is
range-checked; a missing module hashes as absent.

**V lines**: `V session frame object values`: the same values decoded (`world speed=.. battle_frames=.. counter20=..
grounds=.. vertices=.. handles=..`, then `f0 id=.. kind=.. st=.. mo=.. fr=.. pos=x,y,z lr=.. dmg=.. shield=.. speed=..`,
and the first 64 other objects), every `CEMU_SMASH4_GAMEPLAY_VALUES` frames (default 60; 0 = only at a mismatch) and
at the first G mismatch with the reference.

**Against a reference** (`CEMU_SMASH4_CHECKSUM_REF`) whose log has G lines, the G lines decide: the first G mismatch is
logged (`[det] gameplay checksum: FIRST MISMATCH ...`), writes the V lines and triggers the dump; an F mismatch is only
logged. With an older reference (no G lines) the dump follows the F lines as in 0003.

**Dumps** carry, after 0003's regions, the objects the G lines read, as named regions: `g_f` / `g_wp` / `g_c2` / `g_c3`
/ `g_it` (each category's whole entry array), `g_groundmgr`, `g_grounds`, `g_vertices`, `g_handles`, `g_fightermgr` and
`g_fighterentry<i>` (`[0x102F7024]`, `+0x24 + 4 x i`), `g_stagemgr` (`[0x102F7020]`), `g_objholder`. With
`CEMU_SMASH4_DUMP_GAMEPLAY=1` a dump holds only these (a few MB, not 85).

| setting | what |
|---|---|
| `CEMU_SMASH4_GAMEPLAY` | `0` turns the G and V lines off (on by default whenever checksums are) |
| `CEMU_SMASH4_GAMEPLAY_VALUES` | V lines every N frames (default 60; 0: only at the first G mismatch) |
| `CEMU_SMASH4_DUMP_GAMEPLAY` | `1`: dumps hold only the gameplay objects |

**Comparing runs.** `compare_checksums.py` compares the G lines when both logs have them: the first frame whose G line
differs, the fields that differ, and the V lines of both runs at or before it; exit 0 when every G line both logs have is
equal, whatever the F lines say (`--memory` makes those count too). Without G lines it behaves as before. Tests:
`tools/rollback/compare_checksums_test.py` (25).

Checked here: 0001 - 0004 apply at `29f2f1f` with the workflow's apply loop (the result is the tree the patch was made
from); `Smash4Probe.cpp` compiles (g++ 13 `-fsyntax-only -std=c++20 -Wall -Wextra`, Cemu's precompiled header, fmt 12.1,
Boost 1.83: clean), and so do 0003's other two files; `check_gameplay_sites.py` finds all 57 sites in the vanilla
executable and two of the modpack's. **Built** with MSVC on Actions: run 46530566456 (commit 2772c7c; apply, configure,
build, package and upload passed; `Smash4Probe.cpp` compiled without a warning). Not checked here: the values in a
running game (the fighters aren't in any dump yet; run 3 is the test).

## Match-end freeze and match records (0005)

Phase 1, after run 3 (`docs/rollback-netplay.md`, "Phase 1, after run 3"): every G field matched on every battle frame, and
the one difference left was the freeze at the match's end: 21 frames in some runs, 22 in others, so everything after it ran a
frame apart. 0005 fixes that and adds the match's score to the G lines.

**What set the freeze's length.** In the freeze the fighters are taken down (frame 3938 in every run) and re-made for the
victory screen; that happened at 3950 or 3951. The victory controller (`0x02FCECB8`, a state per player) asks the two
damage-panel UIs for the player's new portraits and re-makes the fighter only once both say "ready" (`0x02FCEF68` ->
`0x028FA85C`). A panel's slot update (A `0x026610B8`, panel `+0x754`; B `0x0266DBB4`, panel `+0x7B8`) polls "are the slot's
three textures loaded" (A `0x0266100C`, B `0x0266DB08`, through the UI texture manager `0x02900D84` to the ResourceSystem's
file state), swaps them in when they are, and is ready 5 updates later. The textures load on the ResourceSystem threads in
real time, so that poll's first "yes" came a frame earlier or later from run to run. Not the cause: the scene's ready gate
(`0x02FF8510`; its sync manager `[0x102FDCFC]` only blocks online), sound, vsync.

**The load hold.** During a battle session, hooks right after the two polls (A `0x02661114`, B `0x0266DC10`, both
`cmpwi r3, 0`) answer "not loaded" until the slot has been polled for `CEMU_SMASH4_LOAD_HOLD` frames (default 20; run 3's
loads took about 5), then pass the real answer. If the load still isn't done then, the logic thread sleeps in 1 ms steps
(other guest threads, the loaders among them, keep running) and asks again until it is, up to `CEMU_SMASH4_LOAD_WAIT_MS`
(default 10000; past that it gives up, logs it, and that load lands on a host-timed frame). The waiting happens inside one
frame, so frame numbers, the tape and the checksums don't move. Result: the swap, the panels' ready bytes and the fighters'
re-making land on the same frame in every run and on every PC; the freeze gets up to about 20 frames (a third of a second)
longer. The panels' readiness has one reader (`0x028FA85C`), so nothing in the battle can change. Log: `[det] load hold:
panel A slot 0: polled from frame .., really loaded at frame .., released at frame ..` and an `L` line in the checksum log
(`L session frame panel slot first_poll real_ready released waited_ms`); `CEMU_SMASH4_LOAD_HOLD=0` turns it off.

The other pause, frames 3826-3831, is the time-up: the match clock reaches 60 seconds at frame 3820 (it started at 220, at
"GO"), the world goes to quarter speed at 3822 (the battle singleton's divisor, `0x02FFA168`), stops for 6 frames, runs at
full speed 23 frames, then at quarter speed from 3855 until the victory screen. It is counted in frames and was identical in
all nine sessions so far.

**New G fields** (V lines decode them):

| field | what |
|---|---|
| `timer` | the match clock: frames of match time since "GO", `.bss` `0x104881F0` (run 2's `.data` dumps: 0 at frame 0, 1580 at frame 1800 in both C4 and C5). Nothing addresses it directly (its object is reached through a pointer), so `check_gameplay_sites.py` can't check it; V lines print it (`world ... timer=..`) |
| `fm` | FighterManager `[0x102F7024]` `+0x70`-`+0xC0`: its battle words (no pointers; `+0x7C` changes during the battle, `+0xA0`-`+0xBB` the match-end flags) |
| `e<i>` | FighterEntry i (`[FM + 0x24 + 4 x i]`, i < `[FM + 0x18]`) `+0x80`-`+0x9EC`: the fighter's match record, pointer-free in every run 3 dump: the damage copy `+0xB4`, the KO and fall tallies from `+0xC0` (in C8 DK's `+0xCC` and `+0x130` and Mario's `+0xC0` went 0 -> 1 when DK KO'd Mario), the results screen's statistics `+0x830`-`+0x9E8`, and the stock count (which word isn't confirmed: every run so far was timed). V lines: `e0 dmg=.. 84=.. c0=..`, every non-zero word in `+0x80`-`+0x150` |

Dumps also carry `g_clock` (`0x104881C0`, 0x40 bytes).

**Against a reference from another build** (a run 3 log without these fields), the G lines are compared on the field kinds
both have (the log says which were left out), in the game and in `compare_checksums.py`. `compare_checksums.py` also lists
the stretches where the battle world paused in each log (for example `battle world paused (same in both): 3826-3831 (6), 3935-...`)
and the loads the hold released (L lines). Tests: `tools/rollback/compare_checksums_test.py` (31).

| setting | what |
|---|---|
| `CEMU_SMASH4_LOAD_HOLD` | frames a battle's portrait load is held after its first poll (default 20; 0 = off) |
| `CEMU_SMASH4_LOAD_WAIT_MS` | the longest real-time wait at the release frame (default 10000) |

Checked here: 0001 - 0005 apply at `29f2f1f` with the workflow's apply loop (the result is the tree the patch was made from);
`Smash4Probe.cpp` compiles (g++ 13 `-fsyntax-only -std=c++20 -Wall -Wextra`, Cemu's precompiled header, fmt 12.1, Boost 1.83:
no warning in it); `check_gameplay_sites.py` finds its 77 sites (0005's hook sites and the code around them among them) in the
vanilla executable and two of the modpack's. **Built** with MSVC on Actions: run 46543827746 (commit 49068ec; apply,
configure, build, package and upload passed; `Smash4Probe.cpp` compiled without a warning). **Run 4: the load hold never
ran** (no panel texture poll came in the freeze, which still lasted 21 or 22 frames); the timer field is the match clock
(0 / 1580 / 3380 at frames 0 / 1800 / 3600). 0006 replaces the hold with the re-make hold and turns it off by default.

## Match end and the re-make hold (0006)

Phase 1, run 4 (`docs/rollback-netplay.md`, "Phase 1 results: run 4" and "Phase 1, after run 4"): 0005's load hold never
ran. Its two hooks were installed in every session, but no panel texture poll came during the match-end freeze (the
portrait requests didn't need a load), so the freeze still lasted 21 or 22 frames: the fighters came back for the victory
screen at 3950 in C11 / C12 and 3951 in C10. From that frame on, C10 was C11 one frame later on every G field, through the
whole victory screen (3951-4490): the re-make's frame is the one host-timed decision. 0006 fixes that frame and gives the
match a defined end.

**The match's end (E line).** At the end of every session frame, the FighterManager's game-set byte (`[0x102F7024]
+0xA8`) is read. `0x02E4FC4C` sets it (and clears each entry's `+0xDAC` / `+0xDAD`) when the match is over; the
fighters' code reads it (e.g. `0x02DDC06C`, `0x02E23B80`); the match's start clears it (`0x02E4FBE0`). The first frame
that finds it set is the match's end: logged (`[det] match over at session 1 frame ..: ..; match clock .. frames`) and
written to the checksum log as `E session frame match_end game_set timer=.. fighters=.. last_world_frame=..`. In run 4 the
byte was set at frame 3820, the frame the match clock reached 3600 (60 s), on the same frame in all three runs. Netplay
ends its rollback session there (`docs/rollback-netplay.md`, "The end of a netplay session"); `compare_checksums.py
--to-end` compares two logs only up to it. The session's own end line (`E session frame last_world_frame ..`, 0003) is
unchanged.

**The re-make hold.** The victory controller's per-frame step (`0x02FCE1B4`, run by `0x02FCE644`) takes a player in
state 3 / sub-state 4 through the sync manager's wait (`0x02A4B6B4`) to state 4, and re-makes a player in state 4
(`0x02E45C04` and the rest, then state 0) on its next step. The gate is a hook on that step's state test (`0x02FCE284`,
`cmpwi r11, 3`; r11 the state, r19 the player, r26 the controller): after the match's end, a player in state 4 isn't
re-made before frame anchor + `CEMU_SMASH4_REMAKE_HOLD` (default 30), where the anchor is the first frame after the match's
end with no live fighter (the freeze takes them down: 3938 in every run so far). Until then the hook makes r11 0 (neither
3 nor 4: the loop goes on to the next player, and r11 isn't read again), so the player stays in state 4 and is re-made on
the release frame. A player who reaches state 4 only after the release frame is re-made when it does (late: host-timed
again; logged as `LATE` and counted). Run 4's re-makes came 12 or 13 frames after the anchor, so the freeze gets about 17
frames (0.3 s) longer. Nothing in the battle reads the re-make's frame before it happens, so the match's result can't
change. Log: `[det] re-make hold: anchor at frame ..`, `[det] re-make hold: player 0 re-made at frame ..: state 4 from frame
.., anchor .., release frame ..` and an H line in the checksum log (`H session frame player state4_at anchor release`).

**The trace.** Which of the controller's earlier waits takes a host-timed number of frames isn't known (the panel polls
weren't it). The steps before the re-make run in its sync task `0x02FCECB8` (registered with the sync manager
`[0x102FDCFC]` at `0x02FCC610`, run by its update `0x02A4A6A8`): state 2 waits for the FighterEntry (`+0x14F5` clear),
state 3 sub-states 1-3 register the player's sync id (`0x02A4AF64`), request the portraits (`0x028FA678`), wait for the
panels (`0x028FA85C`) and commit (`0x02A4B100`). A second hook (`0x02FCED68`, `cmpwi r4, 2`, log only) and the gate log each
player's state / sub-state when it changes, with the frame and the thread (`[det] victory: frame .. player .. state .. / ..
(sync task 0x02FCECB8 | re-make step 0x02FCE1B4, controller .., thread ..)`). Dumps add the controller (`g_victory`, 0x300
bytes: states `+0xA0`, sub-states `+0xC0`, sync ids `+0xE8`) and the sync manager (`g_syncmgr`, 0x900 bytes: the request
ring `+0x420`-`+0x430`, the tasks `+0x8D8`).

**0005's load hold** is off unless `CEMU_SMASH4_LOAD_HOLD` is set; its hooks stay, and each panel poll is logged (`[det]
panel poll: panel A slot 0 polled at frame ..`), so a run that does load a portrait shows it.

| setting | what |
|---|---|
| `CEMU_SMASH4_REMAKE_HOLD` | frames from the anchor (the first frame without a live fighter after the match's end) to the victory screen's re-make (default 30; 0 = off) |
| `CEMU_SMASH4_LOAD_HOLD` | 0005's portrait-load hold, now off by default (0) |

Checked here: 0001 - 0006 apply at `29f2f1f` with the workflow's apply loop (the result is the tree the patch was made from);
`Smash4Probe.cpp` compiles (g++ 13 `-fsyntax-only -std=c++20 -Wall -Wextra`, Cemu's precompiled header, fmt 12.1, Boost
1.83: no warning in it); `check_gameplay_sites.py` finds its 93 sites (0006's hook sites, the game-set byte's writers and
a reader, and the code around them among them) in the vanilla executable and in the modpack's (`exe_v46z_gkb21_cem16`, the
one run 4 ran: RPX hash `f86510a2` in its log); `compare_checksums_test.py`: 41 tests. **Built** with MSVC on Actions: run
46553686319 (commit e8be9f9; apply, configure, build, package and upload passed; `Smash4Probe.cpp` compiled without a
warning). Not run yet: run 5 (`docs/rollback-phase1.md`) is the test.

## Updating the base

When moving to a newer Cemu: check out the new commit, `git apply --3way` each patch, fix conflicts,
regenerate the patch with `git diff`, update the commit above.
