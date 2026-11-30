# Rollback phase 0: the checklist

Phase 0 of the rollback plan (`docs/rollback-netplay.md`) measures Cemu on your PC before the rollback
work starts. The host is decided: **a patched Cemu** (approach A, Brawl Online's design). Smash4PC
(approach B) is ruled out for now: its builds only run the unmodified executable, so it can't host the
modpack's executable changes (`docs/rollback-netplay.md`, "Phase 0 decision"). There's nothing to do
with Smash4PC.

Part A uses the Cemu build you already have (patch 0001); part B needs the new build (patches
0001 + 0002). Part B doesn't repeat anything part A covers. What's left of A and all of B can be done
in either order. Your PC's details are already known from run 1's `log.txt`.

## Settings (both parts)

- **CPU mode: Single-core recompiler.** In Cemu's game list, right-click Smash 4 > Edit game profile >
  CPU > Mode. Cemu's own profile for the USA / EUR game already sets it.
- Graphics API: Vulkan, as you normally play.
- Keep your usual graphic packs, but write down which ones are on. Turn off any pack that changes the
  game's speed or frame rate. The game has to run at its normal 60.
- Close other heavy programs. On a laptop, plug it in.
- Don't change any setting between sessions A2 and A3.

**The logs.** The probe writes `smash4_probe.log` next to Cemu's `log.txt`: in `%APPDATA%\Cemu`
(paste that into Explorer's address bar), or in the `portable` folder next to `Cemu.exe` if you have
one. Both files are **overwritten** each time Cemu starts the game. So after each session, close Cemu
and rename both with the session's name: `A1_smash4_probe.log`, `A1_log.txt`, and so on.

**Starting Cemu with settings** (A2, A3, and B if you want an option). Open a command prompt (Start,
type `cmd`), then:

```
cd /d C:\path\to\the\cemu\folder
set CEMU_SMASH4_SEED=0x12345678
set CEMU_SMASH4_CLOCKSEED=0x9ABCDEF0
Cemu.exe
```

The `set` lines only apply to a Cemu started from that window.

## Part A: with the build you already have (patch 0001)

- **A1: done** (run 1, 2026-11-30: DK vs Mario, 1 stock, on Battlefield and then the Minecraft World;
  results below).
- **Still to do: A2 and A3**, the fixed-seed pair. About 10 minutes.
- **No 0001 build any more?** Use the new build (0001 + 0002) with probe 2 switched off: add
  `set CEMU_SMASH4_PROBE2_OFF=1` to the `set` lines for A2 and A3. Its install then returns before any
  of 0002's hooks are made, so the run behaves like the 0001 build (0001's logging and seed overrides
  stay on). The log then has a `probe 2 off` line.
- **A2, the fixed-seed match.** Start Cemu from the command prompt with the two `set` lines above.
  Set up a match with no human player: Smash mode, 1 minute, items off, Battlefield, CPU level 9
  Mario against CPU level 9 Link, the default costumes. Don't touch the controller once it starts.
  Let it end, go back to the main menu, close Cemu. Rename the logs `A2_...`.
- **A3, the same match again.** Exactly as A2: same command prompt lines, same menu path, same
  settings. Rename the logs `A3_...`.

What A2 / A3 give: the first determinism check. With both seeds fixed, the `rng0` / `rng1` values
should match line for line between the two runs. That includes RNG instance 1, which run 1 showed the
battle uses too; `CEMU_SMASH4_CLOCKSEED` fixes its seed at the battle start. Where the runs part,
something other than the seeds leaks into the battle.

## Part B: with the new build (patches 0001 + 0002)

**Get the build.**

1. On the repository's GitHub page, open the **Actions** tab, then **Cemu (Smash 4 patches)** in the
   list on the left.
2. Each push that changes a patch starts a build by itself. Open the **newest** run on branch
   `claude/msc-c-moveset-code-rbda9p` (an earlier 0002 build, from before run 1's additions, is out
   of date).
   - If there's no run, or it failed: click **Run workflow** (top right of the run list), keep the
     branch `claude/msc-c-moveset-code-rbda9p`, and click the green **Run workflow** button.
   - A build takes 1-2 hours when it has to build Cemu's libraries. It's faster when the cache from
     your first build is still there.
3. When the run shows a green tick, open it. Under **Artifacts**, download `cemu-smash4-windows-x64`
   (you must be signed in to GitHub).
4. Unzip it into a **new** folder; keep your 0001 build. Check that `patches-applied.txt` lists
   both `0001-smash4-rollback-probe.patch` and `0002-smash4-rollback-probe2.patch`. The new
   `Cemu.exe` uses your normal Cemu settings, games and keys.

Or build it yourself in Visual Studio: `cemu/README.md`, "Build on Windows yourself", with both
`git apply` lines.

**The sessions.** About 10 minutes. Same settings as part A. Part B only measures what's new; A2 /
A3 stay with the old build.

- **B1, a timed match on Battlefield.** Start the new `Cemu.exe` normally (no `set` lines). (Not the
  Minecraft World: it picks a random layout each time, so a run couldn't be repeated or compared.)
  Smash mode, **2 minutes, timed** (not stock: the probe needs at least a minute of battle), you as DK
  against a CPU Mario, as in run 1. Play the match out, back to the main menu, close Cemu. Rename the
  logs `B1_...`.
  - Expect a short hitch every 10 seconds (the probe measuring memory) and a longer one, up to about
    2 seconds, every 30 seconds (it finds which thread writes which memory). That's expected.
  - The snapshot timing needs up to 1 GB of free RAM and the write check up to 64 MB. If Cemu runs out
    of memory or crashes, run B1 again with `set CEMU_SMASH4_SNAP=0` and `set CEMU_SMASH4_ATTRIB=0`,
    and say so.
- **B2, Training.** Start Cemu, Training mode, the same fighter on the same stage, about 1 minute:
  move, attack, use a special or two. Back to the main menu, close Cemu. Rename the logs `B2_...`.

Quick check: `B1_smash4_probe.log` should have:
- a `probe 2 installed` line that says `single-core recompiler` and has every hook `on`;
- a `probe 2 census` line with `3 of 3` function hooks;
- many `[step N]` lines.

If any of these is missing, say so.

What these give (0002's new lines, see `cemu/README.md` "Probe 2"):
- the host CPU time all of Cemu's guest threads take per battle frame (the main number: it sets how
  many frames of rollback fit);
- the same time for each thread;
- whether a main-loop pass ever runs two logic steps;
- which thread reads the pads;
- what Cemu's GPU thread writes into the game's memory during a battle;
- how long saving and restoring the battle's memory takes on your PC;
- added after run 1:
  - which code steps RNG instance 1 during a battle, and who calls the two time helpers;
  - which thread writes which memory;
  - the heaps run 1 couldn't see (frame / unit / user heaps, large blocks).

## What to send back

| from | files and notes |
|---|---|
| your PC | only if something changed since run 1 (settings, graphic packs, hardware) |
| A | `A2_smash4_probe.log`, `A2_log.txt`, `A3_...` (4 files); A1 is in (run 1) |
| B | `B1_smash4_probe.log`, `B1_log.txt`, `B2_...` (4 files); whether you needed `CEMU_SMASH4_SNAP=0` / `CEMU_SMASH4_ATTRIB=0` |

You can send A2 / A3 as soon as you have them; part B can follow when the new build is ready.
If something fails part-way, send what you have and say where it stopped. A failure is a result too.

## What the results decide

The full rule is in `docs/rollback-netplay.md`, "Phase 0: what the results decide". In short:
- The main number is B1's CPU time per battle frame (the `guest threads` average in the `[step N]`
  lines). Under about 5 ms, rollback in Cemu has room for 2 or more frames, and phase 1 starts.
- 5-8 ms: it works with fewer rollback frames (more input delay online), and we look for savings
  first.
- Over about 8 ms (one frame of rollback or less), or if the game can't hold 60 in single-core mode,
  we stop and rethink with you before building anything.
- The other lines (threads, input reads, GPU writes, memory) shape phases 1-3. A2 vs A3 is the first
  look at determinism.

## Results: run 1 (0001), 2026-11-30

The user's PC: Ryzen 7 9700X, RTX 3080, Windows 11; Smash 4 USA, update v304; single-core recompiler; graphic packs
"Mods/Edit" and "Graphics" at 4K. Two matches, DK vs Mario, 1 stock:
- Battlefield, battle seed `0x3238434a`, about 80 s;
- the Minecraft World, battle seed `0xacd014ad`, about 48 s.

Both were seeded from `0x02FF6A10` (the call at `0x02FF6A0C`, one of the four match set-ups). The full analysis
is in `docs/rollback-netplay.md`, "Phase 0 results: run 1".

- **Frame time:** 16.6-16.7 ms on average in battle, with spikes from loading and from the probe's own 1 GiB hash
  every 10 s. This is the 60 fps cap, so it says nothing about headroom. Probe 2's per-thread CPU time is the
  measure.
- **RNG instance 1 is used by the battle.** It's re-seeded from the clock at each battle start (`clock seed taken`,
  caller `0x033741B0`, in the battle-seed function). It then changed in 75 of 79 one-second samples in the first
  battle and 42 of 48 in the second, against 19 of 83 in menus. Netplay must force its seed as well as the battle
  seed, as `CEMU_SMASH4_CLOCKSEED` does. The code has 93 inline steps of instance 1 and 13 calls to its helper
  `0x024F6BE8`; probe 2 now finds which of them run in battle.
