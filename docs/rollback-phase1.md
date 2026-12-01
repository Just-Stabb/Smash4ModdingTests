# Rollback phase 1: the checklist

Phase 1 of the rollback plan (`docs/rollback-netplay.md`) makes a battle repeat exactly: the same inputs on
the same frames give the same game, frame for frame. The new Cemu build (patches 0001 + 0002 + 0003) can:
- record your inputs in a match to a tape, keyed to the battle's frames;
- play the tape back in place of the controller;
- write a checksum of the battle's memory after every frame.

The test: you record one match, then replay the tape twice. If the checksums are identical on every frame,
the battle is deterministic. About 15 minutes.

## Settings

The same as phase 0:
- **CPU mode: Single-core recompiler** (Cemu's own game profile for the USA / EUR game already sets it).
- Graphics API: Vulkan, as you normally play. Keep your usual graphic packs, but none that changes the game's
  speed or frame rate.
- Use the same controller, plugged in the same way, in all three sessions, as player 1.
- Don't change any setting between the sessions.

**The logs.** The build writes `smash4_probe.log` and `smash4_checksums.log` next to Cemu's `log.txt`, in
`%APPDATA%\Cemu` (paste that into Explorer's address bar), or in the `portable` folder next to `Cemu.exe` if
you have one. All three are **overwritten** each time Cemu starts the game. The .bat files below rename them
for you after each session: `C1_smash4_probe.log`, `C1_smash4_checksums.log`, `C1_log.txt`, and so on. The tape (`tape_C1.bin`) lands in the same folder; don't rename it.

## Get the build

1. On the repository's GitHub page, open the **Actions** tab, then **Cemu (Smash 4 patches)** in the list on
   the left.
2. Open the **newest** run on branch `claude/msc-c-moveset-code-rbda9p` with a green tick.
   - If there's no green run: click **Run workflow** (top right of the run list), keep the branch
     `claude/msc-c-moveset-code-rbda9p`, and click the green **Run workflow** button. A build takes 1-2 hours
     when it has to build Cemu's libraries.
3. Under **Artifacts**, download `cemu-smash4-windows-x64` (you must be signed in to GitHub).
4. Unzip it into a **new** folder. Check that `patches-applied.txt` lists
   `0001-smash4-rollback-probe.patch`, `0002-smash4-rollback-probe2.patch` and
   `0003-smash4-rollback-determinism.patch`.

## The match

All three sessions use the same match:
- Smash mode, **1 minute, timed**, items off, **Battlefield**.
- You as **DK**, against a **CPU Mario** (level 9), default costumes.
- Take the same menu path each time.

## The three sessions: double-click a .bat file

The build's folder has three files: `C1_record.bat`, `C2_replay.bat` and `C3_replay.bat` (if your download
doesn't have them, they're in this repository's `cemu/phase1/` folder; put them in the folder with the new
`Cemu.exe`). Each one starts Cemu with that session's test settings and waits. When you close Cemu, it renames the
session's logs to `C1_...`, `C2_...` or `C3_...` for you, then says what to run next. Leave its black window open
while you play.

1. **C1: record.** Double-click `C1_record.bat`. Set up the match and play it out normally. Then go through the
   results screen back to the main menu, wait about a minute there, and close Cemu.
2. **C2: replay.** Double-click `C2_replay.bat`. Set up the same match the same way. **Once the match starts,
   don't touch the controller.** The tape plays your C1 inputs: DK should do what you did. The tape also presses
   what you pressed on the results screen; when it runs out, the controller works again. Once you're back at the
   main menu, wait about a minute, then close Cemu.
3. **C3: replay again.** Double-click `C3_replay.bat` and do exactly as in C2.

C2 and C3 check that the earlier sessions' files are there first, and say so if one is missing.

What the .bat files set (for reference; you don't need to type anything):

| setting | C1 | C2 | C3 |
|---|---|---|---|
| `CEMU_SMASH4_SEED` / `CEMU_SMASH4_CLOCKSEED` | `0x12345678` / `0x9ABCDEF0` | same | same |
| `CEMU_SMASH4_PROBE2_OFF` / `CEMU_SMASH4_HASH_EVERY` | `1` / `0` | same | same |
| `CEMU_SMASH4_TAPE` | `record` | `replay` | `replay` |
| `CEMU_SMASH4_TAPE_FILE` | `tape_C1.bin` | same | same |
| `CEMU_SMASH4_CHECKSUM_REF` | none | `C1_smash4_checksums.log` | `C2_smash4_checksums.log` |

**Quick check** (in `C2_smash4_probe.log`):
- a `determinism (0003) on:` line that says `single-core recompiler`, with every hook `on`;
- a `[det] tape: replaying ...` line;
- a `[det] session 1 starts` line, and `[det] every 600 frames` lines during the match.

If any of these is missing, say so.

What to look for while you play: nothing new on screen. If the PC stalls, the game slows down for a moment
instead of skipping ahead; that's intended. The checksums cost a few ms per frame; if the match runs slower
than normal, say so.

## What to send back

| from | files |
|---|---|
| C1 | `C1_smash4_probe.log`, `C1_smash4_checksums.log`, `C1_log.txt` |
| C2 | `C2_smash4_probe.log`, `C2_smash4_checksums.log`, `C2_log.txt` |
| C3 | `C3_smash4_probe.log`, `C3_smash4_checksums.log`, `C3_log.txt` |
| dumps | any `smash4_dump_s1_f....bin` files in the folder (made when a replay differs from the run it's compared with) |
| notes | whether DK did what you did in C2 and C3; anything odd |

The checksum logs and the dumps are large: zip them. The tape (`tape_C1.bin`) isn't needed.

If something fails part-way, send what you have and say where it stopped. A failure is a result too.

## What the results decide

- **C2 and C3 identical on every frame:** the replays repeat exactly, so the battle is deterministic given its
  inputs. Phase 2 (saving and restoring the battle) can start.
- **C1 and C2 identical too:** a recorded match and its replay are the same game. That's what netplay needs,
  since each side's game runs on inputs fed at the reads.
- **A difference:** `tools/rollback/compare_checksums.py` gives the first frame that differs and the 64 KiB
  memory blocks there; a dump pins it to bytes. That names the next thing to control (or to leave out of the
  checksum, if it's a timer that doesn't affect play), and the test runs again.

## Results: run 1 (C1 / C2 / C3), 2026-11-30

**The match repeated.** The random numbers were identical in all three sessions on every frame of the match, and
the battle stepped on the same frames. Every pass ran one step, the tape played to its end, and checksums cost 2.8
ms a frame. With a level 9 CPU, any change in play would have shown in its random numbers within frames.

**But the memory checksums differ, from the first frame.** The likely reason is that the same things sit at
different memory addresses in each session, because the menus and loading before the match differ. That would
change every pointer without changing play. To prove it, two snapshots of the same frame are needed. C3's
snapshot replaced C2's, because they had the same file name; the .bat files now name them per session.

Also: the freeze at the end of the match ("Time!") lasted one frame longer in C3. That's after the battle, and
netplay ends with the battle, so it doesn't matter for rollback.

Full analysis: `docs/rollback-netplay.md`, "Phase 1 results: run 1".

## Run 2: C4 and C5 (memory snapshots)

Two more replays of the same tape (`tape_C1.bin`, from C1), each saving memory snapshots at frames 0 and 1800.
Double-click `C4_dump.bat`, then `C5_dump.bat`, the same way as C2. Set up the same match, and don't touch the
controller once it starts. Each snapshot is about 85 MB.

Send back: the `C4_` and `C5_` files (probe log, checksum log, `log.txt` and the two `smash4_dump_` files each),
zipped.

## Results: run 2 (C4 / C5), 2026-11-30

The match repeated again: the same random numbers on every battle frame, the same steps, and this time the same
end-of-match freeze too.

The memory snapshots explain most of the differing checksums: the same things at different addresses. A few
thousand values do really differ, though, from the first frame on. They look like things that were already running
before the battle (the stage's background, effects, the camera, the UI); they didn't change the play. Next, each
is being named from the game's code, and a checksum of just the gameplay (fighters, items, timer, random numbers) is
being added for comparing two PCs.


What the snapshots showed: everything that differs is either memory nothing uses (left over from before the match),
or things you see and hear but that don't change the fight: the particle effects, sound, menus and the HUD, and the
camera before the match starts. The fighters themselves weren't in the snapshots at all, so the new build adds a
second checksum made only of the fight: each fighter's position, speed, damage, shield, action and animation frame,
the projectiles and items, the random numbers and the stage's floors and platforms.

## Run 3: C6 to C9 (the fight's own checksum, and a stage with moving platforms)

Get the newest build the same way as before (Actions, newest green run on `claude/msc-c-moveset-code-rbda9p`).
`patches-applied.txt` must list `0004-smash4-rollback-gameplay-checksum.patch` too. The .bat files `C6_replay.bat`,
`C7_replay.bat`, `C8_record.bat` and `C9_replay.bat` come with it (or from this repository's `cemu/phase1/` folder). Same settings as before; keep
`tape_C1.bin` and the C1 to C5 files where they are.

1. **C6: replay the Battlefield tape.** Double-click `C6_replay.bat`. Set up the same match as in C1 (Battlefield, DK
   vs a level 9 CPU Mario, 1 minute, items off) and don't touch the controller once it starts. Back at the main menu,
   wait about a minute, close Cemu.
2. **C7: replay it again.** `C7_replay.bat`, exactly as C6.
3. **C8: record a new match on Kongo Jungle 64.** `C8_record.bat`. Same rules and characters, but on **Kongo Jungle
   64**, and play it yourself. Stand on the moving platforms now and then, and go into the barrel under the stage once
   if you can. Back at the main menu, wait about a minute, close Cemu.
4. **C9: replay the Kongo Jungle 64 tape.** `C9_replay.bat`: set up the same match as in C8 and don't touch the
   controller.

Each session saves three small snapshots of the fighters, items and the stage (a few MB each, at the start, at 30
seconds and at the end).

**Send back:** every `C6_` to `C9_` file (probe log, checksum log, `log.txt` and the `smash4_dump_` files), zipped.
Also say whether DK did what you did in C9, and anything odd. The tape `tape_C8.bin` isn't needed.

**What it decides:**
- C6 = C7 and C8 = C9 in the fight's checksum: the matches repeat exactly, including the moving platforms and the
  barrel, so a recorded match and its replay are the same game. That closes phase 1 on one PC (two PCs come with
  the netplay phases).
- A difference on Kongo Jungle 64 only in the stage's part: the platforms' timing depends on what happened before the
  match (loading), and has to be lined up at the start of each netplay match.
- A difference in a fighter: the first frame and the values that differ name the next thing to fix.

## Results: run 3 (C6-C9), 2026-11-30

**The gameplay is identical, frame for frame, on both stages.** That covers the fighters, projectiles, items, the
stage's collision (including Kongo Jungle 64's moving platform) and the random numbers. It holds for every battle
frame of the Battlefield replays and of the Kongo Jungle 64 recording and its replay.

The one thing that still differs is how long the freeze at the end of the match lasts ("Time!"): 21 frames in one
run, 22 in another. It comes after the result, so the match itself is decided the same way. It's the next thing
to pin down, along with adding stocks and the match timer to the checksum. After that comes phase 2: saving and
restoring the battle.

## Run 4: C10 to C12 (the end-of-match freeze, fixed)

What run 3 found: the freeze at the end of the match ("Time!", then the victory screen) waits for the new portraits in the
damage panels to load, and they load in the background at whatever speed your PC manages, so the freeze lasted a frame
more in some runs. The new build (patch 0005) holds those loads to a fixed number of frames, so the freeze is the same
length every time (about a third of a second longer than before). It also adds the match timer and each fighter's score
(KOs, falls, the results screen's numbers) to the fight's checksum.

This time you don't play: three replays of the Kongo Jungle 64 tape you recorded in run 3 (`tape_C8.bin`), about 3
minutes each.

Get the newest build the same way as before (Actions, newest green run on `claude/msc-c-moveset-code-rbda9p`).
`patches-applied.txt` must list `0005-smash4-rollback-match-end-freeze.patch` too. The .bat files `C10_replay.bat`,
`C11_replay.bat` and `C12_replay.bat` come with it (or from this repository's `cemu/phase1/` folder). Same settings as
before. `tape_C8.bin` has to be in Cemu's log folder (where it was after run 3); keep `C8_smash4_checksums.log` there too if
you still have it (C10 compares itself with it).

1. **C10.** Double-click `C10_replay.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle
   64**, you as DK vs a level 9 CPU Mario. Once it starts, don't touch the controller. Let it run through the victory screen
   and the results back to the main menu, wait about a minute there, close Cemu. (The tape's button presses on the results
   screens now come a moment earlier than when you made them, because the freeze is longer. If the game stays on a results
   screen, press A to go on: that's fine, what matters ends with the victory screen.)
2. **C11.** `C11_replay.bat`, exactly the same.
3. **C12.** `C12_replay.bat`, exactly the same.

Each session saves four small snapshots of the fighters and the stage (at the start, at 30 seconds, at the end of the match
and on the victory screen).

**Quick check** (in `C11_smash4_probe.log`): a `[det] load hold (0005): ...` line with both hooks `on`, and, near the end
of the match, `[det] load hold: panel A slot 0: polled from frame ..., really loaded at frame ..., released at frame ...`
lines (one per panel and player).

**Send back:** every `C10_` to `C12_` file (probe log, checksum log, `log.txt` and the `smash4_dump_` files), zipped. Say
whether anything looked odd at the end of the match (the freeze before the victory screen should be a little longer, and
the same every time).

**What it decides:**
- C10, C11 and C12 the same, frame for frame, through the victory screen (the fight's checksum and the freeze's frames):
  the match's end is deterministic, and phase 1 is done on one PC. Phase 2 (saving and restoring the battle) is next.
- A difference inside the freeze anyway: its first frame says which other background step varies (the stage swap is the
  candidate); then netplay ends its session at the freeze's start instead.
- The new timer values show whether the match timer was found right (it should read 1580 at 30 seconds into the session,
  3380 at 60).

## Results: run 4 (C10-C12), 2026-12-01

The user saw nothing odd.
- **The battle matched again.** The whole match was identical frame for frame in all three replays. The new match
  timer is confirmed: 0, 1580 and 3380 at 0, 30 and 60 seconds.
- **The freeze still differed.** C10's freeze lasted one frame longer than C11's and C12's. The logs show why: the
  fix's hooks were installed but never called. The game's end-of-match portrait swap must run through a different
  piece of code than the one hooked; the modpack changes the damage panels, which is the first suspect.
- **Next:** find the real path and fix it. Also, end each netplay session where the freeze begins, from the game's
  own match-end state, so the freeze can never desync a match whatever its length.


### Run 4, read closer (2026-12-01)

It isn't the modpack's damage panels after all: the game code involved is the same as in the unmodded game, and the
damage panels simply didn't wait for any portrait to load at the end of the match, so the fix was in a place the game
never reached. What does vary is the single frame on which the two fighters come back for the victory screen; everything
after it simply follows a frame later.

So the new build (patch 0006) holds that moment itself to a fixed frame, about a third of a second later than before. It
also marks the frame where the match is decided (time up, or the last stock lost): from there, netplay will stop exchanging
inputs, so nothing after it can make two players' games disagree about the match.

## Run 5: C13 to C15 (the fighters' return, fixed)

Again you don't play: three replays of the Kongo Jungle 64 tape from run 3 (`tape_C8.bin`), about 3 minutes each.

Get the newest build the same way as before (Actions, newest green run on `claude/msc-c-moveset-code-rbda9p`).
`patches-applied.txt` must list `0006-smash4-rollback-match-end-remake.patch` too. The .bat files `C13_replay.bat`,
`C14_replay.bat` and `C15_replay.bat` come with it (or from this repository's `cemu/phase1/` folder). Same settings as before.
`tape_C8.bin` has to be in Cemu's log folder (where it was for run 4). If `C12_smash4_checksums.log` is still there too, C13
compares itself with it; if not, that's fine.

1. **C13.** Double-click `C13_replay.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle
   64**, you as DK vs a level 9 CPU Mario. Once it starts, don't touch the controller. Let it run through the victory screen
   and the results back to the main menu, wait about a minute there, close Cemu. (If the game stays on a results screen,
   press A to go on: what matters ends with the victory screen.)
2. **C14.** `C14_replay.bat`, exactly the same.
3. **C15.** `C15_replay.bat`, exactly the same.

What's new on screen: the pause between "Time!" and the victory screen is about a third of a second longer than in run 4,
and should be the same length every time.

**Quick check** (in `C14_smash4_probe.log`):
- a `[det] match end and re-make hold (0006): ...` line with both hooks `on`;
- `[det] match over at session 1 frame 3820 ...`;
- `[det] re-make hold: anchor at frame 3938 ...`, then two `[det] re-make hold: player .. re-made at frame 3968 ...` lines,
  without `LATE`;
- `[det] victory: ...` lines (they show what the game waits for at the end of the match).

**Send back:** every `C13_` to `C15_` file (probe log, checksum log, `log.txt` and the `smash4_dump_` files), zipped. Say
whether anything looked odd at the end of the match.

**What it decides:**
- C13, C14 and C15 the same, frame for frame, through the victory screen, with the fighters back at 3968 in all three: the
  match's end is deterministic, and phase 1 is done on one PC. Phase 2 (saving and restoring the battle) is next.
- A difference anyway: the `[det] victory:` lines and the dumps say which step moved; netplay's session ends at the match's
  end (frame 3820 here) either way, so this would only affect the victory screen, not the match.

## Results: run 5 (C13-C15), 2026-12-01

**The match end is now marked on the same frame in every run, and everything up to it is identical**, frame for frame,
in all three replays. That's what netplay needs: it stops rollback at that frame, where the result is final.

The victory-screen freeze still varied by a frame. The new fix's hooks never ran, so the game takes yet another
route to bring the fighters back. That's after the result and only changes when the victory poses start, so it's
left as a low-priority item. **Phase 1 is done.** Next is phase 2: saving and restoring the battle, and rollback tests
on one PC.

