# Rollback netplay, phase 3: GekkoNet (plan, 2026-12-05)

Phase 2 ended with run 63 (`docs/rollback-phase2.md`, "Phase 2 status"): on the C8 test, sync 4 back every 4th frame and
mispredict 2 and 4 keep the gameplay identical to the run without rollbacks, at 60 fps, with no effect, sound or HUD problem the
user can see. Phase 3 puts a real network under it. The plan below is staged so that every stage ends with something the user can
run by double-clicking and a pass / fail that the logs decide, as in phases 1 and 2.

Stages:

| Stage | What | Proves | The user tests |
|---|---|---|---|
| 0 | The fold: 0001 - 0070 into a few patches with the final defaults | the folded stack is the same program | 4 sessions on the C8 tape (run 65: run 64's three and a reference) |
| 1 | GekkoNet in the build; a stress session drives our rollbacks | the event mapping (Load / Advance / Save onto our restore / re-run / save) | 1 - 2 sessions on the C8 tape |
| 2 | Two Cemu instances on one PC over loopback, with simulated latency | the input exchange, prediction and corrections over a socket; the desync check | two windows, one tape each, then one played by hand |
| 3 | Two PCs on a LAN, then over the internet (direct IP) | real latency, jitter, pacing, frame advantage | matches with a second player |
| 4 | Usability: a connect dialog, delay setting, stats, replays | it can be used without bats | normal play |

## Stage 0: the fold

The stack is 70 patches (1.6 MB of patch text, 16,000 lines in `Smash4Probe.cpp`), each one a step of the investigation with its
own explanation. Phase 3 needs a base that is easy to rebase on Cemu and to read. The fold is done **before** GekkoNet goes in, so
that a desync in stage 2 is never blamed on a fold mistake.

**Plan.**
1. **A pure squash first, no code change.** The tree after 0001 - 0070 at `29f2f1f`, split by area into about six patches:
   - `0101-smash4-hooks` (every file outside `src/Cafe/Smash4`: the GX2, coreinit, Latte, AX, FS, MMU, MemMapper, recompiler and
     interpreter hooks);
   - `0102-smash4-probe-determinism` (the probe, the seeds, the virtual clock, the tape, the G checksum: 0001 - 0006);
   - `0103-smash4-rollback-core` (snapshot, restore, whole passes, parking, the region set and the attribution: 0007 - 0033);
   - `0104-smash4-rollback-render` (effects, display lists, rings, the view, teardowns, sound starts: 0034 - 0069's render and
     sound parts);
   - `0105-smash4-rollback-harness` (sync / mispredict modes, the menu tape, auto exit, the logs);
   - `0106-smash4-rollback-defaults` (0070).
   Because `Smash4Probe.cpp` is one file, the split above is by hunk ranges only where the file allows it; if a clean split by area
   isn't possible, `Smash4Probe.cpp` goes in one patch and the others are split by file. The test of this step: **the tree after the
   new patches is byte-identical to the tree after 0001 - 0070** (`git diff --stat` empty, `cmp` of every file), and the Actions
   build's artifact is then the same program. No user run is needed for this step.
2. **Dead code out, in separate small patches**, one family each, so a regression points at one removal. Candidates (each a switch
   no run since 57 set, or one whose result was "changed nothing"):
   - the ring shift (0066 - 0068: `RB_EFT_RINGSHIFT`, its votes, `_LEAD`) and `RB_EFT_RANGES_AT=kick` (0066's kick images);
   - 0050's present wait (`RB_PRESENT_WAIT`), 0061's detector (`FXJUMP=1` / `2`; `watch` stays), 0066's `HEAP_CHECK=sample`;
   - the phase 2 bisect switches: `RB_STORE=full`, `RB_EFFECTS=dedupe` / `duplicate`, `RB_TD_*` off paths, `DL_KEEP=on`, `RB_GPU_FLUSH=all`;
   - the investigation tools that found their bug and are off by default: the traced passes (0013 - 0015), `GPUCHECK` / `GPUSEQ`
     (0049), `DRAWREC`, `FXDUMP` / `FXWORDS`, 0036's call measurements.
   Each removal: the unit tests pass (normal and ASan), no new compiler warning, and the build's startup log lists the same
   settings for the defaults.
3. **The diagnostics kept** for phase 3 debugging, all off by default and behind their current names: the G checksum (it is the
   desync digest) with its V lines and dumps; `FXDRAWS`; the `LP` / `K` / `KT` lines; the attribution log; `RB_CHECK`, `DRAWTRACK`,
   `FXJUMP=watch`; the 0069 hashes. The sync and mispredict modes stay: they are the regression tests for every later change.
4. **The old patches move to `cemu/patches/phase2-history/`** (text only), with the README's per-patch sections, so the history
   stays readable. The workflow applies only `cemu/patches/0*.patch`.

**How we prove the folded stack is the same.**
- Step 1: byte-identical source (above). Nothing to run.
- Step 2: a confirmation run on the C8 tape, the same sessions as run 64 (sync 4 every 4th frame with FXDRAWS, mispredict 4,
  mispredict 2) plus a reference without rollbacks:
  - the G checksum identical to P1 on every match frame (the first mismatch after the match only, as now);
  - the views of the frames drawn during a batch equal to the reference's (`vbytes.py`-style check: 41 of 41 in run 63);
  - the unmatched draws spread evenly over GPU frames 0 - 3 after a restore (none extra in the batch frame);
  - the counters in the same range as run 63: 0058's copies, 0059's ranges (no room 0), 0069's fresh copies (changed after the bind 0),
    0060's deferred releases, batch medians within 0.3 ms, the late presents within run 63's range;
  - the user sees no effect, sound or HUD problem and 60 fps.

**Risks.**
- A "diagnostic" with a side effect the play path depends on (a hook that also feeds a list, a static that a later patch reads). The
  per-family removals and the unit tests catch most; the confirmation run catches the rest.
- Settings names: the bats name settings explicitly; removed settings are ignored silently, so the startup log must say which
  removed setting was given (one line), or an old bat looks valid and isn't.
- Losing the per-patch history: kept in `phase2-history/` and the docs.
- Rebasing on a newer Cemu later is easier after the fold, but must be its own step with its own confirmation run, never in the same
  build as a fold step.

### Stage 0 as built: 0101 - 0119

Done as planned (`cemu/README.md`, "The folded stack (0101 - 0119)", has the details and the proof):
- **The squash** is 0101 - 0106: four hook patches by area (CPU and memory, coreinit and VPAD, sound, GPU), `Smash4Probe.cpp` / `.h`
  whole in 0105 (its areas are interleaved line by line), and 0070 unchanged as 0106. Two clean trees at `29f2f1f`, one with
  0001 - 0070 and one with 0101 - 0106: `git diff` empty and `cmp` of all 1,574 files equal.
- **Dead code out** is 0107 - 0119, one family each: 0050's present wait; 0066's `HEAP_CHECK=sample`; the ring shift and the kick
  images; `RB_STORE=full`; `RB_EFFECTS=dedupe` / `duplicate` and `RB_KILL`; the `RB_TD_*` switches; `DL_KEEP=on`;
  `RB_GPU_FLUSH=all`; the traced passes (with the recompiler's guard); `DRAWREC` (with 0047's `DRAWREFS`, which only ran from a
  draw record); `FXDUMP` / `FXWORDS`; 0061's detector (`FXJUMP=1` / `2`; `watch` stays); `GPUCHECK` / `GPUSEQ`. A removed setting
  given logs one startup line (`[rb] removed setting NAME=VALUE given: ignored (...)`).
- **Kept**: 0036's call measurements (no switch: they run in every session, and the allocator hook is the one 0038 / 0059's re-run
  sound drop uses), and the diagnostics listed in the plan.
- The old patches are in `cemu/patches/phase2-history/`; the workflow applies only `cemu/patches/0*.patch`.

## Run 65: P188 - P191, by hand (the folded stack confirmed)

On the build with 0101 - 0119 (`cemu/README.md`, "The folded stack (0101 - 0119)"). It shows that the folded stack plays as phase
2's did. The bats come in the Cemu build's artifact: get the newest green run on `claude/msc-c-moveset-code-rbda9p` (Actions);
`patches-applied.txt` must list `0101-smash4-hooks-cpu-memory.patch` to `0119-smash4-fold-gpu-check.patch` and nothing else, and
`bats-included.txt` the four `P188_` to `P191_` bats. Keep `tape_C8.bin` and `P1_smash4_checksums.log` in Cemu's log folder.

Each session: double-click it, set up the same match as in C8 (Smash, 1 minute timed, items off, **Kongo Jungle 64**, you as DK
vs a level 9 CPU Mario), don't touch the controller once it starts, let it play through the results back to the main menu, wait
about a minute, close Cemu. Run them in order (each one's window says which is next).

| Session | Mode | What it tests | Watch for |
|---|---|---|---|
| P188 | sync, 4 back every 4th frame, FXDRAWS 2290 - 2310 and 3560 - 3600 (P185's windows) | the folded stack's rollbacks; the view exact against P191 | any effect off for a frame; 60 fps |
| P189 | mispredict, `RB_DELAY=4`, `RB_GAP=0` | the realistic case | effects, sound, DK snapping, 60 fps |
| P190 | mispredict, `RB_DELAY=2`, `RB_GAP=0` | the shallow realistic case | the same |
| P191 | save only (no rollback), FXDRAWS as P188 | the reference for P188's draws | nothing should be off: it is the plain game |

Besides the mode, the bats set only the test's own settings (the seeds, the tape, the G checksum against P1, the dumps; P188 also
`RB_EFFECTS=rewind`, as P185) and, in P188 and P191, FXDRAWS: everything else is the folded stack's default. Send every `P188_` to
`P191_` file, zipped.

**What it decides** (passes when all hold; "How we prove the folded stack is the same", above):
- the G checksum identical to P1's on every match frame in all four (the first mismatch after the match only, as in run 64);
- P188's views of the frames drawn during a batch equal to P191's (the `vbytes.py`-style check: 41 of 41 in run 63);
- P188's draws that differ from P191's (`compare_fxdraws.py P188 P191`) spread evenly over GPU frames 0 - 3 after a restore, none
  extra in the frame drawn during a batch (run 64: 318 / 345 / 320 / 338);
- the counters in run 63 / 64's range: 0058's copies, 0059's ranges (no room 0), 0069's fresh copies (changed after the bind 0, no
  room 0), 0060's deferred releases; the batch medians within 0.3 ms of run 63 / 64's; the late presents (over 20 / 25 / 41.7 ms) within
  run 63 / 64's (P185 45 / 11 / 1, P186 44 / 9 / 0, P187 23 / 2 / 0);
- no `[rb] removed setting` line in any startup log (the bats name only settings that still exist);
- the user sees no effect, sound or HUD problem, and 60 fps.

A failure points at one removal (0107 - 0119, each its own patch) or, if P188 - P190 differ from run 64 where the removals can't
reach, at the squash (which is byte-identical, so that would be the build).

### Run 65's results: the folded stack confirmed

The user: "P188: No issues. P189: No issues. P190: No issues. P191: Nothing odd noticed, no issues."

- **Gameplay**: the G checksum matched P1's on every match frame in all four (first mismatch 3950, after the match, as in every run
  since P155). `RB 1 totals`: P188 896 rollbacks / 3,584 frames rerun, P189 421 / 1,684, P190 701 / 1,402 (the same counts as P186 /
  P187 in run 64), P191 none; g_mismatches 0, byte_diffs 0, skipped 0 in all four. Saves 0.34 - 0.37 ms, restores 1.8 - 2.0 ms,
  reruns 0.61 - 0.69 ms a frame.
- **No `[rb] removed setting` line** in any of the four logs.
- **0069's fresh copies** (to frame 4200): P188 81 / reused 81, P189 40 / 40, P190 60 / 60; no room 0, left on the ring 0.
- **Draws** (`compare_fxdraws.py P188 P191`): 896 of 13,823 differ from P191 (run 64's P185 against P181: 1,321), by GPU frames
  since a restore 185 / 205 / 183 / 323: the frame drawn during a batch (0) the lowest, so nothing extra there.
- **Late presents** (over 20 / 25 / 41.7 ms, to frame 4200): P188 43 / 11 / 0, P189 21 / 2 / 0, P190 18 / 2 / 0, P191 10 / 1 / 0;
  inside run 63 / 64's range.

**Stage 0 is complete.** Next: stage 1 (GekkoNet in the build, a stress session).

## Stage 1: GekkoNet in the build, a stress session

**GekkoNet** ([HeatXD/GekkoNet](https://github.com/HeatXD/GekkoNet), BSD-2-Clause; read at `5d7b05c`, 2026-12-02): a C API
(`gekkonet.h`) over a C++20 static library, with a UDP adapter (asio, Boost Software License 1.0) that can be replaced, and zpp_bits
(MIT). Sessions: `GekkoGameSession` (players), `GekkoStressSession` (a local session that rolls back on purpose to find desyncs),
`GekkoSpectateSession`, `GekkoReplaySession`. Per update it returns game events in order: `GekkoSaveEvent` (frame, a state buffer, a
checksum to fill), `GekkoLoadEvent` (frame, the state saved for it), `GekkoAdvanceEvent` (frame, every player's input,
`rolling_back`). Session events: syncing, connected, disconnected, started, `GekkoDesyncDetected` (frame, local and remote checksum).
Config: players, `max_input_prediction_window`, `input_size`, `state_size`, `limited_saving`, `desync_detection`, `check_distance`.
`gekko_frames_ahead` gives the frame advantage, `gekko_set_local_delay` the input delay, `gekko_network_stats` ping and jitter,
`gekko_rollback_stats` rollbacks and stalls, `gekko_start_recording` a replay of the confirmed inputs (with checksums).

**In the build.** The workflow clones GekkoNet at a pinned commit into `dependencies/GekkoNet` and adds `GekkoLib` with
`add_subdirectory` (static, `GEKKONET_STATIC`); one new Cemu file `src/Cafe/Smash4/Smash4Net.cpp` holds the session, and
`Smash4Probe.cpp` gets a small interface (below). GekkoNet's, asio's and zpp_bits' licence texts go into the artifact
(`THIRD_PARTY_NOTICES.txt`): BSD-2 requires the notice in binary distributions.

**How GekkoNet's events map onto what phase 2 built.**

| GekkoNet | Ours |
|---|---|
| a session frame `f` | battle frame `F0 + f`, `F0` the first simulation frame (phase 1's barrier) |
| `GekkoSaveEvent` for `f` | the save we make anyway at the frame boundary (the step return): we write an 8-byte token (the battle frame and the save's generation) as the state (`state_size` 8, not portable) and fold the frame's G checksum (64 bits, xor of the halves) into `checksum` |
| `GekkoLoadEvent` for `f` | a correction from frame `F0 + f`: the restore the mispredict mode does at the end of a window (the save of the frame before, found by the token) |
| `GekkoAdvanceEvent` with `rolling_back` | a re-run frame of that correction: its inputs go into the frame's `truth` record, which the re-run's pad reads feed (`Rb_PadRerun`) |
| `GekkoAdvanceEvent`, not rolling back | the next live frame: its inputs go into the frame's `used` record, which the live pad reads feed |
| no `GekkoAdvanceEvent` (a stall) | the frame boundary waits: poll the network 1 ms at a time, the screen keeps the last frame; after 5 s (GekkoNet's timeout) the session ends |
| `max_input_prediction_window` | 4 (phase 2's depth cap) |
| `GekkoDesyncDetected` | the desync report (below) |

The order inside one frame boundary (the step return of battle frame K, where the mispredict mode starts its batches today):
1. the local input for frame K + 1 + delay goes to `gekko_add_local_input` (stage 1 takes it from what step K's own pad read got,
   which costs one frame of latency; stage 3 reads Cemu's controller state at the boundary to win it back);
2. `gekko_update_session` returns the events; they are taken in order: Save events answered at once (the save exists); a Load and
   the rolling Advances after it are collected, then run as one batch (restore, re-run with their inputs, the batch's end), which is
   exactly the mispredict mode's correction with the inputs from GekkoNet instead of the tape's `truth`;
3. the last Advance (not rolling back) sets frame K + 1's inputs; step K + 1 runs.

The save we keep must reach every frame GekkoNet may load: 0063's `reach` keeps the re-run saves later rollbacks can land on; in a
session that's every frame inside the prediction window, so the reach becomes "the last 4 + delay frames".

**Things phase 2 skips that netplay can't**:
- The first attribution samples three frames (230 - 232) and rollbacks are skipped meanwhile. In a session: run it in the countdown
  (`RB_ATTRIB_AT=120`, P172 showed it costs one short stutter there) and set the prediction window to 0 while it samples
  (`gekko_set_input_prediction_window`: GekkoNet then waits for inputs instead of predicting; in the countdown nobody moves, so it
  costs nothing).
- A parked frame (0055: a load mid-frame, e.g. a Final Smash's model) can't be rolled back to. When one is parked, the window goes to
  0 until that frame is confirmed: a stall of a few frames at worst, instead of a desync.
- The match's end: rollbacks stop (`s_matchOver`); the session runs until both sides confirmed the last match frame, then closes;
  the results screens are local.

**The stage 1 test**: `CEMU_SMASH4_NET=stress`, one Cemu, the C8 tape as the local input of player 1 (player 2 the level 9 CPU, as
in C8: only one input is sent), `GekkoStressSession` with `check_distance` 4 and desync detection on. GekkoNet then loads and re-runs
on purpose; every frame's G checksum must equal P1's (the existing `CHECKSUM_REF` check), and GekkoNet must report no desync. This
proves the event mapping with the truth we already have, without a network.

### Stage 1 as built: 0120 - 0121

`cemu/README.md`, "GekkoNet (0120 - 0121)", has the settings, the build and the tests. In short:
- **The pin**: GekkoNet `5d7b05cd8cc067e890b34d3c7757c707145fd408` (upstream HEAD on 2026-12-02, "CI: build every variant in one
  job per platform"; asio 1.38.1 and zpp_bits vendored in it). The workflow clones that commit into `dependencies/GekkoNet` and
  checks it against `Smash4Net.h`'s `GEKKONET_COMMIT`; CMake adds `GekkoLib` with `add_subdirectory` (static, `GEKKONET_STATIC`,
  the static CRT as Cemu's) and links it into `CemuCafe`. `THIRD_PARTY_NOTICES.txt` (GekkoNet's BSD-2 licence, asio's notice and
  BSL-1.0 text from tag `asio-1-38-1`, zpp_bits' MIT licence, each verbatim) goes into the artifact; the workflow checks that the
  pinned sources' licence texts are in it.
- **0120** (`Smash4Net.h` / `.cpp`, the standard library and `gekkonet.h` only): the session and the mapping. `MakePlan` turns one
  update's events into the probe's terms and checks the order the mapping relies on (a Load first, the rolling Advances contiguous
  after it and ending at the boundary's frame, one live Advance for frame K + 1, every Save for a frame that has run or runs in this
  update); anything else ends the session with the reason. Nothing calls it until 0121.
- **0121** (`Smash4Probe.cpp`): the mode `net` (`CEMU_SMASH4_NET=stress`; `CEMU_SMASH4_RB` is then ignored, with a line). At each
  live step return: the save's checksum (G folded to 32 bits) and generation, GekkoNet's Save events answered, the local input for
  frame K + 1 given, the update's Load and rolling Advances run as one batch through `RbBegin` (the mispredict correction, the
  inputs GekkoNet holds fed to the re-runs' pad reads), the live Advance's input fed to frame K + 1's pad reads.
- **The mapping's frames**: session frame `f` is battle frame `F0 + f`, `F0` the frame after the first step return of the session;
  GekkoNet's "state of frame `f`" is the probe's save point `F0 + f + 1` (made at frame `F0 + f`'s step return; `f` = -1, a game
  session's first save, is save point `F0`). A Load of `f` restores save point `F0 + f + 1` and re-runs to the boundary's frame. The
  token is the save point and the save's generation (every save of a point counts it up), so a Load of a state a later correction
  replaced is refused (`tokens_refused`).
- **The input** (8 bytes, player 1): the frame's number and a hash of the tape's pad reads for it. Stage 1 has one source of truth
  (the tape), so the bytes name the tape's frame and are checked against it (`inputs_not_tape`); stage 2 sends the pad state itself.
- **Window 0** (stage 2's prediction window; corrections declined in stage 1): before `RB_FROM`, while the attribution samples, after
  the match's end, and for the reach's frames after a save made with a render thread busy (a "parked" frame can't be gone back to).
  A declined correction is answered with the held saves (the frames stay as they ran: their checksums are the first run's, so GekkoNet
  compares like with like). In net mode the first attribution moves to frame 120 (`RB_ATTRIB_AT=120` unless given) and corrections
  start at 123 (`RB_FROM`, unless given), in the countdown. **0122 changed this** (run 66 crashed there, "Run 66 crash" below):
  corrections start at `RB_FROM`'s own default, 240, as in phase 2.
- **The reach** is `max(check distance, window)`; the save ring is that plus 3.
- **The end**: the match's end (`s_matchOver`) ends the session (`NET ... end` line); so does a desync, a stall over 5 s, a refused
  mapping, or the tape stopping.
- **A desync** (`GekkoDesyncDetected`): a `[net] GekkoNet: DESYNC` line, `# GekkoNet desync` in the checksum log with the frame's V
  lines from the latest run and VF lines from the first, the usual dump (`smash4_dump_...`), and the session ends.

What differs from the plan above:
- **`gekko_rollback_stats` stays 0 in a stress session**: GekkoNet fills it only in a game session (the stress session's class
  doesn't override it). The `[net]` lines carry our own counts instead (loads, frames re-run, batches, declined); the stats line
  says so.
- **`gekko_set_input_prediction_window` does nothing in a stress session** (it doesn't predict). The window is still set (0 where a
  correction would be declined, and counted) for stage 2, and in stage 1 the corrections inside it are declined instead.
- **Rollbacks from frame 123**, in the countdown: phase 2 never rolled back there (its corrections started at 240). Run 66 crashed
  there; 0122 moved them back to 240 ("Run 66 crash").
- **A stress session at check distance 4 loads and re-runs 3 frames on every frame** (each update loads `C - 4`, re-runs `C - 3` to
  `C - 1` and advances `C`): about three times P188's re-run frames and four times its restores. 60 fps isn't sure (phase 2's 4-frame
  batches took about 7.5 ms). P193 (check distance 2: one frame re-run a frame) is the lighter check. A deeper check distance isn't
  worth a session (phase 2's 7-back batches took about 15 ms); a window of 4 is the default and does nothing here.

Checked here (Linux, g++ 13; no Windows build, no game):
- `cemu/tests/net_mapping_test.cpp` (`run_net_mapping_test.sh`, GekkoLib built from the pinned source): a real
  `GekkoStressSession` against a fake game (a counter and its checksum) at check distances 4, 2 and 8: the loads (one an update from
  the fifth, at 4), the rolling frames (3 a load at 4), every Save answered, the final state the straight run's; a corrupted re-run
  found as GekkoNet's desync at its frame and the session ended; declined corrections without a desync; a real `GekkoGameSession`'s
  first save (`f` = -1) answered with save point `F0` and generation 1; scripted stalls, a timeout, a correction without the live
  input, a refused token, a mapping error.
- `cemu/tests/rollback_store_test.cpp` (`TestNet0120`, `TestNetSettings`): the probe itself with a real stress session over its
  saves, restores and re-runs: 55 loads as 55 batches re-running 165 frames, 118 pad reads fed, the state byte for byte the run
  without the session; a desync found at its frame with its report and dump; a refused token; corrections declined while the window
  is 0 (before `RB_FROM`, during the attribution). The settings: the defaults, stress's 120 / 123, overrides, an unknown kind off.
- Both pass, also with AddressSanitizer and UBSan, against 0101 - 0121 applied to a clean `29f2f1f` (git tree `a3e49f9`).
- **With `CEMU_SMASH4_NET` unset nothing changes**: the startup log built from 0119 and from 0121, for run 65's four sessions' settings,
  the bare and empty environments and the removed settings, is the same byte for byte; only `NET=stress` adds the `[net]` line.

## Run 66: P192 - P193, by hand (GekkoNet's stress session)

On the build with 0101 - 0121 (`cemu/README.md`, "GekkoNet (0120 - 0121)"). It shows that GekkoNet's events drive the rollbacks
without changing the game. The bats come in the Cemu build's artifact: get the newest green run on
`claude/msc-c-moveset-code-rbda9p` (Actions); `patches-applied.txt` must list `0101-smash4-hooks-cpu-memory.patch` to
`0121-smash4-net-stress.patch`, `bats-included.txt` the `P192_` and `P193_` bats, and `THIRD_PARTY_NOTICES.txt` must be there. Keep
`tape_C8.bin` and `P1_smash4_checksums.log` in Cemu's log folder.

Each session: double-click it, set up the same match as in C8 (Smash, 1 minute timed, items off, **Kongo Jungle 64**, you as DK
vs a level 9 CPU Mario), don't touch the controller once it starts, let it play through the results back to the main menu, wait
about a minute, close Cemu. Run P192, then P193.

| Session | Mode | What it tests | Watch for |
|---|---|---|---|
| P192 | `NET=stress`, `NET_CHECK=4` (4 back, 3 frames re-run on every frame), FXDRAWS as P188 (run 65's windows) | the event mapping at the planned depth; the draws against P191 | 60 fps above all; effects, sound, DK snapping; the countdown |
| P193 | `NET=stress`, `NET_CHECK=2` (1 frame re-run on every frame) | the same, lighter | the same |

Besides the mode, the bats set only the test's own settings (the seeds, the tape, the G checksum against P1, the dumps,
`RB_ATTRIB_AT=120`, `RB_EFFECTS=rewind`) and, in P192, FXDRAWS. Send every `P192_` and `P193_` file, zipped.

**What it decides** (passes when all hold):
- the G checksum identical to P1's on every match frame in both (the first mismatch after the match only, as in run 65);
- no `[net] GekkoNet: DESYNC` line, no `# GekkoNet desync` in the checksum log, no `[gekko] error` line;
- GekkoNet loaded and we re-ran: the `NET ... end` line in the checksum log (and the last `[net] end of` line in the probe log) with
  `why the match ended`; `loads` one a frame from the session's first few frames to the match's end (about 3,800), `declined` only the
  loads before frame 123 and the attribution's (about 125; a few more near a save made with a render thread busy), `batches` the rest
  (about 3,700); `rolling_frames` about 3 a load in P192 and 1 in P193; `tokens_refused 0`, `inputs_not_tape 0`,
  `pads_differing 0`; no session ended early (no `NET ... ended` line). `gekko_rollback_stats` shows 0 in a stress session by
  design (above): our counts stand in for it;
- no `[rb] removed setting` line in either startup log;
- the user sees no effect, sound or HUD problem, and 60 fps; the late presents (`LP`, over 20 / 25 / 41.7 ms) near run 65's
  (P188 43 / 11 / 0).

For the record, not pass / fail: P192's draws against P191's (`compare_fxdraws.py P192 P191`), the batch and checksum times in the
`[net]` lines.

If P192 misses 60 fps but P193 holds it and both keep the G checksum, the mapping is proven and the cost of a batch every frame is
the open item (a game session only corrects on a wrong guess, as P189 / P190 do). A G mismatch or a desync points at the mapping
(0121) first: the desync's V / VF lines and dump say which values differ between the runs.

## Run 66 crash: the file resource heap (0122)

**What happened.** The user: "Both tests crashed after GO!". P192 and P193 both crashed at session 1 frame 227, on the logic thread
outside the step (the draw side), in the same guest function (entered at `0x032D2B18`):
- P192 read guest `0x00000010` at `lwz r4, 0x10(r31)` (`0x032D2278`, r31 = 0) after the batch back to save point 225;
- P193 wrote guest `0x01FFFFE8` from `0x032D23DC`'s callee while re-running frame 228 after a restore to 228.

Before that, every frame from 123 on had been corrected: 4 (P192) or 2 (P193) frames back on every frame, through the countdown and
GO!. Phase 2's corrections never started before 240 (`RB_FROM`'s default: "the match clock starts at about 220").

**The cause.** The code at `0x032D2xxx` is the game's own heap allocator. In both crashes its object is r30 = `0x10577064`: the
**file resource heap**. The boot code makes it at `0x033FA2A0` (`0x032D2DAC(0x10577064, start, size 0x1CC00000 from 0x02010AF8, ...)`;
`docs/native-notes.md`'s "file resource heap"). The function at `0x032D2B18` is a free: it merges the block with its neighbours,
updates the used bytes at `+0xB8` and unlinks blocks (`lwz r0, 0(r31)` / `stw r0, 0(r4)` ...). The heap is split across the
snapshot's edge:
- its control block, 0xC0 bytes at `0x10577064` (eight fill words `0xDEADBEA1` at `+0x04` - `+0x20`, the list pointers at `+0x9C` -
  `+0xA8`, the size at `+0xB4`, the used bytes at `+0xB8`), is in `.data`, inside the snapshot (region `data`);
- its blocks, their headers and its bin table (`+0x34`, the first 0x838 bytes of its memory) are in its own memory, past the
  snapshot's regions ("the resource heap", left out; the crashing blocks were at `0x226420E8` / `0x1EC880E8`, the snapshot's
  regions end at `0x1AA00000` below the effect heap).

So a restore back past one of the heap's allocations or frees puts the control block back and leaves the blocks as they are. The
next allocation or free then walks a list that doesn't match: a null `next` in P192, a block header with a garbage size in P193.
Around GO! the game allocates or frees in this heap. Phase 2 never went back past those frames, so this never showed. It isn't
GekkoNet's mapping, and nothing ran ahead of its frame: "the last restore: frame 228" is the K line's frame (the step return the
batch started at), and the crash's "frame 227" is the frame the draw side was on, as the G lines number them (`G 1 226` comes after
`K 1 227`).

**The fix (0122).**
- Every save keeps a hash of the heap's control block. A rollback whose save points, from its target to now, don't all match the
  block now is skipped; in net mode the correction is declined, and its held saves answer GekkoNet. This holds in every mode, so a
  mid-match load (a Final Smash's files, phase 5) can't do this either.
- In net mode the window is 0 for the reach's frames after such a change (stage 2's game sessions then wait instead of predicting
  past it).
- The guard is armed only when the block's fill words are there; otherwise one session line says it isn't.
- It logs the first skips as `[rb] rollback at frame N skipped: the file resource heap ... since save point P ... (0122)`, and at the
  session's end `[rb] 0122: N rollbacks skipped (corrections declined) ..., the first at frame F`.
- Net mode's corrections start at `RB_FROM`'s own default again, 240 as in phase 2 (0121 had made it the attribution's end, 123).
  The plan only moved the attribution into the countdown, and that stays (120 - 122). Before 240 the window is 0: in a game session
  GekkoNet waits for the inputs there instead of predicting, and in the countdown nobody moves.

Checked here:
- `rollback_store_test.cpp`'s `TestResHeap0122`: a real stress session with the heap's used bytes changed in frame 20's step. The
  loads at frames 20 - 22 are declined (3, the first at frame 20), the window is 0 to frame 25, there is no desync, and the state is
  byte for byte the run without the session. Without the fill words the guard is off and every correction is made.
- `TestNetSettings`: stress's defaults are 120 / 240 and `RB_FROM=123` is taken.
- All the tests pass, also with AddressSanitizer and UBSan, and `Smash4Probe.cpp` has no warning with `-Wall -Wextra`.
- 0101 - 0122 apply at `29f2f1f` and give the tree they were made in (git tree `7350076`).
- With `CEMU_SMASH4_NET` unset, the startup log is byte for byte 0119's for run 65's four sessions' settings, the bare and empty
  environments and the removed settings.

What this can't show here: whether the heap really changes in the frames around GO! (the logs carry no trace of it; the crash is in
its code, with its object, after the first restores across those frames). P196 shows it: with corrections from 123 again, 0122's
skips must appear around frames 220 - 228, and the game must not crash.

## Run 67: P194 - P196, by hand (run 66 again, on 0122)

On the build with 0101 - 0122 (`cemu/README.md`, "GekkoNet (0120 - 0121)" and its "0122" part). The newest green run on
`claude/msc-c-moveset-code-rbda9p` (Actions):
- `patches-applied.txt` lists `0101-smash4-hooks-cpu-memory.patch` to `0122-smash4-resource-heap-guard.patch`;
- `bats-included.txt` lists the `P194_` to `P196_` bats;
- `THIRD_PARTY_NOTICES.txt` is there.

Keep `tape_C8.bin` and `P1_smash4_checksums.log` in Cemu's log folder. Each session: the same match as in C8 (Smash, 1 minute
timed, items off, **Kongo Jungle 64**, DK vs a level 9 CPU Mario); don't touch the controller once it starts; let it play through
the results back to the main menu, wait about a minute, close Cemu. Run P194, P195, then P196.

| Session | Mode | What it tests | Watch for |
|---|---|---|---|
| P194 | `NET=stress`, `NET_CHECK=4`, corrections from 240, FXDRAWS as P188 | run 66's P192 on 0122: the event mapping at the planned depth | 60 fps above all; effects, sound, DK snapping |
| P195 | `NET=stress`, `NET_CHECK=2`, corrections from 240 | run 66's P193 on 0122, lighter | the same |
| P196 | `NET=stress`, `NET_CHECK=4`, `RB_FROM=123` (corrections in the countdown, as run 66) | 0122's guard where run 66 crashed | that it gets past GO!; the same |

The bats set only the test's own settings: the seeds, the tape, the G checksum against P1, the dumps, `RB_ATTRIB_AT=120`,
`RB_EFFECTS=rewind`, P194's FXDRAWS and P196's `RB_FROM`. Send every `P194_` to `P196_` file, zipped.

**What it decides** (passes when all hold):
- no crash in any of the three;
- the G checksum identical to P1's on every match frame in all three (the first mismatch after the match only);
- no `[net] GekkoNet: DESYNC` line, no `# GekkoNet desync` in the checksum logs, no `[gekko] error` line;
- each checksum log's `NET ... end` line says `why the match ended`; there is no `NET ... ended` line; `tokens_refused 0`,
  `inputs_not_tape 0`, `pads_differing 0`;
- P194 / P195: `loads` about 3,800, `declined` about 240 (the loads before frame 240; a few more near a save made with a render
  thread busy), `batches` the rest (about 3,580); `rolling_frames` about 3 a load in P194 and 1 in P195. No 0122 line is expected:
  one would mean the heap changes during the match too (not a failure, but it's reported);
- P196: 0122's skips around GO! (`[rb] rollback at frame N skipped: the file resource heap ...`, N about 220 - 230, and the
  end-of-session `[rb] 0122: ...` count). The diagnosis stands only if they're there and P196 doesn't crash;
- no `[rb] removed setting` line in any startup log;
- the user sees no effect, sound or HUD problem, and 60 fps (P194 / P196 re-run 3 frames on every frame: "Stage 1 as built").

If P196 still crashes at GO! with no 0122 line, the diagnosis is wrong: send its logs and dump. P194 / P195 then decide the event
mapping on their own, since they no longer correct before 240.

## Run 67 crash: NU's command buffer halves (0123)

**What happened.** The user ran P194 only: "P194 crashed very late into the match. It reintroduced the garbled hud and laggy/choppy
look for DK. Outside of that there were no effect or sound issues." The log (`P194_smash4_probe.log`) and the minidump
(`smash4_crash_s1_f3581.dmp`):
- an access violation reading guest `0x0000000C` on the `NU::CommandManager` thread (r1 `0x115D6DB0`) at session 1 frame 3581,
  0.2 ms after the restore at the step return of frame 3585, while the logic thread ran the first re-run draw side (frame 3581;
  frames 3582 - 3584 to re-run);
- no desync, no 0122 line, no G mismatch in the 600-frame lines (the last at 3000); every update had been a batch since 240 (2,994 loads by frame
  3000, 236 declined before 240), 3 frames re-run each;
- the clip (83 frames, 0:45.46 - 0:44.11 on the timer): in consecutive frames DK holds a pose for two frames and then jumps (the clip's
  frames 54 - 55 and 57 - 59) while Mario, the stage's moving platform and the timer move every frame. The clip is too short to show the HUD
  problem (the dark bar at the top is the moving platform; the damage digits flash as they do on a hit).

**The crash.** The guest pc in the report (`0x0372C67C`) is where the recompiled function was entered; the fault is at `0x03731408`
in the function at `0x037313BC`, the execute method (vt `+0xC`) of NU's group node (vtable `0x1020ACA0`, made by `0x03731460` from
`0x03718514`: 0xC bytes, `+0` next, `+4` vtable, `+8` its first child). It calls the render context's vt `+0x124` (`r30 =
0x36621E40`, the thunk `0x036F45EC`: `[obj + 0x1CC] = 0`), then for each child `lwz r10, 4(child)` / `lwz r11, 0xC(r10)` /
`bctrl`. Its first child was `0x3A040EC0` (r31), whose vtable word was 0. The command manager (object `0x39E40840`: its thread
`0x036ED4B4` takes it as its argument and waits on its condition at `+0x120`, `0x39E40960`; every one of P194's restores found it
waiting there) gives the command nodes out of a 4 MiB buffer in two halves (`0x39E40D80` / `0x3A040D80`, 0x200000 each: `+0x30` /
`+0x34`; the half in use at `+0x38`, its write pointer at `+0x3C`, its end at `+0x40`). The draw side builds its lists into one half
(`+0x44` / `+0x50` / `+0x5C` / `+0x68`), hands them over (`0x036ED08C`: the lists the command manager runs are `+0x48` / `+0x54` /
`+0x60` / `+0x6C`) and kicks it; the command manager runs them (`0x036ED3AC`) while the next draw side builds the other half. The
dump: the command manager was running half 0's lists (`+0x48 = 0x39E40DA0`), the logic thread building half 1 (`+0x38 = 1`, `+0x3C
= 0x3A040EC0`, 0x140 bytes in). The child the command manager followed was half 1's write pointer itself: memory the re-run draw side
had just started to reuse.

**Why.** The command manager's object and its buffer are in the rendering area (`0x36600000 - 0x42220000`), outside the snapshot
(0018 / 0020): a restore leaves the half in use as it is. The game's state (in the snapshot) goes back to the save point, taken d
draw passes earlier: the frames re-run, each one's draw side from p0 - 1 to K - 1. With d even the half in use after the restore is
the save point's; with d odd it is the other one, and whatever the restored state holds of the command buffer (nodes or lists built
before the save point, chains not yet handed over) points into the half the re-run pass rebuilds, or into the one the command
manager is running. Most of the time those nodes are still there, from another frame: wrong draws (the garbled HUD, DK's pose from
another frame: choppy). Rarely the command manager reaches one just as the re-run pass has reset that memory: the crash. That is a
race at every odd batch, about once in 3,300 here, not a leak: nothing grew in P194 (0057's copies ring, too big 0; 0069's fresh
copies, no room 0; 0058's copies the same size at every restore; the command buffer's write pointer 0x140 bytes into its half).

Against the earlier runs: P188 (sync, 4 frames, a rollback every 4th frame) and every 2- or 4-frame session (P113, P122, P125, P129)
ran with d even and had no garbled HUD; phase 2's P131, 7 frames back (d odd), had "DK jittery, the HUD garbled" (run 53), never
explained until now. P194 is the first session with d odd at every update (3 frames). The display-list fixes (0055 / 0057) assume
nothing about how often a rollback comes; 0055's redirect, used for batches under 4 frames, ran at every update in P194 (3,861
lists built in the scratch buffer in the 600 frames to 3000) and never in P188 (in place), and with 0123 the batches are 4 frames, built in place, as
P188's.

**The fix (0123).**
- The half in use is read at every save (the command manager is parked then) and before each restore. The object is found from the
  command manager's thread, waiting on its condition (`+0x120`), and checked before use (the halves' sizes and bases, the half 0 or
  1, the write pointer inside it).
- A batch whose restore would leave the other half from its save point's goes back one frame further. That frame re-runs with the
  input it ran with, so the save point asked for comes out the same; in net mode it keeps its GekkoNet token when its checksum does.
  Where the half can't be read, the frame count decides (odd: one more).
- One frame can't be added where the ring holds no earlier save point, or it was taken with a render thread busy, or across a heap,
  file or loading change the batch's own checks wouldn't see: the batch then runs as asked (counted; the first 8 logged).
- The ring holds one more frame, and the merged saves' reach is one more. `CEMU_SMASH4_RB_EVEN`: `on` (default), `count` (read and
  compared, no frame added), `off`.
- Log: `[rb] 0123: NU::CommandManager's object at 0x...` once; a startup line; every 600 frames `[rb] every 600 frames: ... 0123:
  NU's command buffer (...): at the batches asked for, the half in use the save point's A, the other B, not known C (the frame
  count's parity agreeing D, not E); one frame added F (the extra frame's save the same as before G, not H), left as asked I; after
  the restores the half the save point's J, the other L`.

Checked here:
- `rollback_store_test.cpp`'s `TestEven0123`, the per-frame soak: a real GekkoNet stress session as long as a match (3,700 frames, a
  correction at every update: 3,695 batches) with the command manager modelled outside the snapshot (a draw pass after every step
  return, as the game's main loop runs it, the halves used in turn, the game's state holding the node its last draw built). With
  0123, by the halves read or by the frame count: every batch 4 frames, no draw pass finds a stale node, every added frame remakes
  its save point with the same checksum, no token refused, no desync, the state byte for byte the run without the session's. With
  `count` or `off`: 3 frames a batch, a stale node at every batch's first draw pass, the state parts from the run without it. At
  check distance 2 (P198's): 2 frames a batch, no stale node. Then the pick's rules one by one, the object found from a fake waiting
  thread and refused when malformed, and the setting.
- `TestNet0120`: 55 batches of 4 frames (220 re-run), the same state.
- All the tests pass, also with AddressSanitizer and UBSan; `Smash4Probe.cpp` has no warning with `-Wall -Wextra`.
- 0101 - 0123 apply at `29f2f1f` and give the tree they were made in (git tree `8e42f8f`).
- With `CEMU_SMASH4_NET` unset, the startup log for run 65's four sessions' settings, the bare and empty environments and the removed
  settings is 0122's plus the one `0123:` line.

What this can't show here: the holder of the stale pointer in the game's state (the minidump has the command manager's object, not
the game's), and the real cost of the fourth frame (a re-run pass took 1.6 ms in P194: updates should go from 9.2 ms to about 11 ms
on average). Run 68 shows both: the 0123 line must say the half after every restore was the save point's (`the other 0`), and the
HUD and DK must look right.

**P195 / P196 on run 67's build.** Not worth running: P195 (2 frames back) re-runs 1 frame at every update and P196 3 frames, both
odd, so both would show the same garbled draws and could crash the same way. P198 and P199 are the same sessions on 0123.

## Run 68: P197 - P199, by hand (run 67 again, on 0123)

On the build with 0101 - 0123 (`cemu/README.md`, its "0123" part). The newest green run on `claude/msc-c-moveset-code-rbda9p`
(Actions): `patches-applied.txt` lists `0101-smash4-hooks-cpu-memory.patch` to `0123-smash4-even-rerun-passes.patch`,
`bats-included.txt` the `P197_` to `P199_` bats, and `THIRD_PARTY_NOTICES.txt` is there.

As run 67: `tape_C8.bin` and `P1_smash4_checksums.log` in Cemu's log folder; the same match as in C8 (Smash, 1 minute timed, items
off, **Kongo Jungle 64**, DK vs a level 9 CPU Mario); don't touch the controller; let it play through the results back to the main
menu, wait about a minute, close Cemu. Run P197, P198, then P199.

| Session | Mode | What it tests | Watch for |
|---|---|---|---|
| P197 | `NET=stress`, `NET_CHECK=4`, corrections from 240, FXDRAWS as P188 | P194 on 0123: 4 frames re-run at every update | the HUD, DK choppy, a crash late in the match, 60 fps; effects, sound |
| P198 | `NET=stress`, `NET_CHECK=2`, corrections from 240 | run 67's P195: 2 frames re-run at every update | the same |
| P199 | `NET=stress`, `NET_CHECK=4`, `RB_FROM=123` | run 67's P196: 0122's guard in the countdown | that it gets past GO!; the same |

Send every `P197_` to `P199_` file, zipped (a clip of anything odd helps).

**What it decides** (passes when all hold):
- no crash in any of the three, the whole match;
- the HUD right and DK smooth (the user's eye), no effect or sound problem;
- the G checksum identical to P1's on every match frame; no `[net] GekkoNet: DESYNC`, no `# GekkoNet desync`, no `[gekko] error`;
  `tokens_refused 0`, `inputs_not_tape 0`, `pads_differing 0`; the `NET ... end` line says the match ended;
- the `0123` lines: the command manager's object found once; at the batches asked for nearly all "the other" in P197 / P199 (3
  frames asked) and P198 (1 frame asked), the frame count's parity agreeing with all of them; one frame added to each of those;
  `not 0` for the added frame's checksum; after the restores `the other 0`; batches left as asked 0 or a handful (each logged);
- `rolling_frames` as before (3 a load in P197 / P199, 1 in P198: GekkoNet's count; the probe re-runs one more), updates' average
  under 16.7 ms;
- P199: 0122's skips around GO!, as run 67's P196 was to show.

If the HUD or DK still look wrong with `after the restores ... the other 0`, the command buffer's halves aren't the whole story: send
the logs and a clip.

### Run 68's results: P197 and P198 (P199 still to run)

The user: "P197 and P198 had no issues" (the HUD right, DK smooth, no effect or sound problem, no crash). The logs agree:
- **No crash**: no `CRASH REPORT` in either; both sessions ended with the match (`[net] end of frame 8091: the session ended (the
  match ended)`).
- **GekkoNet**: P197 3,579 batches, P198 3,581, 236 declined before 240 in each; `tokens refused 0`, `desyncs 0`, inputs differing
  0, missing 0, not the tape's 0.
- **Gameplay**: `RB 1 totals ... g_mismatches 0 byte_diffs 0 skipped 0` in both; the first G mismatch with P1 is at 3950, after the
  match (it ended at 3820; the post-match scene, as in every run since phase 2), not a rollback problem.
- **0123**: the command manager's object found (`0x39e40840`); at every batch asked for the half was "the other" (358 + 5 x 600 +
  221 = 3,579 in P197, all with the frame count's parity agreeing), one frame added to each, the added frame's save the same every
  time, left as asked 0, after the restores the save point's half every time and `the other 0`.
- **Speed**: updates 8.3 ms average (20.1 max) in P197 at 4 frames a batch, 10.6 ms (22.6 max) in P198; both under 16.7 ms.
- No 0122 skip in either (corrections from 240, as expected).

So the garbled HUD, DK's choppy look and run 67's crash were the command buffer's halves (0123), and a correction at every frame
holds for a whole match. P199 (0122's guard through GO!) is still to run.

### Run 68's results: P199

The user: "P199 had the garbled hud and laggy DK movement". The logs (`P199_smash4_probe.log`, `P199_smash4_checksums.log`,
`P199_log.txt`, the dump `P199_smash4_dump_s1_f3950.bin`):
- **No crash**: the match ended and the session with it (`[net] end of frame 8091: the session ended (the match ended)`).
- **0122 did its job**: 8 rollbacks skipped for the file resource heap at frames 220 - 231 (`[rb] 0122: 8 rollbacks skipped ...,
  the first at frame 220`), as P196 was to show.
- **GekkoNet**: 3,687 batches, declined 119 (window 0) + 9 (refused: the 8 skips and frame 125's), `tokens refused 0`, `desyncs 0`,
  inputs differing 0, missing 0, not the tape's 0; `RB 1 totals ... g_mismatches 0 byte_diffs 0 skipped 9`. Updates 9.0 ms average
  (20.2 max).
- **0123 never added a frame.** Every 600-frame line: at the batches asked for the half in use the other one (the frame count's
  parity agreeing), `one frame added 0`, left as asked (the first at frame 125), and after the restores `the half the save point's 0,
  the other N`: all 3,687 restores on the other half, the state P194 was in (garbled HUD, DK choppy), for the whole match.
- **The sequence** (probe log lines 357 - 392): frame 125's batch (to save point 123) and frame 126's (to 124) were left as asked
  because "the earlier save point was taken with a render thread busy" (save point 123, made right after the attribution at 120 -
  122); frame 125's rollback was then skipped (save point 123 busy) and frame 126's ran with 3 frames, on the other half. From frame
  127 on every batch says "the earlier save point's half isn't the one in use either".
- The dump is the gameplay dump of the first G mismatch with P1 (3950, after the match, as in every run): it holds the gameplay
  objects, not the rendering area, so it says nothing about the command buffer.

## Run 68's P199: the seam (0124)

**The cause.** A save point's half (0123's `cmHalf`) is read from the command manager's object when the save is made, live or in a
re-run (`RbSave`): it is the half in use at that moment, a real reading, not a count. The command manager switches halves at every
draw pass, live or re-run, so a restore is on the save point's half when the passes made since that save point was taken are even.
In a match with no slip, consecutive save points alternate and one of the save point asked for and the one before it always has
the half in use: 0123's pick. Frame 126's batch (back to 124, 3 passes) couldn't take 123 and ran odd. The save points its re-run made
(125 - 127) then hold the half as it was after that restore, and the ones it didn't (124 and earlier) the half from before: 124 and 125
on the same half, a seam. At frame 127's batch (back to 125) both 125 (3 passes since its re-run save) and 124 (7 since its live save:
4 live, 3 re-run) are on the other half, so 0123 left it as asked; its re-run remade 126 - 128, and the seam moved to 125 / 126, the
same place relative to the next batch. Every batch from there was left as asked, for the whole match.

The logs show it: the watch list's fifth word (`0x39E400A4`, in the rendering area, not restored) grows by one at every draw pass
(`d124: 1831`, `d125: 1832`, ...). Frame 126's batch restored at 1830 and made save point 125 at 1831; frame 127's batch restored at
1834 (3 after 125's 1831: odd) and save point 124 was made live at 1827 (1830 less the 3 live passes since; 7: odd); frame 128's batch restored at 1838 against 126's 1835
and 125's 1831 (3 and 7). The model shows it too: P199's start built against 0123 (`TestEven0124`'s scenario on the 0123 tree) leaves
every batch as asked, every restore on the other half and a stale node at nearly every batch; P197 and P198 never had a batch left
odd, so they never had a seam.

Not the cause: the halves recorded at the saves (they're right); the comparison (the half the live run would have at the batch's end
is the same information: a count of the passes since the save point, which the recorded half already is); 0122 (its skips add live
passes without a batch, they don't make a seam; but a heap change can block 0123's extra frame and leave a batch odd, as it did near
GO!: by the pass counts the batch at frame 223 had the half in use one frame back, at save point 220, across the heap's change in
frame 220; the pick's reasons aren't logged past the first 8).

**The fix (0124).** The options weighed:
- *Write the command manager's half back* (its `+0x38`, and `+0x3C` / `+0x40` with it) after a batch: rejected. The object belongs to
  `NU::CommandManager`'s thread, outside the snapshot and running during a batch's re-run (run 67's crash was that thread 0.2 ms after a
  restore); writing it races with that thread, and what the game does with the write pointer and the end when it switches halves (at
  the draw side's start or at the hand-over) isn't known here. A wrong guess is a crash, not a garbled frame.
- *Compare against the half the live run expects at the batch's end*: the same information as the recorded halves, so it would pick
  the same save points; the missing piece was a save point to pick.
- *Decline the correction where even is impossible* (0122's way): in a stress session harmless, but in a game session a correction
  carries a real input change, and declining it is a desync unless the window was 0 there (0122 can make it 0 because the heap's
  change is seen at the save; nothing at the save says a batch will be left odd). A restore on the other half costs one frame's draws.
- *Re-anchor* (taken): a batch that can't be even goes back far enough that the save points its re-run makes cover the next batch.

So 0124's pick, when the save point asked for has the other half:
- the save point before it with the half in use (or, the halves not known, the frame count odd): one frame further back (0123);
- else the save point two back with the half in use: two frames further back, on the save point's half (the seam right after a batch
  left odd);
- else, where the save point before it (or two back) can be restored, back to it anyway: this restore is on the other half again, but
  every save point after it is made again, on the halves the next batch finds: that one's save point or the one before it has the half
  in use, and it's even again;
- else as asked (counted; the first 8 logged): no save point before it in the ring, or a heap, file or loading change in those frames.

Each save point an added frame makes again keeps its GekkoNet token when its checksum is the same (0123's rule, now for up to two).
The ring holds two more frames than without 0123, and the merged saves' reach is two more. With P199's start, the expected course:
frame 125's correction declined as before, 126's run as asked (the slip), 127's back one frame further on the other half (re-anchored,
save point 123 being busy), and from 128 on every batch 4 frames on the save point's half; near GO! a heap change can leave one batch
odd again (the batch at 223, as P199's), and the next one or two recover it.

The log: the 600-frame `0123:` line keeps its counts and adds `two frames added`, `re-anchored`, and `0124: slips S, recovered R (the
longest N restores on the other half)` (a slip: a restore on the other half after one on its save point's half; recovered: the next
restore on its save point's half), with `one open since frame F (N restores)` while one is; the first picks, slips and recoveries as
`[rb] 0124: ...` lines (16 at most). `CEMU_SMASH4_RB_EVEN` as 0123's.

Checked here (`cemu/README.md`, "0124"):
- `TestEven0124`: P199's start in the model, a match long (the live save points 28 - 30 taken with a render thread busy, corrections
  from 30): the first correction declined, the second left as asked (the slip), the third re-anchored, from the fourth every batch
  4 frames on the save point's half: 3,668 batches, 2 restores on the other half, 1 slip, recovered, no stale node after it, no desync,
  no refused token, the game's state the run without the session's. A batch left odd in mid-match (`count` for one batch): the next
  goes two frames back on the half in use, recovered at once. `TestEven0123`'s pick rules updated to 0124's.
- `TestEven0123` (P197's and P198's soaks) and `TestNet0120` give the same counts as on 0123.
- All the tests pass, also with AddressSanitizer and UBSan; `Smash4Probe.cpp` has no warning with `-Wall -Wextra`; 0101 - 0124 apply at
  `29f2f1f` and give the tree they were made in (git tree `6fad500`).

What this can't show here: that the game's command buffer behaves as the model (the halves switching once per draw pass, nothing
else holding a half): run 69 shows it, by the slips recovering and the HUD and DK looking right in P200.

## Run 69: P200 - P201, by hand (run 68's P199 and P197 again, on 0124)

On the build with 0101 - 0124 (`cemu/README.md`, its "0124" part). The newest green run on `claude/msc-c-moveset-code-rbda9p`
(Actions): `patches-applied.txt` lists `0101-smash4-hooks-cpu-memory.patch` to `0124-smash4-cm-half-recover.patch`,
`bats-included.txt` the `P200_` and `P201_` bats, and `THIRD_PARTY_NOTICES.txt` is there.

As run 68: `tape_C8.bin` and `P1_smash4_checksums.log` in Cemu's log folder; the same match as in C8 (Smash, 1 minute timed, items
off, **Kongo Jungle 64**, DK vs a level 9 CPU Mario); don't touch the controller; let it play through the results back to the main
menu, wait about a minute, close Cemu. Run P200, then P201.

| Session | Mode | What it tests | Watch for |
|---|---|---|---|
| P200 | `NET=stress`, `NET_CHECK=4`, `RB_FROM=123` (P199's settings) | 0124: the half recovered after the countdown's odd batches | the HUD and DK (garbled / laggy in P199), getting past GO!, 60 fps; effects, sound |
| P201 | `NET=stress`, `NET_CHECK=4`, corrections from 240, FXDRAWS as P188 (P197's settings) | that 0124 changes nothing where 0123 was right | the same |

Send every `P200_` and `P201_` file, zipped (a clip of anything odd helps).

**What it decides** (passes when all hold):
- no crash in either, the whole match;
- the HUD right and DK smooth (the user's eye), no effect or sound problem;
- the G checksum identical to P1's on every match frame; no `[net] GekkoNet: DESYNC`, no `# GekkoNet desync`, no `[gekko] error`;
  `tokens refused 0`, `inputs_not_tape 0`, `pads_differing 0`; the `NET ... end` line says the match ended;
- P200's `0123` lines: `one frame added` at nearly every batch; a few `[rb] 0124:` lines in the countdown (frames 125 - 128) and
  near GO! (about 220 - 235): a slip, a re-anchored or two-frames-back batch, and the slip recovered after 1 - 2 restores; `left as
  asked` a handful; in the 600-frame lines from frame 1200 on `after the restores ... the other 0` and `slips 0`; at the end no slip
  open (`one open since` absent from the last line); 0122's skips around GO! as in P199;
- P201's `0123` lines as P197's: one frame added at every batch, `two frames added 0`, `re-anchored 0`, `left as asked 0`, `the other
  0` after the restores, `slips 0`;
- updates' average under 16.7 ms in both.

If P200 still shows the garbled HUD or laggy DK with `slips` recovered and `the other 0` after the countdown, the halves aren't the
whole story for the countdown's corrections: send the logs and a clip. If its slips stay open (`one open since`), send the logs: the
lines say which save points the pick couldn't use.

### Run 69's results: P200 and P201 (stage 1 done)

The user: "No issues noticed for either" (the HUD right, DK smooth, no effect or sound problem, no crash). The logs agree:
- **No crash**: no `CRASH REPORT` in either; both sessions ended with the match (`[net] end of frame 8091: the session ended (the
  match ended)`).
- **GekkoNet**: P200 3,687 batches (119 declined before 123 + 9 refused, as P199), P201 3,579 (236 declined before 240, as P197);
  `tokens refused 0`, `desyncs 0`, inputs differing 0, missing 0, not the tape's 0.
- **Gameplay**: `G mismatches 0, byte-check differences 0` in both totals (P200 skipped 9: 0122's 8 around GO! from frame 220, as
  P199, and frame 125's busy save point); the first G mismatch with P1 at 3950 (P200) / 3949 (P201), after the match (it ends at
  3820; the post-match scene, as in every run since phase 2).
- **0124 (P200)**: three slips, each recovered after 2 restores on the other half: at frame 126 (save point 123 taken with a render
  thread busy), at 223 (220 across 0122's heap change) and at 233 (230 the same); each next batch re-anchored and the one after back
  on the save point's half. First 600 frames: one frame added 460, re-anchored 3, left as asked 5, after the restores the save
  point's 460 / the other 6, `slips 3, recovered 3 (the longest 2)`. From frame 1200 to the end: one frame added at every batch,
  `the other 0`, `slips 0`; no slip open at the end.
- **P201** as P197: one frame added at every batch, `two frames added 0`, `re-anchored 0`, `left as asked 0`, `the other 0`,
  `slips 0`.
- **Speed**: updates 8.0 ms average (20.3 max) in P200, 8.0 ms (20.1 max) in P201; both under 16.7 ms.

So corrections on every frame now hold through the countdown, GO! and the whole match with the HUD and drawing right: stage 1
(GekkoNet's stress session in one Cemu) passes. Next: stage 2.

## Stage 2: two Cemu instances on one PC (loopback)

**Input path for two players.** Each side has one local player: the host is port 1, the guest port 2 (chosen in the session
settings, not by the controller). The input sent is a compact record of what the game's pad read returns for that player
(`input_size` 32: the pad kind, buttons, both sticks, the triggers): `KPADReadEx` (Pro Controller / Wii Remote) or `VPADRead` (the
GamePad); `HPADRead` (the GameCube adapter) returns 0 in Cemu and stays out. At the frame's pad reads (0003's frame-anchored hooks),
port 1's read gets player 1's input and port 2's read player 2's, on both PCs, so both games read the same bytes.
Unused ports read "no controller".

**Session setup (direct IP first).** Settings, from a bat at first:
- `CEMU_SMASH4_NET=host` / `join` (`stress` for stage 1);
- `CEMU_SMASH4_NET_PORT` (local UDP port, default 7000), `CEMU_SMASH4_NET_PEER` (the other side's `ip:port`);
- `CEMU_SMASH4_NET_DELAY` (input delay frames, default 2 at first; later from the measured ping: one-way time in frames minus 2,
  at least 1).
Before the match:
- both sides exchange a hello: the build id (the list of patches applied), the RPX hash and the gameplay files' hash, and refuse a
  mismatch;
- each side sets up the match in its menus; at the first simulation frame (phase 1's barrier) they exchange a match descriptor
  (stage, fighters, colours, rules, the seeds) and refuse a difference;
- the frame-0 hold is the barrier: neither side runs frame 1 until `GekkoSessionStarted`.

**Loopback has no latency**, so without help nothing would ever be predicted wrong. The adapter is wrapped with a simulated link
(`CEMU_SMASH4_NET_SIM=latency_ms,jitter_ms,loss_percent`, e.g. `50,10,1`) that holds packets back; that produces corrections of 2 - 4
frames, the case phase 2 tested.

**Pacing and frame advantage.** Cemu paces the game by the vsync / swap; the side that runs ahead (`gekko_frames_ahead` above 0.5)
sleeps a little at the frame boundary (GekkoNet's example stretches the frame by 1.6 %), so the two sides converge without stalls.
Logged every 600 frames: frames ahead, ping, jitter, rollbacks (count, average and max frames), stalls (`gekko_rollback_stats`),
next to phase 2's batch times and `LP` lines.

**Desync detection.** GekkoNet's own check (`desync_detection`, `check_distance` 4..8) compares the folded G checksum of confirmed
frames. On `GekkoDesyncDetected`: log the frame and both checksums; write that frame's V lines (the gameplay values) and the
gameplay dump (0004's), the same files phase 1 compared; end the session with a message. Every session also records a replay of the
confirmed inputs with checksums (`gekko_start_recording` with `gekko_record_checksums(1)`), saved next to the logs: a
`GekkoReplaySession` replays it on one PC and stops at the first differing checksum (`GekkoReplayDesync`), which makes any desync
reproducible offline.

**The stage 2 tests (the user)**:
- N1: two Cemu folders (two portable copies, one game), `N1_host.bat` and `N1_join.bat`; the host replays the C8 tape as player 1,
  player 2 the level 9 CPU (as C8), no simulated latency. Pass: both G logs identical to P1's.
- N2: N1 with `NET_SIM=50,10,1`. Pass: the same, with corrections in the logs; no effect or sound problem in either window.
- N3: both ports human: the host replays C8 for player 1, the guest a second tape for player 2 (recorded once by the user with
  `C9_record.bat`; built as `C16_record_p2.bat`, C9 being phase 1's replay), `NET_SIM=50,10,1`. Pass: the two windows' G logs identical to each other on every frame; no desync event.
- N4: N3 with the guest played by hand (the user plays player 2 in the guest window, the host replays the tape). Pass: no desync, 60
  fps in both windows (two Cemus on one PC is a heavy load: if the PC can't hold both at 60, this test moves to stage 3).

### Stage 2 as built: 0125 - 0127

`cemu/README.md`, "Two Cemus (0125 - 0127)", has the settings and the tests. In short:
- **0125** (`Smash4Net.h` / `.cpp`): the game session over UDP. A `Link` (non-blocking UDP; on Windows `SIO_UDP_CONNRESET` off, so an
  ICMP "port unreachable" before the other side is up doesn't break the socket; bound to loopback when the peer is `127.x`) carries
  GekkoNet's datagrams through its network adapter, and our own control messages ("S4NC": the hello, the match descriptor, their
  acks, a refusal), resent every 100 ms until acknowledged. Datagrams from any other address are dropped.
  - **The simulated link** (`CEMU_SMASH4_NET_SIM=latency_ms,jitter_ms,loss_percent`): on a sender thread, every datagram this side
    sends is held back (and dropped at the given rate); set on both sides for the delay each way.
  - **The barrier**: the first boundary blocks until both sides have each other's hello and descriptor and agree on both. A
    difference ends the session before GekkoNet starts, with every key that differs ("this side refused the other's: ..." / "the
    other side refused this one's: ..."). Then GekkoNet's game session starts (the host is port 1, the guest port 2), and the
    boundary waits for `GekkoSessionStarted`. The barrier waits up to `CEMU_SMASH4_NET_WAIT` seconds (600), with a progress line
    every 5 s.
  - **GekkoNet's events are read after every poll**: GekkoNet clears its session events at the start of each update, so a
    disconnect or a desync raised during a poll would be lost by the next update.
  - **A desync** ends the session after a linger (300 ms of polling, so the other side gets the last inputs and finds it too).
  - **Pacing**: a frame is stretched by 1.6 % while this side is more than half a frame ahead (`gekko_frames_ahead`); after 60
    frames in a row 1.5 or more ahead, one whole frame is held (Cemu's frame limiter may absorb the small stretch).
  - **The recording**: the confirmed inputs with every frame's checksum (`gekko_start_recording`, `gekko_record_checksums`), with
    both hellos and the descriptor as its user data, written when the session ends. `NET=replay` plays one back
    (`GekkoReplaySession`): the hello (role, pad and link settings aside) and the descriptor are compared first, and it ends at the
    first checksum that differs ("the replay differs from its recording at frame N").
- **The input record** (32 bytes a player): `[0]` kind (0 a filler, 1 VPAD, 2 KPAD, 3 a side without a pad), `[1]` flags (a sample,
  no controller, and the session frame's low 6 bits), `[2..3]` battery and volume (VPAD) or device type and data format (KPAD),
  `[4..15]` hold / trig / release, `[16..31]` four stick floats. Decoding rebuilds the buffer Cemu's `VPADRead` / `KPADReadEx` writes:
  the rest as Cemu writes it for a pad at rest (motion, touch and the pointer aren't carried). GekkoNet predicts by repeating the
  last record it got, so **the frame tag tells a prediction**: a record whose tag isn't its frame's is one, and the frame is re-run
  when the real record comes (a correction).
- **0126** (`vpad.cpp`, `padscore.cpp`): `VPADRead` and `KPADRead(Ex)` tell the probe the channel, the buffers and whether Cemu
  has a controller there (`OnPadCall`). The game's own reads don't say which pad they read.
- **0127** (`Smash4Probe.cpp`): `CEMU_SMASH4_NET=host` / `join` / `replay`. In a battle session every `VPADRead` / `KPADReadEx` of
  the logic step is virtual:
  - the pad each port plays on (named in that side's hello) gets that port's record of the frame;
  - every other pad reads as a GamePad at rest or a KPAD channel with no controller (its buffer left as it was);
  - a second KPAD read of a channel in a frame has no sample (Cemu's own answer when it's read twice within 1 ms);
  - frames before the session's frame 0, and GekkoNet's delay frames, read every pad at rest;
  - re-run frames read their records again. `HPADRead` stays out (Cemu has none).

  Each side's input at the boundary after frame K is its pad's record for frame K + 1 + delay: the tape's read of that frame when
  a tape is replayed, else the latest live read. A frame run on a prediction is `RBK_PREDICTED` and closes no G line; its correction
  re-runs it with the real records, and it closes then. So every G line in the checksum log is of the frame's real inputs.
- **The hello**: `proto`, the patch list (`0101-0127`), the build's date and time, the GekkoNet commit, the hash of `/vol/code` (the
  RPX and every file there) and of `/vol/content/patch` (every path and size, and the bytes of every file up to 1 MiB), the window,
  the input size, both seeds, the role and the pad. Information only (shown, never refused): the pad's device type, the delay, the
  link settings, the input's source.
- **The match descriptor**: the G checksum at save point F0 and every field it folds (stage, fighters, stocks / time, the RNG, the
  positions, ...), and the fighters' kinds.
- **This side's pad**: `CEMU_SMASH4_NET_LOCAL_PAD` (`none`, `vpad0`, `kpad0` - `kpad6`). Else, replaying a tape, the pad the tape's
  reads press in the most frames; else the first pad Cemu has a controller on. The two sides' pads must differ (unless one is
  `none`): the hello refuses two sides on one pad.
- **A desync**: GekkoNet's `[net] DESYNC at session frame N (battle frame F)` line with both checksums. The checksum log gets
  `# GekkoNet desync ...` and the frame's V lines, kept 240 frames back (GekkoNet checks frames the ring has already let go). The
  gameplay dump is written, the session ends, the pads are live again and a "Netplay: DESYNC" message shows.
- **`smash4_net_result.txt`** (the log folder) and a message on screen say how it went: connected, not started (refused and why,
  the barrier timed out), `DESYNC at battle frame F (...)`, `ended at battle frame F with no desync: the match ended; recorded to
  smash4_net_replay.bin`, or the other side left.
- **The 600-frame line** adds the pad reads (a port's, at rest, no controller, no sample, not named by Cemu), the frames run on a
  prediction, this side's inputs by source, and the declined corrections that brought other inputs. A declined correction parts
  the sides; GekkoNet's check then reports the desync.
- **Defaults**: window 6, delay 2, ports 7000 (host) / 7001 (guest), peer `127.0.0.1` at the other's port, pacing on, the recording
  `smash4_net_replay.bin` in the log folder (`CEMU_SMASH4_NET_RECORD`, `off` for none). Rollbacks as stage 1's: the first attribution
  at 120, corrections from 240 (`RB_FROM`); before 240 the window is 0, so GekkoNet waits for the other side's input instead of
  predicting (lockstep through the countdown: with the simulated link it runs slower there).

What differs from the plan above, and what isn't sure:
- **The colours and the controller slots aren't in the descriptor**: the colours only show where they change the G fields, and
  which controller plays which slot is set in each window's menus. Set up both windows with the same controllers in the same slots.
  The pads each side's hello names are what both games read during the battle.
- **The first frames of the battle** (before F0 + delay) read at rest on both sides, where P1 read the tape. A press in those frames
  of C8 (at the battle's very start) would show as a G difference with P1 from there. N1 tells.
- **The last frames before the match's end** can stay predictions: the session closes at the match's end and those frames close
  no G line. The `NET ... end` line counts them.
- **A correction the probe declines** (back past a save point taken with a render thread busy, past a resource-heap change, during
  the attribution) can't be undone in stage 2: the sides part, and GekkoNet's check says so. The window is 0 for the reach after
  such a point, so this needs a prediction made just before one. The 600-frame line counts them (`corrections declined that brought
  other inputs`).
- **Two Cemus on one PC at 60 fps each** isn't sure; the pacing keeps the sides together, not at 60.
- **The rebuilt reads** carry the buttons and sticks, not the motion sensors, the touch screen or the pointer
  (`rebuilt reads like the tape's / differing`). Smash 4's battles aren't known to read those.
- **The hello's hashes** are read once per Cemu run, at the first battle's barrier (the `[net] the hello's hashes` line gives the
  time): a modpack with many loose files in the update can hold the battle's start a few seconds longer there.
- **The on-screen messages** use Cemu's notifications overlay (Options, Overlay): with notifications off only the result file and
  the log say how it went.

Checked here (Linux, g++ 13; no Windows build, no game):
- `cemu/tests/net_mapping_test.cpp` (Smash4Net alone, real GekkoNet sessions over loopback UDP, two threads):
  - two sides with no simulated link and with 20 ms (+- 8, 3 % lost) each way: every frame last run with its real inputs, in the
    straight run's state, on both sides (with the link: about 180 loads a side and about 900 frames run on a prediction);
  - the host's recording played back: 402 frames, no difference; a corrupted recorded checksum is caught at its frame;
  - refusals: another build, another match, two hosts, two sides on one pad, the barrier's timeout, a port taken;
  - a desync found on both sides at its frame; a side that leaves ends the other's session;
  - the pad record's encode / decode.
- `cemu/tests/rollback_store_test.cpp` (`TestGame0127`, `TestNetSettings`): the probe itself, with the two sides as two processes
  (fork) over loopback UDP, each with its own memory, saves, restores, re-runs and virtual pad reads. The host replays a tape (its
  pad the tape's most pressed, the GamePad); the guest plays a Pro Controller on KPAD channel 0 live.
  - With the simulated link 20 ms (+- 6, 3 %) each way: about 100 loads a side, about 500 frames run on a prediction, and the
    checksum of every save point (the regions' bytes, the rebuilt reads mixed in) the same on both sides for the 168 frames
    compared. Both results say "ended at battle frame 200 with no desync".
  - The host's recording played back on one side (`NET=replay`): the same 168 checksums.
  - A gameplay file that differs on the guest: refused at the hello on both sides ("not started ...: files: here ..., there ..."),
    the pads live.
  - The guest's state changed at frame 60: "DESYNC at battle frame 60" on both sides.
  - The settings: host / join / replay's defaults, every stage-2 setting given, an unknown kind off.
- Both pass three times in a row, and with AddressSanitizer and UBSan. `Smash4Probe.cpp` has no warning with `-Wall -Wextra`;
  `vpad.cpp` and `padscore.cpp` compile against Cemu's headers. 0101 - 0127 apply at `29f2f1f` with the workflow's loop.

## Run 70: N1 - N4, by hand (two Cemus on one PC)

On the build with 0101 - 0127 (`cemu/README.md`, its "0125 - 0127" part): `patches-applied.txt` lists up to
`0127-smash4-net-host-join.patch`, `bats-included.txt` the `N1_` - `N4_` bats, `N_replay.bat` and `C16_record_p2.bat`.

**Two Cemu folders, once** (the first is the one runs 65 - 69 used, with `tape_C8.bin` and `P1_smash4_checksums.log`):
1. Unzip the build into the first folder as before (the bats with it).
2. Make a second folder next to it (e.g. `Cemu_guest`), unzip the same build into it, and make an empty folder named `portable`
   inside it (next to `Cemu.exe`): that Cemu then keeps its settings and logs there.
3. Copy into `Cemu_guest\portable`, from the first Cemu's settings folder (its `portable` folder, or `%APPDATA%\Cemu`):
   `settings.xml`, `keys.txt` if it's there, and the folders `controllerProfiles` and `graphicPacks`. Not the logs, tapes or caches.
4. Start the second Cemu once (double-click its `Cemu.exe`). If Smash 4 isn't in its game list with its update and DLC, set
   Options > General settings > MLC path to the first Cemu's `mlc01` folder (in its settings folder, unless you moved it) and the
   game paths as the first one's. Check its input settings show the same controllers as the first one's. Close it.
5. Copy `P1_smash4_checksums.log` from the first Cemu's log folder into `Cemu_guest\portable` (N1 / N2's guest compares with it too).
   Both Cemus then read the same game, the same update and mods, and the same controller setup. The hello checks the game's code
   and gameplay files.

**C16 (once, before N3)**: `C16_record_p2.bat` in the first folder records a tape where you play Mario as player 2, with a
different controller from C8's DK. Smash, 1 minute timed, items off, Kongo Jungle 64; player 1 DK (a human player you leave
alone), player 2 Mario (human). Then copy `tape_C16.bin` into `Cemu_guest\portable`.

**Each session**: double-click `Nx_host.bat` in the first folder and set up the match there. When the battle starts, that window
holds at its first frame. Then double-click `Nx_join.bat` in `Cemu_guest`, click into its window and set up the same match, with
the same controllers in the same slots. When its battle starts, both run. Don't touch the controllers (but in N4, where you play
Mario in the guest's window). Let both play through the results back to the main menu, wait about a minute, close both Cemus. Each
bat window renames its logs (`NxH_` in the first folder, `NxJ_` in the second) and prints `smash4_net_result.txt`. A physical
controller may reach both windows at once: set up the host's match first (its window then holds and ignores it), then the
guest's.

| Session | Host (first folder) | Guest (`Cemu_guest`) | Link | What it tests |
|---|---|---|---|---|
| N1 | C8 tape as DK (port 1) | nobody (`LOCAL_PAD=none`); Mario the level 9 CPU | loopback | the barrier, the input path, both games the same as P1 |
| N2 | the same | the same | `NET_SIM=50,10,1` both sides | predictions and corrections with real pads |
| N3 | C8 tape as DK | C16 tape as Mario (port 2, a human slot) | `50,10,1` | two players' inputs, both corrected |
| N4 | C8 tape as DK | you play Mario with the controller you played C16 with (`LOCAL_PAD=kpad1`, Cemu's controller 3: the C16 tape's pad in N3; until run 72 the bat said `kpad0`, the C8 tape's) | `50,10,1` | a real player, feel, 60 fps |

Then `N_replay.bat` in the first folder (it asks which: N1 - N4) plays that session's host recording back on one Cemu, the same
match set up by hand.

Send every `N1H_` - `N4H_`, `NxR_` and `C16_` file from the first folder and every `N1J_` - `N4J_` file from `Cemu_guest`, zipped
(a clip of anything odd helps).

**What it decides** (passes when all hold):
- no crash; both bat windows print "ended at battle frame ... with no desync: the match ended" (the host's adds "recorded to
  smash4_net_replay.bin"); no "Netplay: DESYNC" on screen; no `[net] DESYNC` line or `# GekkoNet desync` in either log;
- the `[net] agreed with the other side` line on both, its `this side's pad` lines: the host the C8 tape's pad, the guest `none`
  (N1, N2), the C16 tape's pad (N3), the same pad, `kpad1` (N4);
- N1 / N2: the G checksum identical to P1's on every match frame on both sides (the checksum log's compare, as in run 69; the
  guest's when P1's log was copied there). N3 / N4: the two sides' G lines identical to each other on every frame (checked here
  from the two logs); GekkoNet's check compares them anyway;
- N2 - N4: loads in the 600-frame lines (corrections), `corrections declined that brought other inputs 0`, `tokens refused 0`;
  effects, sound and the fighters right in both windows;
- `N_replay.bat`: "the replay finished" or "ended ... with no desync", no "differs from its recording", its G lines the host's;
- the frame rate in both windows (the `LP` lines and the eye): 60 is hoped for, not required in N1 - N3; N4 tells whether two Cemus
  on one PC can be played (if not, stage 3 on two PCs).

If the barrier refuses ("not started: ... refused ..."), the result line says which key: `files` or `rpx` (the two Cemus don't
read the same game: check the MLC path), `seed` (a bat edited), `pad` (both sides on one pad: N4's `LOCAL_PAD`), the match
(`g.` keys: the menus' setups differ). If it times out ("no agreement with the other side in 600 s"), the guest's battle wasn't
started within 10 minutes, or a firewall holds UDP on 127.0.0.1 ports 7000 / 7001.

## Run 70's N1: the desync at GO (0128)

N1 (the C8 tape as DK on the host, nobody on the guest, no simulated link) parted at GO. The host's and the guest's logs:
- **The guest predicted from the start.** Its 600-frame line: "frames run on a prediction 1196", "declined 201 (window 0) + 0
  (refused), 201 of them with other inputs"; its log has "the correction at frame 7 back to save point 4 brings other inputs and is
  declined (before RB_FROM)" and the same for every correction after it. The host had 0 frames on a prediction only because port 2's
  pad is `none` (the guest's records never change, so GekkoNet's predictions of them were right).
- **GekkoNet then found a desync** at frame 220 (battle 222): "checksum ccef27bc here, b7d45572 on the other side" on the guest. The
  two checksum logs' G lines agree up to log frame 236 and differ from 237 in `f0` (DK) / `e0`.
- **Both end lines** say "the window changed 1 times".

The cause (0125 / 0127): a game session's `Session::Start` (`IsPeer`, no test source) opens the link and returns with no GekkoNet
source; `Session::Agree`, the frame-0 barrier inside the first `AtBoundary`, makes it with `MakeGekkoSource`, whose config sets
`max_input_prediction_window` to `CEMU_SMASH4_NET_WINDOW` (6). The probe calls `SetWindow(0)` (before `RB_FROM`:
`RbNetWindowZeroWhy`) right before that boundary. `Session::SetWindow` kept the 0 and counted the change (the 1 change) but skipped
the source, which didn't exist yet, and every later `SetWindow(0)` returned early (the same window). So GekkoNet kept 6 through the
countdown and predicted, the probe declined every correction before 240 (as it must: no rollback before `RB_FROM`), and the sides
parted.

**0128** (`cemu/README.md`, "0128"): `Session::Agree` hands the new source the window asked for before the agreement, before
GekkoNet's first update. GekkoNet's source (`game_session.cpp` at the pinned commit) honours it from the first frame:
`gekko_start` sets the window to the config's maximum, `gekko_add_actor` copies it into the remote player's input buffer, and
`gekko_set_input_prediction_window` sets every remote's buffer at once. The other way (a config whose maximum starts at 0) doesn't
work: a maximum of 0 is GekkoNet's lockstep mode, where `gekko_set_input_prediction_window` returns at once, so the 6 from 240 would
never reach it. The window is the only setting the probe gives a session before the agreement. The logs now say the window at the
start:
- `[net] agreed with the other side ...: ..., window 6 (0 in force from GekkoNet's first frame, asked for before the agreement)`;
- `[net] 0128: GekkoNet's prediction window from its first frame: 0 (before RB_FROM: until frame 240 (RB_FROM)), 6 from then: until
  then GekkoNet waits for the other side's inputs instead of predicting`.

The tests reproduce N1 on the 0127 tree: two real game sessions asking for the window 0 before frame 150 run frames from 2 on a
prediction and decline the corrections (a desync at frame 2 - 4); the probe in two processes with `RB_FROM` 60 gives "DESYNC at
battle frame 4" on both sides. With 0128 neither predicts or declines anything before the window opens, the states (the probe's
checksums) are the same on both sides, and the 6 from then on reaches GekkoNet (loads and predicted frames after it).

The N bats' set-aside loop (the `move /Y ... earlier_...` line before `start "" /wait`) also sends its errors to nul: the result
file and the recording, named without a wildcard, printed "The system cannot find the file specified." when they weren't there.

## Run 71: N1 - N4 again, on 0128

The same N1 - N4 as run 70 (and `N_replay.bat`), on the build with 0101 - 0128: `patches-applied.txt` lists up to
`0128-smash4-net-window-before-agree.patch`, `bats-included.txt` the `N1_` - `N4_` bats and `N_replay.bat`. Unzip it over both
folders (the first Cemu's and `Cemu_guest`, keeping `Cemu_guest\portable`); nothing else changes. What it decides is run 70's list,
plus: both logs have the `[net] 0128:` line with the window 0 until frame 240, and no "declined (before RB_FROM)" line with other
inputs (`corrections declined that brought other inputs 0` on both sides in N1 - N4).

## Run 71's N3: the guest's device lost (0129)

N1 and N2 passed on 0128 (DK KO'd in both, no crash, no desync). N3 (the C8 tape as DK on the host, port 1; the C16 tape as Mario on
the guest, port 2; the simulated link 50 ms +- 10, 1 % lost each way) ended with the guest's Cemu gone:
- **What happened.** DK walked off the bottom left and was KO'd (session frame 592: `f0` changes, the render data's `RD 591` / `RT 592`
  lines, restores reaching back to the KO for the next frames). At 01:03:52.721 the guest's log.txt ends with "Unrecoverable error in
  Vulkan renderer / Msg: vkGetFenceStatus returned unexpected error -4" (`VK_ERROR_DEVICE_LOST`), thrown on Latte's thread; the
  probe's crash reports: the C++ exception, then `abort()` (Windows' entry: BEX64, c0000409, P9 7 = `FAST_FAIL_FATAL_APP_EXIT`, the
  abort that follows the uncaught exception: a consequence). The NVIDIA driver logged **Event 153** ("Error occurred on GPUID: 100")
  at 01:03:52 in the System log, with **no 4101** (no "display driver stopped responding and has recovered").
- **Where the game was.** The probe's state at the crash: "session 1 frame 629; not re-running; outside the step (the draw side /
  the loop); the last restore: frame 630, 507 pages, 9.0 ms ago; the probe last at: a batch's end". The checksum log's last lines are
  `KB 1 630 628` and its `K 1 630 628 2 ... 507 corrected 0 9.142`: a correction at 630 back to 628, two frames re-run, done.
- **The game's state was right.** The host and the guest's G lines are identical on frames 0 - 628; no desync. The host had no crash:
  its session ended at frame 636 ("the other side left (or sent nothing for 5000 ms)"), it played on offline to the match end.
- **Rollbacks around it: as many as all match.** The guest corrected at about 35 of every 50 frames from frame 250 on (the link's
  50 ms against the 2-frame delay; every prediction, the last record repeated, is wrong once DK's pad changes), each going back 2 - 4
  frames; 32 corrections in the 46 frames 585 - 630, no more than before the KO. The 600-frame line: 252 rollbacks of 534 frames,
  "GPU drained before a restore 0 times" (restores don't wait for the GPU in a game session). What was new at the end is what the
  re-runs drew: the KO, its effects and the respawn.
- **The guest's GPU work.** In 600 frames the guest's game made about 62,000 `GX2DrawEx` and 3,000 `GX2DrawIndexedEx` (about 5 indexed
  draws a frame: models), the command manager about 121,500 draws; its shader cache had 439 shaders (the host's 3,563), so it was still
  compiling pipelines in the match. Two 4K Cemus ran on one GPU, as in N1 and N2.

The ranked theories (none proven: no log names the draw):
1. **A fault from the work submitted: a draw built from rolled-back memory with garbage parameters.** Event 153 without 4101 is the
   driver reporting a GPU error / reset, not Windows' timeout-and-recover; the loss came 9 ms after a restore, in the stretch of
   rollbacks after the KO, with the game's state right. The way garbage faults: Cemu fetches vertices with no robustness on NVIDIA
   (`VK_EXT_pipeline_robustness` only for its full-constant-bank and stream-out shaders, vertex inputs at the device default; the
   device's `robustBufferAccess` off), and `LatteBufferCache_Sync` sizes the synced range in 32 bits (`stride * maxIndex + range`):
   garbage u32 indices (or a garbage instance count or base vertex) wrap it to a few bytes while the GPU reads gigabytes past the
   bound buffer; a garbage count or instance count makes a draw of billions of vertices (a hang). What the GPU reads (display lists,
   index data, the effect library's buffers) is guest memory the snapshot restores or leaves out, and the GPU thread runs a frame or
   two behind the restores, which aren't drained.
2. **Index data isn't protected as binds are.** 0053 / 0058 / 0059 keep or move the attribute and uniform binds into the effect heap
   and its rings; `GX2DrawIndexedEx`'s index address went to the GPU as given, and `RbRcPatchList` didn't move `IT_DRAW_INDEX_2`'s
   address in the pending lists' copies. Indexed draws are rare here (models, not effects), which weakens it, but the KO and the
   respawn change models.
3. **Overload (two 4K Cemus on one GPU): unlikely.** No 4101; N1 and N2 ran the same two Cemus through a KO without it; the host ran on.
4. **A driver or Cemu fault with nothing to do with rollback: possible.** The guest's small shader cache means many pipelines compiled
   during the match. The repro on one Cemu tells this from 1 and 2: the same corrections at the same frames, or random ones.

**0129** (`cemu/README.md`, "0129") is diagnostics with protection, not a proven fix:
- Latte's draws are checked before Vulkan gets them: a count past 16M, instances past 64K, an attribute range past 64 MiB or a
  32-bit sum of Cemu's that wraps is not drawn (nor the rest of its sequence) and logged (`[rb] 0129: a garbage draw not made`).
- Every pipeline gets robust vertex inputs and buffers (an out-of-range read gives zeros, not a fault).
- `GX2DrawIndexedEx`'s index data is kept and moved as the binds are (0053, 0059), also in the pending lists' copies.
- The device-lost report: `VK_EXT_device_fault` and `VK_NV_device_diagnostic_checkpoints` (a checkpoint at each command buffer's
  end; before each draw in the repro), and the probe's `[rb] 0129: GPU FATAL` lines in the probe log and the checksum log: Vulkan's
  message, the driver's fault, the checkpoints reached, the frame, the last restore, the last 32 command buffers and 48 draws, each
  with the frame and whether it was made in a re-run or a batch. The 600-frame `0129:` line counts the draws checked, their maxima,
  the guard's hits and the index data moved.
- The repro on one Cemu: a recording played back mispredicting (`CEMU_SMASH4_NET_REPLAY_PREDICT` / `_LAG` / `_SCHEDULE`): the
  chosen players' records arrive late, by a random lag or as a checksum log's corrections (its `KB` lines: the same rollbacks at the
  same frames back to the same save points, the re-runs on the same mispredicted inputs), every frame still checked against the
  recording once its real inputs ran.

## Run 72: run 71's N3 on one Cemu, then N3 / N4 again (on 0129, then 0130)

**The repro refused N3's recording on 0129 (fixed in 0130).** `N3_repro.bat` on the 0129 build stopped before the match with
"Netplay: not started: [net] the replay isn't played: the recording's build or setup differs: build: here ..., there ...". A replay
compares the recording's hello with this build's and refuses any difference (`Session::Start`, 0125), and the hello's `build=` is
the compile date and time: N3's recording was made on run 71's build (0101 - 0128), so 0129 refused it every time. Nothing else
differed (`patches=` was the constant `0101-0127` on both builds; the protocol, GekkoNet's commit, the game's hashes, the window, the
input size, the seeds and the match are the same). The tests had only replayed recordings of the same build. **0130**
(`cemu/README.md`, "0130") adds `CEMU_SMASH4_NET_REPLAY_BUILD=any`: a replay of a recording of another build of this series, its
`patches` / `build` let through and said loudly (the probe log's `[net] 0130: WARNING: the recording is from ANOTHER BUILD ...`,
`smash4_net_result.txt` and the on-screen message, a `# 0130:` line in the checksum log); the game's files, GekkoNet, the settings and
the match still have to agree, and every frame is still checked against the recording, so a gameplay difference between the builds
shows as "the replay differs from its recording at frame N". `N3_repro.bat` sets it for A - D; the default (`N_replay.bat`) stays
strict. Whether 0128's and 0130's builds play N3 frame for frame the same is itself what the replay checks (not proven here):
0129's changes are on the GPU side (the draw guard, robust pipelines, the index data kept and moved like the binds) and 0130's on the
replay's check, none meant to change the game's simulation, so a difference would point at the index data's handling (theory 2's
change) or a determinism bug, not at the setting.

Use the build with 0101 - 0130: `patches-applied.txt` lists up to `0130-smash4-net-replay-any-build.patch`, `bats-included.txt` has
`N3_repro.bat` (0130's, with the setting) with the `N1_` - `N4_` bats and `N_replay.bat`. Unzip it over both folders (the first Cemu's and `Cemu_guest`, keeping
`Cemu_guest\portable`). The first start compiles the pipelines again (robust now): let the title screen settle.

**1. The repro** (in `Cemu_guest`, the Cemu that crashed):
1. Copy `N3H_smash4_net_replay.bin` and `N3H_smash4_checksums.log` from the first Cemu's log folder into `Cemu_guest\portable`
   (where `N3J_smash4_checksums.log` already is). The result's first line should say "replaying N3H_smash4_net_replay.bin ...; the
   recording is from ANOTHER BUILD, let through (CEMU_SMASH4_NET_REPLAY_BUILD=any): build: here ..., there ...".
2. Double-click `N3_repro.bat` in `Cemu_guest`, answer **A** (the guest's 274 corrections, the GPU protections off: as run 71,
   checkpoints before every draw), set up N3's match (Smash, 1 minute timed, items off, Kongo Jungle 64, DK and Mario in the same
   slots with the same controllers as in the host's window), start it, don't touch the controllers. If Cemu stops with a Vulkan
   error, note the time and the System log's nvlddmkm entry. Else let it play to the main menu, wait a minute, close Cemu.
3. Then **B** (the same corrections, the protections on).
4. If A didn't crash: **C** (DK's records 1 - 3 frames late at random) and **D** (both players' 2 - 4), A again once.
Send every `R72A_` - `R72D_` file (with the Event Viewer entries).

**2. N3 and N4 again** (`N3_host.bat` / `N3_join.bat`, `N4_host.bat` / `N4_join.bat`, as in run 70): the defaults have the guard
and the robust pipelines on and a checkpoint at each command buffer's end. **N4's pad (fixed with 0130's push):** `N4_join.bat` set
`CEMU_SMASH4_NET_LOCAL_PAD=kpad0`, the host's pad (the C8 tape plays DK on `kpad0`, Cemu's controller 2), so the barrier refused
("this side refused the other's: the builds or setups differ: pad: both sides play on kpad0 ... (also: local: here tape, there
live)"). In N3 the guest's C16 tape played Mario on `kpad1` (Cemu's controller 3; `N3J_smash4_probe.log`: "[net] this side's pad:
kpad1 (the tape's reads press it in 2515 frames ...)"). `N4_join.bat` now takes that pad from `N3J_smash4_probe.log` in its log
folder (`kpad1` when the log isn't there) and says which controller to play with: the one you played C16 with. Send the `N3H_` / `N3J_` / `N4H_` / `N4J_` files.

**What it decides:**
- A crashes: run 71's crash is reproduced on one Cemu by the corrections; the `[rb] 0129: GPU FATAL` lines (the checkpoints: the
  last draw the GPU started and finished; the driver's fault address; the last draws with their frames and restores) name the draw
  and the restore it came after. A crash in C or D too: rollback-made, not N3's exact frames.
- A crashes and B doesn't: the protections are the fix for it; B's log has `[rb] 0129: a garbage draw not made` lines (theory 1, the
  draw's numbers say which: a count, instances, a range that wraps) or only the robust pipelines did it (no such line: an
  out-of-range fetch inside the 32-bit range). B crashing too: the fault isn't a vertex fetch or a draw size (a texture, a shader on
  bad uniforms, the driver): the report says where.
- "the replay differs from its recording at frame N" (0130 lets run 71's build's recording through): the two builds play N3
  differently from frame N; the frame's V lines and dump say where (the G lines against `N3H_smash4_checksums.log` too). A crash
  after N says little about run 71's (the match had already parted).
- A, C and D don't crash: not reproduced by the corrections alone (theory 4, or something only two Cemus at once bring: timing,
  pacing, load); N3 / N4 then tell with the protections on.
- N3 / N4: run 70's list (no crash, no desync, the G lines the same on both sides); the 600-frame `0129:` lines' "not made 0" (else
  their logged draws say what the guard caught) and "past the limits" counts.

## Run 72's N4 retry: the crash after DK's KO (0131)

**What happened.** N4 again on 0130 (two Cemus over loopback, the host on the C8 tape, the guest played live): both processes
crashed at the same game frame, session 1 frame 2812 while re-running 2813 .. 2814, 0.2 ms after the restore of frame 2815 (556
pages), two to three frames after DK's KO (the checksum log's `RD 2813` / `RT 2813`: the respawn's render data made and torn down).
No desync before it. Both crash reports say the same: an access violation executing 0x0, guest lr
`0x0373141c`, ctr a word read from data (host `0x36622640`, guest `0x36626940`), r3 the command buffer's half + 0x140 (host
`0x3a040ec0`, half 1; guest `0x39e40ec0`, half 0: each side on its own save point's half, 0123), r10 that node's "vtable word"
(`0x368df040` / `0x3662ef40`: addresses in the rendering area, not vtables).

**The mechanism (from the two minidumps and the RPX).** `0x037313BC` is NU::CommandManager's group node: it walks its children and
calls each one through `[[child + 4] + 0xC]` (`0x03731404 lwz r10,4(r31)`, `lwz r11,0xC(r10)`, `mtctr r11`, `0x0373141c bctrl`), on
the command manager's thread (`0x115c6e20`, object `0x39e40840`, its double buffer at +0x24: 2 MiB halves `0x39e40d80` /
`0x3a040d80`, the half in use at +0x38, its write pointer at +0x3C; the lists being built at +0x44 .. +0x70; a small allocator at
+0x74). The child was the half's +0x140: the first node queued after the hand-over (the half starts with the list heads). The game's
draw side holds a pointer to it in the snapshot; the command buffer is in the rendering area, outside the snapshot (0018 / 0020).
0123 keeps every restore on its save point's half, so the pointer is in the right half, but the live passes after the save point
rebuilt that half: as long as each frame lays the half out the same way, +0x140 is still a node; DK's KO changed the layout (the
respawn's allocations), so after this restore +0x140 held the last live pass's raw data. The re-run's draw side wrapped it in a group,
handed it over and kicked, and the command manager called the data. Run 67's crash (a vtable word 0, after a restore) fits the same
mechanism; run 71's device loss might (not shown: it died in the driver, not in guest code).

**Not proven.** Which object in the snapshot holds the pointer: the dumps don't hold the memory around it, so the holder is
inferred from the chain (the node the re-run handed over is what the restored state pointed at), not read. Everything the dumps do
hold fits: the command manager's allocator, its lists, both halves' heads, the call chain, the restore 0.2 ms before, no 0123 slip.

**0131** (`cemu/README.md`, "0131"):
- `CEMU_SMASH4_RB_CM_KEEP` (on by default; `count`; `0` / `off`): each save point keeps the half in use from its start to its write
  pointer, the lists being built and the small allocator (at most 1 MiB); a restore whose half in use
  is the save point's and whose command manager is idle (waiting on its condition) puts them back where they differ. The re-run then
  finds the save point's nodes where the restored state points.
- `CEMU_SMASH4_RB_CM_GUARD` (on; `0` / `off`): the command manager's three node calls (`0x03731404` in the group node, `0x036ED2A8`
  / `0x036ED318` in its run loops) are hooked (only when their code is the expected code): a node whose vtable isn't in the game's
  data or whose function isn't code is not called and its list is left. A stale node the keep misses costs one frame's draws, not
  the process; it is logged (the first 16, and a `# 0131:` checksum-log line).
- The crash report names a ctr that isn't code, with r3's words, the vtable's and where r3 is in the command buffer.
- Tests: `rollback_store_test.cpp`'s `TestCmKeep0131` (0123's draw model with draw passes whose layout changes by frame: with 0131
  no node run after a restore is the wrong one in 1495 batches; counted only or off, 597 run raw data, the crash), the guard at its
  three sites, the settings; both test files pass (the store test also with AddressSanitizer and UBSan).

**Run 73: what to look for.** N4 again on the build with 0101 - 0131 (`patches-applied.txt` up to
`0131-smash4-cm-half-keep-guard.patch`; no bat changed). In both probe logs: the startup line "[rb] 0131: NU's command buffer's half
in use at each save ... kept with the save point and put back ...; the command manager's nodes checked before it runs them ...";
the 600-frame "0131:" lines: "different" counts restores whose half had been rebuilt, "put back" should equal it, "on the other half"
and "the command manager not idle" should stay 0 (else that restore wasn't covered), and "not run 0". A "not run" line names the node,
its place in the buffer, the frame and the restore: a stale node the keep didn't cover (the match goes on without that frame's draws).
No crash past DK's KOs and no desync: 0131 was it. A crash with "0131: ctr ... isn't code" in its report: a call the guard doesn't
cover, the note says where its node is.

## Run 73: N4 passed the KO, but choppy (0132)

**What happened.** N4 again on the build with 0101 - 0131 (two Cemus over loopback, the host on the C8 tape, the guest live): the match
ran to its end (battle frame 3821 / 3822) with no crash and no desync (the G lines agree host and guest through the match; the first
difference, at 3839, is after it), but "now it's drawn extremely laggy at 60fps. All elements of the game seemed laggy during the
match" and "The game wasn't running slower, it was very choppy though". Run 72's N4 on 0129 / 0130 had been smooth at 60.

**What the logs say** (N4H / N4J probe logs; run 72's N4J on 0129 for comparison):
- The presents' pace is run 72's: 0063 59.5 - 59.7 presents a second in every match window, 17 - 38 late (over 20 ms) per 600 frames
  (run 72: 27 - 33), the longest ~31 ms; 0040 600 presents shown per 600 frames. Not a pacing problem.
- 0131's keep is cheap and did what it was made to: 380 - 435 restores per 600 frames, every one "different" and "put back", none on
  the other half, the command manager idle at all but one, no node not run; the saves 7.7 - 8.1 KB on average, 58 KB at most.
- Every 0131 restore line: "the write pointer +0xd180 now, +0x1e00 at the save", the first word different +0xa8, `0x00000000` at the
  save and now `0x3a042ba0` (half 1's +0x1e20; half 0's lines `0x39e42ba0`): a list head in the half's first 0x140 bytes now pointing
  just past the save's write pointer.
- 0129's draws checked per 600 frames during the match: guest 37,211 / 49,430 / 41,375 / 51,185 / 39,071, host 48,420 / 41,909 /
  41,459 / 46,575 / 46,895, against run 72's 135,360 / 137,317 / 145,057 with the same rollback rate (run 72: ~403 - 414 restores per
  600; run 73: 379 - 435). Divided by the frames *without* a restore, run 73 gives 225 - 236 draws a frame in all ten match windows on
  both sides, run 72's rate per frame (226 - 242): **the frames with a restore drew nothing at all**, the others drew in full.

**The cause.** The main loop runs (0065's marks) save, the draw side's wait for the render, its return, the render's kick, the step,
the step's return, and the scene render (`core0_scene_render`) works from its kick, during the step and after it. It adds the frame's
scene nodes to NU's command buffer's half in use (~0xB380 bytes, past the step's ~0x1E00) and links them into the half's lists; the next
draw side hands the half over and the command manager runs it. Those nodes are all of a frame's draws (re-run passes skip their render,
0023, and draw nothing: run 72's ~233 draws a frame were the live renders'). The live save at the step return (K + 1) mostly comes
before the render has added anything (the 0x1E00 at the saves), and a rollback first waits for the render to finish (0032 / 0035): the
half then holds 0xD180. 0131's restore put the half back to the save point's, write pointer, lists and bytes: the render K's nodes were
unlinked (+0xa8 back to 0) and the re-run's draw side allocated over them. The batch's first hand-over (the re-run of p0 - 1's draw side)
is the present that the live render's credit makes the one shown (0040): it drew no scene, so the screen kept the picture before it.
With a restore on ~2 frames of 3, two of every three presents showed the previous picture again, at a steady 60 presents a second and
full game speed: choppy, everything at once. The keep's copy cost (8 KB a save) and the presents' pace are not it; 0123 / 0124's halves
are not involved (no restore on the other half).

Not proven: the frame-by-frame link (the logs count per 600 frames; 0129 doesn't say which present a draw went to). The fit is exact
across ten windows on two machines and the mechanism follows from the 0131 lines, but it is a fit of counts, not a per-frame reading.

**0132** (`cemu/README.md`, "0132"):
- `CEMU_SMASH4_RB_CM_MERGE` (on by default; `0` / `off`: 0131's put-back): a restore merges three copies of the half: the save point's (P,
  what the restored state points at), the live save made at this step return (B: the batch's K + 1, the latest keep, on this half) and
  the half now (L). A word written after B (L != B: the render's links) stays; any other word up to P's write pointer takes P's value
  (0131's protection: the save point's step part as it left it, so run 72's crash stays fixed); past P's write pointer the half stays (the
  render's nodes) with the live write pointer. The lists being built and the small allocator the same. Where it can't merge (a word
  both P and the render changed from B; the render's nodes past B's write pointer where P's part reaches: the step part shrank, run 72's
  case, the two can't share the addresses; no live save B) it puts the half back whole as 0131 (that frame's scene dropped, counted).
- The presents' GPU draws counted: 0129's guard counts each draw on Latte's thread, each present takes the count since the one before,
  apart for the presents right after a restore: the average, none, under a quarter of the usual. A present with none is a stale picture.
- The keep's copies timed (at the saves, at the restores).
- Tests: `rollback_store_test.cpp`'s `TestCmMerge0132` adds the live render to 0131's draw model (its nodes after the live save, linked,
  a present credit; the hand-over's list is the picture; the step part's length changing every 50 frames). 1495 batches: merged 1459,
  every present shown is the latest render's frame once but the 36 where the step part shrank, every node run after a restore the right
  one, the state the straight run's. 0131's put-back in the same model: a stale present after every one of the 1495 restores (run 73).
  The keep off: the presents right, 116 raw-data nodes run (run 72's crash). Both test files pass (the store test also with
  AddressSanitizer and UBSan).

**Run 74: what to look for.** N4 again on 0101 - 0132 (`patches-applied.txt` up to `0132-smash4-cm-merge-render-nodes.patch`; no bat
changed). The picture should be run 72's: smooth at 60, no choppiness, nothing drawn from another frame. In both probe logs:
- the startup line "[rb] 0132: a restore's put-back merged with what the live frame's scene render added after the live save (on, the
  default) ...";
- the 600-frame "0132:" lines: "merged" near the restores' count; "put back whole" small (each is a frame's scene dropped, as 0131: the
  reason with it: "the live nodes reaching into the save point's part" when the step part shrank across a batch, e.g. at a KO; "a word
  both changed" or "no live save to compare with" shouldn't happen); "a list the live save already held another way" small (a render
  that linked before the step returned: its nodes dropped);
- "presents by the GPU's draws": "right after a restore" with about the same draws avg as "the others" (~230 in a match), "none" no more
  than "put back whole" plus "a list the live save already held another way";
- 0129's draws checked back near run 72's (135 thousand or more per 600 frames in the match);
- 0131's lines as in run 73 ("not run" 0) and no crash past the KOs (0132 keeps 0131's put-back for the save point's part), no desync.
If it is still choppy with "right after a restore" drawing in full, the cause is elsewhere (send the clip and both logs); if "none"
right after a restore is high with "merged" high too, the render's nodes aren't the only words it loses (the 0132 restore lines give
the write pointers: send them).

## Run 74: 0132 crashed after GO (0133)

**What happened.** N4 on the build with 0101 - 0132 (two Cemus over loopback, the host on the C8 tape, the guest live): "Both games
crashed after GO". Both sides wrote a crash report and a minidump at the same game frame (guest 278, host 277), each re-running two
frames (279 .. 280 / 278 .. 279) about 0.2 s after a restore, with identical registers.

**What the reports and logs say** (N4J / N4H probe logs and minidumps; untrusted files read as data only):
- The crash: an access violation on NU::CommandManager's thread (r1 `0x115D6D98`) reading guest `0x00000000`; guest pc `0x036F3C10`,
  lr `0x036DED50`, ctr `0x00E05D44`; r10 `0x3A042A40`, r28 `0x3A042420`, r30 `0x36621E40`, r31 `0x39E40A80`.
- The code (the RPX): `0x036DECC4` is the command manager's execution of a draw node. It binds the node's slots through the render
  context's `[[r30] + 0x64]` (`0x036F3AC4`, the slot binder: slots 0 / 3 / 4, an import call per changed slot) and then walks the node's
  draw items from r28 = `[node + 0xC]` to r27 = `[[node + 0x10] + 0x34]` (the loop at `0x036DED68` .. `0x036DEFF4`, each item's next at
  +0x34), calling each item's object (+0x1C) through `[[object] + 0x3C]` (`lwz r3, 0x1C(r28)`; `lwz r12, 0(r3)` at `0x036DEDAC`).
  `0x036DED50` (lr) is the return from the binder into the walk, where r10 = `[node + 0x10]` is loaded: r10 `0x3A042A40` (half 1 +0x1CC0)
  and r28 `0x3A042420` (half 1 +0x16A0) are the item list's end and an item, both in NU's command buffer. pc `0x036F3C10` is the return
  from the binder's last import call (Cemu's registers are as of that call; ctr `0x00E05D44` is that import's entry in Cemu's trampoline
  area, not data as 0131's note read it). The read of guest 0 is the item's object word, 0, read through at `0x036DEDAC`.
- 0132's restore lines (the first 8 a side): merges at most restores ("the save point's words put back 96 (its part to +0x1e00), the live
  run's words kept 4 ..., the live nodes past it kept (+0x1e00 .. +0xcd40)"); three not merged because the step part shrank ("the scene
  render's nodes past the live save's write pointer reach into the save point's part"); and the guest's frame 250: merged with a live
  save that already held the render (+0xD120), nothing kept, 1124 words of the save point's part put back.
- The minidumps hold Cemu's own memory around the crash, not the guest's command buffer: the item's bytes can't be read.

**The cause.** The draw items the walk follows are built in the half's step part, and the scene render's nodes point at them. 0132's
merge kept the render's nodes (and its links written after the live save) while it put the save point's step part back under them; where
the step part's contents changed between the save point and the live frame (a different allocation sequence: frame 250's 1124 words),
the nodes it kept pointed at other bytes, and the command manager's walk read an object word of 0. The merge's own checks (a word both
sides changed, the render's nodes reaching into the save point's part) look at the half's words, not at what the nodes point to, which
can't be known without walking every node kind: the merge can't be made safe. Not proven byte by byte (the merge at the crash isn't among
the 8 logged, and the dumps don't hold the half); the registers, the code and the logged merges agree, and the test's model shows the
merge's crash with a render allocated before the live save and linked after it.

**0133** (`cemu/README.md`, "0133"):
- **The merge is off by default** (`CEMU_SMASH4_RB_CM_MERGE=1`: 0132's merge, a test only): a restore puts the half back whole as 0131,
  which ran run 73's match with no crash. That alone is safe but brings back run 73's choppy picture, so:
- **The batch's last re-run pass's scene render is made** (`CEMU_SMASH4_RB_LAST_RENDER`, on by default): the kick of the pass that steps K
  again isn't marked a re-run kick, so 0023 doesn't skip its render; it builds the corrected frame K's scene into the half the first live
  pass after the batch hands over, and that present shows it. Its present is owed until the next live kick or a present made while the
  half being built isn't the render's (the batch's last hand-over, which has no scene, doesn't get it). At the restore the live render's
  present is taken back (its nodes went with the put-back); a present of an earlier hand-over still to come keeps its credit. One
  present a live frame, each with a scene: run 73's frames without a scene don't come back.
- **The walk is checked** at `0x036DED68` (each item, the loop's back edge too): an item that isn't readable, is in the other half from its
  list's end, or whose object isn't one (vtable in the game's data, function in the code) ends the walk at its own exit, logged (16); a
  walk over 1M items ends too. A frame's draws lost instead of a crash.
- **The crash note** names the walk and its binder (with r28 / r27 and the guard's counts) when the pc or lr is in them, reads a ctr in
  Cemu's trampoline area as an import, and lists every register holding an address in NU's command buffer with 8 words.
- Tests: `TestLastRender0133` (the model: a draw item per step node, render nodes holding items, the probe's kick / render / present code,
  1495 batches): no bad item or list, no stale present, every frame shown once, with three orders of the command manager's present and
  with renders before or across the live save; 0132's merge in the same model crashes (18 lists into other bytes); the keep off: run 72's
  crash; the last render off: run 73's stale presents. Both test files pass, also with AddressSanitizer and UBSan.

**Run 75: what to look for.** N4 again on 0101 - 0133 (`patches-applied.txt` up to `0133-smash4-last-render-merge-off.patch`; no bat
changed). The picture should be run 72's: smooth at 60, nothing drawn from another frame, no crash after GO or past the KOs. In both probe
logs:
- the startup line "[rb] 0133: a batch's last re-run pass's scene render made ... (on, the default); NU's command buffer at a restore put
  back whole as 0131 (the merge off, the default); the command manager's draw items checked ... (on)" (if it says "skipped as the others"
  or "not checked", a hook is missing: send the log);
- the 600-frame "0133:" render line: "kicked" and "made" and "given" all near the restores' count, "taken back" near it too ("none to
  take back" small), "presents shown while a batch ran" small;
- 0040's line: presents shown ~600 per 600 frames; 0063's presents a second ~59.5 as in runs 72 / 73;
- 0132's line: "merged 0" (the merge off), "presents by the GPU's draws: right after a restore" with about the draws avg of "the others"
  and "none" near 0; 0129's draws checked back near run 72's (135 thousand or more per 600 frames in the match);
- 0131's lines as in run 73 ("not run" 0) and the "0133: the command manager's draw items" line's "lists ended at a bad item" 0 (any
  other count: the logged items say where);
- 0039's draw wait in live passes: the last render's cost lands there (a few ms more a rollback is expected; if 0063's presents a second
  drop well below 59, say so).
If it crashes, the report's 0133 note lists the command buffer registers with their words: send both logs and dumps. If it is choppy
with "right after a restore" drawing in full, send the clip: the cause is elsewhere.

## Run 75: the stage smooth, the fighters choppy (0134)

Run 75: N4 on 0101 - 0133 (two Cemus over loopback). The user: "DK and Mario and their effects look choppy now as opposed to the entire
game", and "the tags looked choppy too". Then the guest crashed at battle frame 1786 (the host saw "the other side left" at 1795 and
didn't crash).

**The clip** (Medal, 488 frames once its duplicates are dropped: 451 gaps of 16.7 ms, 36 of 33.3 ms where the recorder dropped one),
measured frame by frame with template matching (the P2 tag, the stage beside it, Mario's red pixels):
- The stage scrolls smoothly: its shift from frame to frame is steady (e.g. 6.0 / 6.6 / 6.4 / 7.1 / 7.3 px). Mario's body moves with it
  (frames 22 - 43: his screen x +2 - 3 px a frame, about (-4, -7) px a frame against the stage), no jumps.
- The P2 tag above Mario jumps against both. In frames 22 - 43 its x offset from Mario switches between about -22 .. -27 and about
  -38 .. -40 px (16 px), in runs (25 - 27, 29 - 31 and 39 - 43 against 22 - 24, 28 and 32 - 38). In frames 181 - 195 (Mario standing on a
  moving platform, the camera panning (-7, +5) .. (-9, +9) px a frame) the tag's error lies along the camera's motion (across it ~0): the
  tag is drawn with the camera of about 1.5 frames away on most frames and -1 on others, so the jumps are about two frames of the camera's
  motion. With Mario still and the camera still (frames 144 - 180): no jumps. The jumps come where rollbacks happen.
- Mario is the local fighter (his inputs are never predicted), but the camera follows DK, whose inputs are. So a tag drawn by a predicted
  frame's camera, in a corrected frame's picture, jumps exactly like this.

**The logs** (guest r75j, host r75h; 600-frame lines):
- 265 restores by the crash, 1.94 frames a batch, 4 at most. 0133: kicked = made = given = the restores; "presents shown while a batch
  ran" 0; no bad draw item. 0132: right after a restore 242 - 245 draws a present, the others 203 - 220 (presents with a scene, as meant).
- 0039's "calls of lists last built in a re-run pass": 336 by frame 600 and 559 by 1200 (host 334 / 502 / 624), about 1.3 a batch; run 71
  (0129, no last render) had 5 - 18, then 0. 0055: 878 of 1344 lists begun in re-run passes built in the scratch buffer.
- 0057: placeholder words (0xCAFEBEEF) in a display list called at 0x136d0f20 (frame 739, during a batch) and 0x13652ae0 (1227); "placeholder
  words in a pending list just before the restore" at 1626 and at 1786: 0x13650f00+0x1d60 of frame 1784. Host: the list at 0x0E206260
  changing at +0xb9 (12 bytes of position-like floats) in every redirected re-run build; a call with placeholders at 1100.
- 0131: "not run 2" on the guest (a node at the half's +0x140 with the write pointer at +0x140 / +0x160, 0.3 ms after a restore: the guard
  doing its job, one frame's draws lost); host "not run" at 1143 / 1586 / 1604.

**The crash**: an access violation on the GPU thread at Cemu.exe+0x36a2e4 reading 0x7ffa0b03d858, then one reading 0x48 on another
thread and abort(). RDI 0x00000000EFBEFECA (0xCAFEBEEF as read) and R14 0x40024: run 50's P116 and run 51's P120 register for register
(`cemu/README.md`), Latte's command processor indexing a table with a placeholder word of a display list. Every frame of the stack is
Cemu.exe: not Medal's capture hook. 90 ms after a restore, with 0057's pending list holding placeholders just before it.

**The cause** (the mechanism from the code and these counts; the link to each jump in the clip inferred): the logic thread's draw side
of frame f builds its display lists (the effects and the tags: ~6 GX2 draws a live frame) into NU's arena f % 3 (0x135D0EE0 / 0x13650F00
/ 0x136D0F20) and into the list at 0x0E206260. At a restore the live lists of K - 2 and K - 1 are pending; in batches under 4 frames
(0057's auto) a re-run pass's list over a pending one is built in 0055's scratch buffer, on the rule "nothing reads a re-run pass's
lists". 0133 broke that rule: the batch's last re-run render is made and presented, and its nodes call the lists of the draw side before
its kick (frame K - 1, always over the pending K - 1 list, so always redirected) at their arena addresses. Those still hold the live
K - 1 list, built on the predicted inputs (the camera following the predicted DK), with the re-run passes' own writes past the redirect
on top (0057's H2: the game's placeholder blocks, filled only by renders that are made). So the corrected frame's stage and bodies were
shown with the predicted frame's effects and tags (0039's ~1.3 such calls a batch), and a list whose placeholders no render filled could
reach the GPU (the crash). Not ruled out: something else on the render side read from another frame; 0134's counters say which.

**0134** (`cemu/README.md`, "0134"): **`CEMU_SMASH4_RB_LAST_LISTS`** (on by default; needs 0133's last render): the lists the batch's last
re-run pass begins (its draw side and its step) are built in place, as a live pass's, over the pending list: what the presented render
calls is that pass's own list, filled by that render. The command manager's calls into pending lists during the batch keep 0057's
copies; 0131's put-back and 0133's last render (no merge) unchanged. A 600-frame "0134:" line counts, after each batch, the calls into a
list the last pass built in place and into a list a re-run pass left in the scratch buffer (its arena holding another frame's list), and
the presents with each; the first 8 such calls are logged; the crash note flags a host register holding 0xCAFEBEEF. `=0` / `off`: 0133's
redirect, counted the same way.

Tests: `TestLastLists0134` (draw sides' lists in the arenas by frame and in a fixed list, each with a header (frame, build, version:
predicted live, corrected re-run) and a placeholder block the game writes through its own pointer and the made render fills; the
probe's redirect, pending lists, kick, render and present; 3000 frames, rollbacks of 1 - 4 frames, 2004 batches): with 0134 no presented
render calls another pass's list or a placeholder; with `LAST_LISTS=0` (0133) 1497 of the 2004 batches' first presents call the predicted
frame's lists (the batches under 4 frames), 1025 with placeholders, and the probe's counts match the model's; no last render: none. Both
test files pass, also with AddressSanitizer and UBSan.

**Run 76: what to look for.** N4 again on 0101 - 0134 (`patches-applied.txt` up to `0134-smash4-last-pass-lists-in-place.patch`; no bat
changed). The picture should be run 73's smoothness with run 74's scene every frame: the tags and effects moving with the fighters, no
crash. In both probe logs:
- the startup line "[rb] 0134: the display lists of a batch's last re-run pass built in place: the render 0133 makes calls them after
  the batch, ... (on, the default)" (if it says "scratch buffer", "0055's redirect off" or "no last render made", send the log);
- the 600-frame "0134:" line: "built in place over a pending list" > 0 (about 2 a batch of under 4 frames), "left in the scratch buffer"
  0; after the batches, calls into "a list the last pass built in place" > 0 and into "a list a re-run pass left in the scratch buffer"
  0 (or near it), presents after a batch "calling another frame's" 0 and "later presents calling another frame's" 0; no "[rb] 0134: a
  display list a re-run pass built in the scratch buffer called after its batch" lines;
- 0039's "calls of lists last built in a re-run pass": now the last pass's own (expected about one a batch: not a fault any more; the
  0134 line says which they are);
- 0057's "placeholder words in a display list called" none; 0133's and 0132's lines as in run 75; 0131's "not run" rare.
If the tags still jump: the 0134 line says whether the presents called another frame's lists; if they didn't, the cause is elsewhere on
the render side (send the clip and both logs). If it crashes, the crash note says whether a register held 0xCAFEBEEF.

## Run 76: the fighters a frame behind after the deep batches (0135)

Run 76: N4 on 0101 - 0134. The user: "N4 still looks choppy but there was no crash and I didn't feel any delay"; after copying the host's
shader cache to the guest, "the characters and effects are still choppy". Both sides ended at battle frame 3821 / 3822 with no desync.

**The logs.** 0134 works as meant on both sides: "left in the scratch buffer 0", no present calling another frame's list, no placeholder.
Batches 262 / 442 / 418 / 445 / 448 / 427 per 600 frames (host 252 / 445 / 424): a rollback on about 3/4 of frames. 0063: 600 presents
per 600 frames, 59.04 a second. 0131 "not run" 8 times (the guard).

**The clip** (the guest's: Mario local; 172 frames, 158 gaps of 16.7 ms and 13 of 33.3 ms), measured frame by frame:
- The match timer (its hundredths read on every frame by glyph clustering, its seconds unwrapped) gives 182 game frames over 184 vsyncs:
  one repeat and one skip (clip frames 66 - 67); every other difference is a pair (two frames in one gap, one in the next) where the
  recorder's own timing slipped. The pacing is right.
- The stage scrolls smoothly (frame-to-frame template matching, steady 1 - 3 px a frame, the 33 ms gaps showing double steps).
- The P2 tag (visible in clip frames 0 - 18 and 139 - 171) moves steadily (+3 .. +3.5 px a frame in x in 152 - 171), except at clip
  frames 162, 165 and 168, where it moves -1 / -1 / -0.5 (it stands about a frame's motion behind) and +6 on the next. Mario's body (his
  red pixels) does the same on the same frames. The stage doesn't.
- Matched with the guest's checksum log through the timer (the V lines: the timer counts from session frame 220, a 60 s match, so the
  session frame is 220 + 3600 - the frames left, within one or two): in 1126 - 1145 every frame has a batch, of 2 frames except at
  K + 1 = 1137, 1140 and 1143 (4 frames); the lag frames are 1136, 1139 and 1142, the presents right after those three. The 10 frames
  1126 - 1135 (batches of 2 on every frame) show none. Near the other batches of 4 in the tracked stretches (978 / 979, 1125) the tag's
  motion jumps too.
- So it isn't the pacing (the stage and the timer are right on every frame) nor the rollback rate as such (2-frame batches on every frame
  look clean): the presents after the batches of 4 frames show the fighters about a frame behind. The user's "the characters and
  effects" (not the stage) fits.

**Why only the deep batches** (inferred): the one path the probe takes for batches of 4 frames or more, and not for shorter ones, is
0057's `CEMU_SMASH4_RB_DL_REDIRECT=auto`: every re-run pass builds its display lists in place, the first one (the draw side of K - 4)
over the arena of the pending live K - 1 list; in a shorter batch the earlier passes over a pending list are redirected and (0134) the
last one is built in place. 0123 / 0124's added frame and 0058's ring copy behave the same at both lengths. The mechanism isn't known:
Mario's body is drawn by the scene render thread, not by those lists, so whatever carries the lag is something else those in-place
passes touch (or their order against the render). Run 77 tests the inference.

**The rollback rate** (not changed): N4's link is simulated at 50 ms +- 10 each way with an input delay of 2, so most frames run on a
prediction, and every such frame is re-run: the pad record carries its frame's low 6 bits as a tag (0125: how the probe tells a
prediction) and GekkoNet compares whole records, so a prediction never matches. The two recordings (the same inputs on both sides) show
the records changed (tag aside) on 1309 of 3821 frames for port 1 (the C8 tape) and 358 for port 2 (the user): a tag that only changes
with the input would cut the rollbacks to at most a third (guest) and about a tenth (host). Not done here: it changes how predicted
frames are told apart and closed in the checksum log, and run 76 shows that 2-frame batches on every frame look clean. The shader
cache: the guest compiled shaders during play (497 cached against the host's 3563); copying the host's cache didn't change the chop.

**0135** (`cemu/README.md`, "0135"): `CEMU_SMASH4_RB_DL_REDIRECT` defaults to on (the redirect at every depth, the last pass in place
by 0134): a deep batch builds as a 2-frame one does. `auto`: 0057's. A 600-frame "0135:" line counts the batches by length (1 / 2 / 3 /
4+), those built in place by auto, and the presents after them by length, calling the last pass's own lists. Tests: `TestDepth0135`
(0134's model, 2004 batches, 507 of 4 frames): with 0135 no earlier re-run pass writes over a pending list where it lies and every
present after a batch is counted as calling the last pass's own lists; with auto, 2535 such writes in the deep batches. The model holds
no fighter data, so the lag itself isn't reproduced: the clip and the log are the evidence. Both test files pass, also with
AddressSanitizer and UBSan.

**Run 77: what to look for.** N4 again on 0101 - 0135 (`patches-applied.txt` up to `0135-smash4-redirect-every-depth.patch`; no bat
changed). The characters, their tags and effects should move as smoothly as the stage; no crash. In both probe logs:
- the startup line "[rb] 0135: a batch's re-run passes' display lists over a pending one built in the scratch buffer at every depth, the
  last pass's in place (on, the default) ..." (if it says "built in place in batches of 4 frames or more", the setting is `auto`);
- the 600-frame "0135:" line: batches by length (4+ about a tenth of them, as in run 76), "built in place by 0057's auto 0", presents
  right after them calling the last pass's own lists near their count at every length (minus the batches with no pending list);
- 0134's line as in run 76 (another frame's 0); 0057's "batches built in place 0"; no new placeholder or crash lines.
If the fighters still lag on single frames, send a clip with the timer in view (it lets the frames be matched to the log): then the
in-place passes weren't the cause and the next step is the fighters' render data across a deep batch. If it crashes, send both logs.

## Run 77: both fighters choppy on both sides (0136)

Run 77: N4 on 0101 - 0135 (0135's redirect at every depth on by default). The user: "Both characters appeared choppy for both the host
and the guest. There was no desync but I closed the game early". The files sent (log.txt, smash4_probe.log, smash4_checksums.log,
smash4_net_replay.bin, smash4_net_result.txt) are the guest's: the probe log's side is `join` (port 2, UDP 7001, its pad kpad1, the C16
tape's), and the result reads "ended at battle frame 2039: the other side left (or sent nothing for 5000 ms)".

**The logs.**
- 0135 as meant: "built in place by 0057's auto 0" in every 600-frame line; 0134's "another frame's 0", no placeholder word, no crash
  line. The pacing as in run 76 (600 presents per 600 frames, 59.0 - 59.2 a second). So nothing points at a regression from the redirect
  at every depth, and 0134 isn't fighting it (its "left in the scratch buffer 0", every last pass built in place).
- Batches per 600 frames 251 / 367 / 379 (a batch on 63 % of frames; run 76's guest about 73 %); by length 2 / 4 only (0123's even
  passes): 185 / 66, 307 / 60, 284 / 95 (4-frame 20 % over the match; run 76 about a tenth). The checksum log's K lines: 1166
  batches, 932 of 2 frames and 234 of 4, the gaps between them mostly 1 - 3 frames.
- The presents right after a batch calling the last pass's own lists (0135's count): 2-frame 128 / 185, 196 / 307, 171 / 283 (60 - 69 %;
  run 76 83 - 91 %); 4-frame 53 / 66, 37 / 60, 22 / 95. 0135 counts a present as "own" only when it called one of the last pass's lists;
  the rest called another list or none: not told apart (0136 counts it).

**Why both fighters, on both sides.** The local fighter is choppy too, and its inputs are never predicted on its own side: a
correction changes only the other fighter's past. What both fighters share is the batch itself (a restore, the re-run passes, the
present right after), and it comes on most frames: 63 % here. Run 76's reading ("2-frame batches on every frame look clean") rested
on one 10-frame stretch of its clip; the whole-match reports of runs 73 - 77 all say choppy. So the evidence points at the rate (how often
a batch's present is shown) rather than at what 0135 changed: run 77's 4-frame share is twice run 76's, and the chop is on both fighters
at once.

**Why the rate is that high** (established): 0125's pad record carries its frame's low 6 bits as a tag (flags bits 2 - 7) so the probe can
tell a frame run on a prediction (GekkoNet repeats the last record received, which carries the old frame's tag). GekkoNet's
`InputBuffer::AddInput` compares whole records with `memcmp`, so a prediction never matches and every frame run on one is rolled back.
The recording (the confirmed records of both ports, decoded): tag aside, port 1's record (the host's C8 tape) changes on 46 % of
frames, port 2's (the user's Mario) on 4 %. 43 % of the guest's batches re-ran records that were right all along (run 76's host, which
predicts port 2: about 80 %).

**0136** (`cemu/README.md`, "0136"): `CEMU_SMASH4_NET_TAG=input` (the default) takes the tag out of the records, so only a real
misprediction rolls back. The probe then can't tell a prediction from a record (a filler past its side's delay still says so): every
frame closes its G line when it runs; a correction bringing other records takes the G line again of each frame it re-runs from the
first with other records on (compare_checksums keeps a frame's last G line); frames re-run before it are compared with their first run
as before. The match's end is decided once its frame is final (window + 2 frames later), so a game set seen on a prediction doesn't end
the session. The hello says `tag=input`; a side or a recording of the other mode is refused. `frame`: 0125's tag, for the A/B
(`N4T_host.bat` / `N4T_join.bat`). Counted: `[net] 0136:` at the start; every 600 frames `[net] ... 0136:` (corrections bringing other
inputs / the same, G lines taken again, match ends held) and `[rb] ... 0136:` (the presents right after a batch: the last pass's own
lists, other lists only, none; the other presents: some list, none).

Tests: `TestGame0136` (two processes over loopback, 20 ms +- 6, 3 % lost, the guest tapping a button for one frame every 7), both
modes: the same 168 frames and the same final G lines on both sides and across the modes; frame 101 / 104 loads (33 / 77 bringing
only the tag), input 61 / 28 (none). A first version took the G line again only for the frames whose own records changed: after a
one-frame tap the next frame's records match the prediction again but its state doesn't, and 20 final G lines differed; fixed and
kept as the test's case. The match's end held to `N - 8` in input mode. Replays of the input recording (plain, mispredicting both ports);
the modes' refusals. Both test files pass, also with AddressSanitizer and UBSan.

Confidence: high that 0135 didn't regress and that the batches carry the chop; medium that fewer batches is enough to make it smooth
(the render path of a batch's present isn't understood; the new `[rb] 0136:` count is for that). If input mode is smooth and frame mode
choppy, the rate was it; if both are choppy at about the same batch rate per side, the next step is the present after a batch.

**Run 78: what to look for.** The build with 0136 (Actions run 47803163279, artifact 16054110505; `patches-applied.txt` up to
`0136-smash4-net-input-tag.patch`). Two sessions on the
same two Cemus, through the victory screen:
1. N4 (`N4_host.bat`, then `N4_join.bat`: CEMU_SMASH4_NET_TAG=input). Smoothness of DK and Mario in each window.
2. N4T (`N4T_host.bat`, then `N4T_join.bat`: =frame, run 77's behaviour). The same.
Send both sides' files of both sessions (N4H_ / N4J_ / N4TH_ / N4TJ_) and, if either looks choppy, a clip with the timer in view. In the
probe logs:
- `[net] 0136: the pad records carry no frame tag (CEMU_SMASH4_NET_TAG=input, the default) ...` (N4T: `... carry their frame's tag`);
- the 600-frame `[net] ... 0136:` line: in N4, "the same inputs 0", G lines taken again about as many as the frames re-run; the batches
  (0135's line) far fewer than run 77's (the host's on a few percent of frames, the guest's under half); in N4T, "the same inputs" most
  of the corrections;
- the `[rb] ... 0136:` line: after a batch, how many presents called no list at all;
- the end: "ended ... with no desync" on both sides, the E line of the match end (in N4 with "0136: seen at its close, decided at the
  live save of frame ...").
`compare_checksums.py` over N4H_ / N4J_ checksum logs should find no differing G line.

## Run 78: DK still choppy, Mario better (0137)

Run 78: N4 on 0101 - 0136 (`CEMU_SMASH4_NET_TAG=input`, the default); N4T wasn't played. The user: "Mario was somewhat less choppy but
DK seemed about the same as before". Both sides' files came (the guest's N4J and the host's N4H: smash4_probe.log, smash4_checksums.log,
smash4_net_replay.bin, smash4_net_result.txt; both log.txt files stop at about 5.9 KB, Cemu's own log, not needed) and one clip. Both
results: "ended at battle frame 3828 with no desync: the match ended".

**The logs.**
- 0136 as meant: corrections bringing the same inputs 0 on both sides; corrections bringing other inputs 1030 on the guest (27 % of
  the frames; run 77 63 %) and 391 on the host (10 %); G lines taken again 607 / 252; the match's end held until final once on each
  side. Pacing 59.7 (guest) and 60.1 (host) presents a second.
- `[rb] 0136:` the presents right after a batch called the last pass's own lists 935 times on the guest, other lists only 95, none 0
  (host 350 / 41 / 0); every other present called some list. So no present after a batch is empty.
- What the corrections were (the recordings against the K lines; the recording's frame is the session's - 2): every guest batch has
  port 1's records changing (DK, the host's C8 tape, an analog stick): buttons or kind 314, the stick only 716 (the largest change under
  0.01 145, under 0.05 112, under 0.2 221, more 238). Every host batch has port 2's (Mario, the guest's live pad): buttons 146, the stick
  by 0.2 or more 245 (a stick that jumps). Each side predicts the other player only, as it should.
- Did they matter: a G line taken again after the batch differs from the frame's first for 215 of the guest's batches (21 %) and 133
  of the host's (34 %). The tape's small stick moves (under 0.05: a quarter of the guest's batches) almost never change the state.

**The clip** (Medal, 1134 frames passed through as recorded, the in-game timer as the clock). It's the guest's window: Mario is the
fighter under the P2 tag and the local one. The stage and the camera (its scroll, measured on the bottom rows) are smooth. Per frame,
lined up with the guest's K lines by the timer: at the present right after a batch the fighters are now and then a frame behind; Mario
holds still on 24 % of those presents against 8 % of the others, also for batches that changed nothing. DK's marker could be tracked on
too few frames for a share of his own.

**Why Mario got better and DK didn't.** On the guest Mario is local and never predicted; what he shared with DK in run 77 was the
batch's present, on 63 % of frames, now 27 %. DK is the guest's remote fighter: each of the guest's batches is one of his inputs
arriving late, and the 21 % that change the state move him back on top of the stall. So the batches that are left are all DK's, and
DK looks the same. (The host's window, not clipped, would show the mirror: Mario corrected, DK local.)

**Why there are still that many**: the link. N4's simulated link holds each packet 50 ms (+- 10) each way, about 3.5 frames, and the
input delay is 2 frames: an input reaches the other side after its frame ran on a prediction (the last input repeated), and the tape's
stick moves on 46 % of the frames (run 77's count), so the prediction is often wrong. The fix is to give the input time to arrive: an
input delay of the one-way trip.

**0137** (`cemu/README.md`, "0137"): `CEMU_SMASH4_NET_DELAY=auto` (the default). When the prediction window opens (about frame 150,
before the countdown's end) each side sets its own delay to `ceil(GekkoNet's average round trip / 2 / 16.7 ms)`, at least 2 and at
most `CEMU_SMASH4_NET_DELAY_MAX` (4), with `gekko_set_local_delay` (GekkoNet repeats the side's last input over the frames added and
drops the next old-delay's worth of local inputs once; the tape record is read for frame + delay, so the tape keeps its frames). About
4 on N4's link. A number fixes the delay: `N4F_host.bat` / `N4F_join.bat` keep 2 for the A/B. Counted: `[net] 0137: input delay ...`
at the decision (the round trip, its jitter, the one-way trip in frames, raised or kept) and every 600 frames `[net] ... 0137:` (the
delay; corrections by what the other inputs changed, each with how many changed the state; G lines taken again / differing; rollbacks
by frames re-run), so run 79 has per side, live, what the recordings had to be decoded for here.

Tests: `TestGame0137` (two processes over loopback, 50 ms +- 10, 1 % lost: N4's link; the guest tapping), fixed 2 and auto: the same
188 frames and final G lines on both sides; loads 66 / 23 fixed, 1 / 6 auto (delay 4, decided at the window's opening, frame 60 in
the test); the counters add up; the auto recording replays. Both test files pass, also with AddressSanitizer and UBSan.

Confidence: high on the numbers and that the remaining batches are the other side's real input changes arriving late; medium on how
much smoother fewer batches make DK (the stall at a batch's present is still not understood; its rate is what 0137 cuts). If N4 (auto)
is smooth and N4F (2) choppy, it was the rate; if N4 is still choppy with batches on a few percent of frames, the next step is the
present after a batch itself.

**Run 79: what to look for.** The build with 0137 (Actions run 47895679792, artifact 16094819636; `patches-applied.txt` up to `0137-smash4-net-auto-delay.patch`). Two sessions on
the same two Cemus, through the victory screen:
1. N4 (`N4_host.bat`, then `N4_join.bat`: the delay auto). DK and Mario in each window; how Mario feels to play (about 4 frames of
   delay plus the simulated link: late, snapping, stuttering?).
2. N4F (`N4F_host.bat`, then `N4F_join.bat`: the delay fixed at 2, run 78's). The same.
Send both sides' files of both sessions (N4H_ / N4J_ / N4FH_ / N4FJ_) and clips of both windows with the timer in view (or say which
window a clip is). In the probe logs:
- `[net] 0137: input delay 4 at frame ... (CEMU_SMASH4_NET_DELAY=auto, at most 4): GekkoNet's round trip ... ms ...; raised from 2` on
  both sides in N4 (N4F: the 600-frame line says `2 (fixed)`);
- the 600-frame `[net] ... 0137:` line: the corrections by kind and how many changed the state, per side; the batches (0135's line)
  far fewer in N4 than in N4F;
- the end: "ended ... with no desync" on both sides; `compare_checksums.py` over the two sides' logs finds no differing G line.

## Run 79: N4F and N4T both choppy (0138)

Run 79 on 0101 - 0137: N4F (`N4F_host.bat` / `N4F_join.bat`: the delay fixed at 2, the input tag) and N4T (the frame tag; 0137 keeps the
delay at 2 there), not N4 (auto). Both sides' files of both, and a clip of N4F's guest window. The user: "N4F was still choppy", "N4T was
also choppy". Results: N4F "ended at battle frame 3828 with no desync", N4T "ended at battle frame 3821 with no desync".

**N4F reproduces run 78** (the same build path, the delay 2): corrections bringing other inputs 1030 on the guest (run 78: 1030) and 394
on the host (391), the same inputs 0, G lines taken again 620 / 239 (607 / 252), the match's end held once on each side. 0137's
counters, per side:

| | buttons | stick < 0.01 | < 0.05 | < 0.2 | more | changed the state | rollbacks 1 / 2 / 3 / 4+ |
|---|---|---|---|---|---|---|---|
| guest (DK predicted) | 234 (36) | 262 (16) | 160 (24) | 232 (47) | 142 (38) | 161 of 1030 (16 %) | 436 / 569 / 24 / 1 |
| host (Mario predicted) | 165 (21) | 0 | 0 | 0 | 229 (95) | 116 of 394 (29 %) | 165 / 219 / 10 / 0 |

Presents right after a batch: the last pass's own lists 833 / other lists only 197 / none 0 (guest), 348 / 46 / 0 (host); late presents
96 / 106; GekkoNet's stalls 189 / 193.

**N4T** (frame tag): the guest 2512 corrections (1542 only the tag), re-running 4700 frames; the host 2447 (2163 only the tag), 4114 frames;
by depth 781 / 1291 / 424 / 16 and 1002 / 1233 / 203 / 9. Presents after a batch 2124 / 388 / 0 and 2081 / 366 / 0. So N4F re-ran 2.8x
(guest) and 6.5x (host) fewer frames than N4T and the user saw both choppy: at these rates fewer batches isn't enough. N4 (auto, about 4
frames of delay) takes them to near zero; N4K (below) tests the other explanation.

**The clip** (12.5 s, N4F): the guest's window (the overlay: "connected to 127.0.0.1:7000: this side is port 2 on kpad1"); the timer
0:54.16 to 0:41.80 (read per frame from its centiseconds, battle frames about 570 - 1310); Medal kept 677 of about 747 frames (72 gaps
of 33 ms). The game repeated one frame in the clip; no frame froze whole. Around the guest's batches (K lines lined up by the timer), the
camera's step departs from its neighbours' by over 2 px on 14 - 15 % of the presents right after a batch against 8 % of the others. Mario's
P2 tag was too noisy to separate his steps; DK was KO'd at the clip's start and off screen for most of it.

**N4TJ's log.txt (489 KB, the others 5.9 KB)**: 25 "Detected error in GPU command buffer" dumps, each walking on 4 bytes and printing the
buffer: 16 in the display list 0x136D1920 - 0x136D24C0, then 9 in 0x13651900 - 0x13653840, about 35 and 38 s into the battle. Both lists are
in NU's display-list arenas (blocks 0x136D0F20, 0x13650F00): the class 0019 counts. The probe's "a display list called ... not a packet"
lines: N4TJ 15 (frames 843 - 3658, all while re-running), N4TH 2, N4FH 1, N4FJ 0 (run 78: 0 / 0). They go with frame mode's rate and depth;
nothing in 0137 touches drawing; no crash.

**0137 in both modes**: N4F's 600-frame line says `input delay 2 (fixed)`; N4T's decision line `input delay 2 kept at frame 240
(CEMU_SMASH4_NET_TAG=frame ...)`. That frame shows the first fault: the window opens at RB_FROM, frame 240, after GO (about 220), so `auto`
would have raised the delay after GO and lost 2 of the player's inputs. The second: N4T's corrections bringing only the tag were counted as
buttons (N4TH: 2283, 2163 of them only the tag).

**0138** (`cemu/README.md`, "0138"):
- The delay is decided at the session's first frames (window 0 or not) once GekkoNet has a round trip, at most 60 frames after the first
  try: before GO. The test: decided at frame 15, the window opening at 60.
- A correction bringing the same records has its own count (`the same records (the frame tag only) N`), and in frame mode the line says
  the state counts are none by design.
- **N4K** (`N4K_host.bat` / `N4K_join.bat`, logs `N4KH_` / `N4KJ_`): N4 (the delay auto) with run 72's draw path:
  `CEMU_SMASH4_RB_CM_KEEP=0`, `CEMU_SMASH4_RB_LAST_RENDER=0`, with 0131's node guard and 0133's walk check on
  (`CEMU_SMASH4_RB_CM_GUARD=1`). The guards hook exactly run 72's crash path (the group node's child call, `0x03731404` .. `0x0373141c`) and
  run 74's (the draw-item walk, `0x036DED68`), whatever the keep says. Said at start: `[rb] 0138: the draw path: run 72's (N4K: ...)`.
  The model (`TestKeepOff0138`): 1500 frames, a correction at every update, 30 layout changes: 1500 presents for 1500 frames, none stale
  or repeated; 80 raw-data nodes stopped by the guard (without it: run 72's crash), 1412 nodes of another frame or kind let through
  (wrong draws in re-run passes, not presented), nothing run that isn't a node or an item.

**Run 80: what to look for.** The build with 0138 (Actions run 47903889429, artifact 16099057388; `patches-applied.txt` up to `0138-smash4-delay-before-go-n4k.patch`). Two sessions on
the same two Cemus, through the victory screen:
1. N4 (`N4_host.bat`, then `N4_join.bat`: the delay auto, the default draw path). DK and Mario in each window; how Mario feels (about 4
   frames of delay).
2. N4K (`N4K_host.bat`, then `N4K_join.bat`: the delay auto, run 72's draw path with the guards). The same, and whether it gets past DK's
   KOs.
Send both sides' files of both sessions (N4H_ / N4J_ / N4KH_ / N4KJ_), and a clip of either window with the timer in view (saying which). In
the probe logs:
- `[net] 0137: input delay 4 at frame ... (... at most 4): GekkoNet's round trip ... ms ...; raised from 2`, at a frame before 220;
- the 600-frame `[net] ... 0137:` line: corrections far fewer than N4F's (1030 / 394);
- N4K: `[rb] 0138: the draw path: run 72's (N4K ...)` at start; every 600 frames 0131's line (`not run N`: stale nodes the guard stopped)
  and 0133's (`lists ended at a bad item N`); the first 16 stops logged with their frame; a crash or not past the KOs (a crash writes a
  report and the result file says so);
- the end: "ended ... with no desync" on both sides.
If N4 is smooth, the batch rate was it; if N4K is smooth and N4 isn't, the put-back's draw path is; if neither, the cause is elsewhere.

**Run 80's result: both smooth (the user: "Both tests were smooth").** The batch rate was it: 0137's delay, decided before GO by
0138, is the fix; the default draw path is fine and stays the default (N4K's path is not needed).
- All four sides: "ended at battle frame 3828 with no desync: the match ended". No crash (the only "CRASH REPORT" text is the start
  line saying reports are on).
- The delay: N4 `input delay 4 at frame 3` (host) / `frame 4` (join), round trip 116 ms; N4K at frames 15 / 17, round trip 101 ms.
  All before GO (about 220), so no input is lost.
- Corrections (the last 600-frame line):

  | side | buttons | stick, more than 0.2 | rollbacks re-running 1 / 2 / 3 / 4+ frames |
  |---|---|---|---|
  | N4H | 205 | 115 | 317 / 3 / 0 / 0 |
  | N4J | 1 | 0 | 1 / 0 / 0 / 0 |
  | N4KH | 2 | 0 | 2 / 0 / 0 / 0 |
  | N4KJ | 6 | 1 (+14 smaller stick changes) | 21 / 0 / 0 / 0 |

  N4F (delay 2) had 1030 / 394. Rollbacks are now nearly all one frame deep.
- 0133's walk check: 44913 (N4H) / 19073 (N4J) / 18673 (N4KH) / 38133 (N4KJ) draw items checked, 0 lists ended at a bad item.
  N4K's 0131 keep off: no saves and no restores of the command buffer, as configured.
- Presents (N4H): 600 per 600 frames at 58-60 a second, 2-6 late (over 20 ms) per 600 frames, none within 2 presents of a restore.

Next: stage 3 (two PCs), below; the user has one PC, so run 81 takes stage 3's worse links onto the simulated one first.

## Run 81: worse links on one PC (N5A / N5B / N5C)

No new patch: the 0138 build, three new pairs of bats (`cemu/phase3/N5A_*.bat` .. `N5C_*.bat`). Each is N4 (the delay auto, at most 4,
the default draw path) with a worse `CEMU_SMASH4_NET_SIM` on both sides (each side's own sends; the ping is about twice the
latency):

| session | `CEMU_SMASH4_NET_SIM` | ping | stands for | expected |
|---|---|---|---|---|
| N5A | `75,15,1` | ~150 ms | a far opponent | one-way ~4.5 frames: the delay capped at 4, most rollbacks 1 frame, some 2 |
| N5B | `100,25,2` | ~200 ms, jitter | another continent, busy Wi-Fi | one-way ~6 frames: the delay at 4 leaves 2-3 frame rollbacks (window 6 holds them) |
| N5C | `50,10,5` | ~100 ms | bad Wi-Fi (5 % lost) | run 80's delay; the lost packets' frames rolled back deeper now and then |

The same steps as run 80 (`N5A_host.bat` then `N5A_join.bat`, Mario by hand in the guest's window, through the victory screen), one
session after another. Logs `N5AH_` / `N5AJ_` .. `N5CJ_`. What to look for: how Mario feels and whether DK snaps in the guest's
window in each; in the logs the decision line (`input delay 4 at frame ...`, the round trip), the 600-frame line's rollbacks by depth
(1 / 2 / 3 / 4+) and corrections, 0063's late presents, the result line. If N5B feels laggy but smooth, the next lever is
`CEMU_SMASH4_NET_DELAY_MAX` (up to 8: more delay, fewer and shallower rollbacks); if it stutters, the rollback depth is.

**Run 81's first build: the join bats closed at once.** Their "no portable folder" block (`if not exist ... ( ... )`) had an echo
ending `"Run 81" (set-up: "Run 70").`: cmd reads the block before running it, the unescaped `)` ended it there, and the bat failed to
parse. Fixed (`^(` / `^)`) and rebuilt. `tools/bat_paren_check.py` flags any unescaped bracket in an echo inside a block (240 bats: 0;
the broken one: caught), and the workflow runs it before building.

**Run 81's result** (the rebuilt bats, 171fe75; both sides' files of all three, and two clips of the guest's window). The user: N5A
"slightly jittery but controlled fine and looked mostly fine outside of slight choppiness for DK/Mario"; N5B "more jittery and choppier
but still controlled fine but looked a bit more off"; N5C "seemed completely normal".
- All six sides: "ended at battle frame 3828 with no desync: the match ended". No crash.
- The delay (0137 auto, `ceil(rtt / 2 / 16.7 ms)`, at most 4):

  | session | round trip host / join | one-way, frames | delay host / join |
  |---|---|---|---|
  | N5A | 148 / 153 ms | 4.44 / 4.59 | 4 / 4 (capped; 5 wanted) |
  | N5B | 180 / 221 ms | 5.40 / 6.63 | 4 / 4 (capped; 6 / 7 wanted) |
  | N5C | 100 / 104 ms | 3.00 / 3.12 | 3 / 4 |

- Rollbacks by the frames re-run (1 / 2 / 3 / 4+) and the 0063 presents that came late (over 20 ms after the one before), summed over the
  600-frame lines from 1200 on (the first line holds the loading):

  | side | rollbacks 1 / 2 / 3 / 4+ (at frame 3600) | late presents | of them within 2 presents of a restore |
  |---|---|---|---|
  | N5AH | 166 / 114 / 13 / 0 | 12 | 4 |
  | N5AJ | 493 / 181 / 18 / 0 | 15 | 8 |
  | N5BH | 62 / 103 / 97 / 94 | 69 | 62 |
  | N5BJ | 184 / 241 / 211 / 110 | 70 | 61 |
  | N5CH | 157 / 8 / 2 / 0 | 11 | 1 |
  | N5CJ | 106 / 10 / 1 / 0 | 10 | 0 |

  (Run 80's N4H: 317 / 3 / 0 / 0.) N5C's 5 % loss barely shows: its rollbacks are run 80's, a few deeper ones aside (the lost packets'
  inputs come with a later packet).
- **The clips** (Medal's file times against the logs': 04:50 = N5A's end, 20.6 s; 04:54 = N5B's end and the results, 35.4 s): the
  guest's window. Medal drops repeated frames, so its 33 ms gaps (N5A 147 of 994, N5B 40 of 531 in the battle) are its capture's, as in
  run 79's clip; no stall in either. The choppiness is the fighters' own movement: a rollback 3-4 frames deep moves the remote fighter
  where the real inputs put it, and re-running that many frames makes the present after it late (N5B: 60 of its 70 late presents are
  next to a restore).
- So: at a one-way trip over the delay cap, the frames the delay doesn't cover become rollback depth. The lever is the cap:
  `CEMU_SMASH4_NET_DELAY_MAX` (up to 8) lets `auto` pick 5 for N5A and 6 - 7 for N5B, which takes the rollbacks back to 1 - 2 frames
  at the cost of 1 - 3 frames more input delay.

## Run 82: the delay cap raised (N6A / N6B)

No new patch: the 0138 build, two new pairs of bats (`cemu/phase3/N6A_*.bat`, `N6B_*.bat`, made from N5A / N5B): the same simulated
links with `CEMU_SMASH4_NET_DELAY_MAX=8` on both sides, so 0137's `auto` sets the whole one-way trip as the delay (GekkoNet's input
buffer holds 128 frames; the delay plus the window 6 fit):

| session | `CEMU_SMASH4_NET_SIM` | ping | the delay expected (run 81) |
|---|---|---|---|
| N6A | `75,15,1` | ~150 ms | 5 (4) |
| N6B | `100,25,2` | ~200 ms, jitter | 6 - 7 (4) |

The same steps as run 81 (`N6A_host.bat` then `N6A_join.bat` in Cemu_guest, Mario by hand in the guest's window, through the victory
screen), then N6B. Logs `N6AH_` / `N6AJ_` / `N6BH_` / `N6BJ_`. What to look for: DK and Mario smooth in the guest's window (run 81:
jittery in N5A, more in N5B), and how much later Mario answers (1 - 3 frames more than run 81). In the logs: the decision line (`input
delay 5` / `6` / `7 at frame ...`), the 600-frame line's rollbacks by depth (expected mostly 1 - 2 frames, against N5B's 184 / 241 / 211 /
110) and 0063's late presents next to a restore (N5B: 61 - 62). If they're smooth but Mario feels too late, the trade-off between the
two is a setting for the user to choose (a lower cap: less delay, more rollback).

**Run 82's result** (both sides' files of N6A and N6B). The user: "N6A and N6B were very smooth visually but the input delay was high.
The reason for people to use rollback over delay exclusively is to have as low input delay as possible with game smoothness intact
when possible."
- All four sides: "ended at battle frame 3828 with no desync: the match ended". No crash.
- The delay (0137 auto, at most 8), decided at frames 3 - 8, before GO:

  | side | round trip | one-way, frames | delay (run 81) | rollbacks 1 / 2 / 3 / 4+ at the end (run 81) |
  |---|---|---|---|---|
  | N6AH | 168 ms | 5.04 | 6 (4) | 41 / 0 / 0 / 0 (166 / 114 / 13 / 0) |
  | N6AJ | 161 ms | 4.83 | 5 (4) | 9 / 0 / 0 / 0 (493 / 181 / 18 / 0) |
  | N6BH | 204 ms | 6.12 | 7 (4) | 147 / 10 / 0 / 0 (62 / 103 / 97 / 94) |
  | N6BJ | 168 ms | 5.04 | 6 (4) | 267 / 16 / 1 / 0 (184 / 241 / 211 / 110) |

- Late presents next to a restore: 0 - 1 a side (N5B: 61 - 62). The other late presents are the loading (the first 600-frame line)
  and the match's end (frame 4200: one present of 369 - 432 ms, the results screen loading).
- Batches by wall time, from the 600-frame lines: a 1-frame batch 6 - 9 ms, the longest 14 ms (N6BJ, a 3-frame one). Phase 2's
  profile (`docs/rollback-phase2.md`, the batch's parts) had about 2.7 ms fixed per batch and about 2 ms per re-run frame against a
  budget of about 9 ms (16.7 less the logic thread's 7.7); with two Cemus on one PC a 1-frame batch here costs more than that.
- So the cap did what was expected: the delay covers the whole trip, nearly every rollback is 1 frame, and it is smooth, at 5 - 7
  frames of input delay. What rollback is for (the user) is the other end: about 2 frames of delay (Slippi's, Orca's), the rest of the
  trip rolled back, still smooth. Orca (yougame-co/yg-dolphin, ORCA_ARCHITECTURE.md; the netcode Brawl Online credits with
  GekkoNet) keeps the delay at 2 and re-runs a frame in about 2.2 ms (host drawing skipped; copy-on-write snapshots, about 2 ms) on an
  M4 Pro: "Short rollbacks of 1 to 3 frames fit easily in a 16.7 ms frame". Ours already skips the draws and copies only written
  pages, with a similar cost per re-run frame; what differs is Smash 4's own frame in Cemu (about 7.7 ms of the 16.7), the fixed
  cost per batch, and both Cemus sharing one PC in these tests. Next: the delay chosen by the rollback this PC can afford (below).

## Run 83: Orca's delay rule (N7A / N7B / N7C, 0139)

Run 82 was smooth at 5 - 7 frames of delay; the user wants as little delay as the link allows with the game still smooth. 0139
(`cemu/README.md`, "0139") changes three things:
- **`auto` by Orca's rule**: the delay is the fewest frames that leave at most 1.75 frames of the one-way trip to rollbacks,
  `ceil(rtt / 2 / 16.667 ms - 1.75)`, 1 - 6 (`CEMU_SMASH4_NET_ROLLBACK_MARGIN`, `CEMU_SMASH4_NET_DELAY_MIN` / `_MAX`; margin 0 is run
  82's rule). Still decided once, before GO. The window stays 6.
- **The press-to-use probe**: each press this side sends, from the frame Cemu read it to the frame the game's own frames-since-press
  counter (the fighter's ControlModule struct, `+0x51 + 2 n`) goes back to 0. By the code a press read in frame P is used at
  P + D + 1 (GekkoNet fixes a frame's inputs at the boundary before it, ahead of the game's own read): one frame more than the delay,
  structural, written up and not changed (moving GekkoNet's boundary to the game's poll is a larger change than this run's).
- **A cheaper rollback batch**: `CEMU_SMASH4_RB_HEAP_CHECK=ties`, the default in a netplay game session: 0023's whole heap walk
  before a restore (0.87 of run 82's 2.11 ms restore) runs on the first restore and every 30th, and 0025's left-out ranges are
  checked at the block each is tied to (the walk's verdict, without the walk). 0123's even passes and every other guard stay.

Three pairs of bats (`cemu/phase3/N7A_*.bat` .. `N7C_*.bat`, made from N6B / N6A), the build's defaults otherwise (no
`CEMU_SMASH4_NET_DELAY_MAX` line now):

| session | `CEMU_SMASH4_NET_SIM` | delay | expected delay host / join (run 82's round trips) | run 82 / run 81 |
|---|---|---|---|---|
| N7A | `100,25,2` (~200 ms, jitter) | `auto` | 5 / 4 (204 / 168 ms: one-way 6.12 / 5.04 frames; 4 - 5 either side, as the jitter falls: 159 - 192 ms gives 4, 192 - 225 ms 5) | 7 / 6, 4 / 4 (capped) |
| N7B | `100,25,2` | `3` (fixed) | 3 / 3 | 7 / 6, 4 / 4 |
| N7C | `75,15,1` (~150 ms) | `auto` | 4 / 4 (168 / 161 ms: 5.04 / 4.83 frames; 3 below 158 ms, as run 81's 148 / 153 would give) | 6 / 5, 4 / 4 |

N7A is the default on the worst link; N7B is the same link at 3, a frame or two under the rule, so the deeper rollbacks it leaves (2
- 3 frames and the jitter's) say whether the cheaper batch holds them smooth; N7C is the 150 ms link at the new rule's 3 - 4, about run
81's N5A delay (4 / 4, "slightly jittery") on the same link, so N7C against N5A shows what 0139's cheaper batch does at about the same
depth, and N7C against N7A separates the jitter (+- 25 ms against +- 15) from the margin. The same steps as run 82 (`N7A_host.bat`
in the first Cemu folder, then `N7A_join.bat` in Cemu_guest, Mario by hand in the guest's window, through the victory screen and the
results), then N7B, then N7C. Logs `N7AH_` / `N7AJ_` .. `N7CJ_`.

What to look for: how soon Mario answers in each (N7A and N7C about 2 frames sooner than run 82's N6B / N6A, N7B 3 - 4 sooner) and
whether DK and Mario stay smooth in the guest's window. In the logs:
- **The decision line**, per side (the start unchanged for the report tools): `[net] 0137: input delay 5 at frame 3 (CEMU_SMASH4_NET_DELAY=auto,
  0139's rule: the fewest frames, 1 - 6, leaving at most 1.75 frames of the one-way trip to rollbacks, CEMU_SMASH4_NET_ROLLBACK_MARGIN):
  GekkoNet's round trip 204.0 ms avg (jitter ...), a one-way trip 6.12 frames, 1.12 left to rollbacks; raised from 1: ...; a press used 6
  frames after the game's read of it (GekkoNet's 5 + 1 ...)`; at 168 ms: `input delay 4`, 1.04 left; N7B: `[net] 0139: input delay 3
  (fixed, CEMU_SMASH4_NET_DELAY)` at the start and no decision line. Every side's start line `[net] 0139: ...` says the heap check is
  `ties`.
- **The press-to-use lines** (`[net] 0139: press N: ...`, the first 16, and the 600-frame summary), on the guest (Mario, the live pad):
  press-to-use = D + 1 + the game's own (N7A 5 - 6 + own, N7B 4 + own, N7C 4 - 5 + own); the game's own (G - T) 0 if Smash 4 takes a
  press on the step that reads it, 1 if it acts on a frame-old copy. On the host (DK, the tape: P is the tape's frame) the line holds
  the game's own only. `presses the game took that no record started` counts presses made while another button was held; `not within
  8 frames` presses the fighter didn't take (a menu button, a frame it doesn't read its pad). The path line: the read -> the step's
  return about 1 ms, -> the kick about 14 ms, -> the swap a few ms: a frame reaches the swap about one frame after its read, Cemu's
  presenter after that.
- **Rollbacks by depth** (the 600-frame line's 1 / 2 / 3 / 4+): N7A expected mostly 1 - 2 with some 3 (the trip past the delay about
  1.1 frames, the jitter +- 0.75 frames each way), between run 81's N5A (166 / 114 / 13 / 0 at delay 4 over 75 ms) and N5B (184 /
  241 / 211 / 110); N7B deeper, about N5B's (2 - 3 frames past the delay, 4+ with the jitter); N7C mostly 1, some 2 (about N5A's).
- **Late presents next to a restore** (0063's, from 1200 on): run 82 0 - 1 a side, run 81's N5A 4 - 8, N5B 61 - 62. Fewer than run 81
  at the same depth would be the cheaper batch; as many, the depth itself.
- **Batch wall times** against run 82 (a 1-frame batch 6 - 9 ms, the longest 14 ms on N6BJ; a restore 2.11 ms): about 0.9 ms less a
  batch expected from the walk (the 0060 line: `ties: the walk before X of Y restores, every 30th (0139), 0025's ranges checked at their
  block N (0 not the same allocation, ... ms)`, the heap checks' ms about 1 / 30 of run 82's), more batches and longer ones where the
  delay is lower (N7B).
- The result line: `ended at battle frame 3828 with no desync` on all six sides.

If N7A / N7C are smooth and Mario answers well, 0139's default is the answer for these links; if N7B is also smooth, the margin can
go lower (`CEMU_SMASH4_NET_ROLLBACK_MARGIN`, a setting, no build); if N7A stutters where run 82's N6B didn't, the margin goes up (2 -
2.5) or the batch's cost is the next lever.

## Run 83's N7A result: the guest crashed at frame 2874; the faces a little behind

The user ran N7A (0139, delays 5 / 4 by Orca's rule): "the guest crashed after using medal repeatedly" (Medal, the clip recorder, saving
clips while the two Cemus ran), and "DK and Mario were very slightly choppy ... face or head parts would sometimes lag behind slightly"
(a 5-second clip of the guest's window). The host's result: "ended at battle frame 2884: the other side left"; the guest's: none (the
crash). The guest's 2400-frame line: rollbacks 227 / 221 / 109 / 13 (1 / 2 / 3 / 4+ frames: deeper than expected), 136 stalls for
3671 ms, a pad update as late as 1260 ms.

**The crash** (`N7AJ_smash4_probe.log`'s crash report, `N7AJ_smash4_checksums.log`): session 1, frame 2874, at a live save ("the probe
last at: a save", outside the step, not re-running; the last restore at frame 2866, 8 frames before), pc 0, lr 0x037168CC, r3
0x417E6F40 (`fffffffc 00000001 00000000 00000100 417cd440 3a37fa40`), r30 0x417EFCDC, r31 1.
- 0x037168CC is after the bctrl of NU::ActorObject's per-bone parameter buffers' release loop (0x03716870, called by the array's
  destructor 0x03716A94, called by the ActorObject's destructor 0x0370DF98 when its refcount (+0x44) reaches 0 in 0x0370E1DC; the class
  names from the executable's RTTI). r30 is the ActorObject 0x417EFC40's +0x9C: one 8-byte entry per bone of its skeleton, each an
  NU::ShaderParameterBufferTypeVolatile (vtable 0x102024F0; made on a part's first draw, 0x03716730) and a stamp. r31 1 is the entry.
- Entry 1's object has a live buffer's words (refcount 1, internal count 0, size 0x100, its GPU handle 0x417CD440, its manager
  0x3A37FA40) except the first: the vtable word is 0xFFFFFFFC. The loop read [0xFFFFFFFC + 0x14] = 0 and called it.
- The checksum log's RT line for frame 2712 (0046's teardown of render data made after the restore point) lists `417e6f40` as an
  instance of the render data `1382bdc0` (model `13a5f540`), vtable 0x10207B48 (an ActorObject), released through 0x0370E1DC: 0060
  deferred that release 4 frames and made it (deleted). The rendering heap (outside the snapshot) later gave that memory to the
  buffer. Something still holding the old instance, or a second free of it, then wrote its first word. Which is not in run 83's files:
  the minidump holds no guest memory and the probe had no line for it.
- The crash was at a live save, which is where the probe makes 0020's held teardowns (out of reach), 0021's held releases and 0060's
  deferred releases: the ActorObject's last reference most likely went in one of those (the K lines before it: batches 2861 / 2859,
  2863 / 2861, 2865 / 2861 (4 frames), 2866 / 2864; the RD line at 2873 a live model `13a5f540`'s).

**Medal.** Every frame on the crashing thread is the game's or Cemu's; the call is a stale object's, not Medal's. Medal can matter only
indirectly: saving a clip makes the PC stall (the guest's 136 stalls, 3.7 s, a 1.26 s late update), late updates make deeper rollbacks
(4+ frames 13 times) and more restores and teardowns of render data made inside the window (0046 / 0060), which is the path that
made this stale object. Plausible as a trigger, not the cause.

**The head / face lag.** A mesh part bound to one bone (a face, the eyes, a hat) is drawn with its own matrix, computed when the scene
render draws it from the skeleton's world matrix and cached by a stamp (the per-bone buffer above); the skinned body takes the
skeleton's matrix palette. Not measured from the clip. Candidates:
1. **The stamp cache** carries an earlier render's matrix into the render after a batch (the stamp still holding the view): the
   face drawn at the old pose while the body is at the new one.
2. **The overlap with a batch**: 0030 lets a batch re-run while the live frame renders; the skeleton's matrices are rewritten by the
   re-run steps, so a matrix computed meanwhile may be a re-run frame's pose (older), while the body's palette was taken earlier.
3. **Two copies of the pose**: the body's matrix palette and the bone-bound parts' matrix (the skeleton's, or the ActorObject's own
   +0x74 copy when it has none) may come from two copies, one of which the re-run doesn't refresh before the render after a batch.

## Run 84: run 83's crash fixed, the faces probed (N8A / N8B / N8C, 0140)

0140 (`cemu/README.md`, "0140"):
- **The guards**: the per-bone loop's vtable read (0x037168BC) and the whole-model buffer's (0x03716AD0) check the object; a bad one is
  left (one buffer leaked), counted and logged (the first 16: `[rb] 0140: an ActorObject's per-bone parameter buffer not released ...`,
  with what the probe let go at that address before and the probe's call it is in). `CEMU_SMASH4_RB_BONEBUF_GUARD` (on).
- **The probe's own calls into the game named** (0020 / 0021 / 0046 / 0060): a crash stage, the call and its object in the crash
  report, the instances they let go kept in a ring (512).
- **The scan** at every live save (`CEMU_SMASH4_RB_BONEBUF_SCAN`, on): the per-bone buffers of the ActorObjects the probe knows; a bad one
  logged the first time it is seen.
- **The face probe** (`CEMU_SMASH4_RB_BONE_REDO=count`): per scene render, the render after a batch apart, the bone-bound buffers' first
  draws, how many already held the render's view (candidate 1), the matrices computed while a batch re-ran (candidate 2) and those the
  same as the render before. `on` computes again, after a batch, a buffer that already held the view (candidate 1's fix, if the counts
  show it).

Three pairs of bats, run 83's again with 0140 (the three settings written out at their defaults):

| session | `CEMU_SMASH4_NET_SIM` | delay | run 83 |
|---|---|---|---|
| N8A | `100,25,2` (~200 ms, jitter) | `auto` (5 / 4 in run 83) | N7A: the guest crashed at 2874 |
| N8B | `100,25,2` | `3` (fixed) | N7B |
| N8C | `75,15,1` (~150 ms) | `auto` | N7C |

The same steps as run 83 (`N8A_host.bat` in the first Cemu folder, then `N8A_join.bat` in Cemu_guest, Mario by hand in the guest's
window, through the victory screen and the results), then N8B, then N8C. Logs `N8AH_` / `N8AJ_` .. `N8CJ_`. A clip of the guest's
window where the faces lag helps (with Medal or without: say which).

What to look for: does every side reach the end (`ended at battle frame ... with no desync`), and do the faces keep up. In the logs:
- **`[rb] 0140: ... not released`** lines: each one a crash avoided; their "the probe's last there" and "inside" parts say which of the
  probe's releases left the stale object (the fix then goes there), and "0140's scan saw it bad first at the live save of frame K"
  brackets when it went bad. **`[rb] 0140: at the live save of frame K: ...`**: found by the scan first. None of either and no crash:
  the stale object didn't come back this time (run 83 had one, late in N7A).
- **The 600-frame `0140:` lines**: "not released" and the scan's "not one" totals; for the faces, "already holding the view" after a
  batch (candidate 1: nonzero means the face is drawn from an earlier render after a batch; then `CEMU_SMASH4_RB_BONE_REDO=on` is the
  fix to try, a setting, no build), and "while the logic thread re-ran a batch" (candidate 2: nonzero means faces were computed from a
  skeleton the re-run was rewriting; the fix then is to keep the live frame's pose for the render, a build). Both near 0 with the lag
  still seen: candidate 3, next.
- The crash report, if there is one: its `0140:` notes (the loop, the destructor, the probe's call).

## Run 84's result: no crash, no desync; the faces still a frame behind now and then

The user ran N8A / N8B / N8C (0140). Every side ended at battle frame 3828 with no desync (`ended at battle frame 3828 with no desync:
the match ended`, all six result files); no crash report; no `[rb] 0140: ... not released` and no scan line (the stale object of run
83's N7A crash didn't come back). Delays: N8A 4 / 4 (auto, decided at frame 3), N8B 3 (fixed), N8C 3 / 4 (auto, frame 6). DK's and
Mario's face or head parts still lag their bodies by a frame now and then.

0140's face counts (the 600-frame `0140:` lines summed over each log; "after a batch" is the batch's last render, 0133):

| log | scene renders after a batch / others | per-bone matrices computed first in their render (after / others) | the same 64 bytes as the render before (after / others) |
|---|---|---|---|
| N8AH | 409 / 5677 | 8957 / 90523 | 7465 (83.3 %) / 4722 (5.2 %) |
| N8AJ | 839 / 6619 | 18000 / 97809 | 16233 (90.2 %) / 5034 (5.1 %) |
| N8BH | 197 / 6189 | 4471 / 99913 | 3351 (74.9 %) / 5000 (5.0 %) |
| N8BJ | 812 / 5950 | 17334 / 99234 | 15458 (89.2 %) / 4306 (4.3 %) |
| N8CH | 451 / 5455 | 10211 / 89459 | 8750 (85.7 %) / 5011 (5.6 %) |
| N8CJ | 832 / 14158 | 17256 / 97539 | 15804 (91.6 %) / 6461 (6.6 %) |

- **Candidate 1 (the stamp cache) is ruled out**: "already holding the view" after a batch is 0 in every log; no bone-bound buffer was
  drawn from an earlier render's matrix.
- **"The same as the render before" after a batch is not a stale pose.** The render before the batch's last render is the live render
  K that 0133 drops (rendered, its present taken back): it drew the state after step K - 1 as first run; the batch's last render draws
  the same frame's state again, as re-run. A bone the correction didn't move gives the same 64 bytes. The share is lower on the
  hosts, where the re-run changed the remote fighter more often: the checksum logs' G lines of a re-run frame against its first run show the remote fighter's
  hash different in 44 / 50 / 46 % of re-run frames on the hosts (N8A / N8B / N8C: 83.3 / 74.9 / 85.7 % the same) and 27 / 30 / 34 % on
  the guests (90.2 / 89.2 / 91.6 %), the local fighter's ~0 %. A source left at an old pose would give ~100 % everywhere. The first live
  render after a batch is counted with the others (4 - 7 %): fresh too.
- **"Computed while the logic thread re-ran a batch"** is 100 % after a batch by construction (the batch's last render runs beside the
  last re-run step, as every live render runs beside its step), not candidate 2 shown.
- **Candidate 3 from the code.** The bone-bound parts don't read the skeleton directly: 0x0370F1C8 (from the part's draw, 0x036DAA50)
  reads the ActorObject's NU::MatrixPalette (through its NU::SkinningInfo, [actor + 0xB4] vt +0x8C, element 0's command buffer), or
  without a skeleton its own copy [actor + 0x74]. Both are written by ActorObject::SetBoneMatrices (0x0370F814, called by the game's
  model code at 0x03423680 / 0x034236B8), once per NU::CommandManager epoch (the gate 0x0370F2BC -> 0x036EA6FC; the epoch +1 at every
  hand-over, 0x036ED144; MatrixPalette's update 0x036EA5C4 takes a fresh buffer each time). The command manager is outside the snapshot
  and its epoch only grows, so the gate can't keep a pre-restore palette once the re-run calls SetBoneMatrices. Where SetBoneMatrices
  is called (the step, the draw side, a job, the scene render; the re-run passes' renders are skipped) isn't in the code read, so the
  cause of the lag isn't pinned from the code; run 84's counts can't show it either (they compare matrices, not their source).

## Run 85: the faces' palettes measured, a wait after a batch (N9A / N9B / N9C, 0141)

0141 (`cemu/README.md`, "0141"):
- **The writer**: every ActorObject::SetBoneMatrices call counted by the thread (the logic thread in the step, outside it: the draw
  side, the scene render thread, another), by the logic thread's pass (live, re-run, the batch's last) and whether it wrote the palette
  (or skipped it, already this epoch; or had none); the first calls of each kind logged (`[rb] 0141: ActorObject::SetBoneMatrices ...
  called by ...`).
- **The reads**: each part's palette in a render, rewritten since the render before or not, its age in hand-overs, by render (after a
  batch, the first live one after it, the others); 0140's "the same 64 bytes" after a batch split by it.
- **The wait** (`CEMU_SMASH4_RB_FACE_WAIT=on`, the default; aimed at the lag, not proven): in the render after a batch, an animated
  palette not rewritten since the render before is waited for (at most 1 ms a render, `CEMU_SMASH4_RB_FACE_WAIT_US`); after 8 waits in
  a row that time out, no more for the session (logged). `count` measures only.

| session | `CEMU_SMASH4_NET_SIM` | delay | face wait | run 84 |
|---|---|---|---|---|
| N9A | `100,25,2` (~200 ms, jitter) | `3` (fixed) | `on` | N8B |
| N9B | `100,25,2` | `3` | `count` (the A / B with N9A) | N8B |
| N9C | `100,25,2` | `auto` (4 / 4 in run 84) | `on` | N8A |

The same steps as run 84 (`N9A_host.bat` in the first Cemu folder, then `N9A_join.bat` in Cemu_guest, Mario by hand in the guest's
window, through the victory screen and the results), then N9B, then N9C. Logs `N9AH_` / `N9AJ_` .. `N9CJ_`. Say for each whether the
faces lagged (more, less, the same as run 84; a clip of the guest's window helps).

What to look for: every side to the end with no desync, and the faces. In the logs:
- **The 600-frame `0141:` lines, "written by SetBoneMatrices"**: which thread writes the palettes, and in which passes. Re-run passes'
  writes nonzero: the re-run rewrites them (the step or its draw side). Only live passes or the scene render thread: the re-run never
  touches them and the render after a batch draws whatever the last live pass left.
- **"read by the parts" after a batch, "not"** (not rewritten since the render before; with "the same 64 bytes ... not"): each one a
  part drawn at the render before's pose while its palette's owner moved, the lag the wait is for. 0 in N9B with the lag still seen:
  the palettes aren't it; next the per-bone volatile buffers' GPU side or the body's own source (SkinningInfo's +0x44), not looked at
  yet.
- **"waits"** (N9A / N9C): "written meanwhile" against "timed out", and the ms: the wait works when most are written meanwhile and the
  faces keep up; timeouts mean the writer comes later than the render (or never, "given up for the session": then the fix is to have
  the batch's last pass write them before the render, a build).
- `[rb] 0141: in the scene render after a batch ...` lines: the frames to look at in the clip.

## Run 85's N9A result: the guest crashed at frame 2671; the palettes always fresh (waits 0)

The user ran N9A (0141, the face wait on). The guest crashed at frame 2671 (`N9AJ_smash4_crash_s1_f2671.dmp`; its result file stops
at "connected"); the host ended at frame 2681 with "the other side left (or sent nothing for 5000 ms)". No desync before it, no 0140
"not released" or scan line on either side.

**The crash.** An access violation reading 0x00000015 on the CPU thread: guest pc 0x0341f178, lr 0x0341ef44, ctr 0x0371b32c, r3
0x41858840, r31 0x13a616c0, r1 0x0e2070b8; not re-running, outside the step (the draw side / the loop), 5 frames after the restore of
frame 2666; the probe last at "a save". From the code: the model teardown 0x0341EE14 (r31 the model) released the model's +0x790 (an
NU::ShaderParameterBufferBinder; ctr its release 0x0371B32C, 0x0341F178 the block after it), loaded its +0x2A0 (an
NU::ShaderParameterBuffer at 0x41858840, in the rendering area, outside the snapshot) and read its vtable: word 0 was 1, and `lwz r11,
0x14(r10)` at 0x0341F18C read 0x15. Run 83's N7A crash was the same kind (a word 0xFFFFFFFC in an object of that area that the game
still held). 0021 holds the teardown's bctrls, not the vtable loads before them. The guest's checksums log has the model's history:
0046 saw its render data made at frame 2656 (`RD 2656 2656 live 2 13a616c0 13912f80`), then four batches went back past 2656 (`RT 2656
2651`, `RT 2657 2652`, `RT 2658 2655`, `RT 2659 2656`: the render data torn down before each restore) and each re-run made it again
(`RD 2656 2656 rerun ...`). The model's own memory is restored with the snapshot; the objects it made in the rendering area are not.
Which object +0x2A0 pointed at by 2671 (one made in a timeline a restore took back, or a block freed and handed to someone else) the
files can't say.

**The faces.** 0141's 600-frame lines (the host's five, the guest's four before the crash), "after a batch / the first live render after
one / others":

| log | palette reads | rewritten since the render before | not | waits | SetBoneMatrices: who writes (written / skipped / no palette) |
|---|---|---|---|---|---|
| N9AH | 450 / 450 / 5305 | 450 / 450 / 5299 | 0 / 0 / 4 | 0 | the logic thread's draw side only: 7781 / 23343 / 65800 (live passes 5877 written, re-run passes 1454, the batches' last passes 450); the step, the scene render thread, other threads 0 |
| N9AJ | 1272 / 1272 / 3344 | 1272 / 1272 / 3338 | 0 / 0 / 4 | 0 | the draw side only: 9142 / 27426 / 76840 (re-run passes 3132, the batches' last passes 1272) |

Every palette read in the render after a batch was rewritten since the render before, at age 0 (the command manager's epoch): the
re-run's draw side (its last pass) writes them before that render. So the wait never ran (waits 0), and 0140's "the same 64 bytes as
the render before" after a batch is all "with the palette rewritten" (host 1016, guest 4104; "not" 0): the same frame drawn twice, as
run 84's reading said. The palettes' age isn't the lag. What's left is the GPU side: which render's matrices the GPU actually draws a
part with against its body.

## Run 86: run 85's crash guarded and quarantined, the faces on the GPU (N10A / N10B, 0142)

0142 (`cemu/README.md`, "0142"):
- **The teardown's vtable loads guarded** (`CEMU_SMASH4_RB_TEARDOWN_GUARD`, on): the model teardown's 7 sites, the base destructor's and
  the derived destructors' 7, each checked (the object readable, its vtable the game's, the slot code); a bad member left, not released
  (`[rb] 0142: a model's member not released at ...`, with what the probe let go there and the quarantine's entry).
- **The rendering heap's frees quarantined** (`CEMU_SMASH4_RB_QUARANTINE`, on; `CEMU_SMASH4_RB_QUARANTINE_MB`, 16): NU's graphics
  allocator's frees by the logic thread while rollbacks run, and every free inside the probe's own calls, held until no rollback can reach
  them and 4 saves past the last batch, poisoned (0xDEADB10C) and compared when made; a double free not made; a free a restore took back
  that the re-run doesn't make again given back to the game (not freed). After each batch the +0x2A0 / +0x790 of the models 0046 handled
  are looked up: made in frames a restore took back or not.
- **The crash report**: the registers' objects (r3, r31, the rendering area's) with the ring and the quarantine, the guest's back chain.
  **TD lines** in the checksums log for every release the probe makes.
- **The faces on the GPU** (`CEMU_SMASH4_RB_FACE_GPU`, on, measured only): each part's matrix block as handed to the GPU and each
  palette element as written, looked up in Latte's draws; at each present, each actor's parts' palette epoch against its body's (the
  same, behind 1, behind 2+, ahead) by the parts' render class. 0141's wait is `count` now.

| session | `CEMU_SMASH4_NET_SIM` | delay | draw path | run 85 |
|---|---|---|---|---|
| N10A | `100,25,2` (~200 ms, jitter) | `3` (fixed) | the default (0131's put-back, 0133's last render) | N9A |
| N10B | `100,25,2` | `3` | run 72's: `CEMU_SMASH4_RB_CM_KEEP=0`, `CEMU_SMASH4_RB_LAST_RENDER=0`, `CEMU_SMASH4_RB_CM_GUARD=1` (run 80's N4K) | - |

N10B is the A / B for the faces: with no render after a batch (the live renders' presents shown, NU's command buffer not put back), a
face that still lags isn't from the render after a batch. It was smooth in run 80 on a 50 ms link and hasn't been tried on one this deep:
choppiness there is a finding too. `CEMU_SMASH4_RB_LAST_RENDER=0` alone (with the command buffer kept) isn't offered: 0133 made the last
render because a restored command buffer without it drops scenes.

The same steps as run 85 (`N10A_host.bat` in the first Cemu folder, then `N10A_join.bat` in Cemu_guest, Mario by hand in the guest's
window, through the victory screen and the results), then N10B. Logs `N10AH_` / `N10AJ_` / `N10BH_` / `N10BJ_`. Say for each whether
the faces lagged and whether N10B looked smoother or choppier than N10A (a clip of the guest's window helps).

What to look for: every side to the end with no desync. In the logs:
- **`[rb] 0142: a model's member not released`**: each one a crash like run 85's avoided; its "the probe's last there" and "0142's
  quarantine" parts say what the object was.
- **`[rb] 0142: a double free`** and **`written after its free`**: who frees or writes a block of the rendering heap late (the frame, the
  origin, the offset).
- **`[rb] 0142: after the batch ... made ... in frames the restore of frame R took back`**: a model holding an object from a discarded
  timeline (run 85's other reading); the 600-frame "made in frames a restore took back" count.
- **The 600-frame `0142:` quarantine line**: held / freed / held now (the cap not reached), given back; the first hold's allocator and
  heap range (the static reading confirmed).
- **The 600-frame `0142:` faces line**: "the parts N epoch behind" per class. Nonzero after a batch (or on the first live render after
  one) with the lag seen: the GPU drew the face from an older palette than the body (the fix then goes there); "read changed": the face's
  block overwritten before the GPU read it; "never read" on every part: the measurement doesn't see the parts' uniform blocks (then the
  next step is Latte's uniform buffer path). All "the same" with the lag still seen: not the palettes' epochs at all.
- The crash report, if any: its `0142:` notes.

## Run 86's result: the default draw path crashed and jittered, run 72's ran clean

- **N10A** (the default draw path: 0131's command buffer kept with the save points, 0133's last render): the guest crashed at frame
  2366, the user saw more jitter than run 85. The crash is 0142's own poison read: inside 0021's held release of a model's
  ShaderParameterBufferBinder (0x41821E40; Release 0x0371B32C → its array destructor 0x04AD7B9C → the element destructor 0x0371B6DC →
  0x03724BF0, `lwz r12, 0(r3)` of 0x41820D40), a block the quarantine had just held and poisoned in the same call (0xDEADB10C, the
  fault at 0xDEADB120). What it caught first matters more: 0140's scan at the live saves of frames 1976 and 2356 found live
  ActorObjects (0x41804080, 0x41820100) holding per-bone parameter buffers already freed (poisoned), and 0140's loop guard skipped one
  of them (0x41822540, then an allocator header) at 2366 inside 0020's held teardown: buffers freed while a live object still points
  at them, the dangling reference behind N7A / N9A / N10A. "Written after their free" stayed 0 (no stale writer). Late presents 9 -
  14 per 600 frames (N9A 4 - 12); rollbacks as N9A.
- **N10B** (run 72's draw path: `CEMU_SMASH4_RB_CM_KEEP=0`, `CEMU_SMASH4_RB_LAST_RENDER=0`, `CEMU_SMASH4_RB_CM_GUARD=1`): both sides to
  frame 3828 with no desync and no crash; the user saw no jitter. The quarantine held thousands of frees a window with the poison on,
  0140's scan found no freed buffer in a live object, 0131's and 0133's guards counted 0 ("not run 0", "lists ended at a bad item 0").
  Late presents 16 - 21 per 600 frames on both sides (not seen as jitter); guest rollbacks 127 - 181 per 600 frames (as N10A).
- **The faces on the GPU** (0142): recorded nothing in either session (the parts' blocks 0, "GPU frames 0"): the measurement is broken,
  being looked at.
- **So**: run 87's bats use N10B's draw path; the crash family's cause (the default path keeping references to render data the game
  or the probe releases) is being traced; N10B's path becomes the friends beta's default if run 87's sessions run clean on it.

## Run 87: less delay (N11A / N11B / N11C, 0143 and 0144)

The friends beta's second milestone. 0143 (`cemu/README.md`, "0143") changes three things:
- **The late input** (`CEMU_SMASH4_NET_LATE`, `on` by default): the structural + 1 of run 83's write-up removed. A press read in frame P
  was used at P + D + 1 because GekkoNet fixed the frame's inputs at the boundary before the step that reads the pad. Now this side's
  record goes to GekkoNet at the game's own read, in the step (GekkoNet's delay D - 1, the record landing at P + D), so
  `CEMU_SMASH4_NET_DELAY` is the press-to-use. That frame less of delay is a frame less for the other side's record to arrive before it
  is needed; the other side's records that arrive after the boundary but before the step (the dead window: the draw, the wait) are taken
  off a side channel (the same datagram draw as GekkoNet's) and replace GekkoNet's prediction before the step reads it: a **late catch**.
  GekkoNet's own correction then finds the frame already ran with those records and re-runs nothing (a **no-op load**). So the rollbacks
  should be about as deep as with the extra frame of delay. A catch GekkoNet never confirms ends the session as a desync (it can't
  happen unless the side channel is wrong). `count`: 0142's input path, the catches counted only.
- **The display path measured**: from the game's present to the screen on each PC (the guest's swap → Latte's HLE swap →
  `SwapBuffer`'s parts → shown within 1 / 2 / 3+ presents), and `CEMU_SMASH4_VSYNC` (`immediate` / `mailbox` / `fifo`: the Vulkan present
  mode, the game's pacing unchanged).
- **The auto delay's decision** on the median of GekkoNet's round trips from the session's start, at battle frame 180 - 200 (a fixed
  delay in all three sessions here).

Not done in 0143, a later experiment: Orca's "draw right after the logic" (the scene render moved to just after the step), once these
lines say what the display path costs.

The draw path is run 86's N10B's (run 72's: `CEMU_SMASH4_RB_CM_KEEP=0`, `CEMU_SMASH4_RB_LAST_RENDER=0`, `CEMU_SMASH4_RB_CM_GUARD=1`) in
all three, on both sides: in run 86 the default path (N10A) crashed on the guest at frame 2366 and looked more jittery, N10B ran both
sides to the end with no desync and no crash, no jitter seen, its 0131 / 0133 guards counting 0. A late catch and a no-op load make no
restore and no batch, so nothing the draw path does at a restore or after a batch runs for them (`TestGame0143` runs the late input on
N10B's path settings too: the same records and final G per frame). 0142's other settings at their defaults.

| session | `CEMU_SMASH4_NET_SIM` | delay | `CEMU_SMASH4_NET_LATE` | `CEMU_SMASH4_VSYNC` | press-to-use expected (the guest's Mario) |
|---|---|---|---|---|---|
| N11A | `100,25,2` (~200 ms, jitter) | `4` (fixed) | `on` (GekkoNet's delay 3) | unset (Cemu's VSync setting) | 4 + the game's own |
| N11B | `100,25,2` | `4` | `count` (0142's path, GekkoNet's delay 4) | unset | 5 + the game's own |
| N11C | `100,25,2` | `4` | `on` | `immediate` (both sides) | 4 + the game's own |

N11A against N11B is the input path alone (the same delay setting, one frame of press-to-use apart); N11C against N11A is the display
alone. The same steps as run 86 (`N11A_host.bat` in the first Cemu folder, then `N11A_join.bat` in Cemu_guest, Mario by hand in the
guest's window, through the victory screen and the results), then N11B, then N11C. Logs `N11AH_` / `N11AJ_` .. `N11CJ_`. Say for each
how soon Mario answered (N11A against N11B), whether it looked smooth, and for N11C whether the windows tore.

What to look for: every side to the end with no desync. In the logs:
- **The start**: `[net] 0143: the late input on: press-to-use 4, GekkoNet's local delay 3 (...)` (N11B: `count`, 5 and 4), then
  `[net] 0143: the side channel open at frame ...` (the session's frame 0 + the window + 2). Cemu's log and the probe log:
  `the swapchain: ...` (the present mode: N11C `immediate`, unless the line says the surface doesn't offer it).
- **The press-to-use lines** (0139: `[net] 0139: press N: ...` and the 600-frame `0139: presses` summary), the guest's: N11A and N11C
  press-to-use 4 + the game's own, N11B 5 + the game's own; the game's own (G - T) 0 as in run 83 (Smash 4 takes a press on the step
  that reads it). The guest's press lines say `(0143) at the read in frame P` with the late input on.
- **The 600-frame `0143:` line**: the adds at the read (the guest: one a live frame) and at the scene step (the host: the tape's), few
  at the boundary; late catches (N11A / N11C) or "would have caught" (N11B) a share of the frames GekkoNet mispredicted; caught then
  confirmed by GekkoNet's load as many as the catches (re-run otherwise: a later correction brought another record), **caught but never
  confirmed 0**; no-op loads (each an `LN` line in the checksums log, each a batch that wasn't needed); the side datagrams sent and
  received, bad 0.
- **Rollbacks by depth** (0137's 600-frame line, 1 / 2 / 3 / 4+, and the loads): N11A about N11B's mix (a frame less of delay, made up
  by the catches), not N11B's shifted a frame deeper. N11A clearly deeper (more 3 / 4+) would say the dead window is shorter than the
  frame the delay lost.
- **Pacing** (the session's 600-frame `pacing:` part, the stalls): as run 86's N10B in all three; **late presents** (0063's, next to a
  restore) about N10B's 16 - 21 per 600 frames, fewer in N11A if the no-op loads replace batches.
- **The display line** (`[display] ... 0143: the host's display path (Vulkan): ...`, each side, every 600 frames): the guest's swap →
  Latte's HLE swap, → `SwapBuffer`, its parts (the acquire, the previous frame's command buffer, the present wait of the queue limit,
  `vkQueuePresentKHR`), and presents shown within 1 / 2 / 3+ presents. N11C against N11A: the present wait near 0 and more shown within
  1 present is the display's frame saved; "when a frame is shown isn't measured (no present wait)" means the driver doesn't offer
  `VK_KHR_present_wait` (the times still count).
- The result line: `ended at battle frame ... with no desync` on all six sides.

If N11A plays smooth and answers a frame sooner than N11B, the late input stays on (the default); if N11A is choppier at the same depth,
the catches aren't covering the frame and `CEMU_SMASH4_NET_LATE=count` keeps 0142's path while it's looked at. If N11C saves a frame
with no tearing worth the name, `CEMU_SMASH4_VSYNC=immediate` (or mailbox) goes into the beta's defaults; then the draw's phase shift.

### 0144, added to run 87 (the bats unchanged but for their comments)

The N11 bats hadn't gone out yet, so run 87 ships with 0144 (`cemu/README.md`, "0144") on top of 0143. Reading run 86's N10A crash
family (N7A, N9A, N10A: a NU::ShaderParameterBuffer deleted while an entry still held it) against the code: 0131's put-back writes the
command manager's retire list being built (+0x50 / +0x58) back at a restore, so the save point's constant-buffer update nodes, which the
timeline that went on had already retired, are retired a second time by the re-run's hand-overs: one internal release too many per
buffer. Run 72's path (N10B) never rewinds the command manager and ran clean. So:
- **Run 72's path is now the default** for host / join sessions (`CEMU_SMASH4_RB_CM_KEEP=0`, `CEMU_SMASH4_RB_LAST_RENDER=0`,
  `CEMU_SMASH4_RB_CM_GUARD=1` unless the bat sets them; the N11 bats write them out, as before). `CEMU_SMASH4_RB_CM_KEEP=1` is the old
  path for a later A / B, with 0144's fix for it (`CEMU_SMASH4_RB_CM_RETIRE_FIX=on`: each node retired once).
- **A retire counter** on every path: an update node retired again with no construction in between (the first 16 logged with the
  buffer's counts).
- 0142's quarantine `keep` by default for host / join (the N11 bats keep `on`); a restore's reach for the held frees GekkoNet's window
  + 4 (10); 0142's face measurement fixed (it looked at r23, the locked-cache staging block (0xFFC00000 on core 0), which the GPU never reads
  and the measurement doesn't record, so no part was recorded), and the GPU skinning's draws logged against the palettes.

What to look for, besides 0143's list above:
- **The start**: `[rb] 0144: the draw path: run 72's (CEMU_SMASH4_RB_CM_KEEP=0, ...): as the bat sets it (...)`; the counter
  `counted (0x036DF964 / 0x036DF998 ...)` (not `NOT counted`); the reach `10 frames (GekkoNet's window 6 + 0123's 2 + 2)`; the
  quarantine `on: poisoned`.
- **The 600-frame `0144:` line**: update nodes made and retired in step (about the same counts), **retired again 0** (and no
  `[rb] 0144: frame ...: ... retires its update node ... again` line, no `# 0144:` line in the checksums log); the put-back counts all 0
  (the keep is off).
- **0140's and 0142's lines clean**: 0140's guard and scan finding no bad buffer, 0142's teardown guard leaving nothing (`not released`
  0), the quarantine with no double free and no `written after its free`, few or no blocks given back; no crash report.
- **The faces' measurement now recording**: 0142's 600-frame line's `0144: the faces' measurement:` parts at r21 (not 0; at r23 and
  none 0), and 0142's face lines with parts recorded and read by the GPU: the same epoch as the body, behind 1 / 2+, ahead. The first 16 `[rb] 0144: stream-out draw N ...` lines say where the skinning reads the palettes (a uniform-block slot with a
  palette element in it, or the uniform registers); the measurement's ms per 600 frames small next to the frame (16.7 ms a frame).
- **Your verdict, for each of N11A / N11B / N11C**: do the faces stay with their bodies (no face a frame behind after a rollback), and
  is it smooth on run 72's path (no jitter, no choppy picture after the batches)? Run 86's N10B looked smooth; with 0143's late input
  and 0144 the same is expected.

If the counter shows a retire again on run 72's path, the double retire has another source (the line names the node and its buffer); if
it stays 0 and nothing crashes, run 72's path stays the default and 0131's put-back with 0144's fix waits for an A / B
(`CEMU_SMASH4_RB_CM_KEEP=1`) once the faces are settled.

## Run 87's result: no crash, no desync, no jitter; the late input works (N11A best)

The user: "N11A felt fine and there was no jittering or lag. N11B felt noticeably worse in terms of delay. Still no jittering or lag.
N11C felt bad in terms of delay but there were no noticed bugs." All six sides' files (the logs, probe logs, checksums, results).
- **All six sides: "ended at battle frame 3828 with no desync: the match ended"**; no crash report (the only "CRASH REPORT" text is
  the start line). Every side started on run 72's draw path (`[rb] 0144: the draw path: run 72's`).
- **0144's counter: retired again 0** on all six sides (about 100,000 update nodes made and retired per side); 0140's guard / scan and
  0142's teardown guard found nothing; the quarantine no double free, nothing written after its free.
- **The press-to-use** (the guest, Mario, the live pad; 0139's probe): N11A 4.00 (53 presses, all 4), N11B 5.00 (59, all 5), N11C
  4.14 (49 at 4, one at 11). So 0143's late input takes the structural frame off as designed; the user felt N11B's extra frame.
- **The late input**: N11A's guest 112 late catches, all 112 confirmed by GekkoNet's load (never confirmed 0), 50 no-op loads; the host
  37 / 19. N11C 81 / 24 and 44 / 16.
- **Rollbacks** (GekkoNet's, the guest, the session): N11A 765 (3.13 frames avg, 6 max; 1 / 2 / 3 / 4+: 15 / 150 / 289 / 311), N11B
  799 (2.50 avg), N11C 770 (3.25 avg). Deeper than run 82's (nearly all 1 frame at delay 5 - 7), and **no jitter seen**: on run 72's
  draw path, rollbacks of 3 - 6 frames look smooth. Late presents (over 20 ms) 10 - 23 per 600 frames, the longest 30 - 38 ms (one
  missed refresh); batches by wall time under 16 ms (N11AJ the longest 15.8 ms).
- **Stalls** (171 / 5.5 s on N11AJ) are nearly all in the first 600 frames (the loading and the start), as before.
- **The display path**: read -> swap about 32 ms on every side; every present shown within one present (N11B one within 2). N11C's
  `immediate` present mode was in force (the swapchain line) and measured the same as N11A's on the probe's side (the swap, SwapBuffer
  under 0.2 ms); the user felt N11C as more delayed. In a window the desktop compositor shows the frame at its own refresh, so
  `immediate` gains nothing there and can make the frame's age at the screen uneven (0 - 16.7 ms), which may be what was felt; the
  probe can't see past the present. **`CEMU_SMASH4_VSYNC` stays unset** (Cemu's own) for the beta; fullscreen may differ, untested.
- **The faces**: no lag seen in any session. 0144's measurement records the parts now (13,394 at r21 on N11AJ, 0 unrecorded), and
  the GPU skinning's (stream-out) draws read their palettes from one uniform block (0x368DF100, 0x31C0 bytes, FULL_CBANK), not from
  the ranges the palette records are matched against (no palette element found in them), so the parts-against-body epoch comparison
  is still empty; with no lag seen on run 72's path it is not pursued further now. Its cost: 12 ms on the game's threads and 33 ms on
  Latte's per 600 frames.

So: run 72's draw path with 0144 is the default; the late input stays on; deep rollbacks are smooth, which is what the delay-2 policy
(below) needs.

## Run 88: the delay 2 policy (N12A / N12B / N12C)

No new patch: the 0144 build again (Actions run 48247596437 from 8ae5817, artifact 16257298076, zip sha1 4c9f227bb21c29c11e326b108038521f0714cd6f, sha256 19724dec5538fca5bedf5b80b40d68446688611805239f4970b75c64c0485399; `patches-applied.txt` up to `0144-smash4-retire-lists.patch`, the N12 bats in the zip the same bytes as the repo's), three new pairs of bats (`cemu/phase3/N12A_*.bat` .. `N12C_*.bat`) made from N11A (the
late input on, run 72's draw path, the quarantine on, Cemu's own VSync), the delay fixed at 2 (a press used 2 frames after its read):

| session | `CEMU_SMASH4_NET_SIM` | ping | window | what it shows |
|---|---|---|---|---|
| N12A | `100,25,2` | ~200 ms, jitter | 6 | N11A at delay 2: rollbacks about 4 - 6 frames deep, at the window |
| N12B | `100,25,2` | ~200 ms, jitter | 8 | N12A with room for the deepest rollbacks (GekkoNet waits less) |
| N12C | `50,10,1` | ~100 ms | 6 | a far friend in the same region: rollbacks about 1 - 3 frames |

The same steps as run 87 (`N12A_host.bat` in the first Cemu folder, then `N12A_join.bat` in Cemu_guest, Mario by hand in the guest's
window, through the victory screen and the results), then N12B, then N12C. Logs `N12AH_` / `N12AJ_` .. `N12CJ_`.

What to look for: how Mario feels (2 frames from press to use, against N11A's 4) and whether DK and Mario stay smooth. In the logs:
the press-to-use 2.00; GekkoNet's rollbacks by depth (N12A / N12B deeper than N11A's 3.13 average, N12C shallower) and the stalled
updates past the window (N12A against N12B); 0063's late presents and the batches' wall times (a 6-frame batch near the 16.7 ms
frame); retired again 0. If N12C is smooth, delay 2 is the default for the beta's links; if N12A stutters where N12B doesn't, the
window goes to 8; if both stutter, a far link raises the delay (the auto rule with a higher margin) or the batch gets cheaper.

## Run 88's result: delay 2 smooth; deep rollbacks cost frames on one PC; the countdown runs in lockstep

The user: "N12A was smooth and I felt little delay. ... the framerate was between 55-58 fps and the "3,2,1, GO!" was very laggy. The
countdown could be addressed the way Slippi does by simply holding both players until it's stable then begin the countdown." "N12B
felt and looked almost the same as N12A." "N12C felt great and looked identical to offline play. The countdown was still laggy but far
less than N12A and N12B. The framerate was consistently 58-60."
- All six sides ended the match with no desync (N12B at 3830), no crash; 0144's retired again 0; press-to-use 2.00 on every guest
  press (43 / 68 / 57).
- Rollbacks (GekkoNet's, the guest): N12A 825, 4.68 frames avg, 6 max; N12B 777, 4.64 avg, 8 max; N12C 938, 2.59 avg, 5 max (run 87's
  N11A at delay 4: 3.13).
- **The frame rate** (0063's presents a second, the guest, from 1200 on): N12A 56.1 - 57.7, N12B 56.5 - 57.8, N12C 59.4 - 59.9 (N11A
  59.5). Batches by wall time at frame 3600: N12BJ 21 of 64 at 16 ms or more (the longest 24.5 ms), N12AJ 9 of 76 (20.2 ms), N12CJ 0 of
  77 (13.0 ms). A re-run frame costs about 1.9 ms (its step 0.75, its kick / display lists 0.86, its save 0.32) and a restore 1.5:
  4 - 6-frame batches don't fit the frame next to the live frame's own work, with both Cemus on one PC (each doing the same). N12B's
  window 8 took the in-battle stalls away (7 after frame 600 against N12A's 429) but not the frame rate: the batch cost is it, not the
  stalls. Two PCs (stage 3) halve the load on each; not measured yet.
- **The countdown** (battle frames 0 - 240): 0122 set GekkoNet's prediction window to 0 before `RB_FROM` (240) after run 66's crash
  at a correction in the countdown, so the countdown runs in lockstep: each frame waits for the other side's input of that frame.
  Lockstep runs at about D frames per round trip: delay 2 on a 200 ms link is about 10 frames a second, on a 120 ms link about 17; the
  stalls in the first 600 frames: N12A 12.0 s, N12B 11.9 s, N12C 5.6 s (run 87 at delay 4: about 5.4 s). Run 85's write-up's
  "in the countdown nobody moves, so it costs nothing" was wrong for this reason.

Next (0145): the countdown without lockstep (Slippi's way: hold both sides at the start until the link is measured and the clocks
agree, then run the countdown on both without waiting for each other's inputs, pads at rest where nobody can move), the delay rule
for far links (2 by default, raised just enough to keep rollbacks about as deep as N11A's / N12C's, which held 60), and a cheaper
re-run frame (its kick and display lists are nearly half of it).

## Run 89: the countdown without lockstep, the auto delay (N13A / N13B / N13C)

Patch 0145 (`cemu/README.md`, "0145"; the build: Actions run 48261815240 from cdde376, artifact 16264312396, zip sha1
b4c651889467cb5a18007e6e6762fd6c7fbae870, sha256 80e0a6276a540b08fc79bd981103ada8516da036b7190afbb6ca68f1cabac80b;
`patches-applied.txt` up to `0145-smash4-free-countdown.patch`, the N13 bats in the zip the same bytes as the repo's). What it changes for host / join, by default:
- **The countdown runs free.** The players get control in battle frame 221 (FighterManager::start_battle sets FighterManager +0xA7
  there; the fighters read their pads only with it set). Every pad record before frame 221 is "at rest" on both sides, so GekkoNet's
  prediction there is always right: neither side waits for the other and nothing is rolled back. From frame 221 to about 232 the two
  sides run in lockstep (the window 0: the start's file resource heap changes end about frame 230, and run 66's crash was a rollback
  across them); rollbacks from frame 232 (`CEMU_SMASH4_RB_FROM`'s default with the free countdown), or from the last heap change's frame
  + 4 if that is later. `CEMU_SMASH4_NET_COUNTDOWN=lockstep` is 0144's countdown.
- **The start is held and agreed.** At the battle's first frame, after the two sides agree on the match, GekkoNet is started and both
  sides ping each other for at least 750 ms (`CEMU_SMASH4_NET_HOLD_MS`) until the round trip is steady (a second or two in the tests);
  the host then plans the start and both begin the countdown at the same moment (within about 10 ms in the tests).
- **The input delay is decided in the hold** (`CEMU_SMASH4_NET_DELAY=auto`): 2 up to a round trip of about 147 ms, 3 to 180, 4 to 213,
  5 to 247, 6 above (`CEMU_SMASH4_NET_DELAY_MIN` 2, `CEMU_SMASH4_NET_ROLLBACK_MARGIN` 2.4: rollbacks about 3 frames deep on average or
  less, from runs 87 / 88's depths). The match runs at it from its first frame.
- The re-run frame isn't made cheaper (README "0145": skipping its draw side can't be shown safe without the game).

Three new pairs of bats (`cemu/phase3/N13A_*.bat` .. `N13C_*.bat`) made from N12A (the late input on, run 72's draw path, the
quarantine on, Cemu's own VSync):

| session | `CEMU_SMASH4_NET_SIM` | ping | delay | what it shows |
|---|---|---|---|---|
| N13A | `100,25,2` | ~200 ms, jitter | auto (4 expected) | 0145's defaults on N12A's link: the countdown at 60, the delay the rule picks |
| N13B | `50,10,1` | ~100 - 120 ms | auto (2 expected) | 0145's defaults on N12C's link: the countdown at 60, the match as N12C's |
| N13C | `100,25,2` | ~200 ms, jitter | 2 (fixed) | N13A at run 88's delay: the free countdown at the delay with the longest lockstep after it |

The same steps as run 88 (`N13A_host.bat` in the first Cemu folder, then `N13A_join.bat` in Cemu_guest, Mario by hand in the guest's
window, through the victory screen and the results), then N13B, then N13C. Logs `N13AH_` / `N13AJ_` .. `N13CJ_`.

What to look for:
- **The countdown**: "3, 2, 1, GO!" at a steady 60 in both windows, the two windows counting down together, on all three. At GO: no
  hitch on N13A / N13B; on N13C a short one is expected (the lockstep after frame 221 at delay 2 on this link took about 0.4 s in the
  tests).
- **After GO**: the first moves arrive as before (no extra delay); N13A at delay 4 against N12A's 2 (how Mario feels, and whether the
  frame rate holds 60 with the shallower rollbacks: N11A at 4 held 59.5); N13B as N12C; N13C as N12A.
- No desync, no crash on any side.
- In the probe log: the line `[net] 0145: the start: held N ms (...), round trip X ms (...), input delay D from frame 0, decided in the
  hold (...)` (N13A: D 4, N13B: 2, N13C: 2, fixed; the round trip about 200 / 100 - 120 ms; "the other side's start" a few ms from this
  side's), and the 600-frame line `0145: the free countdown: N frames before the control frame 221 (stalls 0 expected; corrections 0;
  GekkoNet's loads 0; run on a prediction 0), lockstep N frames (221 - .., the window open from ..) (stalls, ms) ...; GekkoNet's frames
  ahead in the countdown ...; the control: FighterManager +0xA7 set in frame 221, the control frame; the file resource heap's changes ...
  (0 at or after the window opened)`. A WARNING that +0xA7 was set before frame 221 means the control frame is wrong for this match.

## Run 89's result: the countdown fixed; N13C's guest crashed on the GPU at frame 1685

The user: "N13A was about the same as in run 88 but with the countdown running smoothly and no noticeable lag on "GO!". The delay felt
like 4 frames (slightly worse than 2 frames)." N13B (written "N12B"): "felt like offline play, didn't have lag on "GO!" or countdown.
Frame rate felt mostly at 60 with slight drops." "N13C felt like N12B with less frames near the start of the match. It froze for the
guest about 30s in. I had to close the guest's emulator with Task Manager."
- N13A and N13B: both sides "ended at battle frame 3828 with no desync". The hold: about 1.6 - 1.8 s, round trips 201.7 ms (N13A) and
  103.7 ms (N13B), the auto delay 4 and 2 (decided in the hold, as 0145's rule gives). Session stalls on the guest: N13A 854 ms, N13B
  1280 ms, N13C 1869 ms (run 88: 12 - 17 s). The free countdown: no corrections, no loads, no predicted frame; the guest's stalls there
  (N13AJ 48 / 492 ms, N13BJ 94 / 926 ms) are GekkoNet's frames-ahead pacing (the guest started ahead: frames ahead up to 4.9); the GO
  lockstep 13 - 14 frames, 232 - 625 ms. Rollbacks: N13A 2.82 frames avg (delay 4), N13B 2.27 (delay 2), N13C 4.21 (delay 2, ~200 ms).
  Presents a second (the guest): N13A 57.3 - 59.3, N13B 58.6 - 60.2.
- **N13C's guest crashed at frame 1685** (host: "ended at battle frame 1695: the other side left"). Cemu's Latte command processor:
  "Detected error in GPU command buffer ... Buffer 0x48768500 Size 0x747180bc ... Error at 0x48768644": a command buffer run from
  0x48768500, read on past its end into the effect library's data (shader uniform-block names: "emitterStaticUniformBlock",
  "viewUniformBlock", ...), not GPU commands. (First read here as a size of 0x747180bc "text bytes"; it is the end Latte computed: see
  the cause below.) Latte then read past the end of guest memory (guest
  0x50000000) on the GPU thread: an access violation, heap corruption, abort(); the logic thread waited on the command manager forever
  (the freeze). The probe: re-running 1684 - 1687, the last restore at frame 1688. Not seen in runs 87 - 88 (N12A ran the same delay and
  link to the end). Cemu's crash dump of guest memory made the guest's log 505 MB. The 24 "GX2RSetAttributeBuffer(): Offset exceeds
  buffer size" lines at the session's start are in every session's log (runs 88 and 89), not this crash's.

**The cause (found for 0146; README "0146").** Latte prints the buffer's end as its "Size": 0x48768500 + 4 x 0xCAFEBEEF = 0x747180bc
(mod 2^32), so an INDIRECT_BUFFER packet called 0x48768500 with the size word 0xCAFEBEEF. 0x48768500 itself is a valid display list
(one of the effect library's shader lists, 0x140 bytes of register writes); with a size four billion words long Latte ran it, then the
data after it, then off the end of guest memory. The game's only writer of 0xCAFEBEEF is the effect manager (0x032EFD04): after each
frame's effect display lists it writes 16 words of 0xCAFEBEEF at its arena's pointer (0x032EFE00), a placeholder the next frame's list
overwrites. In a re-run pass the draw side's list is built in 0055's scratch buffer, but the arena's pointer still moves by the re-run
list's size, while the arena still holds the pending live list: wherever the re-run's list is shorter, the marker lands inside the
pending list (0057's "H2", logged in every session of runs 88 / 89: N13CJ's census 352 placeholder words in the pending lists before
the restores, 992 new at the batches' ends). Normally nothing calls those words (the batch calls 0057's clean copy taken at the
restore). In N13C two things came together at frame 1687 / 1688: the render ran late ("0034: the wait for the live frame's render ran
out (20 ms) at frame 1687", eight 0140 lines of the scene render running through the next batch) and two 4-frame batches ran back to
back (the restores at 1687 and 1688). The first batch's re-run of 1683 marked 1686's list in arena 0; the restore at 1688 copied that
list (pending again) with the marker in it, and the command manager called it: one of its calls to the effect shaders' lists had the
size word 0xCAFEBEEF. The crash came in the second batch's re-run of 1685. Confidence: high on the mechanism, medium-high on the path
(the call itself isn't in the log: the session died before the 600-frame line, and 0057's "in a display list called" lines were used
up; the dump has no guest memory). The freeze: the command manager waited in GX2WaitTimeStamp for a GPU that had died, and Cemu's wait
has no timeout; the logic thread waited on the command manager.

## Run 90: the effect manager's marker kept off the pending lists, the GPU checked (N14A / N14B)

Patch 0146 (`cemu/README.md`, "0146"; the build: Actions run 48278338540 from d891adc, artifact 16273095129, zip sha1
6b4ef4ae72ccd85d74de51fe147dccba965c9a10, sha256 2d0ad5daa8b6299cfdf01c01ed1a84500baedce56b03ac9f572e362e9ac215c1;
`patches-applied.txt` up to `0146-smash4-eft-marker-gpu-guard.patch`, the N14 bats in the zip the same bytes as the repo's). What it changes for host / join, by default:
- **The marker** (`CEMU_SMASH4_RB_MARKER`): the probe writes the effect manager's 16 words itself, and in a re-run pass not where they
  would land inside a pending display list. Nothing reads them (the next list overwrites them; the GPU stops at each list's size).
- **The GPU's display list calls checked** (`CEMU_SMASH4_GPU_IB_GUARD`): every display list the game begins is noted; a call the GPU is
  handed that runs past its list (or GX2's command pool, 0055's scratch buffer, 0057's copies), is over 32 MiB or isn't readable is not
  run, counted and logged (the first 16). A bad command buffer's rest is skipped (Cemu went on reading it).
- **The GPU waits bounded** (`CEMU_SMASH4_RB_GPU_STALL_MS`, 10 s): if the GPU finishes nothing for 10 s in a session, the waits for it
  end and the session ends with "the GPU stopped (0146: ...)" in `smash4_net_result.txt` and on screen, instead of a freeze.

Two new pairs of bats (`cemu/phase3/N14A_*.bat`, `N14B_*.bat`), N13C and N13A again with 0146 (its three settings on, written in the
bats):

| session | `CEMU_SMASH4_NET_SIM` | ping | delay | what it shows |
|---|---|---|---|---|
| N14A | `100,25,2` | ~200 ms, jitter | 2 (fixed) | N13C again: the session whose guest crashed, the deepest rollbacks (4.2 frames) and the most re-run passes |
| N14B | `100,25,2` | ~200 ms, jitter | auto (4 expected) | N13A again: the same link at the auto delay, for comparison |

The same steps as run 89 (`N14A_host.bat` in the first Cemu folder, then `N14A_join.bat` in Cemu_guest, Mario by hand in the guest's
window, through the victory screen and the results), then N14B. Logs `N14AH_` / `N14AJ_` and `N14BH_` / `N14BJ_`. N14A is the one that
matters: play it to the end (3828 frames, about a minute); if it runs to the end once, a second N14A is worth more than N14B.

What to look for:
- **No crash and no freeze** on either side; "ended at battle frame 3828 with no desync" on both. If a side stops, its
  `smash4_net_result.txt` says why: "the GPU stopped (0146: ...)" means the GPU failed (send both logs), not a freeze.
- In the probe log, the 600-frame and end lines `0146: the effect manager's end marker (0x032efe00, CEMU_SMASH4_RB_MARKER=on): written
  live N, in re-run passes N, over a pending list N (not written N); calls into the last batch's pending lists after it N (handing the
  GPU placeholder words 0); the GPU's indirect buffers (CEMU_SMASH4_GPU_IB_GUARD=on): checked N, ... not run 0 ...; command buffer errors
  0 ...`: "over a pending list" and "not written" the same and above 0 on N14A (that is the run 89 case, now avoided), "handing the GPU
  placeholder words 0", "not run 0", "command buffer errors 0".
- 0057's census: "placeholder words in the pending lists before the restores 0, new at the batches' ends 0" (run 89: 352 / 992).
- No `[rb] 0146: an indirect buffer the GPU was handed ...` and no `[rb] 0146: a GPU command buffer error` line, and no "Detected error
  in GPU command buffer" in Cemu's log. One of them would be a second source of bad GPU commands: send the logs.
- As run 89 otherwise: the countdown at 60, no hitch at GO on N14B (a short one on N14A at delay 2), the frame rate after GO.

## Run 90's result: no crash, no freeze; the frame rate is the batches' cost on one PC

The user: "Both tests felt good and didn't crash. The fps was still 56-59 fps though."
- All four sides ended the match at battle frame 3828 with no desync. N14B's auto delay picked 4 (the link's ~200 ms round trip),
  N14A ran at 2.
- 0146's marker: "over a pending list" N14AH 222, N14AJ 392, N14BH 113, N14BJ 161, every one "not written": the run 89 case
  happened hundreds of times and was avoided each time. Calls handing the GPU placeholder words 0, indirect buffers not run 0 on all
  four.
- **One GPU command buffer error on N14AJ** (frame 660, the batch of the restore at 662), caught by 0146 instead of crashing: the
  command manager called the display list 0x136d0f20 with 0xb40 bytes while it held 0xae0 (0057 counted that one call). The words past
  0xae0 were the live pass's 16 marker words (the live write, which 0146 allows) and 8 more; Latte stopped at the first marker word and
  skipped the rest of that buffer. The list's own commands (ending in type-2 filler at +0xad0) all ran, so nothing drawn was lost. The
  route: a call size longer than the list's last end (a size kept from an earlier pass), not a re-run's marker. 0146's guard covers it;
  the clean fix (a call into a pending list cut at that list's last end) goes in with the friend kit.
- **The frame rate** (0063's presents a second, from 600 on): N14A 56.7 - 57.6 on both sides (40 - 70 presents a 600-frame window
  over 20 ms after the one before), N14B 59.0 - 59.6 (7 - 30). The same as run 88 (N12A 56.1 - 57.7 at delay 2 on this link,
  N12C 59.4 - 59.9 on a ~100 ms link): the late presents are rollback batches (restore 1.4 ms, a re-run pass about 1.9 ms with its
  save, 8.7 - 12.3 ms a rollback from restore to check) landing next to a live frame, with both Cemus on one PC. The auto delay halves
  them on a 200 ms link; a same-country link (Radmin, a ~30 - 80 ms round trip) gets delay 2 and rollbacks of 0 - 2 frames. The two-PC
  number comes from the friend test's logs; cheaper batches stay on the list after the beta's kit.
- Verdict: 0146 holds; the friend kit starts.

## Run 91: the friend kit (F1)

Patch 0147 (`cemu/README.md`, "0147"; the build: Actions run 48377197807 from b38d2d6, artifact 16322949150
`cemu-smash4-windows-x64`, zip sha1 b7935c73186f5bd502d2e7f63a589e9257f29175, sha256
81e97ec8f941ade83e33297c64d030bce5124230986924b5acf17eb00aabd830; the friend kit alone: artifact 16322692748
`cemu-smash4-friend-kit-windows-x64`, zip sha1 9952fedacd31eb2916ee72541acc15cb22c07a64, sha256
00adc3bfb3075fc5c6ba3adb2cef7849aa4c5e1d52977449931999ff2995470d; `patches-applied.txt` up to `0147-smash4-friend-kit.patch`, the F1
bats in both zips the same bytes as the repo's). The first test on two PCs: the user (Windows) and a
friend in the US over Radmin VPN (26.x addresses, nothing forwarded), both on the modpack's exe be400445. The user dry-runs it on one
PC first. What changes:
- **Each player on their own controller** (`CEMU_SMASH4_NET_PADS=remap`): on both PCs Cemu's Controller 1 (a Wii U Pro Controller,
  the player's own pad) plays this side's player; Controller 2 (a Wii U Pro Controller on the keyboard) stands in for the other
  side's, whose inputs come over the network. The hellos check that each side's stand-in is the same kind of controller as the other
  side's own, and that both PCs have the host's fighter in P1 and the guest's in P2 ("the players are in different slots" otherwise).
- **The host listens on every address** (`CEMU_SMASH4_NET_PEER=any`) and learns the guest from its hello; the guest types the host's
  26.x address.
- **The results screen confirms only the local player** (`CEMU_SMASH4_NET_RESULTS=auto`): the other side's slot's "confirms here"
  bit is cleared at the results builder's read of it, so its panel doesn't wait for the stand-in. The fallback (its slot not found):
  the stand-in reads as unplugged for 5 s from the build, and the panel confirms itself after 30 frames.
- **The exe and the mod files really compared**: run 90's hello hashed a folder Cemu doesn't mount, so the exe was never checked.
  Now: the RPX Cemu loaded (the first 8 hex digits of its SHA-1, as the modpack's exes are named, and Cemu's own hash) and the
  update's patch folder (its regions' folders apart, so a US and an EU dump with the same modpack meet). Run 90's Cemu logs say "RPX
  hash (updated): f86510a2" (TitleVersion v304): not the hash of be400445_got_hit.rpx (f3f8810d), so the exe the user's Cemu runs is
  another file; the dry run's hello line names it, and the friend needs that same file. A refusal says what differs in plain words and names the mod folders.
- **Run 90's N14AJ GPU error**: a call 0xb40 bytes into a pending display list of 0xae0 is now cut at the list's end (counted and
  logged); 0146's guard stays behind it.

The bats: `F1_host.bat` and `F1_join.bat` (in the main zip and the friend kit's zip, with `friend-beta-guide.txt`, the guide
`docs/friend-beta-guide.md`). No settings to edit: no settings file read, the seeds fixed, run 90's checksum / guard settings, no
simulated link, the delay auto, the recording on. The host shows this PC's Radmin address; the join asks for the host's (`set /p`,
checked; 127.0.0.1 for the one-PC dry run). Logs `F1H_` / `F1J_`, zipped as `F1H_logs.zip` / `F1J_logs.zip` (dumps left out; run 90's
logs were 3 - 4 MB a side).

**The one-PC dry run** (two Cemu folders, as runs 65 - 90):
1. Unzip the build into the first Cemu folder (over the old build) and into `Cemu_guest` (keeping `Cemu_guest\portable`).
2. In **both** Cemus' input settings: Controller 1 a Wii U Pro Controller on your pad, Controller 2 a Wii U Pro Controller on the
   keyboard, Controllers 3 - 8 none (no GamePad). (Runs 65 - 90 had the guest on Controller 2: change `Cemu_guest`'s.)
3. `F1_host.bat` in the first folder. Start Smash 4: Smash, Time 2 minutes, items off, Kongo Jungle 64; press A on the **pad** first
   (P1: DK, the host's fighter), then on the **keyboard** (P2: Mario). Start: the window holds at the battle's first frame.
4. `F1_join.bat` in `Cemu_guest`: type `127.0.0.1`, Enter. Click into its window, the same match: A on the **keyboard** first (P1:
   DK, the host's fighter), then on the **pad** (P2: Mario). Start: both run.
5. Play with the pad: on one PC the pad reaches both windows, so DK (the host's own) and Mario (the guest's own) move together;
   that's expected. Through the victory screen to the results: press A **once** on the pad. Each window's results should finish
   without the keyboard (the other panel confirmed). Back to the menu, close both Cemus. Send `F1H_logs.zip` and `F1J_logs.zip`.
6. Worth one more each, if there's time: the join typing a wrong address (`1.2.3`: asked again), and the slots the wrong way round
   in the guest's window (pad first: refused, "the players are in different slots").

**The two-PC test** (the guide's steps; the friend reads only the guide):
1. Both: Radmin VPN on the same network; the kit unzipped into a new folder (the friend kit's zip has only what's needed); the
   controllers as above; Windows Firewall: allow this Cemu on Private and Public networks.
2. The host (the user): `F1_host.bat`, tell the friend the 26.x address it shows; the match set up as in step 3 above, the friend's
   fighter picked with the keyboard. The guest: `F1_join.bat`, the address, the same match (keyboard first for the host's fighter, then
   their pad).
3. Mario and DK on Kongo Jungle 64 first; then other original fighters and stages. One match per start of the bats.
4. Both send their zip, with a line on how it felt (lag, stutters, wrong moves, when).

**What to look for in the logs:**
- `smash4_net_result.txt`: "ended at battle frame ... with no desync" on both sides; a refusal names its cause (the exe, the mod
  folders, the controllers, the slots, the match).
- The hello: `[net] 0147: the hello's hashes: the exe XXXXXXXX (path: SHA-1 ..., N bytes, Cemu's hash H (its log's "RPX hash
  (updated)"))` the same on both sides (H the same as Cemu's own "RPX hash (updated)" line in its log; the path the RPX Cemu ran),
  the patch folder's hash the same, `~files_regional` /
  `~code` maybe not (US vs EU); "the hello waited N ms for the hashes' thread" (only when it hadn't finished: the time to hash the
  modpack).
- `[net] 0147: the other side's hello came from 26.x.x.x:7001` on the host; `the other side's player plays here on kpad1 (...); this
  side's own on kpad0` and `the controllers remapped (CEMU_SMASH4_NET_PADS=remap): port 1 (the host's player) plays here on kpad0 /
  kpad1 ...` on both.
- The link: the auto delay chosen at the hold and the round trip (a same-continent Radmin link should give delay 2), the 600-frame
  lines' rollbacks and 0063's presents a second (run 90: 56 - 59 fps with both Cemus on one PC; each PC alone should be at 60).
- The results: `the results (CEMU_SMASH4_NET_RESULTS=auto): the other side's player is in P2 ...` at the end, then a line per human
  panel (`the results screen's panel N is slot S (a human): pad index I (PLAYERINFO +9); confirms here 1 -> 0 ...` for the other side's,
  `1` kept for this side's): the pad index of each panel checks 0147's reading of KPAD channel N as 2 + N. A fallback line ("isn't
  known", "reads as unplugged") means the slot wasn't found: send the logs.
- `[rb] 0147: a GPU call into ... cut at that list's end` (the first 8) and the 600-frame 0146 line's "0147: calls cut at their pending
  list's end N": run 90's case if above 0; 0146's "not run 0" and "command buffer errors 0" as in run 90.
- As run 90: no "Detected error in GPU command buffer" in Cemu's log, no desync, no crash.

## Run 92: the friend kit F2: each player picks his own fighter and name tag

Patches 0148 - 0151 (`cemu/README.md`, "0148", "0149", "0150", "0151"; the build: see the end of this section). Run 91's guest found setting
up the same match on his PC too hard. Now **each player picks only his own fighter (and, if he likes, his own name tag) on his own
controller**; the host's rules and stage are used on both PCs; host in P1, guest in P2. The picks go over a match link open from the
game's start (UDP 7002 on the host, 7003 on the guest) at each side's character select's confirm, where each game waits for the other.
Each name tag's controls are installed for its player on both PCs and its name shown; netplay matches don't add to name-tag records.
The character select still needs a second entrant (A on the keyboard, or a CPU): the merge replaces it, and Controller 2 (the keyboard
stand-in) must stay configured. 0147's descriptor stays the safety net, now with "controls". The bats: `F2_host.bat` / `F2_join.bat`
(`CEMU_SMASH4_NET_MATCH=pick`), logs `F2H_` / `F2J_`, zipped as `F2H_logs.zip` / `F2J_logs.zip`; the friend kit carries F2, the main
zip both. `copy` (0148: the host picks everything) stays available.

**The one-PC dry run** (two Cemu folders, as run 91):
1. Unzip the build into the first Cemu folder and into `Cemu_guest` (keeping `Cemu_guest\portable`). Both Cemus' input settings as
   run 91: Controller 1 a Wii U Pro Controller on your pad, Controller 2 a Wii U Pro Controller on the keyboard. In the guest's Cemu,
   make a **name tag** (Options > Controls, e.g. "GUEST") with a visible change: Tap Jump off and A as special.
2. `F2_host.bat` in the first folder. Start Smash 4: Smash, Time 2 minutes, items off; A on the **pad** (P1: DK, no name tag), A on the
   **keyboard** (any fighter); start; Kongo Jungle 64. "Netplay: waiting for the other player's pick" until the guest confirms.
3. `F2_join.bat` in `Cemu_guest`: `127.0.0.1`, Enter. Start Smash 4, Smash; on purpose a **different** set-up: rules Stock; A on the
   **pad**, pick Mario costume 2 **with the name tag "GUEST"**; A on the keyboard, anything; start; pick Battlefield.
4. Expected on both: Time 2 minutes, Kongo Jungle 64, DK (P1, the default name) and Mario costume 2 (P2, "GUEST" over him), no
   refusal. Playing P2 (the guest's pad): it jumps only with the jump button and A is a special, and the host's window shows the same
   moves (both games map P2's pad with GUEST's layout). Through the results (A once for your own player), back to the menu, close both.
   Send both zips.
5. Worth once more: the guest confirms first ("Netplay: waiting for the host's match" until the host confirms); the guest changes its
   fighter or name tag after the host confirmed (held for the host's next confirm: back out and confirm again on the host); the host
   not started at all (after 120 s "the host's match didn't come in 120 s", then refused at the barrier, as expected).

**What to look for in the logs:**
- Both: `[net] 0148: the match copy (CEMU_SMASH4_NET_MATCH=pick): hooked at 0x02176c04 ..., 0x02176c60 ... and 0x03014e68 ..., 71 code
  words checked, the stage kinds' limit 0x96; the match link on UDP port 7002 / 7003 ...; 0149: each side picks its own player ...` and
  `[net] 0150: names and controls: hooked at 0x030b97a0 (85 code words checked) ...`. A `no hook` / `no controls hook` line names the
  words that differ (another exe).
- `the match link: the other side's hello came from ...: they go together`.
- Each side: `0149: this side's own pick 1 sent (P1 on pad index 2): fighter ... costume ...; 0150: its name "GUEST", controls id 0x0N,
  the name's record ... (hash ...)` (the guest), `name "", controls id 0x78, the default record ...` (the host). An id of 0x78 with
  a name text, or a name's id with no text, is logged as research probe P2's answer.
- The host: `0149: the guest's pick 1 merged into this side's set-up ...; P2 (the guest's player): ...`, `the pads: ... P2 made for pad 3
  (not joined here)`, `0150: the guest's name tag and controls: ...`, `0149: the human slots (P1,P2): the controls ids ... set to none
  ...`, `0150: the names and controls for this battle (the same on both PCs); P1 ...; P2 ...`, `the match set-up 1 sent to the guest`.
- The guest: `the host's match (set-up 1) written ...`, the same `0149: the human slots ...` and `0150: the names and controls for this
  battle` lines with the same hashes as the host's, `SETTINGS ...`, `the host's stage written ...`.
- At the battle: `0150: P1's exchanged controls installed (the battle's start, 1 in all): ...` and P2's, on both sides (the probe P4
  answer); `0149: P1's controls: id 0x78 ..., the record exchanged over the match link (0150) ...; the input manager's copy at this frame
  ... the same` (P5: installed before F0) or `differs` (installed later: still fine, the check compares the exchanged records); the
  descriptor agrees (`controls=P1:78/00/...,P2:78/00/...` the same on both), "ended at battle frame ... with no desync".
- After the battle: `0150: the exchanged controls put away (the battle's netplay session ended ...): installed P1 1 (the battle's start
  1, a controller change 0), P2 1 ...`. "NEVER installed" there means the battle's start didn't reach 0x030B97A0 as read (probe P4).

**What the dry run's logs or the debugger confirm** (docs/nametag-controls-research.md section 7; one Cemu where a probe needs the
debugger):
- P1, the name table: at the main menu `[0x1048EC94]` = T; T + n x 0x4100 holds the n-th name (UTF-16BE). Changing one button of a
  name in Controls changes one byte of T + n x 0x4100 + 0x40B8 ... + 0x40F3. The logs' "the name's record (0x...)" gives the address.
- P2, the pad entry's byte 1 is the picked name: the pick's log line `controls id 0x0N` with that name's text (not 0x78); in the
  debugger `0x10488D99` (P1) / `0x10488DA5` (P2) after picking a name.
- P3, PLAYERINFO +0x26: the `0149: P1's controls: id 0x78` line at F0 (0x78 on both PCs with F2; a name's id with F1's bats).
- P4, the install: the `0150: ... installed (the battle's start ...)` lines; in the debugger a breakpoint at `0x030B97A0`; a controller
  unplugged and plugged in mid-battle logs `(a controller change ...)`.
- P5, the manager's copy: the F0 line's "the input manager's copy at this frame ... the same"; the guest's layout working in play.
- P6, the names: "GUEST" over Mario and on the results screen, on both PCs; the damage panel noted.
- P7, no save write: `0x10475A18 + 0x28 + s x 0x24CC + 7` = 0x78 for both slots (the debugger), and the name's games-played counter
  (T + n x 0x4100 + 0x16 ...) unchanged after the match.
- P8, D's text not saved: after a netplay match and a normal save, the guest's own name list unchanged, and the host's next local
  character select doesn't show "GUEST" as one of its own names.

### 0151: the Extended Memory pack, the graphic packs and the game's files

The modpack needs its **Extended Memory graphic pack** (MEM2 0x10000000 - 0x80000000): with it the exe's cave (0x04BAF000) grows the
pools (animation 160 MiB, effect 128, file resources 704) and the heaps sit above 0x50000000, where 0105 - 0150 stopped looking. Every
run before was without the pack. 0151 reads MEM2's end from Cemu's MMU once and bounds every guest pointer and range with it (the
classification: `cemu/README.md`, "0151"), learns the rendering area with the pack from NU's graphics heap's allocator, logs the
snapshot's regions with their addresses (a dropped one a WARNING, rollback off without `data` or `root`), logs the mirror's host RAM and
the first save's time, and compares MEM2 and the graphic packs that change memory or code in the hellos. The user's dry run found the
modpack itself is a graphic pack (`Super Smash Bros. for Wii U/Mods/Edit`, content replacement over /vol/content/patch) and
`Cemu_guest`'s portable `graphicPacks` an older copy: the hashes now wait for the packs (they started before Cemu activated them), and a
refusal says the game's files as Cemu loads them differ, with each side's file count, packs (names, presets) and each differing
folder's source (a graphic pack or the update).

**The dry run with the pack** (as above, plus):
1. On both Cemus (the first folder and `Cemu_guest`, whose `portable\graphicPacks` is its own): delete `Cemu_guest`'s modpack graphic
   pack folder and copy the first folder's in its place; tick the **Extended Memory** pack and the same packs and presets on both.
2. The F2 steps as above. Expected: no refusal; the same match on both.
3. Once on purpose: the Extended Memory pack off on the guest only (Cemu restarted): both refused with "the Extended Memory pack is on
   for the host's PC, off for the guest's PC (MEM2 1792 MiB with it, 1024 MiB without) ...", at the match link (the F2 hello) already.

**What to look for in the logs (0151):**
- At boot: `[mem] 0151: MEM2 0x10000000-0x80000000 (1792 MiB) as Cemu mapped it for this title: EXTENDED by a graphic pack's [RAM]
  mapping`, then `[mem] 0151: the graphic packs active ... that change the game's memory or code: ... [ram]; ...` (no WARNING), `every
  active graphic pack (N; ...): ...` (the names and presets as Cemu's own "Activate graphic pack:" lines), and `the graphic pack
  Super Smash Bros. for Wii U/Mods/Edit replaces game files from ...`.
- `[net] 0151: /vol/content/patch as Cemu loads it: N files, M from the graphic packs' content replacement (... per pack), ... from the
  update`; the same N and M on both PCs.
- In the menus: `[rb] 0151: NU's graphics heap (its allocator 0x...): 0x...-0x... (... MiB); the rendering area 0x...` (with the pack
  the rendering area is this range; without, whether it lies inside 0x36600000 - 0x42220000).
- At the battle: the region set with `[rb] 0151: MEM2 0x10000000-0x80000000 (1792 MiB, extended by a graphic pack); the exe's
  Extended Memory flag [0x04baf078] set: the pools are grown ...; regions above 0x50000000: ...` and **no** `DROPPED` / `MISSING`
  WARNING; `[rb] 0151: the snapshot's mirror: N MiB of host RAM ..., allocated and filled (the first save) in X ms` (the test's model:
  about 270 MiB without the pack, 778 MiB with it; the first save about 0.16 s and 0.45 s).

**If something fails, the Cemu debugger probes** (docs/room-design.md section 5; one Cemu, a local match, no netplay):
- The written fighters load: a breakpoint at `0x02176C04`; change D slot 1's fighter (`0x1048BE6B`) to another UI id; continue. The
  battle should have that fighter. If not, D isn't what `0x03014D3C` builds from at that point.
- The pads: read PLAYERINFO `+9` (`0x10472891`, `0x10472C31`) in a local match with P1 on the pad and P2 on the keyboard (expected 2 and
  3), and the pad entries `0x10488D98` / `0x10488DA4` (byte 0 the same values).
- The stage pick: a breakpoint at `0x03014E68`, read `r3 + 0x470` .. `+0x47B` after picking Battlefield, Omega and Random.
- The rules: a breakpoint at `0x02176C60`, read SETTINGS `0x10470D30` `+0x60` (time), `+0x64` (stock), `+0x6C` (items) on both sides.

**The build** (0148 - 0151): Actions run 48447548278 from 212e9ac, artifact 16357075147 `cemu-smash4-windows-x64`, zip sha1
a48c6bcd8b7bc0666cb6925e2442391ecb24f5a8, sha256 7024977e981ddd9aaedec59c082dcc8a0044b22b4ccecbcc28db2d6203842031; the friend kit
alone: artifact 16357105165 `cemu-smash4-friend-kit-windows-x64`, zip sha1 f2c66698dcc9f114b2f6bb85b97a7e9812e72e4f, sha256
f8bdd573be6f5d00a1c7623f3ac144591b7389310cadbc582b92d0a259e34914; `patches-applied.txt` up to `0151-smash4-extended-memory.patch`, the
F2 bats in both zips the same bytes as the repo's.

## Run 93: run 92's dry run fixed: the player numbers, each player's own stage, the character select after a match

Patch 0152 (`cemu/README.md`, "0152"; the build: see the end of this section). Run 92's dry run (the two set-ups different on purpose)
ended with no desync but broken on **both** windows: stocks in a Time match, P2's HUD drawing every modpack element without a proper %,
DK's panel with Mario's stock icon, no hits between the two, a white box for Mario on the results, and back at the character select a new
panel for the pad user. The cause: D slot +0x21, read as a "custom preset", is the slot's **player-number key** (D init 0x02867B30 /
0x02867B48 -> 0x02909BB4 -> PLAYERINFO +3, the player's number, and +0xC, the free-for-all colour); the merge copied the guest's slot-0
record whole into P2, its key 0 with it, so both players were number 0 (the logs' "custom preset 1 -> 0" on both sides; the results
building panel 0 only). The control test (the same set-ups) never changed it. Now each slot keeps its own key, the match descriptor
compares the players' numbers and colours (`players=`) and refuses two players with one number, and the guest's moved pad entries (the
extra panel) are put back when the character select is entered again. And **each player picks his own stage**: nobody waits at the
character select; each goes on to his own stage select; after both, the one who picked first waits for the other, and the stage played
is drawn from the two picks (the same on both PCs). The bats keep their names (`F2_host.bat` / `F2_join.bat`, one new line:
`CEMU_SMASH4_NET_STAGE=each`), logs `F2H_` / `F2J_` as before.

**The one-PC dry run** (as run 92, the same deliberately different set-ups, plus a stage pick on each side):
1. The build into both Cemu folders as run 92 (the same graphic packs, the Extended Memory pack on, the guest's modpack graphic pack
   folder a copy of the host's). Both Cemus' input settings as run 91 (Controller 1 a Wii U Pro Controller on your pad, Controller 2 one
   on the keyboard). The guest's name tag "GUEST" (Tap Jump off, A as special) and, for the test with two tags, a host name tag "HOST"
   with another visible change (e.g. B as jump).
2. `F2_host.bat`: Smash, **Time 2 minutes**, items off; A on the **pad**: DK with the name tag "HOST"; A on the keyboard, fighter 21;
   start: **no wait** here; on the stage select pick **Kongo Jungle 64**. "Netplay: waiting for the other player's pick (... they pick
   their fighter and stage and start)" until the guest has picked his stage.
3. `F2_join.bat` (`127.0.0.1`): Smash; **Stock**; A on the pad: **Mario costume 2 with "GUEST"**; A on the keyboard, fighter 30; start
   (no wait); pick **Battlefield**.
4. Expected on both windows: Time 2 minutes (a clock, no stock icons), the same stage (Kongo Jungle 64 or Battlefield, drawn), DK with
   "HOST" in P1 (red, his own HUD panel with DK's icon and %) and Mario costume 2 with "GUEST" in P2 (blue, Mario's panel and %), hits
   both ways, each player's name-tag controls on both PCs. On the results: DK and Mario's portraits on both windows (A once for your own
   player). Back at the character select: on the host DK with "HOST" in P1 and the keyboard's fighter 21 in P2; on the guest Mario with
   "GUEST" in P1 and fighter 30 in P2 - no extra panel; the rules as each set them. Close both; send both zips.
5. Worth once more: the guest picks his stage first (the guest waits: "waiting for the host's match"); both pick the same stage; one
   picks Random (the other's pick is played, or the logs show what a Random pick leaves in D +0x471); back out of the stage select to
   the character select and start again (nothing was merged yet: nothing to put back).

**What to look for in the logs (0152):**
- At boot, both: `[net] 0148: ... 107 code words checked ...` and `[net] 0152: the player-number keys (D slot +0x21) stay each slot's own
  in the merge and the copy; the character select's state is put back at its entry (hooked at 0x0217750c); the stage:
  CEMU_SMASH4_NET_STAGE=each (hooked at 0x02177298) ...`.
- At each confirm: `0152: the character select confirmed (0x02176C04): no hold here ...` and `0152: the confirm's set-up is this side's
  own for now ...`.
- After each stage select: `0152: the stage select done (0x02177298, before 0x03014E28): this side's stage pick (D +0x470) 001c... sent
  with its pick 1` (the host 0x1C-ish for Kongo Jungle 64, the guest's Battlefield id).
- The host: `0149: the guest's pick 1 merged ...; P2 (the guest's player): fighter ... key 1 -> fighter ... key 1` (the key the same on
  both sides of the arrow), `0152: the player-number keys (...): P1 key 0 -> number 0, P2 key 1 -> number 1; P2 keeps its key 1 (the
  pick's 0)`, `0152: the stage: the host's pick ..., the guest's ...: drawn from the two picks (seed ...: the host's / the guest's) ->
  ...`, `0152: the match set-up (0x02176C04) runs again from the stage step, from the merged D`, then 0149 / 0150's set-up lines (the
  human slots, the names and controls for this battle, `the match set-up 1 sent`), `0152: the stage ... sent with set-up 1`, `0152: the
  stage step: D +0x470 = the drawn stage ...`.
- The guest: `0148: the stage select done (0x02177298): the host's match is taken ...`, `the host's match (set-up 1) written ...` (no
  `custom preset` / key change in P2), `0152: the player-number keys ... kept as this side's own slots': P1 key 0 -> number 0, P2 key 1 ->
  number 1 (the same as the host's)`, `the pads: ... moved P1 <- P2's (pad 3), P2 <- P1's (pad 2)` (as run 92), `0152: the host's
  stage (set-up 1): ... -> ...` (no "isn't the one the host drew with"), the set-up run again, the same names / controls hashes as the
  host's, `0152: the stage step: D +0x470 = the drawn stage ...`.
- At the battle, both: `0152: the players' numbers / colours (PLAYERINFO +3 / +0xC): P1:0/0,P2:1/1` (no "TWO PLAYERS SHARE A NUMBER"),
  the descriptor agreeing, then as run 92 (`0150: P1's exchanged controls installed ...`, P2's), "ended at battle frame ... with no desync".
- The results: `0147: the results screen's panel 0 is slot P1 ...` **and** `panel 1 is slot P2` on both sides.
- Back at the character select: `0152: the character select's own state put back (the character select entered (0x0217750C)): N bytes
  ...; the records P2 (...) ...; the pad entries P1 pad 3 -> 2 ..., P2 pad 2 -> 3 ...` (the guest; the host: its P2's record and the
  ids).

**If something fails** (one Cemu, the debugger): after the battle starts, PLAYERINFO +3 at `0x1047288B` (P1) and `0x10472C2B` (P2):
0 and 1; +0xC (`0x10472894`, `0x10472C34`): 0 and 1 in a free-for-all. A breakpoint at `0x02177298` stops after the stage select:
`r1`'s frame is 0x0217721C's; continuing, `0x02176C04` runs once more and returns to `0x02177298`. A refusal "two players have the same
player number" names the slots (the set-up broken: start again from the character select).

**The build** (0152): Actions run 48462038173 from 57bd8e2, artifact 16361987659 `cemu-smash4-windows-x64`, zip sha1
bf4b883707f52df0162ce30be3c1e8ba78e14cb8, sha256 4655348f58ee4f0ed25534d629d5a99a0d0ba32f646477500e770186b0faf433; the friend kit
alone: artifact 16362611633 `cemu-smash4-friend-kit-windows-x64`, zip sha1 072d9a5233a1cb927023625d9a4f631b32be69aa, sha256
702f1ec066f9018262eefa5dc1659659764710799a91f798c243a0c11f4b6184; `patches-applied.txt` up to
`0152-smash4-net-player-keys-stage.patch`, the F2 bats in the kit the same bytes as the repo's.

## Run 94: the Controls test (and every other mode) played locally

Patch 0153 (`cemu/README.md`, "0153"; the build: not dispatched yet). With `F2_host.bat` / `F2_join.bat`, entering Options > Controls'
test area waited for a second player: every battle seeds at the same place, and the netplay session started at every battle whatever
its mode (Training, Home-Run, Multi-Man, Classic, All-Star, Target Blast, Trophy Rush, Events, the Stage Builder's test too). Now only a
battle set up through the Smash mode's character select is a netplay match; every other battle is played locally on that PC.

**What to check** (one Cemu is enough for 1 - 3):
1. `F2_host.bat` alone (no guest started). Options > Controls, pick a controller, go into the test area: it starts at once, no
   "waiting" note; a note "Netplay: The Controls test is played locally (netplay is for Smash matches)" for a few seconds. Back out:
   the Controls menu as before.
2. The same for Training (and, if time, Home-Run Contest, Multi-Man, Classic): each starts at once and plays locally.
3. Then, with `F2_join.bat` started too, a Smash match as run 93: it syncs as before (the hello, both pick, "ended at battle frame ...
   with no desync"). Also once: the Controls test on both PCs first, then the Smash match.

**What to look for in the logs (0153):**
- At boot: `[net] 0153: only the Smash mode's matches are netplay matches: a battle is one when it was set up through the character
  select's confirm (0x02176C04, hooked; ...`. A `NO GATE` line instead means this exe's code differs (send the log).
- Entering the Controls test: `[net] 0153: the Controls test (battle mode 0x0a, Options > Controls' test area; not set up through the
  Smash mode's character select (0x02176C04)) isn't a netplay match: played locally (no hello, no hold, no session; netplay is for the
  Smash mode's matches)` and no `hello` / `waiting` / `session` line after it. Training: the same with `Training (battle mode 0x18;
  ...)`, and possibly `[net] 0153: the stage step (0x03014E28, from 0x02c8fb88: Training) outside a Smash set-up: left alone`.
- A Smash match: `[net] 0153: the Smash mode's match set-up (0x02176C04): the next battle is a netplay match` at the confirm, then
  `[net] 0153: a Smash match (battle mode 0x05; set up through the Smash mode's character select (0x02176C04)): a netplay match` at the
  battle, then as run 93. A line with `WARNING` (a Smash battle mode without the set-up, or the set-up followed by another mode's battle)
  is worth sending.

## Run 93's result: both Cemus crashed loading the battle; the cause, and run 95 (0154)

**What happened.** The first 0152 dry run (one PC, `F2_host.bat` / `F2_join.bat` with `CEMU_SMASH4_NET_STAGE=each`): both synced, the
host picked Kongo Jungle 64 (D +0x470 `0a0a...`), the guest stage 0x01 (`0101...`); the draw gave the host's. Both Cemus crashed in the
battle's load. The logs (F2H / F2J probe logs) agree to the line: the picks and stages exchanged, `the match set-up (0x02176C04) runs
again from the stage step`, 0149 / 0150's lines, SETTINGS, `the stage step: D +0x470 = the drawn stage 0a0a...`, the heap 0x800000,
the forced battle seed, `[det] armed`, P1 / P2's exchanged controls installed, the heaps 0x1c2000 and 0x6c800000 (0x8000000: the
effect heap in the Extended Memory layout), one frame line, then nothing; Cemu's own log.txt not flushed. Run 92 had the same heaps in
the same order, then the fighters' load and the match. The retry with later syncing (the host waited 83 s) crashed at the same point;
so did both players picking the same stage. Deterministic, and not the stage.

**The cause** (`cemu/README.md`, "0154", with the addresses): the match set-up's PLAYERINFO step also gives each player's fighter and
costume to the fighters' preload, and the game takes that **once per character select** (0x030BFD84 returns at once when its entry's
bit 0 is set; only the character select's entry, 0x02A4C6F0, clears it). 0152 ran the set-up at the confirm with each side's own picks
and again after the stage select with the merged ones, with no character select in between: the preload kept the confirm's fighters
(the host's P2: its keyboard fighter 21; the guest's P1 / P2: Mario / fighter 30) while the battle built the merged ones (DK and
Mario). Both games loaded the wrong fighters' files: the crash. Run 92 (0151's flow) had one pass, with the merged picks. 0152's
report had named exactly this as unconfirmed ("the set-up runs safely a second time"); it doesn't. Certainty: high from the code (the
latch and the two passes); the logs can't show it (the crash comes before anything logs it), 0154's new line does.

**The fix** (0154): with `each`, the confirm's pass leaves the preload call out (a hook at 0x03014E04, only for the match set-up's
call); the pass after the stage select makes it once, from the merged picks. Nothing the player sees changes: no hold before the stage
select, each side's own stage, the later picker waits, the same drawn stage on both PCs. `CEMU_SMASH4_NET_STAGE=host` is 0151's flow
(no hook) and stays the fallback: if `each` still crashes, the F2 bats with `CEMU_SMASH4_NET_STAGE=host` play as run 92 did.

**Run 95: the same dry run on 0153 + 0154** (the build into both Cemu folders as run 93; the bats unchanged):
1. As run 93, the set-ups different on purpose: the host Time 2 min, DK with "HOST" on the pad, the keyboard's fighter 21, Kongo Jungle
   64; the guest Stock, Mario with "GUEST" on the pad, the keyboard's fighter 30, another stage. Expected: the battle loads on both
   windows (DK in P1, Mario in P2, the drawn stage), and the rest as run 93's step 4 (HUD panels, hits, results, back at the character
   select).
2. The same stage on both sides; then the guest picking his stage first; then one backing out of the stage select to the character
   select and starting again (a different fighter the second time).
3. If time: Controls test first (0153: played locally), then the Smash match.

**What to look for in the logs (0154):**
- At boot: the 0152 line ends with `0154: the fighters' preload (hooked at 0x03014e04) left out of the confirm's pass, made once by the
  set-up run again from the merged picks`; `130 code words checked` in 0148's line.
- At each confirm: `[net] 0154: the confirm's set-up: the fighters' preload (0x03014584 at 0x03014E04) left out; ...`.
- At the stage step, both: `[net] 0154: the fighters' preload (the battle's start loads each entry's fighter): P1 fighter 5 costume 0;
  P2 fighter 4 costume ... (left out of the confirm's pass, made by the set-up run again: 8 calls)` - the same fighters on both PCs, the
  merged ones (DK 5 in P1, the guest's Mario 4 in P2), and **no `STALE`** (a STALE line names an entry left from an earlier pass: send
  the logs).
- Then as run 93 (`0152: the players' numbers / colours ... P1:0/0,P2:1/1`, the controls installed, `[det] session 1 starts`, "ended
  at battle frame ... with no desync").
- A crash with a clean `0154: the fighters' preload` line means something else in the second pass: send both zips (and Cemu's
  log.txt if it was written).

**The build** (0153 + 0154): Actions run 48474962130 from 6315029, artifact 16367994836 `cemu-smash4-windows-x64`, zip sha1
a3c786260711bc1444dfa46f4fa7879f7f12514b, sha256 17e4358fc76497ab92ba329f877f811ba34c7d4bbaa0fb480c2a4e312179202a; the friend kit
alone: artifact 16368074862 `cemu-smash4-friend-kit-windows-x64`, zip sha1 f131670f841a3030813087edfb4eaeacae793801, sha256
d35561f6034e9b5dcf1a1b0597288e77122000507986aa28e3fc5ccb3ede9ef8; `patches-applied.txt` up to `0154-smash4-net-preload-once.patch`,
the F2 bats in both zips the same bytes as the repo's.

## Run 95's result (2026-12-10): 0153 + 0154 work

The user's one-PC dry run on the 0153 + 0154 kit (zip sha1 f131670f): "All of the fixes worked successfully". The logs (F2H / F2J):
the battle loaded with each side's own stage pick (no crash), both sides "ended at battle frame 7428 with no desync", 0 rollbacks, the
results' panel 0 / panel 1 as P1 / P2 on both sides with each side confirming only its own player, `0153: a Smash-mode battle (battle
mode 0x00 ...): a netplay match`. One diagnostic didn't do its job: `0154: the fighters' preload ...: the preload manager isn't there`
(the stage step's comparison of the preload entries with PLAYERINFO found no manager to read at that point, so it compared nothing; the
battle loading the right fighters is the evidence). The logs hold no Controls-test battle (no `0153: ... played locally` line); the user confirmed separately that the Controls test no
longer starts netplay.
Next: the two-PC test with the friend; then one controller each (the other player's panel from the link).

## Run 96: one controller per PC (0155)

Patch 0155 (`cemu/README.md`, "0155"; the build: not dispatched yet). The user's wish after run 95: each player needs only his own
controller and doesn't pick a fighter for the other player. What changed:
- **The character select:** only this PC's player joins. P2 is the other player's place, shown as a **CPU panel** with their latest
  pick (Mario until anything has come from them). One human can confirm: the game sees two entrants. The match puts the other player
  there as before (the host's player in P1, the guest's in P2 on both PCs).
- **Live status:** while in the character select, each side sends its player's state ('L': not joined / choosing / ready, the fighter,
  costume and name tag); the other's changes show at the top of the window ("Netplay: the other player is choosing: P1 fighter 4
  costume 1, "GUEST""). The panel itself isn't redrawn while the select runs (the select's panels can't be safely driven from outside:
  `docs/room-design.md` 1.9); it takes their latest pick the next time the select is entered.
- **No Controller 2:** with no Controller 2 in Cemu's input settings, Cemu makes one (a Wii U Pro Controller with no device, not
  saved) on kpad1, because the game only reads a controller it was told is connected: in the battle that channel plays the other
  player's inputs, as the keyboard did. A Controller 2 that is still set (the keyboard) stays the stand-in, as before.
- **0154's diagnostic** now reads the preload manager where the code has it (0x102F9028, not 0x10309028): run 95's `the preload
  manager isn't there` becomes the real comparison, and the entries are logged again at the battle's start.

**The one-PC dry run** (two Cemus as run 95, **one controller each**):
1. The build into both Cemu folders as run 95 (the same graphic packs, the guest's Cemu with its `portable` folder). Input settings:
   - the host's Cemu: Controller 1 a **Wii U Pro Controller on the pad**; **Controller 2 Disabled** (Options, Input settings,
     Controller 2, emulated controller: Disabled; or delete `controllerProfiles\controller1.xml` in its settings folder);
   - the guest's Cemu (`portable\controllerProfiles`): Controller 1 a **Wii U Pro Controller on the keyboard**; Controller 2 Disabled.
   The bats now only check Controller 1 (and say so if a Controller 2 is still set).
2. `F2_host.bat`: Smash, Time 2 minutes, items off. Expected right away: **P2 is a CPU** (Mario) and a note "Netplay: P2 is the other
   player's place (a CPU panel until the match starts): join with your own controller and pick". Press A on the **pad** only: DK with
   "HOST" in P1. Don't touch the CPU panel.
3. `F2_join.bat` (`127.0.0.1`): Smash, Stock. Its P2 is a CPU too: the host's place (DK if the host already picked: it shows the host's
   latest pick; else Mario). Click the guest's window, press A on the **keyboard**: Mario costume 2 with "GUEST" in P1. Watch the host's
   window: "Netplay: the other player is choosing: P1 fighter 4 costume 1, "GUEST"" (and the guest's window shows the host's line).
4. Start on each (one human + the CPU: the game lets it start); each picks a stage. When one confirms, the other window shows "... is
   ready". Expected in the battle: DK "HOST" in P1 played with the pad on the host's window, Mario "GUEST" in P2 played with the
   keyboard on the guest's window, hits both ways, no CPU anywhere, the drawn stage, the host's rules (Time).
5. Results: A once for your own player on each window. Back at the character select: P1 your own fighter on your controller, P2 the CPU
   again, now showing **the other player's fighter** (the host's window: Mario costume 2; the guest's: DK).
6. A second match with other fighters; then once with **Controller 2 set again** on the host (the keyboard, the two-controller way):
   the host's select gets no CPU once the keyboard joined, and the match plays as run 95.

**What to look for in the logs (0155):**
- At boot, both: `[net] 0155: Cemu's Controller 2 made as a Wii U Pro Controller with no device on kpad1 (CEMU_SMASH4_NET_PADS=remap,
  the stand-in on kpad1 (pad index 3), no controller there in Cemu) ...`; `[net] 0155: one controller per PC: the other player's place
  a CPU panel (CEMU_SMASH4_NET_OTHER_PANEL=cpu) ...; the fighters' preload read at [0x102f9028]`; 0148's line `136 code words checked`.
  With Controller 2 set instead: `[net] 0155: no virtual Controller 2: kpad1 has a controller in Cemu already ...`.
- The select's entry: `[net] 0155: the other player's place: P2 a CPU panel (was none), fighter 4 costume 0 (nothing from the other
  player yet: the default); this side's own player not joined yet ...`, then `[net] 0155: this side's player hasn't joined the character
  select ('L' 1, the character select entered)`.
- While picking: `[net] 0155: this side's player is choosing: P1 fighter 5 costume 0, "HOST" ('L' 2, the character select)` and
  `[net] 0155: the other player is choosing: P1 fighter 4 costume 1, "GUEST" ('L' ...)`; at the confirm `... is ready ...`.
- The merge (host): `0149: ... P2 made for pad 3 (not joined here)` in the pad line; the guest's copy: the host's P1 on pad 3.
- The stage step: `[net] 0154: the fighters' preload (the battle's start loads each entry's fighter): P1 fighter 5 costume 0; P2 fighter 4
  costume 1 (left out of the confirm's pass, made by the set-up run again: 8 calls)` - **no longer** `the preload manager isn't there`.
- The barrier: `[net] 0147: the other side's player plays here on kpad1 (the stand-in: the next pad Cemu has a controller on); this
  side's own on kpad0`. The session start: `[net] 0155: the fighters' preload at the battle's start (the manager [0x102f9028], ...): P1
  fighter 5 costume 0; P2 fighter 4 costume 1` (or `the entry not set` if the load takes the bit back: information).
- Back at the select: `0152: the character select's own state put back ...`, then `[net] 0155: the other player's place: P2 a CPU panel
  (was CPU fighter 4 costume 0), fighter 4 costume 1 (the other player's lobby state ('L' ...))`.

**Debugger checks** (Cemu's debugger, if something looks wrong):
- The CPU panel: a breakpoint at `0x02A4C6F0` (the select's entry, right after 0155's write): D's P2 at `0x1048BE4C`: `+0x1E`
  (`0x1048BE6A`) 00 = CPU, `+0x1F` (`0x1048BE6B`) the fighter, `+0x20` the costume; P2's pad entry `0x10488DA4` starts `FF 78`. The menu
  mode `0x104882A8` is `00000031` (Smash).
- The virtual controller: kpad1's connect entry `0x10575724` (0x10575700 + 0x24): byte `+1` (`0x10575725`) = 01 once Cemu has
  connected it (byte `+0`, `0x10575724`, must be non-zero, as it was for run 95's keyboard); in a battle a breakpoint at `0x03371D84`
  (KPADReadEx) hits with r3 = 1 every frame.
- The preload manager: the word at `0x102F9028` is a pointer; its entries at pointer + 0x58 + slot x 4.

**If the CPU panel misbehaves** (the human's A takes P2 instead of P1, the select won't start, a crash at the select's entry): set
`CEMU_SMASH4_NET_OTHER_PANEL=off` in both bats and use the keyboard as Controller 2 as in run 95 (everything else of 0155 stays); send
both zips. `CEMU_SMASH4_NET_OTHER_PANEL=plain` keeps the CPU but always as Mario (if another fighter as a CPU misbehaves).

**The build** (0155): Actions run 48484753307 from 09cea8a, artifact 16373196827 `cemu-smash4-windows-x64`, zip sha1
85df64e2710f3e80c704754f49d6e266e347acea, sha256 932327c8916968425ebd62ea5e8f2c050cbab1d0911a58398ce1b5a00b414ad0; the friend kit
alone: artifact 16371958670 `cemu-smash4-friend-kit-windows-x64`, zip sha1 07d323ea1fba90eafd49cdc5147c489e6cf838cd, sha256
d45c36eab54d9081511338e6cf1850664b0f0fc67388eb7e7e8bb71474d39987; `patches-applied.txt` up to `0155-smash4-net-one-pad.patch`, the
F2 bats in both zips the same bytes as the repo's.

**Result (2026-12-10, the 0155 kit: Actions run 48484753307, the friend kit's zip sha1 `07d323ea`).** "The CPU panel doesn't appear",
"the P2 slot was empty". Both logs, at every entry of the character select: `[net] 0155: the character select entered in menu mode 0x1
(MODE +0x68; not 0x31 Smash or 0x32 8-Player): no placeholder`: 0155's check for the Smash mode was wrong (the Smash menu's select
runs in mode 0x1), so the placeholder was never written. Both sides also logged `[net] 0155: no virtual Controller 2: kpad1 has a
controller in Cemu already`: Controller 2 was still set, so the virtual pad wasn't tried either. What worked: the lobby ('L') both ways,
with the names (`the other player is choosing: P1 fighter 255 costume 0, "HOST"`: fighter 255 is "not picked yet"). Fixed in 0156
(Run 97).

## Run 97: the CPU panel made (0156)

Patch 0156 (`cemu/README.md`, "0156"; the build: not dispatched yet). What changed since run 96:
- **The CPU panel is made in the Smash menu's select.** 0155 waited for a menu mode (0x31) that isn't the Smash menu's (0x1). The hook
  is the Smash flow's own select, so the placeholder is now made at every entry of it (Smash, and 8-Player).
- **It is made the game's way.** The fields the game itself writes when a panel's button turns it into a CPU (0x028BB95C): the level 3,
  "no controller on it" (+0x1B 0xFF), the record's other bytes and MODE's word for the slot, as well as the type, fighter and costume.
  The select's panels read D every update (0x028BBDE0 compares each slot's type with what it shows), so a CPU written at the entry is
  drawn as soon as the select runs.
- **A watch and full logs.** Every field before and after the write is logged. If the select's start clears P2 back to "none" within
  about 5 s, the placeholder is put back once (logged); the first change after that is logged and left alone (it's yours).
- **The bats** now say plainly when Controller 2 is still set, and how to turn it off.

**Before the run: turn Controller 2 off in both Cemus** (the bats now warn if it's set). Close Cemu, start Cemu.exe on its own,
Options, Input settings, the **Controller 2** tab, **Emulated controller: Disabled**, close the window. Or, with Cemu closed, rename
`controllerProfiles\controller1.xml` (the guest's: `portable\controllerProfiles\controller1.xml`) to `controller1.xml.off`. Controller 1
stays your own Wii U Pro Controller.

**The one-PC dry run** (as run 96, one controller each):
1. `F2_host.bat`: no Controller 2 warning. Smash, Time 2 minutes, items off. Expected right away: **P2 is a CPU** (Mario: nothing has
   come from the guest yet) and the note "P2 is the other player's place ...". Press A on the pad: your player joins **P1**; pick DK.
   Don't touch the CPU panel.
2. `F2_join.bat` (`127.0.0.1`): Smash. Its P2 is a CPU too, showing the host's latest pick (DK). Join with the keyboard in P1, pick Mario.
3. Start on each (one human + the CPU); each picks a stage. The battle: DK "HOST" (the host's pad) vs Mario "GUEST" (the guest's
   keyboard), no CPU anywhere.
4. Results; back at the select: P2 the CPU again, now the other player's fighter.
5. If the CPU panel doesn't show, or shows and then goes: note when (at once, after a few seconds, after a press) and send both zips.

**What to look for in the logs (0156):**
- At boot: `[net] 0156: the placeholder in the Smash sequence's select in any menu mode ...; 34 code words the same`, and **no** `no
  virtual Controller 2: kpad1 has a controller in Cemu already` (instead `Cemu's Controller 2 made as a Wii U Pro Controller with no
  device on kpad1 ...`).
- The select's entry: `[net] 0156: the character select entered in menu mode 0x1 (the Smash sequence's select:
  CharacterSelectNormalScene)`, `[net] 0155: the other player's place: P2 a CPU panel (was none), fighter 4 costume 0 ...` and
  `[net] 0156: P2 before: type 1 ...; after (the game's CPU path's fields): type 0 +18 00 level 3 pick 04/04 costume 00/00 pad ff +50
  ffffffff +58 ffffffff MODE+DDC 150 ...`.
- About 5 s in: `[net] 0156: P2 still the CPU panel written, 300 GamePad reads into the character select: type 0 ...` (good), or
  `P2 cleared by the character select ... put back once` (the select's start cleared it: tell me), or `P2 changed by the character select
  ...` (a press on it, or the select's own: tell me which).
- The rest as run 96 (the lobby lines, the merge's `P2 made for pad 3 (not joined here)`, the preload lines).

**Debugger checks** (if P2 shows "none"): a breakpoint at `0x02A4C6F0` (right after 0156's write): D's P2 at `0x1048BE4C`: `+0x1E`
(`0x1048BE6A`) 00, `+0x1B` (`0x1048BE67`) FF, `+0x19` 03; the menu mode `0x104882A8` is `00000001`. In the select a breakpoint at
`0x028BBE10` (a panel reading its slot's type): r6 + 0x1E = `0x1048BE6A` for P2's panel, and the byte there 00.

**If the CPU panel still misbehaves:** `CEMU_SMASH4_NET_OTHER_PANEL=off` in both bats and the keyboard as Controller 2, as run 95.

**The build** (0156): Actions run 48490533129 from 344b1b5, artifact 16375985649 `cemu-smash4-windows-x64`, zip sha1
deae4fe534fc013d52ffef7194fdbef558b8cea8; the friend kit alone: artifact 16376085426 `cemu-smash4-friend-kit-windows-x64`, zip sha1
adfb03613e5cfb0e966f4618d1ec2404ffb8284a, sha256 5a48fdc7a71b7251b66d4d1eb4680449c95663afb7f9ebe66dd883b3a68fdcac;
`patches-applied.txt` up to `0156-smash4-net-cpu-panel.patch`.

## Run 97's result (2026-12-10): 0156 works, one controller per PC

The user's one-PC dry run on the 0156 kit (zip sha1 adfb0361), Controller 2 Disabled in both Cemus: "There were no issues." The logs
(F2H / F2J): `0155: Cemu's Controller 2 made as a Wii U Pro Controller with no device on kpad1` on both sides (the virtual Controller 2
used for the first time, and the other player's inputs played through it); `0156: P2 still the CPU panel written, 300 GamePad reads
into the character select` (the game kept the CPU fields; no put-back needed); 0154's corrected diagnostic read the preload entries
(`P1 fighter 4 costume 0; P2 fighter 3 costume 1`, the same on both sides); both sides "ended at battle frame 7428 with no desync".
Next: 0157 (the Online button leads to the netplay flow with the 1on1 select; the Smash button stays local).

Later the same day, on the same kit, the user ran a one-PC dry run with two modpack fighters, **Cementoss and Sephiroth on Smashville**
(the moving platform): "No desync or lag" (no logs sent).

## Run 98: the 1on1 select (probe)

Patches 0157 and 0158 (`cemu/README.md`, "0157" and "0158"; the build: the push's Actions run). New bats: **`F3_host.bat` /
`F3_join.bat`** (the F2 bats' settings plus `CEMU_SMASH4_NET_ENTRY=online`, `CEMU_SMASH4_NET_CSS=1on1`,
`CEMU_SMASH4_NET_SUDDEN_DEATH=session`, `CEMU_SMASH4_NET_SD_FROM=60`; logs `F3H_` / `F3J_`). The F2 bats are unchanged (their matches
still start from the Smash button). What changed:
- **The Online button enters netplay (0157).** On the main menu, **Online** skips the Nintendo Network prompt, the login and the Online
  menu: it runs the Smash button's own sequence (menu mode 1, MeleeLocal's own rules build) with the **1on1 character select**
  (CharacterSelect1on1Scene) in place of the Normal one, then each side's stage select, the draw and the match. Back out of that select
  goes to the **main menu**. Only matches started this way are netplay matches.
- **The Smash button stays the game's own, local**, with the F3 bats too: its select, CPUs, rules and battles as in a plain Cemu (no CPU
  placeholder, no lobby, no hello).
- **Sudden Death over netplay (0158).** A tie (Time, or Stock with a time limit; whatever the game sends to Sudden Death) used to end the
  netplay session with the timer, and then nobody could move. Now, when the game enters Sudden Death (the battle sequence's state 3,
  0x02FB8C30), a new netplay session starts for it: no countdown filler, lockstep for its first 60 frames, then rollbacks as in the match,
  to Sudden Death's own game set; then the results as after any match.

**The one-PC dry run** (as run 97: one controller each, Controller 2 Disabled in both Cemus; the host's Cemu folder and a second one
with a `portable` folder for the guest):
1. `F3_host.bat`. Start Smash 4. **First check the Smash button stays local:** Smash -> the usual select with P2 empty (no CPU panel,
   no "Netplay:" message at the top); back out to the main menu.
2. On the main menu press **Online**. Expected: no "Connect to Nintendo Network?" prompt; the note "Online: the netplay match's select
   (back out of it to return to the main menu)"; the **1on1 select** with P2 a CPU panel (Mario until the guest picks). Note what the
   screen shows: the panels, the title, a countdown ("Left: N") or not, the top bar (rules: it should read the rules you set in Smash).
3. **Back out once** (B): expected the main menu (not the Smash page). Press Online again.
4. `F3_join.bat` (`127.0.0.1`): Online on the main menu too, join with the keyboard, pick Mario. The host: DK.
5. Start on each; each picks a stage. The match: DK "HOST" vs Mario "GUEST", no CPU.
6. **Sudden Death, Time:** the 1on1 select has no rules button (its top bar is display only, `docs/room-design.md` 1.10), so the host
   sets the rules in **Smash** first (the Normal select's rules: **Time, 1 minute**), backs out to the main menu, then Online (does the
   match use them? MeleeLocal builds the rules from what the menu holds: tell me if not). Don't hit each other (or take one KO
   each): the timer ends tied -> Sudden Death. Expected: both players move at 300 %, the picture on both PCs the same; the first KO
   ends it; the results.
7. **Sudden Death, timed Stock:** the host sets **Stock, 2 stocks, time limit 1 minute** the same way (Smash, rules, back, Online).
   Let the timer run out with the same stocks (no KO): Sudden Death as in 6.
8. If you can, a **simultaneous last KO** (both on the last stock, both blasted at once): does the game give Sudden Death? (Either way
   0158 follows the game.)
9. Results (A for your own player), back to the select, then back out: the main menu. Close Cemu; send both zips.

**What to look for in the logs:**
- At boot: `[net] 0157: CEMU_SMASH4_NET_ENTRY=online: the main menu's Online button starts the netplay flow: the key 3 at 0x0218ABDC
  ...` (not `NO REDIRECT`), and `[net] 0158: Sudden Death (the battle sequence's state 3, 0x02FB8C30) gets a netplay session of its own
  ...` (not `NO Sudden Death session`).
- Smash (step 1): `[net] 0157: the Smash button's character select entered (0x0217750C): the game's own ...`; any battle there:
  `[net] 0153: ... isn't a netplay match: played locally ... (0157: ... netplay matches start from the Online button)`.
- Online (step 2): `[net] 0157: the main menu's Online button (0x0218ABDC): the key 3 posted ...`, `[net] 0157: the select's name
  (0x02176FAC ...): CharacterSelect1on1Scene (0x10020f54 ...`, `[net] 0157: the select's start (the Online path at 0x..., from
  0x02034b70: CharacterSelect1on1Scene): local panels +0x154 N, places +0x158 M; the top bar mode_1 (D +0x458 0 ...); D +0x6BC 0: the
  start needs 2 entrants (0x0290CDFC); the placeholder in P2` (the scene's +0x154 / +0x158: tell me the numbers), then 0156's CPU panel
  lines as in run 97.
- The back (step 3): `[net] 0157: back out of the CharacterSelect1on1Scene (the sequence's end, 0x02C87D30): the main menu ...`.
- The confirm and stage select: `[net] 0157: the CharacterSelect1on1Scene confirmed (the set-up 0x02176C04, from 0x02176D90): this side's
  stage select next`, `[net] 0157: the stage select done on the Online path ...`, 0152's draw lines, `[net] 0153: ... a netplay match`.
- Sudden Death: `[net] 0158: Sudden Death (0x02FB8C30, the sequence 0x..., session 1 frame F; ...): the match's netplay session ended at
  its end; a new one for Sudden Death ...`, `[det] 0158: armed for Sudden Death ...`, `[net] 0158: Sudden Death's session: no free
  countdown ..., rollbacks from its frame 60 ...`, the new session's hello, `[det] 0158: Sudden Death's session frame F: the game-set
  byte (FighterManager +0xA8) clear ...` (if instead `WARNING: ... has been set since the timed match`, Sudden Death won't end the
  session by itself: tell me), then `ended at battle frame ... with no desync: the match ended` a second time. The recording of Sudden
  Death: `smash4_net_replay_sudden_death.bin` (if recording).

**Debugger checks:**
- The Online press: a breakpoint at `0x0218ABDC`: after it r4 = 3 (0157's hook). The select's name: at `0x02176FC4`, r31 =
  `0x10020F54` (1on1).
- The back: at `0x02C87D34`, r9 = 2 (main menu) on the Online path, 3 on the Smash button's.
- The select's start check `0x0290CDFC`: D +0x6BC is `0x1048C488` (0: two entrants needed).
- Sudden Death: a breakpoint at `0x02FB8C30` (state 3's enter); after `0x02FB876C` SETTINGS +0x14 has bit `0x00100000`; the game-set
  byte is `[0x102F7024] + 0xA8`.

**If it misbehaves:** the 1on1 select doesn't run right -> `CEMU_SMASH4_NET_CSS=normal` in both F3 bats (the Online button then opens
the Normal select, still the netplay flow); or `internet`. Sudden Death desyncs or hangs -> `CEMU_SMASH4_NET_SUDDEN_DEATH=off` (each PC
plays it alone, as before), or `CEMU_SMASH4_NET_SD_FROM=0` / a larger value. The F2 bats are run 97's flow.

**The build** (0157 + 0158): Actions run 48498019855 from 7911a8a (started by the push), artifact 16378932349
`cemu-smash4-windows-x64`, zip sha1 4483ebdfa9fda15be75b484ce89c8e362d511269; the friend kit alone: artifact 16379242161
`cemu-smash4-friend-kit-windows-x64`, zip sha1 80a56e86bfbefdc5d996e79e0e00665e52bb4086, sha256
14bd303f3b4d1ac4ef90332e2a60bafd7624d210a852c749947ca72a770aad01 (sent as `cemu-smash4-0158-friend-kit-F3.zip`, with the F2 and F3 bats);
`patches-applied.txt` up to `0158-smash4-net-sudden-death.patch`.


## Run 98's result (2026-12-10): the items, then a clean match

Two PCs (the user and the tester, an hour apart in time zones), the F3 bats on the 0158 kit. Seven runs:
- **r98a - r98d: four desyncs**, always the first `rng` difference and nothing else at that frame: RNG instance 0 only, the host one draw
  ahead; at session frame 931 (r98a) and **849** (r98b DK vs Fox on Jungle Hijinxs, r98c with a Ganondorf host, r98d with the same
  graphics preset on both PCs, ruling the graphics out). The same frame in three different matches pointed at something drawn on a
  fixed schedule from the fixed battle seed.
- **r98e: the hosts swapped.** The user's PC, now the guest, diverged at 1011 and **an item spawned only on the user's PC**. 0148's log
  had already listed the SETTINGS bytes it didn't copy: `+0x6C here 02 there 00`.
- **The cause** (read in both exes, the same words; `cemu/README.md` "0159"): SETTINGS +0x6C is the **item frequency**. The set-up's
  builder 0x03013858 copies it from each console's own save (0x030138B0 `bl 0x02FFB53C` -> save +0xE4, the Smash rules' item block;
  0x03013A98 `lbz r12, 0(r18)`; 0x03013AA0 `stb r12, 0x18(r28)`), on the Online path too (0157 runs the Smash button's set-up).
  0148 copied only the switches +0x70 - +0x9F. An item spawner tests +0x6C (0x02CC4854 `lbz r0, 0x6c(r3)`, 0x02CC485C `beq`) and then
  draws instance 0 (0x02CC486C `bl 0x02AB9A60`): the PC with items on (the user's, Medium = 2) rolled for an item the other didn't.
  Confirmed: the user set Item frequency to None in the Smash rules (the tester's already was), then:
- **r98f: clean.** DK (the host) vs Little Mac on Jungle Hijinxs, about 64 ms round trip, 2569 rollbacks, about 59.6 fps: "ended at
  battle frame 7075 with no desync"; 0148: "every other byte the same". (A `rng` difference at frame 7590 in the checksum logs is after
  the session's end: not a desync.) **This is run 98's result: the first clean two-PC match on the Online path.**
- **r98g: no desync** ("ended at battle frame 11611" on both), but after the results **the host's controller did nothing** in the
  character select it went back to (the guest's worked). Not explained by the logs (nothing in the probe touches this side's pad
  outside the battle session; 0147's results fallback reads only the other side's pad and wasn't on; the host's own record went to
  fighter 255 a second after the entry): 0160 logs the select's pads and the put-back's bytes for run 99.
- Confirmed vs inferred: the +0x6C path, the spawner's test and draw, and the per-console save read are read from the code; that this
  spawner (and not another +0x6C reader) made r98's extra draw is inferred from the frame, the instance and r98e / r98f. The time zones
  differed in every run: Smashville's load keeps the local hour (0x025CC3C4 via 0x033F2694's calendar read) in its state, but no run
  used Smashville and no desync needs it, so it is left alone (run 99 checks it).

The fix, **0159**: the guest takes every SETTINGS byte from the host's but the seed; the items **off on the Online path** by default
(its select shows none; `CEMU_SMASH4_NET_ITEMS=host` plays the host's Smash rules' items, shown on both screens); the rules hashed into
the first frame's descriptor and a difference refused; the RNG draws named (RN lines; at a desync the last 32 frames' draws in the probe
log); the 1on1 select's 45 s countdown not started on the Online path (at 0 the game picks for everyone). **0160**: the select's pads
watched after each entry.

## Run 99: rules, items, the countdown, Smashville, the select after the results

Patches 0159 and 0160 (`cemu/README.md`). The F3 bats are unchanged (every new setting's default is the one wanted). Two PCs as run 98
(different time zones are fine, wanted even).
1. Both: `F3_host.bat` / `F3_join.bat`. Leave the Smash rules' Item frequency as it is (Medium on one PC is fine now).
2. Online on both. **The countdown:** the 1on1 select shows no "Left: N" and nothing happens after 45 s (wait a minute on the select
   before picking; tell me if a countdown shows or the game picks for you).
3. Pick, stage, match on **Jungle Hijinxs** (as r98): expected no items (`CEMU_SMASH4_NET_ITEMS=auto`) and no desync.
4. Results (A for your own), back to the select: **move your cursor, both PCs, for 10 s** (the host especially). Tell me whether it moves.
5. A second match on **Smashville** (the clock-dependent stage), to its end.
6. Optional, items: both bats with `set CEMU_SMASH4_NET_ITEMS=host` added: the host's Smash rules' items in play on both PCs (the
   notice "Netplay: items are ON in this match" at the set-up); a match with items, expected no desync.

**What to look for in the logs:**
- At boot: `[net] 0159: the match's rules: the guest takes every SETTINGS byte from the host's ... items: off on the Online button's
  path ...`, `[det] 0159: the RNG draws noted: 247 of 247 draw sites hooked ...`, `[net] 0159: the Online path's select countdown: not
  started (0x02034B48 / 0x02040C14 ...)`.
- At the select: `[net] 0159: the select's countdown (2700 frames, 0x02034b48: CharacterSelect1on1Scene) not started on the Online
  path ...`; `[net] 0160: the character select (entry N of this run), T GamePad ticks in: pads read kpad0 R reads (..., changed C ...)
  ...` every 2 s for 15 s (at the select after the results, kpad0's "changed" on the host is the answer to r98g: 0 = the input isn't
  reaching the game).
- At the set-up: the host `[net] 0159: the items off for the netplay match (...): SETTINGS +0x6C 2 -> 0` (or `the item frequency ...
  0`); the guest `[net] 0148: SETTINGS (0x10470d30): ...; 0159: N other bytes made the host's (the seed +0xA8 kept): ...; the rules
  hash now X (the host's X)`.
- Back at the select: `[net] 0152: the character select's own state put back ...` then `[net] 0160: the bytes put back: ...`.
- In the checksum logs: `RN session frame site:caller:instance ...` lines; at a desync, `[net] 0159: the RNG draws of the last frames
  before the desync ...` in the probe log and `tools/rollback/compare_checksums.py` names the one-sided draws.
- A refusal `the match's rules differ between the two games (...)`: tell me (0159 should make that impossible).

**If it misbehaves:** the countdown back -> `CEMU_SMASH4_NET_CSS_COUNTDOWN=on`; the watch's lines in the way -> `CEMU_SMASH4_NET_CSS_WATCH=off`;
the RNG hooks suspected -> `CEMU_SMASH4_RNG_LOG=off`; a rules refusal you want to play through -> `CEMU_SMASH4_NET_RULES_CHECK=info`.

**The build** (0159 + 0160): Actions run 48514765944 from 60abe9d (started by the push), artifact 16391531130
`cemu-smash4-windows-x64`, zip sha1 c80d4de139da17b8a4992098b3f8487d1b01b712; the friend kit alone: artifact 16391351210
`cemu-smash4-friend-kit-windows-x64`, zip sha1 f5a1ccb47d79bf4e211080c6cee9fea1052f997c, sha256
8bbae3a2e7d83dfc06c53dd450124bdfb1f8483f9d766234c5a4c5beaccc4261 (sent as `cemu-smash4-0160-friend-kit-F3.zip`);
`patches-applied.txt` up to `0160-smash4-net-css-pad-watch.patch`.

## Run 99's result (2026-12-10): no desync on Jungle Hijinxs, the guest's dead select, Smashville refused

- **r99a (Jungle Hijinxs, the host fighter 63, the guest 23):** "ended at battle frame 7487 with no desync" on both sides. 0159 worked:
  the host's `0159: the items off for the netplay match (...): SETTINGS +0x6C 2 -> 0`, the guest `every other byte the same as the
  host's already`, the 1on1 select's countdown not started on either PC.
- **The select after the results: the guest's controller did nothing** (and in r98g it was the guest's too, not the host's). 0160's
  watch on the guest's second entry: `P1 type 2 fighter 23 ... entry pad 2 byte 1 0x22 ..., PLAYERINFO +9 3 +0x54 00000000; P2 type 0
  fighter 63 ... PLAYERINFO +9 2 +0x54 80010000`; the host's (working) `P1 ... entry pad 2 ..., PLAYERINFO +9 2 +0x54 80000000`. 0152
  put D and the pad entries back, PLAYERINFO kept the match's layout: the guest's own player, P1 in its select on pad 2, had the
  stand-in's pad 3 there, and the input manager's slot -> pad table built from it (0161, `cemu/README.md`). 0160's "changed" stayed 0
  even where input worked: it hashed KPAD +0x00 - +0x5F, a Pro Controller's buttons are at +0x60 (fixed in 0161).
- **r99b (Smashville, the host's clock an hour ahead of the guest's):** refused by 0147's start check at battle frame 1 (`g.rng: here
  e6013f1c5aa6858a, there e25991248bdb3dcd`); the G lines differ in `rng` only from session frame 0; the RN lines at frame 1 are
  Smashville's (the host `02ab9aa0:025d0c58:0` x7, the guest x6 and `02ab9aa0:025d1e10:0`). Smashville's load reads the calendar
  (0x025CC5F8) before the session's first frame, on each PC's own local time: another time of day, other draws. No pre-session draws
  were logged (0159 notes them in the session only).

## Run 100: Smashville across time zones, the guest's select after the results

Patch 0161 (`cemu/README.md`). The F3 bats are unchanged (every new setting's default is the one wanted: `CEMU_SMASH4_NET_CALENDAR=host`).
Two PCs as run 99, **in different time zones** (or one PC's clock an hour off).
1. Both: `F3_host.bat` / `F3_join.bat`; Online on both.
2. Pick, stage **Smashville**, play the match to its end. Expected: it starts on both PCs (no "the matches differ" at frame 1), no
   desync, and both PCs show the same time of day on the stage: the host's (morning / day / evening / night by the host's clock; on a
   Saturday from 19:30 K.K. Slider).
3. Results (A for your own), back to the select: **the guest (the tester) moves the cursor and presses A for 10 s**, the host too.
   Tell me whether each cursor moves.
4. A second match (any stage) from that select, then back to the select once more: the same check.

**What to look for in the logs:**
- At the host's set-up: `[net] 0161: the calendar for this match (CEMU_SMASH4_NET_CALENDAR=host): the host's local time ...`; on the
  guest `[net] 0161: the calendar for this match: the host's (...): the host's local time ... (this PC's own ...)`.
- At the battle's load, both PCs: `[net] 0161: the calendar read by 0x025cc5f8 (Smashville's time of day, its load) (the battle's
  load): <the host's time> given (the host's); this PC's own ...`, and `[det] 0161: N RNG draws in the battle's load (...)` with the
  same N and sites on both PCs; the checksum logs' `RP` lines equal (`tools/rollback/compare_checksums.py` names the first that
  differs if not).
- Back at the select: `[net] 0161: PLAYERINFO put back (...): ... P1 (4 bytes): kind 0 pad 3 ... -> kind 0 pad 2 ...; the input
  manager (...): ... its slot -> pad table (+0x2F4) P1 3 -> 2, P2 2 -> -1 ...` on the guest; then 0160's watch: `kpad0 R reads (last
  return 1, changed C, a button held H, ...)` with C and H above 0 while the tester presses, `PLAYERINFO +9 2` for P1 and `the input
  manager's slot pads (+0x2F4, P1 - P8) 2 -1 ...`.

**If it misbehaves:** Smashville still refused -> both probe logs' `0161: the calendar` lines and the checksum logs (the `RP` lines);
`CEMU_SMASH4_NET_CALENDAR=fixed` on the host gives both PCs 2026-01-01 00:10 (late night). The guest's select still dead -> both probe
logs from the second select entry on (0161's put-back line and 0160's watch).

**The build** (0161): Actions run 48525072236 from 3186331 (started by the push), artifact 16398070557
`cemu-smash4-windows-x64`, zip sha1 8ff1549269cef24053165f9a4d25dd02f37a9e5e; the friend kit alone: artifact 16398220289
`cemu-smash4-friend-kit-windows-x64`, zip sha1 760b1243d9a2e06f64177b21fa7f6d8a7b4855dd, sha256
57df0a18ee7e0cff631059b0facc09cd3c7c359b3ccdc2f30559cf01cc5824bc (kept for run 100 while the tester is away, as
`cemu-smash4-0161-friend-kit-F3.zip`); `patches-applied.txt` up to `0161-smash4-net-select-playerinfo-calendar.patch`.

## The iroh connection: an invite code instead of Radmin VPN (0162, the F4 bats)

Patch 0162 (`cemu/README.md`, "0162"; the spike: `docs/iroh-spike.md`). `CEMU_SMASH4_NET_TRANSPORT=iroh` connects the two Cemus
with an invite code through iroh (QUIC datagrams: a direct path between the PCs when their routers allow it, else n0's public relay):
no VPN, no address typed or shown, no port to open. `udp`, the default, is the link of 0101 - 0161 unchanged (F1 - F3).

How it fits on what was there:
- **One connection for the whole Cemu run** (`Smash4Net::IrohRoom`): the host opens a room at the first install and gets the code
  (the room window shows it and puts it on the clipboard); the guest pastes it (or `CEMU_SMASH4_NET_CODE`). Every battle and the match
  link use it; a game restart keeps it.
- **Two channels on it** (`Smash4Net::Mux`): each datagram's first byte is the channel, 1 the battle's link (GekkoNet's datagrams and
  the link's own control messages, as 0125 - 0161 send them over UDP 7000 / 7001), 2 the match link (0148 - 0161's, UDP 7002 / 7003
  before; 0161's 'T' included), each keeping its own resends. Messages over 1161 bytes go in fragments, so no datagram is over 1162
  bytes (iroh's least on a fresh path); 0148's 'M' set-up (1207 bytes) is the only one that needs two.
- **GekkoNet's adapter** is 0125's over the link, with a fixed 1-byte peer address (the room has one other player).
- **Logs:** the room's state, path and RTT as they change and every 60 s (`[net] 0162: ...`), the channels' counts at each session's
  agreement and end (`[net] 0162: the link: iroh, direct, RTT ...`). Never an address, never the code.

Bats: `F4_host.bat` / `F4_join.bat` (F3's with `CEMU_SMASH4_NET_TRANSPORT=iroh`, no address prompt; logs `F4H_` / `F4J_`), in the
friend kit next to F2 / F3. A run with them:
1. The host starts `F4_host.bat`, then Smash; Cemu's "Netplay room (host)" window shows the code (already on the clipboard). Send it.
2. The guest starts `F4_join.bat`, then Smash; in "Netplay room (join)" paste the code, Connect. Both windows say "Connected (direct)"
   or "Connected (relay)" with the round trip, then hide.
3. Online, picks, a match, as F3.

**What to look for in the logs:** `[net] 0162: CEMU_SMASH4_NET_TRANSPORT=iroh: ...` at start; the host's `the room is open after N ms`;
both `connected to the other player ... on a direct path|on the relay; RTT x ms`; path changes (`the path is now direct (was
relay)`); the 60 s summary (RTT min / avg / max); each session's `[net] 0162: the link: ...` with `the largest datagram N bytes (at most
1162)` and `not taken by the connection 0`. Over the relay expect n0's latency (the spike's forced-relay test: about 45 ms RTT).

**If it misbehaves:** no connection -> both probe logs' `0162:` lines and the room windows' text; `CEMU_SMASH4_NET_IROH_PATH=relay` on
both PCs forces the relay (no direct path tried; the relay is reached over HTTPS, so it also works where UDP is blocked); the F3
bats over Radmin VPN remain the fallback.

**The build** (0162): Actions run 48531874799 from 2a6dc07 (started by the push), artifact 16399529297 `cemu-smash4-windows-x64`,
zip sha1 1224be7ada8bdec774c6dd6ab1c74e81777d9be5; the friend kit alone (F2, F3 and F4 bats): artifact 16399274393
`cemu-smash4-friend-kit-windows-x64`, zip sha1 85a2233d9755736333b0b78df2e343439e14b532, sha256
d93cba83e65224832e6f3c7e7eb360517a3d1ca0ec67a8155bcf07bce6724e70; `patches-applied.txt` up to `0162-smash4-net-iroh.patch`.

**The one-PC dry run (2026-12-10):** the user ran F4_host.bat and F4_join.bat (two Cemu folders, one PC) from the 0162 kit
(`cemu-smash4-0162-friend-kit-F4.zip`, zip sha1 85a2233d9755736333b0b78df2e343439e14b532): "The dry run worked" (the room windows, the
code pasted, the connection and the match; no logs sent). Still for the two-PC run with the tester: hole-punching between two homes,
a full match on the relay, Smashville across time zones (0161), the guest's select after the results (0161).

## The host sets the rules on the Online path (0163)

The user, after run 98: "the new online screen doesn't allow for the host switching the ruleset, but uses the default for the smash
mode". Patch 0163 (`cemu/README.md`, "0163").

**The choice.** Two ways were weighed: (A) a rules entry in the Online flow, (B) the host's saved Smash rules shown on the Online
select (set in Smash first). The game makes (A) cheap and exact: the Smash select (CharacterSelectNormalScene) and the 1on1 / Internet
selects build the same title-bar part, `title_group/btn_03`, the Smash one with the pressable rule button (0x020479C4, its action
0x02049DF0: the select's result 3, MeleeLocalSequenceScene's state 6, RuleSequenceScene with the parameter 1, then back to state 1:
the select) and the others display-only (0x02047C54, called at 0x02034B70 / 0x02040CFC / 0x02040D34). So the host's Online select now
calls the Smash one's builder: the game's own Rules button and the game's own rules screen (every rule it has: Time / Stock, stocks,
time, items and their frequency, handicap, damage ratio, stage choice ...), back to the select with the picks kept. No new screen,
no exe change: four HLE hooks, 36 code words checked in both exes. (B) stays as the fallback (`CEMU_SMASH4_NET_RULES=off`, and what a
game with other words gets, said on screen). The guest's select keeps the display-only bar and its Rules action does nothing on the
Online path: the guest can't change the rules; it sees them on screen and its match takes the host's SETTINGS (0159, unchanged: the
descriptor's rules check still passes). `CEMU_SMASH4_NET_ITEMS=auto` is now the host's rules on the Online path too (0159 had items
off there only because the select had no item setting); `off` still forces none.

**The room-design correction:** the select's results are 1 back, 2 confirm, 3 rules, 4 / 5 CharaMake, 7 a join, and state 6 of
MeleeLocalSequenceScene is RuleSequenceScene (`docs/room-design.md` had them one off).

### Run 101: the host's Rules button

The bats are unchanged (F3 or F4; `CEMU_SMASH4_NET_RULES=button` is the default). Two PCs as before.
1. Both: the bats, then Online. **The host's select has a Rules button in its top bar** (where the Smash select has it); the guest's
   bar shows the rules without the button. The guest sees `Netplay: the host's rules for the match: ...` (the host's saved rules).
2. The host presses its Rules button (the guest's PC shows "the host is setting the match's rules"); in the rules screen it picks
   **Time, 2 minutes, items on**, then goes back (B). Both: the host sees `the match's rules (the guest plays them): Time: 2 minutes;
   items on (frequency N)`, the guest `the host's rules for the match: Time: 2 minutes; items on (frequency N)`.
3. Pick, stage, match. Both show `this match's rules ...: Time: 2 minutes; items on ...` at the start; the match is 2 minutes with
   items on both PCs, no desync, no refusal.
4. Back to the select; the host's Rules again: **Stock, 3 stocks, items off**; another match: 3 stocks, no items on both.
5. The guest presses where the Rules button would be: nothing happens (or "the host sets the match's rules").
6. Optional: `set CEMU_SMASH4_NET_RULES=first` in the host's bat: the rules screen opens by itself half a second into the first select
   after each Online press.

**What to look for in the logs:** at start `[net] 0163: CEMU_SMASH4_NET_RULES=button: the host's Online select has the Smash select's
Rules button ...; 36 code words checked` on both; the host's `[net] 0163: the 1on1 select's title bar (0x02034b70, ...): the Rules
button (0x020479C4 ...)`, the guest's `the game's (display only: the host sets the rules)`; the host's `[net] 0163: the host's Rules
button (0x02049DF0 from 0x...): ...` and `[net] 0163: back in the select from the rules screen ...: the rules now ...`; the 'R' lines
on both (`this side's rules sent to the guest ('R' N, ...)` / `the host's rules ('R' N): ...`); at each set-up `[net] 0163: this
match's rules (the host's, SETTINGS +0x08 / +0x60 / +0x64 / +0x6C): ...` and 0159's SETTINGS line (`every other byte the same as the
host's already` or the bytes taken); the first frame's rules check passing.

**If it misbehaves:** no Rules button on the host -> the host's `0163:` install line (`NO Rules button ... (why)`) and the select's
title-bar line; the button there but the screen doesn't open, or it doesn't come back to the select -> both probe logs from the
press (`0163:`, `0157: the select's name`, `0155`'s lobby lines) and a clip; `CEMU_SMASH4_NET_RULES=off` on the host brings back 0157's
select (set the rules in Smash -> Rules before Online). A match refused for the rules -> both logs' `0159` / `0163` rules lines.

**The build** (0163): Actions run 48633550254 from 8ed1a9f, friend kit artifact 16449494620 (zip sha1
53a6d347e4d147af26907a5cf2ee1ecc422398cd), sent as `cemu-smash4-0163-friend-kit-F4.zip` for a one-PC dry run of two reports from the
tester's matches (2026-12-10/11): the guest still can't move in the select after the results (0161 not enough; the guest's logs
weren't kept), and a desync at session frame 8301 as the host's Lucario turned into Mega Lucario during an Aura Sphere charge (only
the host's logs: iroh direct, ~47 ms; the RNG unchanged for frames before; 220 TD releases at frame 8301, the frame of the change;
the guest's side needed to name the first field that differs).

## The room at the Online button (0164, F4.bat)

The user: "please move the netplay host/join popups to the Online menu". Patch 0164 (`cemu/README.md`, "0164").

**The design.** Nothing opens at the game's start any more. The main menu's **Online** press (0157's hook, 0x0218ABDC) opens Cemu's
room window and **holds the game in that hook** until the room is connected: the main menu stays on screen, frozen. With
**`F4.bat`** (`CEMU_SMASH4_NET=online`) the window first asks **Host a room** / **Join a room**; the pick sets the role then (the
session kind, the room's host flag, the sim seed, the hello's `role=` line, the role file for the log names), the room opens, and the
match link is opened again on it with the new hello (one mux for the run over a slot that forwards to the current room, so the match
link and the battles exist before any room). Connected: on to the 1on1 select (0157's way). **Cancel** or closing the window: the room
closes and the hook resumes at the game's own "go to page 0" (0x0218BA8C, what the Smash page's back runs): the main menu, nothing
posted (`CEMU_SMASH4_NET_ROOM_CANCEL=smash`: the Smash page, 0x0218ABB0). **Online again**: with the connection up, straight to the
select (no new code); with it ended, a new room (the window again). `F4_host.bat` / `F4_join.bat` keep their role: the window opens at
the press straight on the host's code / the guest's paste box. The GekkoNet session and the battle hello already read the role at
each match's start; the 0155 stand-in pad and the player slots don't depend on it; ports are UDP's only (F3 unchanged).

### Run 102: Host or Join at the Online button

`F4.bat` on both PCs (from the next kit; the same Cemu folder as before is fine). Two PCs, or two Cemu folders on one PC.
1. Both: `F4.bat`, start Smash. **No window at the start.** The log's `[net] 0164: CEMU_SMASH4_NET_TRANSPORT=iroh: the room opens at
   the main menu's Online press, not now`.
2. One player presses **Online**: the room window ("Netplay room") with **Host a room** / **Join a room**; the game waits (the menu
   frozen). Press **Cancel**: the window hides, the game is on the main menu and works (move the cursor, open Smash, back). Note
   whether the menu came back drawn right.
3. Online again, **Host a room**: the code, copied. The other player: Online, **Join a room**, paste, Connect. Both: "Connected
   (direct|relay)", the 1on1 select by itself; the window hides after a few seconds. A match (the host's Rules button as 0163).
4. Both back out to the main menu, Online again: **straight to the select**, no window. Another match.
5. Optional: one player quits Cemu and starts F4.bat again. The other's next Online press opens the window again (`the last
   room's connection had ended`): pick and connect again with a new code.
6. Optional: both pick **Host** (each gets a code, nothing connects; Cancel on one, then Join). And `F4_host.bat` with `F4.bat`: the
   host's window opens at Online on its code without the choice.

**What to look for in the logs:** at start `[net] 0164: the room at the Online press: the player picks Host or Join in the room
window (CEMU_SMASH4_NET=online); a cancelled press goes back to the main menu (0x0218BA8C) (18 code words the same)`; at each press
`[net] 0164: the main menu's Online press N (0x0218ABDC): no connection yet: the game waits here`; the pick `[net] 0164: Host picked in
the room window: this side HOSTS ...` / `Join picked ...: this side JOINS ...` and `[net] 0164: the match link opened again on the new
room's match channel (its hello role=host|join ...)`; then 0162's room lines and `[net] 0164: connected N s after the Online press`;
a Cancel `[net] 0164: the Online press cancelled after N s (the room window: the room closed): back to the main menu (0x0218ba8c,
...)`; a reuse `the room's connection is up (...): straight on to the select (no new code)`; 0148's hellos agreeing (`role=` the
picked ones) at the first select. The logs zip: `F4H_logs.zip` / `F4J_logs.zip` from the pick (`F4_logs.zip` if none).

**If it misbehaves:** the menu wrong after a Cancel -> a clip and the log's cancel line; `CEMU_SMASH4_NET_ROOM_CANCEL=smash` in the
bat backs out to the Smash page instead (B from there). The window not shown at the press -> the press line and whether `askSeq`
changed (the window's mode); `F4_host.bat` / `F4_join.bat` still work with a fixed role, and `CEMU_SMASH4_NET_ROOM=start` in those
brings back 0162's room at the game's start. The hellos refused after a new room -> both logs' `0164: the match link opened again`
and `0148` lines.

**The build** (0164): not built yet: committed to go with the next fixes in one Actions build (the Windows build and the kit's
F4.bat unverified until then).

## Mega Lucario's desync (0165)

The tester's report with 0163's kit: a desync at session frame 8301 as the host's Lucario turned into Mega Lucario (only the host's
logs). **The dry run** (0163's kit, two Cemu folders on one PC over iroh, 2026-12-11; the logs F4H / F4J) did it again: GekkoNet
found a desync at session frame 1052, as player 1's Lucario took his Final Smash.

**What differed** (`compare_checksums.py` over the two checksum logs, the G lines frame by frame):
- identical to battle frame 1040; **at 1041 both sides take the fighter down** (f0 absent; `fighters` 3abf2a20... -> b456bcfc...);
- the host has him back (kind 61, lucariom) at **1054**, the guest at **1058**; the f0 hashes after it are **the same, 4 frames
  apart** (e035f567... at 1054 / 1058, d48897c2... at 1055 / 1059, c9fe657b... at 1056 / 1060, ...);
- the first G difference is 1054: **f0, fighters, wp, e0** (at 1054 the guest has a wp4 where the host's f0 stands; f0 absent);
- the host made no rollback; the file resource heap changed in frames 1043, 1047, 1050, 1051, 1052 on the host and 1043, 1049, 1050,
  1052 - 1055 on the guest; the guest's longest update took 1152 ms.
The re-make is the same on both sides; only the frame it ends on differs. The tester's 8301 fits: the host's f0 is kind 61 by
frame 8340 and the file resource heap changed from 8284 to 8306 (8301's 220 TD releases are likely the old fighter's held
teardown).

**The cause** (the code: `cemu/README.md`, "0165"). A transformation re-makes the fighter in the FighterEntry's sync task
0x02E44C80: take the objects down and release the fighter's pack, take a free pack, load the new kind into it, make the new objects.
Five of its sub-states (2, 4, 6, 7, 9) wait for work other threads do in real time (the worker thread's jobs, the pack's release,
a free pack, the ResourceSystem's load, the new objects' jobs), and each passes on the first frame its poll sees the work done: the
fighter's return is host-timed. The guest's slower loads put it 4 frames later. The same holds for Giga Bowser, Wario-Man and Giga Mac
(the same request, 0x02E499C0), for the way back (Giga Bowser's and Wario-Man's specializers), and for the rebirth step 0x02E461C0
(a transformed fighter back to its base kind between scenes: waits 3 and 4). The game holds no transformation's pack in advance and
releases the base's pack before loading the new one, so a battle-start preload (0154 / 0155's way) doesn't fit.

**The fix (0165)**: each wait completes its work before it answers. In a session, on the logic thread, the hook at the task's
prologue calls the task until the state moves on (1 ms sleeps between calls: the loading threads run), then returns from it: the
state moves on in the frame its poll first came, on both sides, whatever the disk. At most `CEMU_SMASH4_TRANSFORM_WAIT_MS` (2500)
a poll; past it the game's own frames decide (logged `NOT done`). Rollbacks are unchanged: the load is still a file command and a
file resource heap change (0033 declines a rollback back past it, 0122's window 0 around it); 0142's quarantine is untouched; the
checksums are the same lines.

**What to look for in the next match with a transformation** (both PCs' logs): `[det] 0165: player P re-made from frame F:
lucario (30) -> lucariom (61)`, the sub-state lines and `re-made: the entry's state 6 at frame F (N frames from ...)` **with the
same frames on both PCs**; `[det] 0165: ... state S at frame F: done (state ...) after N polls, T ms` on the slower PC; no `NOT
done`. `compare_checksums.py` over the two checksum logs: `re-make steps (0165): same frames in both`, and no G difference at the
fighter's return. If it still desyncs there: both PCs' probe and checksum logs (the TF / TW lines name the step and frame that
differ). `CEMU_SMASH4_TRANSFORM_WAIT_MS=0` turns the waits off (the log stays).

Not covered: Assist Trophies, Poke Balls and items load through the same preload manager (`item/assist/%s`, reference-counted
loads at 0x030C242C); whether any loads during the battle and waits for it wasn't traced. A desync when one appears: the same
signs (an object on one side a few frames before the other, heap changes on different frames).

## Run 103's dry run: the guest's select after the results, again (0166)

The one-PC dry run of kit 0163: "The guest still has to close and reopen the game to be able to move after on css after the results
screen" (the two-PC run the same; the host fine every time).

**What the logs had.** On the guest's second entry 0161 put PLAYERINFO back (`P1 (8 bytes): kind 0 pad 3 (+0x50 3) number 0 ... ->
... pad 2`), and every field 0160 logged then was the host's: P1 a human on pad entry 2, PLAYERINFO +9 2, the input manager's slot
pads `2 -1 -1 -1 -1 -1 -1 -1`, the KPAD connect table the same. 0160's watch covered 60 GamePad reads, about one second (not 15 s), so
`a button held 0` on kpad0 said only that nothing was pressed in that second.

**Ruled out** (code and logs): the Cemu side: after the session's end the netplay reads are off (`netplay over yes`: the virtual reads
return at once), 0147's unplug reads only the other side's pad as unplugged, the remap applies in the netplay reads only; "det session
on" at the select is the determinism session left on after a match (until 3600 frames without a battle step) and only records the
reads. D, the pad entries, PLAYERINFO and the input manager's table: all as the host's after 0152 / 0161.

**The cause** (the code, both exes; cemu/README.md 0166): the select binds its local panels when it is made to MENUSAVE's place -> pad
bytes (+0x4AC + place, a place a player's number), which the battle writes from the match's PLAYERINFO (0x0222E628 - 0x0222E648). On
the guest the match's P1, number 0, is the host's player on the stand-in's pad 3, so place 0 (the guest's own player's in its
select) becomes 3; back from the battle the 1on1 select's one panel is bound to pad 3 (0x0289EBB8), the join scan (0x0289F0E4) has no
free panel for pad 2, and the D init (0x02867B58: every place -1) at the next start is what cured it. The host's P1 is its own on pad
2. Proven from the code; the guest's place 0 = 3 is inferred (not logged before 0166).

**0166**: the 8 bytes join 0152's snapshot and are put back at the select's entry (`CEMU_SMASH4_NET_PLACE_PADS=off`: logged only); the
watch covers the whole stay in the select (a line a second while something moves) with each pad's buttons as Cemu read them and as the
game got them after the probe's hooks, the panels' pads and the places' pads.

**What the next log shows.** The guest's second entry: `[net] 0166: the select's places' pads ... put back ... 3 2 -1 ... -> 2 -1 ...:
place 1 (number 0) 3 -> 2`, and the watch: `panel 1 pad 2 (its pad object ...: the game's for that pad)`, kpad0's `Cemu's buttons`
and `the game got` moving together, `changed by the probe's hooks 0`, place 1's +0x10 / +0x14 moving. If it still fails: a panel on
another pad (another binder), the game's buttons still while Cemu's move (a hook), or both moving with the panel on pad 2 (the cursor
fed elsewhere) — each is in those lines.

## Looping sounds a rollback left playing (0167)

The user: "There's also a bug with looping sounds. Sounds that loop will loop forever and stack with other looping sounds if cancelled
or used", e.g. "Diddy Kong up special will loop and whirl forever" (Rocketbarrel Boost). Patch 0167 (`cemu/README.md`, "0167").

**The cause.** Since 0038 a re-run's sound allocation that repeats the recorded run's fails, so a sound isn't played twice. A
fighter's start of a sound in a re-run therefore makes no voice: the fighter's slot handle (restored with the snapshot) stays empty,
while the voice the first run made plays on in the engine. A one-shot ends by itself; a loop (Rocketbarrel's charge and flight, the
barrels' whirl) never does, and when the move ends the game's stop finds the slot empty and stops nothing. Each later use starts a new
voice: the loops stack. Every rollback with a re-run past a loop's start did it (in sync too: no misprediction needed).

**The fix.** The two NU starts every SoundModule start goes through (0x03672300 / 0x036723E8) are hooked at their voice-maker call.
A re-run's start of the same sound by the same player is given the first run's voice while it still plays, so the slot holds it and
the game's own stop (end of the move, a cancel, a hit, an article's removal) reaches it. A voice the corrected timeline never starts
again (a mispredicted start) is an orphan: stopped once it has played 120 frames (`CEMU_SMASH4_RB_SND_ORPHAN`) if it is still playing,
left alone if it ends by itself. Stops were never affected (they post a command without allocating). `CEMU_SMASH4_RB_SND_LOOPS=0`
turns 0167 off.

### Run: Diddy's Rocketbarrel across rollbacks

The bats as before (F4), two PCs, one side Diddy Kong (a CPU-free 1on1 is fine; Battlefield or Final Destination).
1. Diddy charges up special (hold B) and lets it go: the charge whirl stops at the launch, the flight's thrust stops when the move
   ends. Do it 10 times in a row, mixed with cancels: charge, then shield or get hit during the charge; launch and get hit mid-flight
   (the barrels fly off and explode).
2. After each: **no whirl or thrust left playing** once Diddy is back in his idle, and no louder stacking after several uses. The
   loose barrels' sound ends when they explode.
3. Repeat from the other PC's Diddy (the remote side is the one whose starts are mispredicted): a held B the other PC predicted then
   corrected may play up to 2 s of whirl before it is cut.
4. Any other move with a held, looping sound (a breath, an inhale, a held charge) ends its sound with the move.

**What to look for in the logs:** `[rb] 0167: looping sounds (CEMU_SMASH4_RB_SND_LOOPS=on): the NU starts' voice makers ... hooked`
at the start; the 600-frame `0167 (looping sounds, ...)` line: `given the first run's voice` close to the old `made again` counts,
`made again` small; `stopped as loops` rare (each with a `[rb] 0167: a looping sound a rollback left playing stopped: sound 0x...`
line: the sound id and the frames). A loop that still plays forever: both probe logs and a clip with the frame it started; try
`CEMU_SMASH4_RB_SND_ORPHAN=30` (orphans stopped sooner) and say if it changes.

## The With Friends probe (0168, F5_probe.bat)

For the choice between making the game's real With Friends screens work over our link and building our own With Friends-style
room on the Online select: how far the game's own Online -> With Friends screens get in an offline Cemu. A probe only; nothing is
made to work. Patch 0168 (`cemu/README.md`, "0168"); what each log line answers: `docs/with-friends-piggyback.md` 10. Cemu stays
offline for the whole run whatever online files or account it has (no Nintendo or Pretendo server is contacted; the game's network
calls are refused on the PC and logged), and no online files are needed.

### Dry run: one PC, no second player

`F5_probe.bat` in the friend kit, next to the new Cemu.exe (patches 0101 - 0168). Two passes, each one Cemu run.
1. **Pass 1:** start `F5_probe.bat`, press **1**. Start Smash 4. On the main menu press **ONLINE** (the game's own now: no room window).
2. At "Connect to Nintendo Network?" press **OK**. Note any error code (P1 gave 102-1021). Press OK on it.
3. If the Online menu shows: press **With Friends**. If the friend list shows: press **Create Room**; back out, then try **Join** (any
   entry). Press OK on every error; wait up to a minute on a "please wait" (the probe ends a task after 45 s with an error).
4. When it is back at the main menu, Cemu shows `Friends probe: back at the main menu: got as far as ...; stopped at ...`. Close
   Cemu. The bat shows the summary and zips **`F5_logs.zip`**.
5. **Pass 2:** start `F5_probe.bat` again, press **2** (the login trick), and do steps 1 - 4 again. If the friend character select
   or the stage select shows, pick anything and go on as far as it lets you. The zip is **`F5L2_logs.zip`**.
6. **Send:** `F5_logs.zip` and `F5L2_logs.zip`, the error codes and screens you saw (photos or a short clip of each pass help), and
   the `Friends probe:` lines the bottom of the Cemu window showed.

**What to look for in the logs:** the install line `[fp] 0168: the With Friends probe, level N (...): ... 23 hooks placed` (`NOTHING
HOOKED` means a different exe: still offline, only Cemu's call trace and refusals); `call nn_act.GetErrorCode(...) from 0x...:
error code 102-1021` (the call behind the error, its caller); the `task Login ... state` lines; the `scene push / change` lines (the
screens); `lib::net request Matching A / B / C` (which one Create Room makes, which one Join makes); `net sequence ... phase`; `the
room state at ...` (the records the game itself touches); `STOPPED at` and `got as far as`.

## The build of 0164 - 0168 (run 104's kit)

**The build:** Actions run 48849908842 from 816ec72 (0164 - 0168 held locally and pushed as one build, as the user asked), friend kit
artifact 16559067639, sent as `cemu-smash4-0168-friend-kit-F5.zip` (sha1 6134faac6ab114a53dc603db3b42fecc757aed7f) for a one-PC dry
run of: the room window at the Online press (F4.bat: Host / Join, Cancel, a second Online press reusing the connection); the guest's
select after the results (0166's put-back line and the whole-stay watch); Mega Lucario and the other transformations (0165's TF / TW
lines); Diddy Kong's up special and other looping sounds (0167's counts and `stopped` lines); and the With Friends probe's two passes
(F5_logs.zip, F5L2_logs.zip), whose results decide the lobby's route.

**Run 104's probe passes (2026-12-11):** both showed the game's own `102-1021` (ErrEula) at the Online press, but the probe logged
nothing: it was never installed with determinism off (0169 fixes it). The passes need running again with 0169's build.

**Run 105 (two PCs, the 0164 - 0168 build):** both players ready, the stage selects done, then a black screen and no match: 0164's
relink never sent the match link's hello again, so neither side built the match (0171 fixes it; `cemu/README.md`, "0171").

## A cancelled Online press: the main menu back (0170)

The user (0164 - 0168's build): "if a player cancels netplay on the online screen the screen stays black". Patch 0170
(`cemu/README.md`, "0170"). From the game's code (no log yet): the Online button is one that leaves the main menu's scene, so its press
starts the **screen fade to black** (0x029ABE7C on the fade [0x102F704C]) instead of sending the buttons out, and keeps the button
controller's decision; 0164 holds the press in that same frame. 0164's Cancel only changed page (0x0218BA8C, page 0 again): nothing
faded back in (the main menu's only fade in is its own start, 0x029ACE38), so the screen went black and stayed black over a working
menu. Now the Cancel restarts page 0 in place (0x029AB9B8: a new controller, the kept decision gone), undoes the fade (0x03023ACC, the
main menu's own fade in) and resumes at 0x0218AAA0's epilogue (0x0218ABE8: no key, no page change; 0164's page 0 -> page 0 also left
page 0 updated twice a frame). `CEMU_SMASH4_NET_ROOM_CANCEL=smash`: the buttons sent out, the fade undone, the Smash page.

**What to look for:** at the press `[net] 0170: at the Online press N: the screen fade out (to black) (+8 1, done 0)` (confirms the
cause; `in` would mean the press didn't fade); at the Cancel `[net] 0170: the cancel's path: menu: page 0 restarted in place ...; the
press's fade to black undone ...` with the fade and the controller before / after. On screen: a short fade from black, the main menu's
buttons coming in, the cursor on Online; Online again opens the room window again. If the screen is still black: a clip and both 0170
lines (`... 0164's ...` means the words differed in that exe).

## The build of 0169 - 0171 (run 106's kit)

**The build:** Actions run 48860344185 from 99ab2ba, friend kit artifact 16564671124, sent as `cemu-smash4-0171-friend-kit-F5.zip`
(sha1 8206c3dc88af89f69f234fc3a1b7b78400d90498): a match after both players are ready (0171), Cancel in the room window back to a
visible main menu (0170's press and cancel lines), and the With Friends probe's two passes again (0169: `[fp]` lines and the summary).

**Run 107 (one-PC dry run of the 0169 - 0171 kit, 2026-12-11): the fixes work.** The user: "The fixes worked". Logs: the Online
press and Cancel took 0170's menu path (`0170: the cancel's path: menu`, the menu back on screen); both sides got the other's hello
(0171) and the match ran to its end, battle frame 3844, no desync, on both sides; the transformation's TF lines start on frame 1405 on
both sides (0165: the same frame); back in the select after the results (entry 2) 0166 put the places' pads back on the guest and its
controller worked. The checksum logs differ only from frame 4042 on, the results screen after the match (the RNG; not synced there).
0167 wasn't exercised (one PC: no re-run starts in the counts); the loop fix still wants a two-PC match with rollbacks.

## The With Friends probe's pass 3 (0172)

Run 106's pass 2 hung on WifiViewTopScene because a result the probe gave a task never reached the game: the game's handler reads
it from the task's +0x74 (the result getter the delegate caller 0x033A8DFC calls), and 0168 only set r3. Pass 3
(`F5_probe.bat` 3, `CEMU_SMASH4_NET_FRIENDS_PROBE=3`) writes +0x74 and gives each NEX task the result its code reads as the offline
console's own (`TaskConfig` / `TaskProfile` / `TaskWFP` / `TaskReport` 2: the Online menu's init goes on), stops where a success would
leave a NEX / Pia object unmade (`InetStart`, `TaskMatching`, ...), gives this player a made-up profile (a random id kept next to Cemu's
settings, `CEMU_SMASH4_NET_NAME`) and nn_fp a made-up friend in a joinable room ("Net friend"), and never hangs (a stall guard after 30 s
without an event: the task's error path, else the scene's own login error exit). Still offline, nothing contacted, no netplay.
Details: cemu/README.md "0172", docs/with-friends-piggyback.md 11.

**Pass 3 (one PC):** `F5_probe.bat` (patches 0101 - 0172), press **3**. Start Smash 4, press **ONLINE**, **OK** at "Connect to
Nintendo Network?", then **With Friends**: look for "Net friend" in the friend list, try **Create Room**, back out, **Join** "Net
friend". OK on every error; if nothing happens for 30 s the probe takes the game back by itself (`Friends probe: stopped at a stall:
...`). Close Cemu at the main menu. **Send:** `F5L3_logs.zip`, a clip of the screens, and the `Friends probe:` lines. **What to look
for:** `[fp] 0172: pass 3 (56 more code words checked ...)` at the install; `WifiViewTopScene ...: step ...` (how far the Online
menu's init gets); `pass 3: given the result 2` / `STOPPED with 2`; `nn_fp.GetFriendList ... 1 friends`; `Matching A / B / C`;
`Cemu's nn_fp UpdateGameMode faked`; `STALLED at` / `idle at`; the summary's "screens reached".

**The build of 0172:** Actions run 48873365351 from e24bd04, friend kit artifact 16568393795, sent as
`cemu-smash4-0172-friend-kit-F5.zip` (sha1 ebe9d16ba462e8699cbbeffa8863572113c087ec) for the probe's pass 3 (F5_probe.bat 3,
F5L3_logs.zip).

## Up to 4 players, stage 1: the net core (0173)

The design for rooms of 2 - 4 PCs (one human per PC; CPUs or empty slots as the host sets; free-for-all and teams) is
`docs/rollback-4p.md`: every two-player assumption, what it becomes, four stages and the risks. 0173 is stage 1, Smash4Net only: a
full mesh over iroh (every PC its own room, the guests dialing the host's one invite code and, with the codes the host hands out, each
other), a GekkoNet session of N players with a link per player, the hold deciding one delay for all, desyncs naming the player, a
player leaving mid-match while the others play on (`CEMU_SMASH4_NET_LEAVE=play`, the default; `end`), and the host's match links
to every guest. Two players play as before; the probe reads `CEMU_SMASH4_NET_PLAYERS` (2 - 4) but still plays two until stage 2 (the
select's stand-ins and set-up for N) and stage 3 (the room window's list of guests and Start). UDP / Radmin stays two players. Tested
in memory (3 and 4 PCs, loss and reordering, the simulated link, a leave, a desync) and over three real iroh rooms through a local
relay; nothing to run in the game yet. Details: cemu/README.md "0173".

## Run 109: the With Friends probe, passes 1 - 3 (the 0172 kit); 0174

One PC, `F5_probe.bat` 1, 2 and 3 in turn. Passes 1 and 2 as in run 106 (pass 1: 102-1021 at the Login task; pass 2: T1, then
TaskConfig / TaskProfile stopped). Pass 3 hooked nothing: two of 0172's checked words are calls into nn_fp, which Cemu's loader turns
into absolute branches to its own trampolines when it loads the game, so the check never matched and the probe stood down (the
Online press the game's own: 102-1021 again). 0174 takes a call read that way; the test reproduces run 109 without the fix; a new
check (`tools/rollback/check_loaded_words.py`) finds no other checked word at such a place. Pass 3 has still to be run with 0174.
Built with 0173 in Actions run 48901195638 (Cemu.exe sha1 a983facb...; the first run, 48898625455, failed only the workflow's iroh
version check, which 0173's library change had outdated); kit `cemu-smash4-0174-friend-kit-F5.zip` sent.
Details: cemu/README.md "0174".

## Run 111: pass 3 hooked, the Online menu waited (0175)

The 0174 kit, `F5_probe.bat` 3. Pass 3 installed and the game took the made-up profile and friend; T1's login, then TaskConfig and
TaskProfile got the probe's result 2, but the result wasn't written where the game reads it (the probe's reader skipped the game's
code, so it took the tasks' getters for something else), so the Online menu waited on its loading screen; and the stall guard, run
only from an update that stops after the Online press, never looked. 0175 reads any mapped address and watches each frame; the
test reproduces run 111 against 0174. Details: cemu/README.md "0175".
Built in Actions run 48905293197 (Cemu.exe sha1 cea3f94b...); kit `cemu-smash4-0175-friend-kit-F5.zip` sent.

## After With Friends: cheaper rollbacks for a steady 60 fps (the user, 2026-12-12)

Next after the With Friends lobbies and their features are done: make rollbacks cheap enough that the frame rate holds 60 fps,
rather than the 56 - 60 seen so far. What is known:
- **The numbers so far** (all with both Cemus on one PC, which costs more than two PCs):
  - run 88 / 90: 56.1 - 57.7 fps at delay 2, 59.4 - 59.9 on a ~100 ms link;
  - r98f: about 59.6;
  - the slow frames are rollback batches next to a live frame: a restore 1.4 ms, a re-run pass about 1.9 ms with its save, 8.7 -
    12.3 ms from restore to check;
  - phase 2's budget: about 9 ms per frame (16.7 less the logic thread's 7.7); a batch costs about 2.7 ms fixed plus about 2 ms per
    re-run frame.
- **First step: a two-PC baseline.** The same match at delay 2 on near / mid / far links, the 0063 presents and the batch times per
  side, so the target is measured on the setup players will have.
- **Then the candidates, each measured against that baseline** (none tried yet):
  - leaving the draw side out of the re-run frames but the last;
  - a smaller or incremental save (only what changed since the last save);
  - a cheaper restore;
  - spreading a deep rollback's re-runs over more than one live frame where the picture allows it.
  Each one is kept only if the checksums stay identical (no desync) and the 600-frame lines show fewer late presents.

## Run 113: pass 3 reached the friend list; InetStart is the next wall (0176)

The 0175 kit, `F5_probe.bat` 3, three tries. Pass 3 worked through the Online menu's whole start, With Friends opened the friend list
with the made-up friend, then the list asked for InetStart (Pia's network start), which pass 3 stops by design: the game showed its
error, tore down and went back to the Online menu. The probe also took that Online menu for the main menu (both are the same kind of
screen), so its summary lost pass 3's state. 0176 is pass 4 (`F5_probe.bat` 4): InetStart given success without starting anything
(the game's own handler then sets what it reads next, read in its code), every call into the game's Pia code logged and, where an
object it reads was never made and the function has a failure answer of its own, given that answer; the Online menu told apart from
the main menu by the menu state the game enters. Details: cemu/README.md "0176", docs/with-friends-piggyback.md 12.
Built in Actions run 48913327000 (Cemu.exe sha1 0fdfb196...); kit `cemu-smash4-0176-friend-kit-F5.zip` sent.

## Run 113b: pass 4 in the field (F5L4)

The 0176 kit, `F5_probe.bat` 4, two tries, the same both times (logs F5L4; the run's field number is 116). InetStart's 1 was taken:
the game's own handler ran, no popup, and nothing on the way to the next wall called the game's Pia code (none guarded). The next
request was Referee (NEX's match-result service), which pass 4 stopped with 2; the game waited in place and showed its error about
60 s later (its own room timer, read in its code), then tore down to the Online menu. Reading Referee's code showed why it never moved:
its result lives at +0x80, not at +0x74 where every other task keeps it, so pass 4's answer overwrote Referee's completion delegate and
the game kept reading "running". 0179 is pass 5 (`F5_probe.bat` 5): Referee given 2 at +0x80 (the value the room controller takes on
to the matching request without copying a record never fetched or writing save data), each task from Referee on logged with its
request kind, site and caller, and the game's Referee and matching handlers logged; TaskMatching (which needs a real session) stays
stopped. Details: cemu/README.md "0179", docs/with-friends-piggyback.md 13.

## Run 114: the first two-PC match clean, the second refused for the rules (0177); runs 117 - 119

Two PCs over iroh (the F4 bats), the host never opening the Rules screen.
- **Match 1: clean.** 9602 frames, 0 mismatches, about 59.5 fps on both PCs; the round trip about 47 ms direct (after about 50.9 ms
  on the relay), the delay 2 (auto). The host made 1141 rollbacks re-running 2199 frames, the guest 75 re-running 150. Saves: the host
  0.73 ms on average, the guest 1.36 ms; restores: the guest 4.70 ms on average against the host's 2.13. This is the **first two-PC
  baseline** for "cheaper rollbacks for a steady 60 fps" (above): the guest's saves and restores cost about twice the host's, while
  the host rolls back about 15 times as often.
- **Match 2: refused at battle frame 1**, "the match's rules differ between the two games (the time, stock, switches or other
  rules)", the only key that differed (the battle's checksum agreed). Each PC then played on alone, and the guest's results waited on
  both panels (its own pad and the stand-in's).
- **The cause, as far as read**: the guest had taken the host's SETTINGS at the set-up (the same hash on both PCs), and the guest's
  select rules (D +0x458, MODE's rule bytes) were already the host's. The bytes of SETTINGS' rules range change between the set-up and
  the first frame on every match (the clean matches' first-frame hash differs from their set-up's, the same on both PCs); in the
  refused match they changed differently on the two PCs. The writer wasn't found in the code read (cemu/README.md "0177").
- **The rules line**: the host's first 'R' (sent at the select's entry) carried the select's rules block before the game filled it,
  so the guest was shown "Time: no time limit" while the match was Stock 3 with a 7-minute limit.
- **Run 117**: one clean two-PC match of 10980 frames (no rematch); the host 1989 rollbacks re-running 3894 frames, the guest 76
  re-running 84: the same asymmetry as run 114.
- **Run 118**: the first match refused at battle frame 1 for the rules, the stage picks differing (the host's drawn).
- **Run 119**: the same stage picked on both PCs, the match clean (8480 frames). With run 114 (its first match clean with different
  picks, its second refused with the same picks) the picks alone don't explain it.
- **The fix (0177)**: the guest takes the host's bytes again at the battle's first frame, at the agreement, when the rules are the
  only difference (SETTINGS, the battle sequence's copy and the rollback store's copy of F0), logged byte by byte; the descriptor
  carries the bytes, so a refusal names each one that differs; the host's 'R' waits for the select's rules and is sent again when they
  change; a refused match says so on screen in plain words until the next character select (pause, then L + R + A + Start, back to the
  character select), and its results don't wait for the other player; each player sees the other's build. The hello is `0101-0177`.
  Details: cemu/README.md "0177".

## Run 120 (the rematch crash)

Two PCs over iroh (the F4 bats, the 0175 kit). Session 1 played 16458 frames clean; back at the main menu the players pressed Online
again and played a rematch, and at session 2 frame 3856, just after a Captain Falcon forward tilt hit, the host crashed (the guest
saw "the other side left"). The probe's report: a failed `cemu_assert` at Cemu.exe+0xbc907e on the CPU thread, outside the step,
the last restore at frame 3840 (back to save point 3838) 279 ms before. The crash family of 0039 / 0054 (runs 25, P53, P59).
- **Proven from the minidump**: `__FSPrepareCmd`'s "block not idle" assert, the block's status 0x0D900A22 (queued) in `rax`; the
  command a synchronous `FSSetPosFile` (`FSSetPosFileAsync`'s return +0xbcadc7, the sync wrapper's +0xbcaf56); the client 0x1056e488,
  the block 0x115ed580 and its queue 0x115edf18, **the three objects 0054 left out in session 1**; the thread `nuscFileAsyncRequest`
  (0x7e822550; its guest stack holds the call's parameters and the returns 0x033F16E0, 0x036960E4: the BGM stream's seek at
  0x033F1670).
- **Proven from the probe's code**: 0054's set of objects already queued for leaving out lived for the process, while each
  session's start rebuilds the exclusions; the rematch's stream used the same objects, so its snapshots held them, and a restore put
  the block back to queued. The 600-frame line's "FS objects left out 3" counted since the process started, hiding it.
- **Inferred**: that save point 3838 caught a seek or read queued (the per-rollback lines were out of budget); that the forward tilt
  only caused the misprediction behind that restore (no move reads a file); session 2's two reads per seek (session 1: one) are
  likely another BGM track, more chances, not a cause.
- **The fix (0178)**: the stream's FS objects are kept for the process and left out again at every session's start (each checked to
  still be the FS object it was), and at a rollback when first used since the last live save; the 600-frame line counts per session
  and says how many known objects are inside the exclusions now; the crash report names the guest thread on the faulting CPU thread.
  `TestStream0178` replays run 120's case: without the fix the rematch's block comes back queued. Details: cemu/README.md "0178".

Built with 0177 and 0179 in Actions run 48927717522 (Cemu.exe sha1 c7ff7977...); kit
`cemu-smash4-0179-friend-kit-F5.zip` sent.

## Run 122: pass 5 in the field (F5L5)

One PC, the 0177 - 0179 kit, `F5_probe.bat` 5. Referee's answer at +0x80 was taken: Create Room and Join no longer wait 60 s, they go
straight on to the matching request (TaskMatching kind 3 for Create Room, kind 5 for Join). The probe stops it with 2 and the game
shows its own error at once ("Unable to start game." / "Unable to join room."), tears down (TaskCleanup, TerminateStart) and goes back
to the With Friends screen. The next wall is TaskMatching's success, which needs a match session: the start of the bridge to our
netplay link. Details: docs/with-friends-piggyback.md section 14.

## Runs 123 - 124 (the rematch refused for the music; effects stuck on the host's screen)

Two PCs over iroh (the F4 bats, the 0177 - 0179 kit). Run 123: a first match clean, the rematch refused at battle frame 1 for
"SETTINGS +0xb3 here 84, there 80"; during the first match guest Link's arrow flash and guest Roy's yellow / white wedge stayed on
the host's screen only, the wedge into the character select and the next battle (which was refused: "the battle itself started
differently"). Run 124: session 1 clean but the flash stuck again on the host; session 2 refused for +0xB3 again; session 3 refused
for `g` (its `g.rng`).
- **The music (proven from the code; 0181)**: SETTINGS +0xB0 - +0xB3 is the battle's BGM id, stored at the battle's start from
  SoundBGM's current request; the track is the My Music pick, weighted by each PC's own save, so two PCs pick different songs from the
  same RNG state. Nothing in the battle reads it: 0181 takes it out of the compare and logs both songs. 0177's copy hook at
  0x02FF0BE0 was never placed (an import call: Cemu's loader makes it a bla to its trampoline, 0x48E10043; not a graphic pack); 0181
  hooks the word after the call. The bump: the hello is 0101-0181.
- **The stuck effects (the mechanism from the code, the attribution inferred; 0182)**: NU's scene manager queues show / hide
  requests and flushes them at the next pass's top; a rollback starts at a step's return, so a restore leaves the dropped step's
  queued requests to be flushed after it, and the scenes (not in the snapshot) keep whatever the dropped frames put in or took out.
  The host is the one re-running the guest's frames, so the guest fighter's effect models are the ones left: the host's 0048 lines
  show scene 2 with 15 / 22 instances more than the guest's, with 0048's "in no scene already" and 0046's "other render objects
  left". 0182 notes the flush's adds / removes per frame, sets a restore's scenes back to the timeline's (the queued requests passed
  over, the dropped frames' adds taken out, their removes put back, only for instances still alive) and takes the session's
  left-overs out at the results' build. Its 600-frame / end lines give the scene counts per PC: host minus guest should now be 0.
- **Session 3's extra stage object (open)**: the stage was 0x1D (Town and City), not Smashville (sessions 1 / 2, 0x1E, whose load
  draws are equal on both PCs: 40). At the load the host drew 47 times, the guest 48: the extra draws are 0x0253966C's (a random
  motion start in the stage objects' state enter 0x02539528; the state tables 0x1006B2A4 / 0x1006B3B8), 10 before the BGM's draw and
  5 after on the host, 11 and 5 on the guest; then frame 1 (0x0253AE18: 5 draws against 3) and frame 2 (11 against 9, two of them the
  fighters' shuffle at 0x0253A074) differ, and `g.rng` with them. Town and City's only calendar call (0x025389E0, the clock hands
  from the hour and minute) goes through 0x033F2694, which 0161 already gives the host's time; its other clock path (0x02538914,
  0x033FB734, a system tick) only feeds what is drawn, no gameplay state. The two PCs' clocks were an hour apart across midnight, Friday / Saturday. Inferred: a load
  timing difference (the guest's session also shows catch-up steps suppressed) lets one stage object change state once more before
  the first frame. No per-PC read (save data, a counter, another clock) was found behind it, so no fix yet: the next run's rng lines
  on Town and City are the evidence to collect.

Fixed in 0181 / 0182 (cemu/README.md "0181", "0182"); the bats' log zips are now written under a temporary name and renamed when
complete. Not yet built or sent.

Built with 0180 in Actions run 48943922343 (Cemu.exe sha1 3b658ef7...); kit `cemu-smash4-0182-friend-kit-F5.zip` sent.

## Run 126: Create Room opens the With Friends room (F5L6)

One PC, the 0180 - 0182 kit, `F5_probe.bat` 6: Create Room opened the game's own With Friends room with only this player in it (the
rules bar and Rules screen working, leaving it clean), with Cemu offline and no online files. The panel's name is the game's
placeholder (おなまえ). Join still shows its error (no host on one PC). Details: docs/with-friends-piggyback.md section 17.

## Run 127: the With Friends room readied to the waiting stage (F5L6); 0183

One PC, the 0180 - 0182 kit, `F5_probe.bat` 6. The player readied with Greninja in the room (Smash, Stock 3, "ready to fight"),
picked a stage and reached the waiting stage (PracticeScene: P1 "Ready!", the others "Waiting for player...", the name still
おなまえ), twice. A solo wait of about two minutes never times out; backing out was the room's leave (a 0x9A to all, phase 7 -> 0xB,
Cleanup, 0xC, TerminateStart, popups 3 and 1, the bridge's block off). No crash, frames at 16.67 ms. The reading after it found what
the waiting stage waits on (every present station's flag 0x40, set at 0x02FDC180) and that the probe's "ready" column was the stage
flow's agreed flags, not the character select's ready. 0183 (`F6_host.bat` / `F6_join.bat`) is the room on two PCs, each player's
name from one per-PC setting (PLAYER by default). Details: docs/with-friends-piggyback.md 18.4 (the run) and 18 (0183); keeping the
room on Quit (back to the character select to change the rules) is the next stage (18.6).

## Run 128: two Cemus in the With Friends room (F6, the 0183 kit); 0185

Two Cemus on one PC, `F6_host.bat` / `F6_join.bat` (HOST / GUEST): the room link came up and each had the other's hello, the host
created its room, but the guest's With Friends list showed the host's entry with Join greyed out and no name. The game had read the
host's presence once, before it hosted, and Cemu's nn_fp never sends a friend notification without a friend server session, so the
game's friend manager never read it again; the name was blank because Cemu's GetFriendScreenName cleared 11 names over a one-name
IPC buffer (the pid included). 0185 delivers the notifications at level 7 (the presence read again: Join lit while the host's room
has space), fixes the clear, carries the host game's own presence and each player's Profile greeting in the hello (the greeting in
the other's list balloon; never written into the save), and bases the checklist's "offered" on what the game read; the netplay
hello is 0101-0185. Details: docs/with-friends-piggyback.md 18.9; cemu/README.md "0185".

## Run 129 (rematch worked; the host choppier than the guest)

Two Cemus on one PC, the 0183 kit, the F4 bats, two matches (the rematch worked). The user: "The host plays and sees the game
choppier than the guest", and asked for a steady 60 fps in netplay. In the clip the left window is the host (the user confirmed)
and the right one the guest. Over 11 s the host's window jumps 76 times (the guest's 14) and repeats 56 frames (the guest's 106),
and it is about one video frame behind the guest's.

**What was measured** (both probe logs; proven unless marked):
- **No game frame was slow in the battle.** The host's average of 17.9 ms a frame covers the whole log, menus and loading
  included. Session 2's battle blocks average 16.63 ms on both sides.
- **The per-frame costs are small.** A live save averages 0.72 ms and peaks at 1.3 - 2.0 ms; it reaches 10.3 ms only on a
  session's first frame. The GekkoNet update costs 0.65 ms and a checksum 0.03 ms.
- **The presents keep up.** 0063 counts 600 presents per 600 frames, 60.11 a second, and none over 20 ms in any battle window on
  either side.
- **The 40 ms+ blocks are outside play.** They are the session starts (frames 3 - 9), the attribution (frames 120 - 122), the
  match's end and the results / loading after it. In the battles the host has only 4 presents over 25 ms (25 - 32 ms).
- **The frames are uneven on both sides.** In every 60-frame block the longest frame is 19.2 - 21 ms.
- **The display is not 60 Hz.** Both Cemus ran VSync "match emulated display" (setting 3), where the emulated vsync comes from the
  display's vblanks. Cemu's ladder (`LatteTiming_NotifyHostVSync`) passes one vblank only after 1 / 60.12 s since its last point.
  The logs' 60.11 - 60.15 vsyncs a second are the ladder's own rate, not a 60 Hz display's 60.00.
- **The host ran late against the vsync all of session 2.** `[det]`'s "catch-up steps suppressed" is the game's frame pacer
  seeing a vsync land between its count reset (0x033FA788) and its catch-up test (0x033FA82C). That puts the vsync inside the
  pass's work. The host has it on 600 of 600 passes in every window of session 2. The guest has it on 0 (after 209 in its first
  600 frames). In session 1 both have it on 600.
- **The guest was ahead on every frame of session 2 and never caught level.**
  - It was up to 7.5 frames ahead at the start.
  - 0125 stretched 13,965 of its frames (4.6 s in all).
  - Each stretch is a 0.27 ms sleep in the step, and the game's wait for the vsync absorbs it.
  - Its only real correction was 55 whole-frame holds, and each one is a skipped vsync on the guest.
- **The guest's rollback work:** 89 rollbacks and 77 stalls (844 ms, at the start). Restoring costs 1.57 ms; each re-run frame
  costs 1.06 ms plus 0.68 ms for its save.
- **The host's rollback work:** 0 rollbacks, stalls and paces.
- **The delay was 2 on both sides** (auto's floor).

**The cause.**
- *Inferred:* a display of about 165 Hz. On it the ladder gives emulated vsyncs 12.1 and 18.2 ms apart (one in four short), which
  matches the longest frames of 19 - 21 ms. A 144 Hz display would give 13.9 / 20.8 ms.
- *Proven by the model* (`net_mapping_test.cpp`, Cemu's ladder copied):
  - Within 0.5 ms of 16.67 ms: 0 % of the emulated vsyncs on a 144 or 165 Hz display, 99 - 100 % on 60 Hz.
  - A side whose pass runs late against its vsync misses the short frames. A 14 ms pass on the 165 Hz ladder repeats 921 frames a
    minute. On an even clock it repeats none.
  - A missed frame shows the old picture, then two steps at once. That is the clip's repeat-then-jump, and why the left window is
    one frame behind.
- *Inferred:* which phase a side settles into is chance. In session 1 both ran late, in session 2 only the host.
- **Not the cause:**
  - the saves;
  - the rollbacks (the host had none);
  - GC, the link, audio and shaders (no slow frames in battle).
- **The cause on any PC:** both windows share one display, but the cause is the display's rate. One PC or two, any 144 / 165 /
  240 Hz display without a 60 Hz mode makes the same uneven vsyncs, as do the guest-ahead imbalance at each start and 0125's
  holds.
- **Specific to one PC:** the shared CPU (run 82) and the shared display.

**The fix: Cemu 0186** (cemu/README.md "### 0186"; Cemu runtime hooks only, no game word hooked, the exe not changed):
- **The even frame clock** (`CEMU_SMASH4_NET_CLOCK`, `auto` by default) is for netplay only.
  - `auto` measures the display's first 120 vblanks. A 60 Hz display (59 - 61 Hz) keeps its own vblanks.
  - Any other rate, or Cemu's own timer, or no vblanks within 2 s, gets the clock instead: a thread signals the emulated vsync
    at absolute 16.667 ms deadlines.
  - While the clock runs, Cemu's own sources signal nothing.
- **The pacing on the clock.**
  - The side 0.6 frames or more ahead runs its clock 1.5 % slower (16.92 ms frames, still even) until it is 0.2 frames or less
    ahead.
  - There is no sleep in the step.
  - A whole-frame hold is kept only as a safety, at 2.5 frames ahead for 120 frames.
  - The model converges in 60 - 172 frames with 0 holds.
- **The measures.** Every 600 frames and per session, histograms of:
  - the presents' intervals (and the share within 16.17 - 17.17 ms);
  - the emulated vsyncs' intervals;
  - the display's vblanks;
  - the logic step's time;
  - the live saves' time.

  The `[net]` line also gets the clock's pacing.
- **Delay impact: none.** 0186 holds no input back and adds no buffering. The input delay (2) and auto delay's rule are unchanged.
  The 1.5 % slowing lasts about a second after a start and only moves the frame advantage, so each side's own input-to-screen time
  is the same.
- **Rollbacks are not made cheaper.** Their costs are measured above and in the new histograms. None of the cuts (fewer saves, a
  cheaper write watch, no draw in re-run frames) can be proven safe without a field run, and they are not what made the host
  choppy.

**The next field run's checks** (the same bats, first one PC with two Cemus, then two PCs). In both probe logs:
- The `[net] 0186:` lines show which vsync source auto chose and the display's measured rate.
- The 600-frame `0186:` lines: on the clock, 99 % or more of the presents and emulated vsyncs are within 16.17 - 17.17 ms.
  Run 129's longest frame was 19 - 21 ms in every window.
- The pacing: "held whole" is 0 (run 129's guest: 55), frames ahead are under 1 after the first seconds, and the rollbacks and
  stalls are no higher than run 129's.
- The delay chosen is still 2.
- A clip of both windows shows no repeat-then-jump on either side (run 129: 76 jumps on the host, 14 on the guest). If one side
  still jumps on the clock, its logic-step histogram shows whether its frames ran over 16.67 ms.

## The room's next steps (plan, 2026-12-12): Quit keeps the room (0187), then the room's match

The user: Quit from the waiting stage keeps the room and puts the host back on the character select (its picks reverted) to change
the rules; the guests go back too. **0187** (no run yet): while in a room through the bridge, the waiting stage's Quit gives the
scene result 9 instead of 4, so the friend sequence goes to the room's character select (phase 4) with the room kept; the host sends
a 'Q' on the room link and the guest's game takes the same path as for a rules change (MODE +0xB1C); `CEMU_SMASH4_ROOM_QUIT=css`
(default) / `leave`; the netplay hello 0101-0187. It also carries the waiting stage's probe (the start machine's states and flags,
NETROOM +0x137B5, the slot maps, the 0x92 diffs, the picks after the quit) to explain run 127's missing 0x10 and the character
select's ready. Open for the next stages: the fighter pick may survive the quit (logged; cleared in the next stage if so); a guest's
own Quit leaves the host waiting (its 10-s fallback to test); then the room's Start into the rollback match. Details:
docs/with-friends-piggyback.md 20; cemu/README.md "0187".

**0188** (no run yet): Miiverse selectable in the room (the stage select's online lock, the random pickers and the bags' clears
answered as offline while the bridge's block is on; its posts' loader and posts check off in the room and in netplay: an empty stage,
no server); Minecraft World's biome once per match, the same on both PCs (be400445's biome cave only: the request from the confirming
PC's held buttons, else a uniform draw from the match's seed, carried in F2's 'G' / 'S' and the room link's 'b' / 'd', and the cave's
use 0x04B7F144 given it); the 0152 draw's random pick is 0x030A9B24's 0 (it was Miiverse's id, so a Miiverse pick always lost) and
its seed mixes both link nonces; each F4 match its own seeds (`Smash4Net::MatchSeed(host nonce, guest nonce, set-up)` in the host's
'S'; the clock seed MatchSeedPart(S, 1); `CEMU_SMASH4_SEED=match`, a number still wins); `stage.folder=` compared at the first frame;
the snapshot's coverage of the two stages logged at frame 120 (not widened). No input delay (it rides 'G' / 'S'). The netplay hello
0101-0188. Details: cemu/README.md "0188".

**0189** (no run yet): the room's match on our rollback session (the room design's option (c)). While in a room through the bridge
(level 7, `CEMU_SMASH4_ROOM_MATCH=rollback`, the default; `pia`: the base game's), the room's real battle (phase 9) is marked once the
host's 'S' (the seed, the ports, the rules' hash, the delay) is agreed; then Pia's lockstep is skipped (0x02FF298C's mode 0), the
arming seed forced, GekkoNet's session runs on the room link's own iroh connection (CH_BATTLE; the host port 1), and phase 0xA ends
it ('E', the next match k + 1, back to the room's select). The delay comes from the room's own round trip ('R' / 'r' every 100 ms in
the select and the waiting stage): 0145's rule, decided before frame 1, with 0145's 750 ms hold skipped when it is steady (20 / 60 /
120 / 200 ms: 2 / 2 / 2 / 4 frames, as before). The netplay hello 0101-0189. Details: docs/with-friends-piggyback.md 21;
cemu/README.md "0189".

**0190** (no run yet): the room's rematch, rules, leave and quit. With Friends has no phase 0xA (0x0217825C goes straight to phase 4),
so the room's match ends at the room's select (phase 4), each next match a new session on the same room link (k + 1, a serial per 'S',
the seed now 0188's `MatchSeed(+0x654, the room epoch, k)`); 0147's results (only this PC's confirm) armed also when the session ends
mid-match. 'S' carries the room's rules (the host's record, as the game's rules watcher compares them): the guest's waiting stage
holds at state 8 (one hook, the start machine's dispatch 0x02FDC2A0 sent to its own idle epilogue) until its copy agrees, at most
`CEMU_SMASH4_ROOM_RULES_HOLD` ms (5000). A lost link mid-match ends the session at once (`Session::Abort`), not after 5 s, and the
battle plays on locally; a guest's Quit in the waiting stage takes the host back to the select ('Q', MODE +0xB1C) with its start held
meanwhile (no battle without the player). Clearing the picks on re-entry is not done (unread). No input delay. The netplay hello
0101-0190. Details: docs/with-friends-piggyback.md 22; cemu/README.md "0190".

**0191** (run 130: the join works; the match and the leave: 0192): the With Friends join with lib::net's drain byte 0. The 0189 kit's run: the guest's Join waited 30 s and got
"A communication error has occurred"; the host's bridge had refused the guest's 0x8D because lib::net's drain byte (the message system
+0xA9C7C) was 0. Offline it always is: its only setter is called only by InetStart's start, which pass 4 never runs, and it gates
only lib::net's own drain of Pia's queue, not the hub the bridge calls. 0191 hands the other PC's room messages to the hub whatever the
byte (nothing written in lib::net; `CEMU_SMASH4_ROOM_DRAIN=drain`: 0183's rule), keeps a message the hub can't take yet and tries it
again each frame (3 s at most), and after the host's 0x8E holds a guest's next messages until its join state 2 (half a second at
most). No hook (32 words checked), no input delay. The netplay hello 0101-0191. Details: docs/with-friends-piggyback.md 23;
cemu/README.md "0191".

**0192** (no run yet): the room battle on the rollback session at its real mode, and the leave. The 0191 kit's run (run 130): the guest
joined (0191 works), but every match desynced at once and a guest that closed Cemu stayed in the host's room. The room battle's
SETTINGS are built by phase 9's 0x02176590 with the mode 2; 0189 armed only at 0xD, the waiting stage's practice battle's (0190 had
read phase 9's vtable call one entry off), so no session started and each PC played alone. 0192 arms at mode 2, puts the other PC's
player on the stand-in before the battle start's input copy (a new hook at 0x02FC23BC: 0189's fix at the session's start came after
the copy had read the pad index -1), calls NETROOM's station left 0x029EBAFC for a departed player (0183's 0x029EBFC4 is the host
change: run 130's host made the departed guest the room's host), and drops the room link as soon as its connection closes (the 8 s
timeout kept). `CEMU_SMASH4_ROOM_STATION_LEFT=0183` / `CEMU_SMASH4_ROOM_LINK_CLOSE=wait` give the old behaviour. No input delay. The
netplay hello 0101-0192. Details: docs/with-friends-piggyback.md 24; cemu/README.md "0192".

**0193** (no run yet): the Profile screen's edits kept. The 0191 kit's field run: editing the name (0184's oval) showed no change and
the greeting wasn't saved. The game's keyboard task runs every decided text through nn::ngc's word filter (state 3, the masker
0x033F8C40) and empties it when the masker can't check (-1); its word list is a system title (0005001B10053000) Cemu's mlc doesn't
have, so every filtered keyboard decided an empty text and the Profile screen took its empty exit before 0184's H4 and the greeting's
store. Three hooks on the `srwi` after the masker's calls (K1 0x02907E10, K2 0x02907D84, K3 0x02907DD4; 78 words checked) turn a -1
while the filter couldn't check into "nothing masked": the name is saved and shown, the greeting reaches the game's own "save
changes?" and save; a working filter masks as before. `CEMU_SMASH4_KBD_FILTER=game` gives the game's emptying (logged). TaskProfile
untouched. Menus only, no input delay. The netplay hello 0101-0193. Details: docs/with-friends-piggyback.md 25; cemu/README.md "0193".

**0194** (no run yet): a player goes back to the room's character select alone. The user, after the 0193 kit's room test: going back
to the select for either player forced the other back too (0187 / 0190's 'Q' set MODE +0xB1C on the other PC). Now
`CEMU_SMASH4_ROOM_QUIT=css` (the default) sends 'Q' with a mode byte "alone": the quitter repicks its fighter and stage (the host its
rules too) while the other PC stays in its waiting stage; `both` gives 0187 / 0190's, `leave` the base game's. The staying PC's start
machine is held at the states 5 - 9 until the quitter's flags drop, then the states 7 - 9 (which have no reset of their own) are sent
through state 5's code, whose own reset puts it back to state 1, where the game's all-ready gate (the host's agreed mask) holds it until
the other player is back; a new hook C1 (0x029EF26C) makes the quitter's clean-up clear every start bit (the game's 0x30 left 0x800 /
0x40 up: a battle without the quitter); the states 1 / 4 / 5 are held while the host's new rules are taken (+0x137B5) instead of going
idle. Read: state 5's 10 s and 6's 60 s need both players' 0x20 (0190's "lone battle" claim was wrong), the rules watcher reads the
host's record and sets MODE +0xB1C only for +0x14F (0190's rules read fixed to the host's record). No input delay, the battle session
untouched. The netplay hello 0101-0194. Details: docs/with-friends-piggyback.md 26; cemu/README.md "0194".

**0195** (no run yet): the room's stage choice. The user: "please add a selection in the Rules menu for stage choice and allow
Loser's pick add an option for Host's choice and Player Random (random between the players between their stage choices)". The
room's Rules menu already has the Stage Choice row, locked by the game in With Friends (0x021F4A14), and the game can't reach, save or
load Host's Pick. Seven hooks on the room's host unlock the row and make it cycle Choose (Player Random) / Loser's Pick / Host's Pick
(A - D at 0x021F4E08, 0x021F4E0C, 0x021F90F0, 0x021F7918); the host plans each match (the chooser: the host, the last loser, or
everyone; match 1 and a loser who left: Player Random) and sends it to the guest as 'P' on the room link; only the chooser sees the
stage select (E 0x021780A8: the game's own 0 path for the other rooms' Loser's / Host's Pick), the other waits with an overlay line;
the host copies the chooser's pick into its record as the game's 0x029EA444 does (F 0x02FDA254; 0188's biome from it; Player Random
with 3 - 4 picks: uniform); the loser is read at the battle's end (G 0x02FBC420: the game's rule on its result bytes, +0x14F after
it; not reached: the result table at phase 9's end, inferred). `CEMU_SMASH4_ROOM_STAGE_CHOICE=rules` / `random` / `loser` / `host` /
`off`; 'S' carries the mode. No input delay, the battle session untouched. The netplay hello 0101-0195. Details:
docs/with-friends-piggyback.md 27; cemu/README.md "0195".

**0196** (no run yet): a profile picture instead of the Mii. The user: "please replace the mii profile picture with a small profile
image a player can choose with an uploaded image in the Profile menu by navigating or clicking on the where the mii profile box would
be". Without FFL every Mii picture is a white square: the creator 0x0309EBCC's FFL call 0x033006B0 returns 0. One new hook, C1
0x0309EC34 (`mr r3, r27`, before that call), answers the names 0196 has a picture for with the game's own FFL-free texture API (the
Share screens' 0x03301BB0 kind 2, its pitch / lock / unlock), the surface checked first (32-bit R G B A, the size asked, else freed and
refused); this player's names (`my_mii_icon`, `res_profile_mii`, ...) get the chosen picture, the other PC's player (by its id or its
station's slot) the picture it sent. On the Profile screen the white box is 0184's cursor position 8 (Left from the name; the red
frame; A through 0184's H3, which skips the keyboard task at 0x021C3504; a tap) and opens a file dialog on the UI thread; the picture
is cropped to a square, saved as smash4_profile_icon.png and written into the screen's texture at once. The room link carries a 64 x 64
PNG to the other PC ('I' datagrams, paced, acknowledged with 'i', never in a battle; the hash in the hello's new tail; cached by hash).
`CEMU_SMASH4_PROFILE_ICON` = a file / `off`. No input delay, the battle session untouched. The netplay hello 0101-0196. Details:
docs/with-friends-piggyback.md 28; cemu/README.md "0196".

**0197** (no run yet): the room battle's players the same on both PCs. Kit 0196's run: the first room battle refused by 0147 at
battle frame 1 (`players` and P1's `controls` differed). Read: PLAYERINFO is built once, by phase 7's 0x03015844 (0x03012D34 at
0x03015958 per slot), from a number each console makes with its own player first (0x02868E0C: 0x02868F44 - 0x02868F9C), so the base
game's two consoles disagree. H1 0x03015958 (`bl 0x3012d34`, gated on the saved LR 0x021763BC) gives every slot the host's number
(the host P1 / red, the guest P2 / blue on both), sets the humans' controls ids to 0x78 and sends this PC's 0150 N block as 'C' on the
room link; both records are armed at M1 / P1 and installed by 0150's hook 0x030B97A0 (placed by 0197 in the room), the other PC's
name-tag text written to its PLAYERINFO +0xE8. 0196's gaps: `res_waiting_mii_<n>`, `prof_mii_icon_<n>` (the station) and the
placeholder for a player without a picture. `CEMU_SMASH4_ROOM_PLAYERS` = host (default) / game. The netplay hello 0101-0197. Details:
docs/with-friends-piggyback.md 29; cemu/README.md "0197".

**0198** (kit 0198's run: the numbers, colours, controls and results agreed; refused at frame 1 for the fighter entries, see 0199): the numbers where the room battle's PLAYERINFO is built. Kit 0197's run: the controls agreed, the numbers didn't
(the guest "P1:1/1,P2:0/0" again). Online, 0x03015844 builds only this console's own slot (0x02909B18), so the practice's H1 saw one
slot. The battle's PLAYERINFO is built again later by another caller of 0x03012D34, from the own-first table (0x02909BB4: MENUSAVE
+0x490 [key]), before phase 9's enter. H2 0x03012E0C (`lwz r12, 0x98(r30)`, 0x03012D34's one read of the number) gives every build
in phases 7 - 9 the host's number, and a human's controls id 0x78. A late check at M1 / P1 writes any entry not numbered the host's
way and names its writer (`CEMU_SMASH4_ROOM_PLAYERS_LATE` = fix / check). H3 0x0222E638 keeps the guest's places' pads (MENUSAVE
+0x4AC) at its own numbering after the results, so its select panel keeps its controller. A watch line logs each change of +3 / +0xC,
with a line right before battle frame 1. The netplay hello 0101-0198. Details: docs/with-friends-piggyback.md 30; cemu/README.md "0198".

**0199** (kit 0199's run: E1 failed on its own enumeration, then both PCs hung; see 0200): the room battle's fighter entries, the friend heart, the plate's spare picture. Kit 0198's run was refused at
battle frame 1 for "g.e0" / "g.e1" alone (each FighterEntry's match record +0x80 - +0x9EC; the fighters, RNG and ground the same),
and its descriptor had no per-word data. The descriptor now lists each record's words (`~g.e<i>.w`) and each player's PLAYERINFO
without its texts (`~pi.P<n>`), so a refusal names the offsets and both values. E1, the entries' take at the agreement (the first
frame, F0 saved, before the first step; a room battle, both sides' `~entries.take`): a word swapped between two entries gets this PC's
own player's value (the same on both PCs, every player local as in F2), any other the host's, written to memory, F0's copy and the
shadow (`CEMU_SMASH4_ROOM_ENTRIES_TAKE` = first / off). F1 0x028BCAA8 (`mr r4, r30`, the online select's name plate's `friend_mc`
visibility from the friend list) gives r4 = 0: no friend heart, the display only (`CEMU_SMASH4_ROOM_FRIEND_HEART` = hide / show).
The host's white square: 0x0333F094's handle table was full (-1 at 0x0333F180); C1 keeps a checked spare texture for that. The room
select stays own-first: its local panel i is bound to place i's pad (0x0289E98C ...). The netplay hello 0101-0199. Details:
docs/with-friends-piggyback.md 31; cemu/README.md "0199".

**0200** (no run yet): a refused room battle ends on both PCs. Kit 0199's run froze on both PCs at the first room battle's first frame:
E1 failed on slot 2's null (FighterManager +0x18 is the slots' count, 8 in a 1v1; the checksum skips an empty slot), then the
agreement held each other's descriptor for good (0199's hold looked at any `~rules.take=will`, and a guest's stays "will" while the
rules are the same). No per-word line was printed, so the words that differ are still unknown. GEntries is now the one enumeration
(the checksum, the descriptor's words, E1). The hold (`Smash4Net::TakeHeldWhy`) lasts only while a take still to come can settle what
differs, 2 s at most (`TAKE_HOLD_MS`); a failed take refuses at once. R1: a refused room battle calls the game's own network error
0x029EB730(NETROOM, -0x3EB, 3) (the battle start's own call at 0x02FF2B60 for a room battle that can't start), so the game shows its
communication error and leaves the room on each PC (`CEMU_SMASH4_ROOM_REFUSED` = error / local). The guest's fault at Cemu's close: the
room link's pump thread read guest 0x102F79E0 after the title's memory went; `OnTitleShutdown` (first in `CafeSystem::ShutdownTitle`)
stops the probe's threads from touching guest memory. The netplay hello 0101-0200. Details: docs/with-friends-piggyback.md 32;
cemu/README.md "0200".

**0201** (no run yet): the room battle's start at the same frame on both PCs. Kit 0200's run started its room battle on rollback and
desynced from the first world steps, with every gameplay field the same at frames 0 and 1: the host's world resumed at session frame
13, the guest's at 14 (its total at 14 the host's at 13). The battle sequence's state 0x6D polls the battle start 0x02FF2868 once a
frame, and it returns 1 only once the room's sync state (0x029EF648) is 4, which happens when the other PC's sync message arrives:
both PCs' logs show that message, then the ready path's 0x9A, then the world's step. So the start was decided by network timing, on
each PC on its own (proven from both exes and both logs; frame 1's step is the session's start, not such a gate). G1 (0x02FF28D0, the
ready path) holds the start to session frame `CEMU_SMASH4_ROOM_START_GATE` (60; game: the base game's timing) and opens it there on
both PCs ("room.gate" in the descriptor, compared; a room up after it is logged "late"); 0145's control frame and RB_FROM move with
it (221 -> 277, 232 -> 288) for that session. T1 traces the stage spectators' decision (0x02539920 / 0x0253A0DC) in the first frames
(`CEMU_SMASH4_ROOM_STAGE_TRACE`). S1 compares the players' records (0x10475A18 + id * 0x24CC), the stage objects and the store's
blocks at the agreement and, with `CEMU_SMASH4_ROOM_START_TAKE=first` (default; check / off), writes the host's words where the
stage's decision reads them (E1's swap rule). S1 would not have caught this run (its start state was equal). The F6 bats zip the
checksums, dumps, rollback diffs and the replay. The netplay hello 0101-0201. Details: docs/with-friends-piggyback.md 33;
cemu/README.md "0201".

**0202** (no run yet): the rollback's save and restore made cheaper, host-side only, with the same state (a save holds and a restore
puts back the same bytes as 0201's; no input delay). The write watch is asked once per run of touching regions (F4's 7 regions in 4
calls, `CEMU_SMASH4_RB_WW_JOIN`; the reset was already in the query), and can be cut into slices asked at once
(`CEMU_SMASH4_RB_WW_SPLIT`, off). Its cost follows the 199284 pages the calls walk, not the dirty ones (0.48 ms at 168 dirty pages on
F6's PCs, 0.45 at 1074 on F4's host), so joining saves only the calls' fixed cost. The page copies (a save's pre-images and mirror, a
restore's pages and mirror) run on a pool of host threads started with the session (`CEMU_SMASH4_RB_COPY_THREADS`: 3 at 8+ host
threads, 2 at 4 - 7, off below; from `CEMU_SMASH4_RB_COPY_MIN` 64 pages), each page copied by one thread (measured here: 1074
pages 0.79 ms on one thread, 0.26 on three). The heap walks (0023, 0025, 0053) prefetch the blocks the walk before found (cold
caches here: 4.8 -> 0.78 ms for 30000 blocks; the same reads and verdict), and 0025's ties check each block once. Nothing is left out
of the saves: no range is proven rebuilt before it is read (the draw side's writes are read by the next step, the render thread's are
rewound on purpose, and skipping excluded or unchanged pages isn't exact); `CEMU_SMASH4_RB_PAGE_STATS` counts the pages and
`CEMU_SMASH4_RB_DROP_PAGES` (unset; `count:`) is for testing. Run 114's guest costing twice the host is most likely its cache-cold
restores (it rolls back about 15 times less often) and the GPU drain; the saves' difference isn't in the code (the same regions), so
the new `0202:` line separates the query, reset and copy times. The netplay hello 0101-0202. Details: cemu/README.md "0202".

**0203** (no run yet): the room battle's start sync made the base game's local one. In kits 0200 / 0201's room battles the world
stood still for 1229 frames after its first step (0201: 61 - 1289 on both PCs), and the match ended about 220 steps after it resumed.
Both come from the game's internet battle start sync ([0x10338E10], made in mode 0 for an internet type at 0x02FF5988, inited from the
ready path at 0x029F340C).
- The host pings (0x82 type 2) and waits for every station's pong (type 4), then sends the start (0x83 type 5). The guest sends type
  3 and waits for type 5. Mode 0 also runs the game's lockstep input (0x029F1D6C) and its lockstep (0x80 - 0x8C).
- 0189 drops those messages, so 0x029F2468 timed the stations out after 20 s and raised the error 2 (0x029F2628, the logs' `70 00 02`
  at +20.0 s). Thirty frames later came state 6 and the world's step: init + 1230 in all four runs. The observer then held the error
  (inferred: the match's early end).
- B1 (0x029F348C, the init's mode test; `CEMU_SMASH4_ROOM_START_SYNC` = local / game) takes a marked room battle's object to the
  local mode 1. The game's own local start (0x029F23FC, state 4) then runs in the init at G1's frame on both PCs. Mode 1 times no
  present station out and runs no lockstep, so nothing waits for a message, and the post-gate frame counts are the same on both PCs.
- W1 (0x029F304C) logs the object's state and errors.
- 0201's countdown move (control 277, RB_FROM 288) now matches a world that steps from 60.
- S1 names the differing words of the records' first piece: PLAYERINFO's copy at +0x28 - +0x3D, the result +0x3C, and the
  spectators' +0x40 - +0x48. The start sync reads none of them (separate from the wait, inferred).
- The room's select being own-first is the base game's, not a regression. 0x02868E0C numbers by station order only for the menu
  modes 0x1B / 0x1F / 0x18; the room's is 0x17 (no patch writes it), so each PC's own slot gets place 0. The field logs show it since
  0190. 0197 / 0198 number the battle the host's way on purpose.
- The netplay hello 0101-0203. Details: docs/with-friends-piggyback.md 34; cemu/README.md "0203".

**0204** (no run yet): a room battle's fighters read the local (GekkoNet) pads. Kit 0203's room battle started at frame 60 on both PCs
and stayed in sync (1711 identical frames), but no fighter took any input. The entries played; 0139 counted presses with none taken.
- **The cause.** After 0189's L1 set the input manager `[0x102F7038]` to mode 0, the battle observer's start (0x02FCA744, called from
  the ready path at 0x02FF2A04) set it to mode 1 again: Pia's lockstep input, at 0x02FCA76C / 0x02FCA770.
- **What mode 1 does.** The manager's step 0x030B9F6C then takes inputs only from the stations in +5's lockstep rings (0x030B9C10),
  and a pad of no station reads 0.
  - In kit 0201 the start sync's mode 0 put both stations in +5 (0x029F1DA0). That held the world until the timeout's state 6 cleared
    +5 and the observer's end set mode 0. So the fighters moved, and the match ended. This proves 0203's inferred world gate.
  - In kit 0203 B1's mode 1 never sets +5, so the world stepped with every pad 0.
- **I1** (0x02FCA76C; `CEMU_SMASH4_ROOM_START_INPUT` = local / game) keeps r4 = 0 in a marked room battle. The manager stays local, and
  every frame reads that frame's GekkoNet pads (host port 1 kpad0, guest port 2 kpad1, 0147's remap): no delay, no buffer, no message.
- **I2** logs the manager's mode, +5 and lock in a room battle, with a WARNING for mode 1.
- **Mode 1 at the end, read:** the finish sends one dropped 0x82 message; state 6, the observer's code 0 end, the results' wait and the
  next battle's new object don't depend on the mode.
- The netplay hello 0101-0204. Details: docs/with-friends-piggyback.md 35; cemu/README.md "0204".

**0205** (no run yet): after a room match the host keeps the Rules and the guest keeps its controller. Kit 0204 played a whole room
match in sync (battle frames 1 - 3854 identical), but back in the select the guest's rule bar was lit and its cursor never moved.
- **The Rules (the base game's rule).** The chooser 0x0290967C is the station in the host's record +0x14F. At a room battle's end
  0x029E9924 stores the loser there (0x029E9A14), on each PC: With Friends hands the Rules to the last match's loser. Kit 0204's guest
  lost, and both PCs' logs show +0x14F 0 -> 1.
- **R1** (0x029E9A14; `CEMU_SMASH4_ROOM_RULES_OWNER` = host / game) stores the room host's station there instead, on both PCs at the
  same fixed point: no message, no wait. 0195 keeps its own loser for Loser's Pick.
- **The dead cursor.** A battle's install (0x02A484AC) also writes MENUSAVE +0x4AC [PLAYERINFO +3] = the pad (0x02A48650), the place
  pads a select binds its panels to. Under 0198's host numbering the guest's P1 (number 0) is the host's player on the stand-in pad 3,
  so the guest's own place 0 became pad 3. **R2** (0x02A48650; `CEMU_SMASH4_ROOM_PLACE_PADS` = own / game) stores it at this console's
  own place, as 0198's H3 does for the results' writer, which the room never runs.
- **W** logs the places' pads, the chooser and the panels in the select after each room match.
- **0139** counts any button newly down and the stick's moves: kit 0204's guest moved with the stick only until frame 3477, and the
  host held a button. The port is right; the auto delay and the late input don't use it.
- compare_checksums' e1 differs only at frame 0 (0203's per-console marks) and after the battle: harmless.
- The netplay hello 0101-0205. Details: docs/with-friends-piggyback.md 36; cemu/README.md "0205".

**0206** (no run yet): a room match ended from the pause menu ends on both PCs at the same frame. In kit 0205 whoever chose "End the
battle?" / OK went back to the select alone, the other PC's match went on, and GekkoNet reported a desync 30 frames later.
- **The cause.** OK calls 0x029F07F0(start sync, 2) at 0x02858E94 (the result 5: 0x029F075C at 0x02858F08). That arms the start sync's
  30-frame countdown to the state 6, the battle's end, and sends the 0x82 type 7 that ends the other station. 0189 drops that message,
  so only the pausing PC ended. The host's W1 lines show code 2, then the state 6 30 frames later at GekkoNet's desync frame, in each of
  sessions 3 - 6. Opening the pause menu itself didn't change the battle: the G lines stayed the same on both PCs while it was open.
- **E1** (both sites; `CEMU_SMASH4_ROOM_END` = synced / game): in a marked room battle on the session (input mode) the call isn't made;
  the end is latched and every record this PC sends from then on carries it in the flags byte's free bits 2 - 7. **E2** (the scene
  step, every pass): a frame whose records carry the end does the function's own writes (no message). Both PCs arm at the same frame
  (the OK's + the input delay) and end together. The end is input, so nothing waits and no delay is added; the other PC re-runs from
  that frame as for any button. 0136's compares now take the whole flags byte in input mode. With `CEMU_SMASH4_NET_TAG=frame` the
  base game's call is kept (no free bits).
- **The late guest's rules** (the second report): not reproduced. Both PCs played the host's Stock 3 in sessions 5 - 6 (0177's lines,
  the same SETTINGS hash); a stock match there has a 7-minute limit, so its clock starts at 7:00, which may have read as a timed match.
  That reading is inferred: nothing logged what the guest's screens showed. **W2** now logs this PC's rules (D +0x458) and the host's
  record's in the room's phases 4 - 7, with AGREES / DIFFERS.
- **Unconfirmed until a run:** the synced end in the field; that the other PC shows nothing odd ending through the pausing side's path
  (+0x36 = 1, which the base game's receiver doesn't set); that the pausing PC's own +0x196 / +0x195 and its popup's call after the state
  6 don't matter; whether the result 5 path happens in a room at all; what the guest saw in bug 2.
- The netplay hello 0101-0206. Details: docs/with-friends-piggyback.md 37; cemu/README.md "0206".

**0207** (no run yet): the F6 room with Cemu started by Steam, so a controller that only works through Steam Input works. A bat added
to Steam starts Cemu through cmd, and Steam Input doesn't reach that Cemu. A Cemu that Steam starts gets none of the bat's environment,
and some F6 settings were environment-only: the room's level 7 (`CEMU_SMASH4_NET_FRIENDS_PROBE`) is read when Cemu's account loads,
before the game's install reads `smash4_rollback.ini`.
- **Cemu:** those settings (the level, 0129's GPU settings, 0007's write-watch) read the environment, else the settings file as it was
  when Cemu started: read once, at the first setting read after Cemu's paths are set, never re-read. A setting read before the install
  takes that file too. The level stays the start's for the run: a later change is logged and not taken. The environment wins. The
  normal bats still point `CEMU_SMASH4_INI` at a missing file. Nothing changes in a battle or on the wire; the hello stays
  0101-0206 (a 0206 PC plays with a 0207 one).
- **The bats:** `F6_host_steam.bat` / `F6_join_steam.bat` run F6_host / F6_join with `steam`: the same name prompt and settings, then
  the settings go to `smash4_rollback.ini` next to Cemu.exe (a file of the player's set aside and put back). "NOW START CEMU FROM
  STEAM": a `tasklist` poll every 2 s (Q gives up). Cemu already running or started from another folder (its path, read with
  PowerShell, must have this run's file next to it) is said, with the fix. The file is removed when Cemu closes, then the usual
  F6H_ / F6J_ logs and zip. Every F6 bat removes an F6 Steam file left behind. friend-beta-guide 6f: adding Cemu.exe to Steam, Steam
  Input on, the XInput mapping once.
- **Checked here:** TestSettings0207 (each F6 bat's 65 settings read the same from the file as from the environment, before and at
  the install; level 7 at the account's load; the environment wins; the GPU settings / write-watch; the missing file). The bat check
  now covers labels and the _steam bats.
- **Unconfirmed until a run:** Steam Input in Cemu started from Steam, and the bats' cmd flow on Windows. Neither can run here.
  Details: cemu/README.md "0207".

**0208** (no run yet): a desync "after Link shot an arrow" in a group of matches on kit 0205 (items on, frequency 2; the logs' session
2). The host's correction across frame 4107 was declined by 0122 ("the file resource heap allocated or freed since save point 4106"),
and GekkoNet reported the desync at 4105 (checksums abe0d4e1 / 0608fad3). The arrow changed nothing in that heap (no weapon spawn
did). Both sides logged the same heap-change frames: 278 / 286 (the start), 841 and 2902 (an item out), 2614 / 2621 and 4107 / 4114
(5 and 12 frames after the last instance went at 2609 / 4102). The dump at 4115 shows the item: a Poke Ball's Gogoat (kind 0x10B),
ridden by Jigglypuff. Session 4 had the same pattern: 9 changes mid-match. The host had also declined a correction across 841, but no
desync followed it.
- **The cause:** the item resource manager X (`[0x103391D4]`, an entry of 0x28 bytes per item kind: the holders at +0) unloads a
  kind 5 frames after its last holder releases it (release `0x0307C244` -> the unloader U `[0x104183F8]`'s schedule `0x0307A468`;
  U's tick `0x0307CCFC` from the item manager's update; the unload frees the models, the effect resource and the loader
  `0x030C25D8`). It loads the kind again at the next request (`0x0307C03C`, 0 -> 1: `0x030C242C`). The battle's preload
  (`0x03054650`) holds the lot's normal items (flags 0), the always list (curry, bunny hood, ... `0x101512D0`), each fighter's items
  (`0x101513A0`: Link's bombs, Diddy's bananas, Peach's turnips ... 19 fighters) and the stage's. It doesn't hold the Assist
  Trophies' characters (flags 0xA, 71 kinds) or the Poke Balls' Pokemon (0x12, 51 kinds): each is loaded when one comes out and
  freed 5 frames after it goes. That makes a heap change mid-match, each a barrier for rollbacks (0122, and 0033's file commands).
  Fighters' weapons (Link's arrows, every article) are in the fighter's own pack: nothing loads.
- **The fix (Cemu, every fighter and every item kind, no added delay or buffering):** during a rollback session, on the logic
  thread, a hook at the schedule's `mflr r0` (`0x0307A468`, r3 = U, r4 = one of X's entries) returns 1 without adding the entry. The
  kind stays loaded with its one holder, as in U's 5 frames. The next request makes it 2 holders: no load, no new files. The
  releases balance as before. X's end at the battle's end (`0x0307A5D0` from `0x03059320`) unloads every entry with holders left,
  so the heap is freed when the battle ends, as it would have been. The heap is always left 32 MiB free
  (`CEMU_SMASH4_RB_ITEM_PIN_RESERVE_MB`); below that, an unload goes as the game's. `CEMU_SMASH4_RB_ITEM_PIN=0` turns it off. Both
  sides play the same battle either way, because create_item waits for its kind's load in the same frame (`0x030555A8`). So the hello
  stays 0101-0206.
- **What is left:** a kind's first load in a battle is still a heap change (an allocation and file commands: 0122 / 0033 still
  decline a correction across it, for up to the reach's frames). With the fix, session 2 would have had 1 mid-match change (841)
  instead of 6, and session 4 1 (2230) instead of 9.
- **Checked here:** TestItemPin0208 models X / U as the code reads. Alone, a kind out twice is loaded and freed twice, 5 frames
  after its release. In a session it is loaded once, with no free mid-match, the holders balanced, and X's end frees it. Also tested:
  re-runs, off the logic thread, not U / not an entry, stopped, the setting, the reserve, and the install's words.
  check_gameplay_sites has 44 code sites and 2 data words, the same in cross_f v288, be400445 and the newest chain exe; the hook isn't
  at a relocation.
- **Unconfirmed until a run:**
  - the pin in game;
  - that the +12 free comes from U's unload chain;
  - the heap's room for every kind a long match brings out (they stay loaded to its end).

  Details: cemu/README.md "0208".

Built: 0183 in Actions run 48952392471 (Cemu.exe sha1 b1d17f4a...), kit `cemu-smash4-0183-friend-kit-F6.zip` sent (run 128); 0184 - 0187 in Actions run 48965391535 (Cemu.exe sha1 c38bff63...; 0186's first build failed on MSVC, fixed in d89357f), kit `cemu-smash4-0187-friend-kit-F6.zip` sent. 0188 - 0189 in Actions run 48973344270 (Cemu.exe sha1 e556aeeb...), kit `cemu-smash4-0189-friend-kit-F6.zip` sent. 0190 - 0191 in Actions run 48999973643 (Cemu.exe sha1 df8829cc...), kit `cemu-smash4-0191-friend-kit-F6.zip` sent. 0192 - 0193 in Actions run 49011863983 (Cemu.exe sha1 7aafcd0f...), kit `cemu-smash4-0193-friend-kit-F6.zip` sent. 0194 - 0196 in Actions run 49050992807 (Cemu.exe sha1 3dfb0ab2...), kit `cemu-smash4-0196-friend-kit-F6.zip` sent. 0197 in Actions run 49071122529 (Cemu.exe sha1 62e8cda2...), kit `cemu-smash4-0197-friend-kit-F6.zip` sent. 0198 in Actions run 49077051281 (Cemu.exe sha1 ef86b529...), kit `cemu-smash4-0198-friend-kit-F6.zip` sent; 0199 in Actions run 49085424598 (Cemu.exe sha1 5c09c99d...), kit `cemu-smash4-0199-friend-kit-F6.zip` sent; 0200 in Actions run 49137909588 (Cemu.exe sha1 1df27884...), kit `cemu-smash4-0200-friend-kit-F6.zip` sent. 0201 in Actions run 49149035021 (Cemu.exe sha1 b4a0ff53...), kit `cemu-smash4-0201-friend-kit-F6.zip` sent. 0202 - 0203 in Actions run 49161670816 (Cemu.exe sha1 306f2ec3...), kit `cemu-smash4-0203-friend-kit-F6.zip` sent. 0204 in Actions run 49170679953 (Cemu.exe sha1 75d38dcb...), kit `cemu-smash4-0204-friend-kit-F6.zip` sent. 0205 in Actions run 49179420369 (Cemu.exe sha1 09d25860...), kit `cemu-smash4-0205-friend-kit-F6.zip` sent. 0206 in Actions run 49192007101 (Cemu.exe sha1 38706dbc...), kit `cemu-smash4-0206-friend-kit-F6.zip` sent. 0207 in Actions run 49202087661 (Cemu.exe sha1 497854dc...), kit `cemu-smash4-0207-friend-kit-F6.zip` sent. 0208 - 0209 in Actions run 49218480878 (Cemu.exe sha1 7d54559c...), kit `cemu-smash4-0209-friend-kit-F6.zip` sent. 0211 - 0213 in Actions run 49243248496 (Cemu.exe sha1 e1784ceb...), kit `cemu-smash4-0213-friend-kit-F6.zip` sent. 0214 - 0216 in Actions run 49260569756 (Cemu.exe sha1 ffb5cb29...), kit `cemu-smash4-0216-friend-kit-F6.zip` sent with `add_friend_button.zip`. 0220 - 0221 in Actions run 49276587513 (Cemu.exe sha1 aa0e6eda...), kit `cemu-smash4-0221-friend-kit-F6.zip` sent. 0222 - 0223 in Actions run 49370926170 (Cemu.exe sha1 c9dda4da...), kit `cemu-smash4-0223-friend-kit-F6.zip` sent. 0224 - 0227 in Actions run 49398213354 (Cemu.exe sha1 77db9482...), kit `cemu-smash4-0227-friend-kit-F6.zip` sent.

## Cemu-Poyo's optimizations: 0228 - 0229 (2026-12-18)

The user asked for Cemu-Poyo's optimizations (`AlephZeroChill/Cemu-Poyo`, MPL 2.0 like Cemu; its author invited rollback projects to
take them). They are ported as two patches after 0227. Each is credited in `cemu/THIRD_PARTY_NOTICES.txt` and its README table row.
Only the needed code was taken, rewritten as probe hooks. Poyo gates on the v304 RPX's hash, which our modded exe doesn't match, so
both patches gate on the words they hook instead, checked in the vanilla exe, the user's modded exe and be400445. Details:
`cemu/README.md`, "0228" and "0229".

- **0228: more of a re-run pass's draw side skipped** (Poyo's "Level 1" resim skips, a subset).
  - **What it does**: a re-run pass that isn't its batch's last also skips four draw-only calls: the 2D layers' draws, two overlays
    and the UI's second pass. It does so only on the logic thread inside the main loop's draw side (0x033FA790 to 0030's kick).
  - **What's kept**: the batch's last re-run pass builds the shown frame's lists (0133 / 0134) and is never touched. Everything phase 2
    found a re-run draw side computes for the next step is still run (the collision, the joint matrices, the camera, the command
    buffer halves, the effect rings, the palettes, the arenas), and so is the modded exe's drain-HUD path (BattleUiManager::update).
    Every exclusion and its reason is listed in the README.
  - **Settings**: `CEMU_SMASH4_RB_SKIP_RENDER` (0023's switch, widened): on (the default), `scene`, `all`, `0`.
  - **The check**: `CEMU_SMASH4_RB_SKIP_CHECK=1` (a test, with the sync byte check) makes the batches take turns: no skip, every skip,
    each function alone. It counts the differing batches by turn. Run it with `cemu/phase3/R228_skip_check.bat`.
  - **Logged**: `[rb] ... 0228:` every 600 frames: calls skipped / made in a re-run pass / made in a live pass / outside a draw side,
    per function, plus the check's counts.
- **0229: the main loop's loop-top order** (Poyo's loop-top pacing and early swap).
  - **What it does**: in a match's passes the main loop kicks the render, waits for it, ends it, hands it to NU's command manager,
    then waits for the vsync itself and steps. Before, the wait and the hand-over came at the next pass's top, and the command manager
    waited for its own vsync. The swap thread's vsync wait is skipped once per frame the main loop paced, and the swap is flushed at
    once.
  - **Expected gain**: about two frames less from a pad read to its picture, with no input buffered or delayed.
  - **Its state is the host's**, not in any snapshot region: a restore must not rewind where the main loop is in real time. Saves and
    restores at the step's return always find the flag set and the render already handed over.
  - **Adapted to our rollback**:
    - re-run passes reorder too (0123 / 0124's halves keep their parity) but skip the vsync wait and the token;
    - 0133's last render is off with it (run 72's draw path, already the host / join default);
    - 0028's batch-end wait is dropped (the next live pass's vsync paces);
    - 0032 / 0035's restore waits find the render done;
    - 0065 gains a `loop-top vsync` mark.
  - **Settings**: `CEMU_SMASH4_LOOPTOP=1` (the default), `0` (the game's order, still timed).
  - **Logged**: an `[lt] 0229:` line when it is applied, off or refused (with the word that differs). An `[lt]` line every 600 live
    passes gives the step -> shown swap time by order. 0139's `[pu]` and 0143's `[display]` lines end with the order and that path.
  - **The hello**: `looptop=on` when applied (a mix refused).
  - **Test**: `cemu/phase3/R229_looptop_ab.bat`: 1 on, 2 off (the A/B for read -> swap), 3 on with sync rollbacks and the byte check.
- **Verified here**:
  - the chain 0101 - 0229 applies (125 patches);
  - every changed file compiles (`-fsyntax-only`);
  - the store test's TestRerunSkip0228 (24 checks) and TestLoopTop0229 (27) pass, and the whole store test passes;
  - `check_gameplay_sites.py` shows 0 of 3621 sites differing in the three exes;
  - no import relocation at a hooked word.
- **Not verified (nothing could be run here)**:
  - whether the four skips change state (R228 decides);
  - the read -> swap gain and the frame rate with the render serialized before the step;
  - the swap thread being the main core's;
  - the drain rule on a slow PC;
  - the sync default's `CM_KEEP` path under the reorder (R229's run 3);
  - the loop's tail call 0x033FA828 now running after the hand-over;
  - catch-up passes (a step count above 1).
- **0230** (abort a restore's abandoned GPU draws instead of waiting) isn't made. Under 0229 a restore meets the live render already
  done, so 0032 / 0035's waits should mostly return at once. Measure R229's restore times before deciding.
- **Not done, as the user asked**: running core 0 and core 1 in parallel (deferred, `docs/rollback-netplay.md`).

## The friends beta (the target, 2026-12-09)

The user's goal: a build friends can play, then less input delay. A friends beta is: two players who can follow a short guide,
the host forwarding one UDP port, 1v1 with items and Final Smashes off, a short list of tested stages and fighters, a launcher that
asks host / join and an address (no .bat settings to edit), a clear message on a desync or a lost connection. Not in it: a relay or
hole punching, every stage and fighter, items, the modpack's own fighters until their caves pass a sync test.

Milestones, in order (each a run the user plays, each gated on the one before):
1. **No crashes** (runs 86+): run 83's and 85's guest crashes (a rendering-area object's word overwritten after rollbacks) found and
   fixed at their source; then several full matches in a row on the simulated 200 ms link with no crash and no desync.
2. **Less delay** (same link, A / B against the run before; nothing else changed in the run):
   - the structural +1: a press read in frame P is used at P + D + 1 (0139's probe; GekkoNet fixes a frame's inputs at the boundary
     before the game's own poll). Taking the local input at the game's poll instead removes one frame at no rollback cost.
   - the display path: a frame reaches the swap about one frame after its read (0139's path line), then Cemu's presenter. Orca's
     fixes (draw right after the logic, present at once, the swap interval) to be measured on this build.
   - the rollback margin (`CEMU_SMASH4_NET_ROLLBACK_MARGIN`, 1.75): raised only once the picture after a rollback is clean (the
     faces), since each frame taken off the delay becomes a rollback frame on a deep link.
   - deep rollbacks shown from an older picture and caught up (the user's idea, run 86's write-up time): a setting with a depth
     threshold, A / B against the snap, if the above leaves deep rollbacks the main visual cost.
   - **The default delay policy (the user, 2026-12-09): 2 frames press-to-use (0143's D) by default, worse links taken by deeper
     rollbacks rather than more delay** (Slippi's / Orca's fixed 2). The delay raised only past what the window holds (one-way trip
     minus 2 over the window, then the window or the delay goes up). What it needs from us: deep rollbacks (3 - 5 frames) smooth and
     cheap, i.e. the batch cost (run 82: a 1-frame batch 6 - 9 ms, about 2 ms per re-run frame, two Cemus on one PC) and the picture
     after a deep rollback (the faces, the old-picture catch-up above); the window (6) checked against a 200 ms link at delay 2 (one-way
     about 6 frames: rollbacks 4 + the jitter). First test after run 87: the delay fixed at 2 on near (~50 ms), mid (~100 ms) and far
     (~200 ms) simulated links, against `auto`.
3. **Two PCs on a LAN**, then **over the internet** with the host's port forwarded (stage 3 below). The forward made for the
   player: UPnP IGD (miniupnpc) and NAT-PMP / PCP (libnatpmp), both BSD-licensed, ask the host's router to map the UDP port and
   report the public address (Dolphin's netplay does the same); a clear message when the router refuses or the host is behind
   carrier-grade NAT. The fallback in the guide: a virtual LAN (Tailscale, ZeroTier, Radmin VPN), nothing to forward. Later: a
   small traversal server for hole punching and join codes, and a relay for the NATs that defeat it.
4. **The launcher and the rules**: host / join and the address in Cemu's menu (or a launcher that writes the settings), the delay
   shown, a stats overlay (ping, rollback frames), the desync / disconnect message, items and Final Smashes forced off, the stage
   list; a one-page guide.
5. **Coverage for the list**: each listed stage and fighter through the sync test (the phase 2 harness, CPU vs CPU, unattended)
   and one played match.

After the beta (the user's wish, 2026-12-09): spectators (GekkoNet's spectator sessions), then up to 4 players (2v2, free-for-all).
GekkoNet takes more than two players; the snapshot / re-run core is player-count agnostic. What changes: rollbacks from any of three
remote inputs (more of them), the delay and depth set by the worst of six links, every pair connected (the relay first, so no
player forwards a port), the re-run cost of four fighters (to measure against the 16.7 ms frame), and our two-player assumptions
(the pad mapping, the hello, the recording, the desync check, the barrier). Tested on two or more PCs.

## Stage 3: two PCs

- LAN first (no NAT): the same bats with the peer's address; then the internet with the host's UDP port forwarded. Hole punching
  and a relay come later (they need a small server).
- Input delay from the measured ping; rollbacks capped at 4 frames: with 2 frames of delay that covers about 100 ms one way.
- The local input read at the boundary from Cemu's controller state (one frame less latency than stage 1's).
- The user tests: matches with a second player, reporting desync messages, effects, sound, stutter; every session keeps its logs and
  replay. Pass: full matches with no desync on a LAN and over the internet.

## Stage 4: usability

A connect dialog in Cemu's menu (host / join, address, port, delay), a stats overlay (ping, frames ahead, rollback frames), the
desync message with "save the report", replays saved and replayable, settings remembered. Pause and the GamePad's own screen are
off in a session.

## The licence

- Cemu is MPL-2.0; our patches are under it.
- GekkoNet is BSD-2-Clause, asio BSL-1.0, zpp_bits MIT: all compatible with MPL-2.0 and with GPL; their notices go into the artifact.
- 0228 / 0229 port code from Cemu-Poyo (MPL-2.0, as Cemu): credited in THIRD_PARTY_NOTICES.txt and the patch table, the ported parts
  marked in the source.
- 0162's iroh library (tools/iroh_spike, MIT OR Apache-2.0) and the Rust crates in it (MIT, Apache-2.0, ISC, BSD and similar
  permissive licences): their notices go into the artifact as `THIRD_PARTY_NOTICES_IROH.txt`, written at each build.
- Brawlback (GPL-2.0-or-later) is a reference, not a source, in stages 1 - 3: we write our own pacing and desync handling on
  GekkoNet's API. If we later port Brawlback code (its pacing after rollback bursts, its two-level desync check), MPL-2.0 section 3.3
  lets the combination ship, and the build is then distributed under GPL-2.0-or-later as a whole, with its source, the ported files
  keeping their copyright lines and naming their origin (`docs/rollback-netplay.md`, "Brawlback lessons"). That decision is made when
  the first ported line goes in, not before.

## Risks

- **Two Cemus on one PC** may not hold 60 fps together; the logs' `LP` lines tell. If not, N4 waits for two PCs.
- **Stalls at the frame boundary** block the guest's main thread: the render threads and the sound must not be starved (phase 2's
  parking already holds them during a batch; a stall is the same situation without a batch).
- **Corrections deeper than 4** (a lag spike): GekkoNet stalls instead of predicting past the window; a long spike is a freeze, not
  a desync.
- **Coverage**: every phase 2 result is from one stage and two fighters. Stage 3 sessions on other stages and fighters (and Final
  Smashes, items) are where phase 5's hardening starts.

### R228 results (the user's run, 2026-12-18): 0228's skips fire, game state unchanged, the byte check too noisy to rank them

The user ran `R228_skip_check.bat` on the 0228 - 0229 build (Cemu.exe 9cc1a2d1; Ryzen 7 9700X, RTX 3080, 4K preset) and sent
`R228_logs.zip`. It set `CEMU_SMASH4_RB_SKIP_RENDER=all` and `CEMU_SMASH4_RB_SKIP_CHECK=1` (0229 off).
- **Session 1** (sync rollbacks 3 back every 4th frame, 7548 frames): every 600 frames, 150 of 600 frames re-run. Restores
  were 1.38 - 1.52 ms avg, re-runs 0.84 - 0.90 ms a frame, saves 0.55 - 0.61 ms.
  - **The skips fire.** In the window to frame 1200, the 2D layers' draws were skipped 306 times and made 1494 times in a
    batch's last pass (the last pass is never skipped). The overlays, the UI's second pass, preRenderUi and updateVisualList
    were skipped 99 - 102 times each (498 - 501 made), runRenderCallbacks 495 (2505 made).
  - **No call outside a draw side.**
  - **Gameplay checksums:** 0 mismatches against the reference.
- **The byte check differs in every batch, the "no skip" turn too.** Totals to frame 1200, bytes a batch:
  - no skip: 16 batches, 3232 bytes (about 200 a batch);
  - every skip: 17, 4149 (about 245);
  - each function alone: 177 - 290 a batch.
  The 12 detailed checks (frames 240 - 284) show the kinds already known as re-run noise (cemu/README "The byte check points
  elsewhere", "The effect heap fragments with rollbacks"):
  - the camera block's 45 bytes (the same `daadd75d...` pattern) and its copy in the effect library's view block (`eft+0x45b4f`);
  - the effect heap's and the `fm` heap's free-list pointers;
  - root-heap list pointers;
  - `.data` counters;
  - one batch at frame 276 with 2101 bytes.
  NU heap (`nu+`) differences appear in 3 of the 12, all skip turns (frames 244, 256, 260). Two of them are allocator
  pointers. Frame 260's are a byte 01 -> 03 at a 0x48 stride in two 0x1000 blocks (draw items' flags?). With one check per
  turn and that noise, it's not attributable to a skip.
- **Session 2** had no rollbacks (0 of 0 frames), so it says nothing about the skips. Its 1593 ms save at about frame 1800 is
  a one-off hitch (the window's average 3.4 ms).
- **Verdict:** keep 0228's default (the four skips). The game state is the same (checksums). The byte check can't separate the
  skips from the known re-run noise. A clean per-function ranking would need that noise masked (the camera block, the heaps'
  free lists), and is left until it matters. The time saved isn't measured: the check's turns dilute it. R229's runs measure
  the timing.

### R229 run 1 results (the user's run, 2026-12-18): 0229 on, about 18 ms from a step to its frame on screen

The user ran `R229_looptop_ab.bat`'s run 1 (0229 on, no rollback) on the 0228 - 0229 build (Cemu.exe 9cc1a2d1; Ryzen 7 9700X,
RTX 3080, 4K preset, Cemu's VSync "match emulated display", FIFO, 2 swapchain images) and sent `R229_ON_logs.zip`. The user:
"Controls were very snappy. No screen tearing or side effects".
- **The reorder ran on every match pass.** Its first `[lt]` window (to frame 220) had 216 loop-top passes and 384 passes
  outside a match. Every later window to frame 8020 had 600 of 600 passes in loop-top order, with 0 re-run passes and 0 drains
  (the swap thread was never a frame behind). The game's order ran only outside a match, as it should.
- **Step -> shown swap**, the time from a live step's start to the swap that shows its frame:

  | Passes | Average | Max | Hand-over -> swap |
  |---|---|---|---|
  | in a match, loop-top | 17.29 - 18.07 ms | 20.2 - 21.4 ms (50.6 in the first window) | 15.2 - 15.7 ms |
  | outside a match, the game's order | 48.3 - 50.2 ms | 48.7 - 302 ms (menu loads) | 16.3 - 16.4 ms |

  So in a match a frame reaches the screen about one frame after its step starts. The game's order took about three frames in
  the menus. The in-match figure with 0229 off comes from run 2 (the A/B); until then the menus are only a stand-in for it.
- **The main loop's vsync wait**: 14.2 - 14.6 ms avg, 17-18 ms max. It's where the time a step and its render don't use goes.
- **Frame pacing in the match**: 16.67 ms avg every 60 frames, 18.8 - 21.6 ms max. The 100 - 260 ms frames are all at loads
  (match start and end, menus).
- **Gameplay checksums**: 0 mismatches against the reference in every window.
- The 24 `GX2RSetAttributeBuffer` lines at the match's start are the known stage burst (caller 0x036F3DAC, frame 0, before
  any rollback; `docs/rollback-netplay.md`).
- **Run 2 (0229 off, `R229_OFF_logs.zip`)**, the user: "Slightly less snappy. No screen tearing or side effects". Every window
  from the match's start to frame 7887 ran the game's order: **48.98 - 49.07 ms** step -> shown swap (max 49.5 - 52.7 ms;
  hand-over -> swap 16.3 ms), the same as the menus. (With 0229 off the gate isn't consulted, so the line counts every pass as
  "in a match".) Frame pacing the same as run 1 (16.67 ms avg), 0 checksum mismatches in 13 windows, the same 24-line
  `GX2RSetAttributeBuffer` burst.
- **The A/B**: 0229 takes a match's step -> swap from about 49.0 ms to about 17.7 ms, **31 ms (about 1.9 frames) less**, with
  the same frame pacing. Keep 0229 on by default.
- **Run 3 (0229 on, sync rollbacks every 4 frames back 2, the byte check; `R229_RB_logs.zip`)**, the user: "Extremely snappy
  like test 1. Some picture stuttering", and "Sudden death also stopped drawing effects".
  - **Step -> shown swap** in the match: 4.1 - 4.5 ms avg (hand-over -> swap 0.5 ms), one window 12.9 ms. With rollbacks on, the
    frame is presented at the hand-over (0040's one present per scene render), not at the swap thread's vsync, so this isn't the
    same measurement as runs 1 / 2's 17.7 / 49.0 ms.
  - **Restores**: 1.083 ms avg (2.34 max) over 1796 rollbacks re-running 3592 frames, re-runs 0.734 ms a frame; 0060's breakdown
    has the GPU drained 0.000 ms and the render wait ended at the render's start event every time (0035). R228 (0229 off, back 3)
    had 1.43 ms. **0230 as planned (abort a restore's abandoned GPU draws) isn't needed**: under 0229 a restore never waits on
    the GPU. The number 0230 goes to the Sudden Death fix below.
  - **The stutter**: about 100 of every 600 presents are late (over 20 ms after the one before), and 97 - 99 % of them are within
    2 presents of a restore (0063). Batches are all under 8 ms (R228: up to 20 ms). Presents over 25 ms: 3 - 18 a window (R228:
    27 - 61). So 0229 roughly halves the long ones, but a rollback still delays the frame after it. This is the stress test (a
    rollback every 4th frame); real netplay rolls back only on a late, mispredicted input.
  - **The display**: the host's vblanks are 6.23 ms apart (a 160 Hz monitor), and Cemu's "match emulated display" makes the
    emulated 60 Hz vsync from them, 2 or 3 vblanks a frame (12.5 / 18.75 ms: 0186's emulated vsyncs, 12-14 x117 and 17.67-19
    x231 at the session's end). 60 doesn't divide 160, so frames judder on that display however the game paces them; a restore's
    extra milliseconds push a frame into the longer slot. A 120 Hz or 60 Hz refresh (or VRR) would take this part out.
  - **Gameplay checksums**: 0 mismatches. The byte check differed in all 1796 rollbacks, as in R228 (the known re-run noise).
  - **Sudden Death lost its effects** (session 2 there, and in R228's run too): at the new session's start 0182's net took 9
    instances of vtable 0x1020b100 out of NU's scenes, put in during the timed match and never taken out. Its type info
    (0x1020b0b0) names the class **NU::CustomDraw**: the battle's custom draws, how the effects are drawn. The net assumes the
    battle was torn down between sessions; Sudden Death carries the same battle on. Fixed in 0230.
  - Session 2 (Sudden Death) had no rollbacks: the game-set byte was set at its frame 0 (in a bat run 0158's netplay session
    isn't made), so the probe ended its rollback session there.
- **Run 3 again at 120 Hz** (the user set the display to 120 Hz; the same bat, `R229_RB_logs.zip` of 2026-12-18 evening): "The
  visual stutters seemed far less bad. They were still present but almost not".
  - **The emulated vsync is even**: 598 of 600 a window within 16.17 - 17.17 ms (160 Hz: 12.5 / 18.75 ms alternating); the
    display's vblanks 8.33 ms.
  - **Two phases, by window** (0063's late presents, 0229's step -> swap):

    | Windows (of 13) | Step -> swap | Hand-over -> swap | Late presents (over 20 ms) a window |
    |---|---|---|---|
    | 2 - 3 (to frame 1800), 11 | 4.3 - 5.0 ms, 12.6 | 0.5 - 1.1 ms, 8.5 | 62 - 149, all within 2 presents of a restore |
    | 4 - 5 | 12.3 - 15.3 ms | 8.1 - 10.9 ms | 19 - 44 |
    | 6 - 10, 12 - 13 | 17.5 - 17.9 ms | 12.9 - 13.6 ms | 0 (4 in the last) |

    When the present happens at the hand-over (no frame queued in the swapchain), a restore's 7 - 9 ms batch pushes the frame
    past its display refresh: the stutter. When a frame is already queued (the hand-over waits about 13 ms for a free image,
    the state runs 1 and 2 were in all match long), the batch is absorbed and no present is late, at the cost of the queued
    frame. The phase drifts on its own (Cemu's "match emulated display", FIFO, 2 images, no queue limit).
  - **Next**: an A/B of the present mode with rollbacks (`R230_present_ab.bat`: `CEMU_SMASH4_VSYNC=mailbox`, `fifo` with
    Cemu's queue limit 1, and Cemu's own setting), to choose a present path that keeps the low delay without the stutter.

### R229 run 3: Sudden Death lost its effects (0230)

The user ran `R229_looptop_ab.bat`'s run 3 (0229 on, sync rollbacks every 4 frames back 2, the byte check) and sent
`R229_RB_logs.zip`: "Extremely snappy like test 1. Some picture stuttering", and "Sudden death also stopped drawing effects".
- **The cause**: the timed match tied, and Sudden Death began a new det session (session 2) in the same battle. 0182's net at the
  next session's start took out the 9 instances session 1 had put in NU's scenes and nothing took out (put in at frames 4 - 7547),
  all of vtable 0x1020B100, **NU::CustomDraw** (the battle's custom-draw hooks, through which the effect library draws). The net
  assumes the battle was torn down between two sessions; Sudden Death carries the same battle on. R228's (10) and M4_2F's (10)
  Sudden Death had the same lines. In netplay 0158 starts a new session there too.
- **The signal**: Sudden Death's session is armed by a battle seed from the battle sequence's state 2 enter (0x02FB82E4, the seed
  hook's caller 0x02FB82E8), the running sequence re-seeding itself through its own state slot; a battle's start seeds from its set-up
  (caller 0x02FF6A10). In every log here 0x02FB82E8 came only before a tie's Sudden Death. 0158's Sudden Death session (state 3's enter,
  netplay) counts too.
- **0230** (`CEMU_SMASH4_RB_SD_NET`, on by default; `off` is 0229's behaviour): a session that starts in the same battle skips 0182's
  net and carries 0182's records on, so the results screen's build after Sudden Death (or the next battle's start) nets only the real
  left-overs; a new battle's start as before. Logged `[rb] 0230: Sudden Death (the battle carries on: ...): 0182's net at the
  session's start skipped, N records carried into session M ...`. No new hook (10 words checked in the three exes), host-side, no
  wire or hello change. Details: `cemu/README.md`, "0230".
- **Numbering**: "0230" above (aborting a restore's abandoned GPU draws) was a plan, not a patch; if it is made it takes a later
  number.
- **To run**: a timed match to a tie with rollbacks (R229's run 3 again): Sudden Death's effects drawn, the `[rb] 0230:` line at its
  start and no 0182 take-outs there, then the results' net after it.

### The stutter at a match's start and end (0231)

The user, after R229 at 120 Hz: "Can you fix the long stutter at the start and end of each match?". From R228's and R229's logs:
- **The end with rollbacks, 1.6 - 1.9 s** (R228 1599 ms, R229 run 3 1880, at 120 Hz 1890), at the results' load: 0142's eviction past
  its 16 MiB cap scanned the whole held map for the oldest block once per block freed early (O(n^2), R228: 8638 blocks in one save,
  1593 ms). **0231**: one sort a save, the same blocks in the same order (`CEMU_SMASH4_RB_QUARANTINE_EVICT=sort`, `scan` is 0142's).
- **The rollback set-up at frame 1, 137 - 192 ms** (the mirror's 778 MiB made and filled 71 - 123 ms, the region set's OS-object scan
  the rest). **0231**: the scan's search and the fill on the set-up's threads (`CEMU_SMASH4_RB_SETUP_THREADS`), the mirror kept across
  sessions (`CEMU_SMASH4_RB_MIRROR_KEEP`) and made during the battle's load (`CEMU_SMASH4_RB_MIRROR_EARLY`); the set-up's parts logged.
- **A netplay match's end**: Session::End's 300 ms linger blocked the logic thread. **0231**: the linger on the main loop's passes,
  one GekkoNet poll a pass, at least 19 (`CEMU_SMASH4_NET_LINGER=frames`, `block` is 0127's).
- **Not ours**: the battle's own start (~170 ms with or without rollbacks) and the results' load without rollbacks (204 / 253 ms);
  **ours, kept**: the attribution at frames 119 - 122 (28 - 77 ms, it adds the snapshot's exclusions). The new diagnostic logs every
  main-loop pass of 25 ms or more in normal play (`[slow] 0231:`: the guest threads' times, idle, the swap and presents, the probe's
  work, file commands, Cemu's shader and pipeline compiles; `CEMU_SMASH4_SLOW_PASS_MS`, `CEMU_SMASH4_SLOW_PASS_MAX`), so the next run
  names them.
- Game state, the snapshot, the wire and the hello unchanged. Details: `cemu/README.md`, "0231".
- **To run**: `R231_hitch_check.bat` (1: a normal match, 2: the same with R229 run 3's rollback test), at 120 Hz as before: the
  stutter at the start and the end as felt, and the `[slow] 0231:` / `[rb] 0231:` lines.

### The refresh rate: the game paced at an even 60 a second (0233)

The user: "Can you fix the refresh rate issue?" (R229 run 3 at 160 Hz: "Some picture stuttering"; at 120 Hz "far less bad").
- **The cause**: outside netplay the emulated vsync was Cemu's: its 60.12 Hz timer (VSync off / double / triple buffering), or with
  "match emulated display" a ladder over the display's vblanks: at 160 Hz every 2 or 3 vblanks, 12.5 / 18.75 ms, never 16.7 (at 120 Hz a
  single-vblank 8.3 ms frame every ~250), with fifo queueing frames without a limit. Under 0229 a short slot is a short frame: a
  restore's batch pushes the next frame a slot late.
- **0233** (`CEMU_SMASH4_PACE`: `auto` the default, `timer`, `display` = 0232's): 0186's clock paces every run of Smash 4. Cemu's vblank
  thread measures the display at the start (and when it moves 1 % or to another monitor); 60 / 120 / 180 / 240 Hz (within 0.25 %)
  lock the clock to every Nth vblank, anything else (160 here, VRR, no vblanks) gets a steady 60.000 Hz timer with absolute deadlines
  (no drift, a stall skipped rather than burst). The present mode mailbox, else fifo with one frame in flight (Cemu's VSync off keeps
  immediate; netplay keeps 0212's). At 160 Hz the screen still shows 60 frames over 160 refreshes (3, 3, 2), but each frame gets its
  full 16.7 ms and the newest frame is shown.
- Host-side only: nothing in the snapshot, no game word hooked, no wire or hello change (each PC's pace is its own; 0212 absorbs a
  0.1 % difference). `[pace] 0233:` lines, every 600 emulated vsyncs in normal play too. Details: `cemu/README.md`, "0233".
- **To run**: `R233_pacing_check.bat` at the usual 160 Hz: 1 the new pacing, no rollbacks; 2 the new pacing with R229 run 3's
  rollbacks; 3 Cemu's own pacing (`display`) with the same rollbacks.

### The input delay compared on the user's link (R234, no patch)

The user: "2 frames of delay and below has given us the best results historically"; with 0228 / 0229 making rollbacks cheaper, is
capping Auto at 2 still the right call? The delay stays as low as possible (never raised for smoothness alone), so it is measured.
- **To run**: `R234_delay_compare.bat` on both PCs, played as normal (With Friends, the preset, iroh): 1 = Auto, 2 = a fixed 2, 3 = a
  fixed 1, one match each in one Cemu session (the lobby's Delay box, both PCs), or one Cemu start per run. Read with
  `python3 -I tools/rollback/delay_compare.py -a HOST_ZIP... -b GUEST_ZIP...`. Ships with the next larger build. Details:
  `cemu/README.md`, "R234".
