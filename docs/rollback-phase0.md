# Rollback phase 0: the checklist

Phase 0 of the rollback plan (`docs/rollback-netplay.md`) measures Cemu on your PC before the rollback
work starts. The host is decided: **a patched Cemu** (approach A, Brawl Online's design). Smash4PC
(approach B) is ruled out for now: its builds only run the unmodified executable, so it can't host the
modpack's executable changes (`docs/rollback-netplay.md`, "Phase 0 decision"). There's nothing to do
with Smash4PC.

Do the parts in order. Part A uses the Cemu build you already have (patch 0001); part B needs the new
build (patches 0001 + 0002). Part B doesn't repeat anything part A covers.

Before you start, write down your PC: CPU model, RAM, GPU, Windows version.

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

About 15 minutes.

- **A1, a normal match.** Start Cemu normally. Smash mode, 2 minutes, you against one CPU. Play as one
  of the modpack's added fighters (Hero or Steve, for example) on the Minecraft World stage (the
  modpack's NewStage01 slot). Play the match out, go back to the main menu, close Cemu. Rename the two
  logs `A1_...`.
- **A2, the fixed-seed match.** Start Cemu from the command prompt with the two `set` lines above.
  Set up a match with no human player: Smash mode, 1 minute, items off, Battlefield, CPU level 9
  Mario against CPU level 9 Link, the default costumes. Don't touch the controller once it starts.
  Let it end, go back to the main menu, close Cemu. Rename the logs `A2_...`.
- **A3, the same match again.** Exactly as A2: same command prompt lines, same menu path, same
  settings. Rename the logs `A3_...`.

What these give (0001's lines): battle and clock seeds, the threads at each battle start, the game's
time reads, heap creations, frame times every 60 input reads, and which MEM2 blocks a battle writes
(every 10 s). A2 and A3 are the first determinism check. With both seeds fixed, the `rng0` / `rng1`
values should match line for line between the two runs. Where they part, something other than the
seeds leaks into the battle.

## Part B: with the new build (patches 0001 + 0002)

**Get the build.**

1. On the repository's GitHub page, open the **Actions** tab, then **Cemu (Smash 4 patches)** in the
   list on the left.
2. The push that added patch 0002 started a build by itself. Open the newest run on branch
   `claude/msc-c-moveset-code-rbda9p`.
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

**The sessions.** About 10 minutes. Same settings as part A. Don't repeat A2 / A3: part A covered
them.

- **B1, the same match as A1.** Start the new `Cemu.exe` normally (no `set` lines). Same fighter, the
  Minecraft World stage, 2 minutes against one CPU. Play the match out, back to the main menu, close
  Cemu. Rename the logs `B1_...`.
  - A short hitch every 10 seconds is the probe measuring memory. That's expected.
  - The snapshot timing needs up to 1 GB of free RAM. If Cemu runs out of memory or crashes, run B1
    again with `set CEMU_SMASH4_SNAP=0` and say so.
- **B2, Training.** Start Cemu, Training mode, the same fighter on the same stage, about 1 minute:
  move, attack, use a special or two. Back to the main menu, close Cemu. Rename the logs `B2_...`.

Quick check: `B1_smash4_probe.log` should have a `probe 2 installed` line that says
`single-core recompiler` and has every hook `on`, then many `[step N]` lines. If it has none, say so.

What these give (0002's new lines, see `cemu/README.md` "Probe 2"):
- the host CPU time all of Cemu's guest threads take per battle frame (the main number: it sets how
  many frames of rollback fit);
- the same time for each thread;
- whether a main-loop pass ever runs two logic steps;
- which thread reads the pads;
- what Cemu's GPU thread writes into the game's memory during a battle;
- how long saving and restoring the battle's memory takes on your PC.

## What to send back

| from | files and notes |
|---|---|
| your PC | CPU model, RAM, GPU, Windows version; Cemu's CPU mode; the graphic packs that were on |
| A | `A1_smash4_probe.log`, `A1_log.txt`, `A2_...`, `A3_...` (6 files); the fighter and stage you used |
| B | `B1_smash4_probe.log`, `B1_log.txt`, `B2_...` (4 files); whether you needed `CEMU_SMASH4_SNAP=0` |

You can send part A's files as soon as you have them; part B can follow when the new build is ready.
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