- **Time reads:** the same every frame in menus and battles.
  - About 45 `OSGetTime` calls per frame through `0x033FB734`, a helper that turns ticks into a time value.
  - 4 per frame through the NU library's timer (`0x04AE185C`).
  - `OSGetSystemTime` from the sound code (`0x03699xxx`, nus::DeviceUpdateThread) and `0x036F4F8C` / `FD4`.
  - Whether battle logic depends on any of them is open: probe 2 lists their callers.
- **Memory a battle writes:**
  - 22-30 MB per 10 s sample: 27 MB in all over the Battlefield match, 31 MB over the Minecraft World, 39 MB for
    both.
  - Mostly the game's `.data` / `.bss` (0.6 MB), the root heap at `0x11039068` (9 MB, including a solid 4.3 MB at
    `0x111B0000`-`0x115F0000`), and the 60 MB battle heap at `0x47E00000` (2-3 MB).
  - Also 11-16 MB at `0x36600000`-`0x42220000`, in no heap the probe saw; sound memory around `0x4E800000` (1.1-1.4
    MB); and `0x4BA00000`-`0x4BD60000` (1.6-1.8 MB) just after the battle heap.
  - Loading writes up to 495 MB; the results screen about 100 MB.

## Results: run 2 (A2 / A3), 2026-11-30

The new build with probe 2 off, both seeds fixed, CPU 9 Mario vs CPU 9 Link on Battlefield, 1 minute. **The match
repeated.** Both runs drew exactly 25,524 numbers from the battle RNG and 2,942 from RNG instance 1 by the end of
the match, which came on the same battle frame, and every sample in between agrees. This matches what you saw. The
full analysis is in `docs/rollback-netplay.md`, "Phase 0 results: run 2".

Next: part B (B1, B2) with the new build started normally.

## Results: run 3 (B1 / B2), 2026-11-30

**The gate passes.** Re-running one battle frame costs about **2.9 ms** of CPU in a match and **3.4 ms** in
Training, well under the 5 ms line. Restoring a frame's memory costs about 0.15 ms. That leaves room for 3-4 frames of
rollback in each 16.7 ms frame, more once sound is held during re-runs. The game held 60 fps with the probe on.

Also found:
- All three controller reads happen on the game's logic thread, so netplay can feed inputs there.
- The GPU doesn't write battle state.
- The game measures button hold times with the real clock. The netplay clock has to cover that.
- After a long frame the game runs two logic steps to catch up. Netplay will force one step per frame.

Full analysis: `docs/rollback-netplay.md`, "Phase 0 results: run 3". Phase 0 is finished; next is phase 1
(determinism).

