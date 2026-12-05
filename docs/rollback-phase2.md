# Rollback phase 2: the checklist

Phase 2 of the rollback plan (`docs/rollback-netplay.md`) is the heart of rollback: the new Cemu build (patches 0001 to 0007)
can save the battle at every frame, go back to an earlier frame, and play the frames since again, all inside one frame and
without showing them. Netplay does that every time the other player's input turns out different from the guess.

This run tests it on one PC with the tapes you recorded in phase 1. You don't play: each session replays a tape.
- **P1** plays the Kongo Jungle 64 tape and saves the battle every frame, but never goes back. That's the reference.
- **P2** and **P3** are the "sync test": every frame, the build goes back 2 (P2) or 7 (P3) frames and plays them again with the
  same input. The game has to come out exactly the same as P1.
- **P4** is the "misprediction test": whenever your input changes, the build first plays 4 frames on a wrong guess (your input
  from the frame before), then goes back and plays them on the right input, like netplay does when a guess was wrong. The game
  still has to come out exactly the same as P1.
- **P5** is the sync test again, on the Battlefield tape.

About 20 minutes in all.

## Settings

The same as phase 1:
- **CPU mode: Single-core recompiler** (Cemu's own game profile for the USA / EUR game already sets it).
- Graphics API: Vulkan, as you normally play. Keep your usual graphic packs, but none that changes the game's speed or frame rate.
- Use the same controller, plugged in the same way, as player 1.
- Don't change any setting between the sessions.

**The logs.** As in phase 1: `smash4_probe.log`, `smash4_checksums.log` and `log.txt` in `%APPDATA%\Cemu` (or the `portable`
folder next to `Cemu.exe`). The .bat files rename them after each session (`P1_smash4_probe.log`, and so on), and any dump files
too. The tapes `tape_C8.bin` and `tape_C1.bin` must still be in that folder, where phase 1 left them.

## Get the build

1. On the repository's GitHub page, open the **Actions** tab, then **Cemu (Smash 4 patches)** in the list on the left.
2. Open the **newest** run on branch `claude/msc-c-moveset-code-rbda9p` with a green tick.
3. Under **Artifacts**, download `cemu-smash4-windows-x64` (you must be signed in to GitHub).
4. Unzip it into a **new** folder. Check that `patches-applied.txt` lists `0007-smash4-rollback-snapshot-harness.patch` too.
5. The .bat files for this run, `P1_truth.bat` to `P5_sync_bf.bat`, are in the build's folder. If they aren't, unzip the
   `Phase2_run1_bat_files.zip` I sent you into the folder with the new `Cemu.exe`.

The build needs a bit more memory than usual while a match runs (about 200 MB more for the snapshots).

## Run 1: P1 to P5

Each .bat file starts Cemu with that session's settings and waits. When you close Cemu, it renames the session's files and says
what to run next. Leave its black window open while the game runs. In every session: once the match starts, don't touch the
controller. Let it play through the victory screen and the results (if it stays on a results screen, press A to go on) back to
the main menu, wait about a minute there, then close Cemu.

1. **P1: the reference.** Double-click `P1_truth.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off,
   **Kongo Jungle 64**, you as DK vs a level 9 CPU Mario.
   - Expect a short pause (about a second or two) a few seconds into the match, and again every 10 seconds: the build is
     looking at which parts of memory each part of the game writes.
2. **P2: the sync test.** `P2_sync.bat`, the same match. P2 checks that P1's files are there first.
   - The match should look and sound normal. Small visual hiccups are possible; note them.
3. **P3: the deeper sync test.** `P3_sync7.bat`, the same match.
   - This one does about 8 times the work per frame, so the match will probably run slower than normal. That's fine.
4. **P4: the misprediction test.** `P4_mispredict.bat`, the same match.
   - Now and then DK may twitch for a moment (a few frames on the wrong input, then corrected). Note what you see.
5. **P5: the sync test on Battlefield.** `P5_sync_bf.bat`. Set up the same match as in C1: Smash, 1 minute timed, items off,
   **Battlefield**, you as DK vs a level 9 CPU Mario.

If a session crashes or freezes, close Cemu (Task Manager if needed). The .bat window still renames the logs. Then go on with the
next session anyway, and say which one failed and when (countdown, during the match, at the end).

**Quick check** (in `P2_smash4_probe.log`):
- a `[rb] rollback (0007) on: mode sync ...` line, with `write watch available` and the hooks `on`;
- `[rb] region ...` lines and a `[rb] the snapshot covers ...` line;
- `[rb] attribution done ...` lines a few seconds into the match;
- `[rb] every 600 frames: ...` lines with `rollbacks` going up.

If any of these is missing, say so.

## What to send back

| from | files |
|---|---|
| P1 to P5 | every `P1_` to `P5_` file: `smash4_probe.log`, `smash4_checksums.log`, `log.txt`, and any `smash4_dump_` / `smash4_rbdiff_` files |
| notes | anything odd you saw or heard in each session (twitches, stutters, sounds doubled or cut, a slow match, a crash) |

The checksum logs are large: zip them.

## What the results decide

- **P2, P3 and P5 the same as their reference on every frame up to the match's end, and no re-run difference in their logs:**
  saving, going back and playing frames again gives exactly the game played straight through. The snapshot holds the whole
  battle. Phase 3 (making re-runs cheap and quiet) and the netplay phase can start.
- **P4 the same as P1:** a frame played on a wrong guess and then corrected ends up exactly where it should. That's what netplay
  does every time a guess is wrong.
- **A difference:** the logs name the first frame and the memory that differs (which object, which part of memory, which
  thread writes it). That piece goes into the snapshot (or out of it), and the test runs again. A crash or freeze says the same
  from the other side: something restored that belongs to another part of the game.
- The timings in the logs (how long saving, going back and playing a frame again take) say how many frames of rollback fit in
  a frame on your PC.

## Results: run 1 (P1, P2), 2026-12-01

- **P1 worked.** Saving the battle every frame changed nothing: the fight came out exactly as in phase 1's C15, frame for frame.
  Saving costs about half a millisecond a frame, and the build's own check found no memory it missed.
- **P2 froze at its first go-back**, right after "GO!". Two things went wrong:
  - going back also put back some of the picture's drawing commands while the graphics card was still using them, and Cemu stopped
    on a broken command;
  - and the frames played again didn't come out the same. The game works out a few things between two frames (where the stage's
    moving platform is, the fighters' joints, the camera) while it draws, and the build only replayed the frames' logic, without that.
- So the new build (patch 0008) never puts back drawing commands, and plays whole frames again, drawing included, the way the game
  plays them the first time.

## Run 2: P6 (the sync test with whole frames)

One session, about 5 minutes. You don't play: it replays the Kongo Jungle 64 tape.

Get the newest build the same way as before (Actions, newest green run on `claude/msc-c-moveset-code-rbda9p`).
`patches-applied.txt` must list `0008-smash4-rollback-whole-passes.patch` too. The file `P6_sync.bat` comes with it (or unzip the
`Phase2_run2_bat_files.zip` I sent you into the folder with the new `Cemu.exe`). Keep `P1_smash4_checksums.log` from run 1 in Cemu's
log folder: P6 compares itself with it, and checks it's there.

1. Double-click `P6_sync.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle 64**, you as DK vs a
   level 9 CPU Mario. Once it starts, don't touch the controller.
2. What you'll see: from about 4 seconds in, the game plays every frame three times (twice again after the first time), and shows
   all of them. So the match runs at about a third of its speed and the picture keeps jumping back a little. Sounds may repeat. That's
   expected for now (phase 3 makes the replays invisible). The short pauses every 10 seconds are back too.
3. Let it play through the victory screen and the results (press A if it stays on a results screen) back to the main menu, wait about
   a minute there, then close Cemu.

If it freezes or crashes, close Cemu (Task Manager if needed); the .bat window still renames the logs. Say when it happened.

**Send back:** every `P6_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, any `smash4_dump_` / `smash4_rbdiff_` files),
zipped. Say what you saw and heard.

**What it decides:**
- No freeze, and P6 the same as P1 up to the match's end with no "differs" in its log: going back and playing frames again works.
  The other tests (the deeper sync test, the wrong-guess test, Battlefield) come next, then making the replays fast and invisible.
- A difference: the log now names exactly which part of the fight came out differently on which frame, and what the game wrote in
  between. That's the next fix.

## Results: run 2 (P6), 2026-12-01

The graphics error is gone, but the game still froze at the first go-back, right after "GO!". The logs stopped a few frames
before it, so they don't say exactly where. The likely cause: the game hands each frame from the part that runs the fight to the
parts that draw it, and going back rewound one side of that handover but not the other.

So the new build (patch 0009) waits, before saving and before going back, until the drawing side has finished its frame and is
idle, and then rewinds both sides together. It also has a watchdog: if the game stops for 3 seconds after going back, it writes down
what every part of the game is waiting for. And the logs are now written out every frame, so a freeze can't lose their end.

## Run 3: P7 (the same test on the new build)

The same as run 2, one session, about 5 minutes. Get the newest build (Actions, newest green run on
`claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0009-smash4-rollback-park-watchdog.patch` too. The file
`P7_sync.bat` comes with it (or unzip `Phase2_run3_bat_files.zip` into the folder with the new `Cemu.exe`). Keep
`P1_smash4_checksums.log` in Cemu's log folder.

1. Double-click `P7_sync.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle 64**, you as DK vs a
   level 9 CPU Mario. Once it starts, don't touch the controller.
2. As in run 2: from about 4 seconds in, every frame is played three times and shown each time, so the match runs slowly and the
   picture jumps back a little. It may run a bit slower than that again: the build now waits for the drawing to finish each frame.
3. **If it freezes:** wait about 20 seconds (the watchdog writes what it sees at 3 and at 12 seconds), then close Cemu (Task Manager
   if needed). The .bat window still renames the logs.
4. If it doesn't freeze: let it play through the victory screen and the results back to the main menu, wait about a minute, close Cemu.

**Send back:** every `P7_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, any `smash4_dump_` / `smash4_rbdiff_` files),
zipped, and what you saw.

**What it decides:**
- No freeze and no "differs": going back and playing frames again works, and the remaining tests come next.
- A freeze: the watchdog's lines name the part of the game that's stuck and what it waits for. That's the next fix.
- A difference: the log names the part of the fight that came out differently, as in run 2's plan.

## Results: run 3 (P7), 2026-12-01

The watchdog worked: the game froze again at the first go-back, and this time the logs say where. The going back itself went
through (480 pages put back in a quarter of a millisecond); then, replaying the first frame, the game got stuck in the part that
manages the battle's visual effects (sparks, dust, trails), looping forever on a list it believed still had entries.

The reason: the build left the effect manager out of the save (effects are only visuals), but the memory its lists' entries come
from was in the save. Going back put the entries back as they were and kept the manager's count of them, so the two disagreed.

So the new build (patch 0010) saves and rewinds the effects together with the battle: the effect manager and the effects' own
memory now go back with everything else, as one system. Replayed frames then make their effects again exactly as the first time,
and the build checks that they do. The watchdog's other lines (what the waiting threads were doing) were also read wrongly; fixed.

## Run 4: P8 (the sync test with effects rewound)

The same as runs 2 and 3, one session, about 5 minutes. Get the newest build (Actions, newest green run on
`claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0010-smash4-rollback-effects-rewound.patch` too. The file
`P8_sync.bat` comes with it (or unzip `Phase2_run4_bat_files.zip` into the folder with the new `Cemu.exe`). Keep
`P1_smash4_checksums.log` in Cemu's log folder.

1. Double-click `P8_sync.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle 64**, you as DK vs a
   level 9 CPU Mario. Once it starts, don't touch the controller.
2. As before: from about 4 seconds in, every frame is played three times and shown each time, so the match runs slowly and the
   picture jumps back a little. Effects may flicker or jump for a moment when the picture jumps back: that's expected.
3. **If it freezes:** wait about 20 seconds (the watchdog writes what it sees at 3 and at 12 seconds), then close Cemu (Task Manager
   if needed). The .bat window still renames the logs.
4. If it doesn't freeze: let it play through the victory screen and the results back to the main menu, wait about a minute, close Cemu.

**Send back:** every `P8_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, any `smash4_dump_` / `smash4_rbdiff_` files),
zipped, and what you saw (in particular anything odd with the effects, or the graphics in general).

**What it decides:**
- No freeze and no "differs": going back and playing frames again works, with the effects; the remaining tests (P2 to P5) come next.
- A freeze: the watchdog's lines name the part of the game that's stuck and what it waits for.
- A difference: the log names the part of the fight (or the effects) that came out differently.
- A graphics error or crash in `log.txt`: the effects' memory the graphics chip reads was put back under it (the build keeps the
  graphics chip's command lists out of the save, but not the effects' vertex data).

## Results: run 4 (P8), 2026-12-01

Real progress: the first go-back now works all the way through. The game went back two frames, played them again, and the fight
came out exactly as before: both fighters, their positions, damage, the random numbers. The effects fix from run 3 worked.

Two things are left:
- **The match timer** came out two frames ahead after going back. The timer is worked out from something the build doesn't put
  back yet (most likely a count of how many frames the game has drawn), and the moving platforms on Kongo Jungle follow it.
- **Cemu closed itself** at the second go-back, without an error message. Just before, Cemu's log had a graphics warning it
  normally never shows (a vertex buffer used past its end), which can crash the graphics side.

So the new build (patch 0011) guards against that graphics case, and if Cemu still dies it now writes down why, and where, in the
probe log. It also hunts, for one frame before the going back starts, for the counter the timer comes from, and records the
timer before and after each go-back.

## Run 5: P9 (the same test, with crash reports)

The same as runs 2 to 4, one session, about 5 minutes. Get the newest build (Actions, newest green run on
`claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0011-smash4-rollback-crash-reports-clock-hunt.patch` too.
The file `P9_sync.bat` comes with it (or unzip `Phase2_run5_bat_files.zip` into the folder with the new `Cemu.exe`). Keep
`P1_smash4_checksums.log` in Cemu's log folder.

1. Double-click `P9_sync.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle 64**, you as DK vs a
   level 9 CPU Mario. Once it starts, don't touch the controller.
2. As before, from about 4 seconds in the match runs slowly and the picture jumps back a little.
3. **If Cemu closes or crashes:** that's fine, the .bat window still renames the logs. If Windows shows an error box, note what it
   says (a screenshot is best) before closing it.
4. **If it freezes:** wait about 20 seconds, then close Cemu (Task Manager if needed).
5. If it keeps going: let it play through the victory screen and the results back to the main menu, wait about a minute, close Cemu.

**Send back:** every `P9_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, any `smash4_dump_` / `smash4_rbdiff_` files),
zipped, and what you saw. If Cemu crashed and there's a new file in Cemu's `crashdump` folder, send that too.

**What it decides:**
- Where the match timer's count comes from (the probe log's "hunt" and "watch" lines), so the next build can put it back too.
- If Cemu dies again: the probe log's "CRASH REPORT" line says which part of Cemu and why.
- If it doesn't die: the graphics guard was the fix, and the log says which buffer it was.

## Results: run 5 (P9), 2026-12-01

The new logging worked. It showed where the timer goes wrong: going back puts it back correctly, but the first frame played
again adds 3 instead of 1. So the game works the timer out from something the build doesn't put back yet. It also found a
stretch of memory, right after the effects' memory, that the game writes during every frame and the build never saved: frame
counters for the stage are kept there.

The crash at the second go-back came from inside the emulated game code (Windows' error report you sent: an access violation
with no module named). The build's crash logging didn't catch that kind of error; now it does, and it saves a crash dump file.

## Run 6: P10 (the same test, with that memory saved too)

The same as runs 2 to 5, one session, about 5 minutes. Get the newest build (Actions, newest green run on
`claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0012-smash4-rollback-after-eft-watchpoints-dumps.patch` too.
The file `P10_sync.bat` comes with it (or unzip `Phase2_run6_bat_files.zip` into the folder with the new `Cemu.exe`). Keep
`P1_smash4_checksums.log` in Cemu's log folder.

1. Double-click `P10_sync.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle 64**, you as DK vs a
   level 9 CPU Mario. Once it starts, don't touch the controller.
2. As before, from about 4 seconds in the match runs slowly and the picture jumps back a little.
3. **If Cemu closes or crashes:** the .bat window still renames the logs and the crash dump (`P10_smash4_crash_...dmp`). If
   Windows shows an error box, a screenshot helps.
4. **If it freezes:** wait about 20 seconds, then close Cemu (Task Manager if needed).
5. If it keeps going: let it play through the victory screen and the results back to the main menu, wait about a minute, close Cemu.

**Send back:** every `P10_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, any `smash4_dump_`, `smash4_rbdiff_` or
`smash4_crash_` files), zipped, and what you saw. If it crashed again, the Event Viewer entry as last time helps too.

**What it decides:**
- Whether the timer and the moving platforms now come back right (the probe log's "sync test" lines stop, or name fewer things).
- If not, the "watchpoints" lines name the game code that sets the timer, for the next fix.
- If Cemu dies again, the CRASH REPORT line and the dump say where in the game code it happened.

## Results: run 6 (P10), 2026-12-01

This time Cemu crashed before any going back: a debugging trick the build used for two frames (hardware watchpoints) clashed
with Cemu's own code, so that run tested the trick, not the rollback. Sorry about that. The crash still told us something
useful: the memory that run 5 found is where the stage's and the fighters' animation state is kept, and it's bigger than the
build saved.

So the new build (patch 0013) drops the trick, saves that whole animation memory, and finds the timer's source differently:
it plays one frame (frame 236, before any going back) slowly, instruction by instruction, and notes what the game reads from
memory the build doesn't save.

## Run 7: P11 (the same test on the new build)

The same as runs 2 to 6, one session, about 5 minutes. Get the newest build (Actions, newest green run on
`claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0013-smash4-rollback-anim-heap-traced-step.patch` too.
The file `P11_sync.bat` comes with it (or unzip `Phase2_run7_bat_files.zip` into the folder with the new `Cemu.exe`). Keep
`P1_smash4_checksums.log` in Cemu's log folder.

1. Double-click `P11_sync.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle 64**, you as DK vs a
   level 9 CPU Mario. Once it starts, don't touch the controller.
2. About 4 seconds in, the game may stop for a second or two (the slow frame), then run slowly with the picture jumping back a
   little, as before.
3. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump. A screenshot of any error box helps.
4. **If it freezes:** wait about 20 seconds, then close Cemu (Task Manager if needed).
5. If it keeps going: let it play through the victory screen and the results back to the main menu, wait about a minute, close Cemu.

**Send back:** every `P11_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, any `smash4_dump_`, `smash4_rbdiff_` or
`smash4_crash_` files), zipped, and what you saw.

**What it decides:**
- Whether going back now works for more than one go-back (the crash of run 5) with the animation memory saved.
- Whether the timer and the moving platforms come back right; if not, the "traced" lines name what the game reads instead.

## Results: run 7 (P11), 2026-12-01

Good progress: the moving platforms now come back exactly right after going back (saving the animation memory fixed them).
The timer still comes back 2 frames ahead. The slow frame meant to find out why didn't actually run slowly (a detail of how
Cemu runs code), so it found nothing. And Cemu crashed at the second go-back, this time with a crash file that shows where:
something on the drawing side found an empty pointer.

So the new build (patch 0014) makes the slow frames really slow (and really traced): the frame played again right after each
of the first two go-backs, including the one that crashed. If it crashes again, the log will say exactly which game instruction
did it.

## Run 8: P12 (the same test on the new build)

The same as runs 2 to 7, one session, about 5 minutes. Get the newest build (Actions, newest green run on
`claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0014-smash4-rollback-traced-passes.patch` too.
The file `P12_sync.bat` comes with it (or unzip `Phase2_run8_bat_files.zip` into the folder with the new `Cemu.exe`). Keep
`P1_smash4_checksums.log` in Cemu's log folder.

1. Double-click `P12_sync.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle 64**, you as DK vs a
   level 9 CPU Mario. Once it starts, don't touch the controller.
2. About 4 seconds in, the game will stop for a few seconds, twice (the traced frames), then run slowly with the picture jumping
   back a little, as before.
3. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump.
4. **If it freezes for more than a minute:** close Cemu (Task Manager if needed).
5. If it keeps going: let it play through the victory screen and the results back to the main menu, wait about a minute, close Cemu.

**Send back:** every `P12_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, any `smash4_dump_`, `smash4_rbdiff_` or
`smash4_crash_` files), zipped, and what you saw.

**What it decides:**
- The traced lines name the instruction that sets the timer and what it reads that isn't saved: the next fix.
- If it crashes at the second go-back again, the exact game instruction and its registers.

## Results: run 8 (P12), 2026-12-01

The slow, traced frames worked this time, and they found the game instruction that sets the timer: it copies the timer from
another place in memory, and that place is the one that comes out 2 ahead. Cemu still crashed at the second go-back, at exactly
the same spot as last time, but one frame after the traced one, so we didn't see it from the inside.

So the new build (patch 0015) follows the timer's value one step further back (who set that other place, and from what), and
traces every frame played again after the first two go-backs, including the one that crashes.

## Run 9: P13 (the same test on the new build)

The same as runs 2 to 8, one session, about 5 minutes. Get the newest build (Actions, newest green run on
`claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0015-smash4-rollback-clock-source-batch-trace.patch` too.
The file `P13_sync.bat` comes with it (or unzip `Phase2_run9_bat_files.zip` into the folder with the new `Cemu.exe`). Keep
`P1_smash4_checksums.log` in Cemu's log folder.

1. Double-click `P13_sync.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle 64**, you as DK vs a
   level 9 CPU Mario. Once it starts, don't touch the controller.
2. About 4 seconds in, the game will stop for a few seconds, twice, then run slowly with the picture jumping back a little.
3. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump.
4. **If it freezes for more than a minute:** close Cemu (Task Manager if needed).
5. If it keeps going: let it play through the victory screen and the results back to the main menu, wait about a minute, close Cemu.

**Send back:** every `P13_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, any `smash4_dump_`, `smash4_rbdiff_` or
`smash4_crash_` files), zipped, and what you saw.

**What it decides:**
- Where the timer's +2 really comes from (the probe log's "came from" lines), for the fix.
- If it crashes again, which object was empty and where it lives.

## Results: run 9 (P13), 2026-12-01

The tracing found both remaining problems, and they turned out to be one: some of the fight's memory was wrongly marked as
"graphics command memory" (memory the build must not touch), because the menus had used that memory for graphics before the
fight started and the build remembered it. The timer's counter and the object that crashed both lived there, so going back
restored everything around them except those bytes.

So the new build (patch 0016) only treats memory as graphics command memory while the current fight is actually using it that
way. The timer, the crash and the weapon difference should all be gone.

## Run 10: P14 (the same test on the new build)

The same as runs 2 to 9, one session, about 5 minutes. Get the newest build (Actions, newest green run on
`claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0016-smash4-rollback-gpu-cmd-per-battle.patch` too.
The file `P14_sync.bat` comes with it (or unzip `Phase2_run10_bat_files.zip` into the folder with the new `Cemu.exe`). Keep
`P1_smash4_checksums.log` in Cemu's log folder.

1. Double-click `P14_sync.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle 64**, you as DK vs a
   level 9 CPU Mario. Once it starts, don't touch the controller.
2. About 4 seconds in, the game will stop for a few seconds, twice, then run slowly with the picture jumping back a little.
3. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump.
4. **If it freezes for more than a minute:** close Cemu (Task Manager if needed).
5. If it keeps going: let it play through the victory screen and the results back to the main menu, wait about a minute, close Cemu.

**Send back:** every `P14_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, any `smash4_dump_`, `smash4_rbdiff_` or
`smash4_crash_` files), zipped, and what you saw.

**What it decides:**
- Whether going back and playing frames again now gives exactly the same fight, frame after frame, to the end of the match.

## Results: run 10 (P14), 2026-12-01

Big step: the timer now comes back right, and going back worked three times in a row before anything went wrong. The fourth
time, Cemu crashed on a sound: the fight keeps little "handles" to the sounds it plays, going back restored the handles, but
the sound system had already thrown one of those sounds away, so the game reached for something that wasn't there any more.

The new build (patch 0017) keeps the sound system from throwing a sound away until going back can no longer bring its handle
back, and undoes the sound handles taken in frames that get replayed. It also logs a few more details about the one remaining
difference (a projectile's values).

## Run 11: P15 (the same test on the new build)

The same as runs 2 to 10, one session, about 5 minutes. Get the newest build (Actions, newest green run on
`claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0017-smash4-rollback-sound-handles.patch` too.
The file `P15_sync.bat` comes with it (or unzip `Phase2_run11_bat_files.zip` into the folder with the new `Cemu.exe`). Keep
`P1_smash4_checksums.log` in Cemu's log folder.

1. Double-click `P15_sync.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle 64**, you as DK vs a
   level 9 CPU Mario. Once it starts, don't touch the controller.
2. About 4 seconds in, the game will stop for a few seconds, twice, then run slowly with the picture jumping back a little. Some
   sounds may play twice: that's expected for now.
3. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump.
4. **If it freezes for more than a minute:** close Cemu (Task Manager if needed).
5. If it keeps going: let it play through the victory screen and the results back to the main menu, wait about a minute, close Cemu.

**Send back:** every `P15_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, any `smash4_dump_`, `smash4_rbdiff_` or
`smash4_crash_` files), zipped, and what you saw (and heard).

**What it decides:**
- Whether going back keeps working for the whole match now.
- Which value of the projectile still comes out different, for the next fix.

## Results: run 11 (P15), 2026-12-01

Going back now works for a long time: about 720 times in a row the replayed frames came out exactly like the first time, and the
fight ran to frame 966 before Cemu crashed. Four things were wrong, and the new build (patch 0018) works on each:
- **No sound effects.** Each time the game went back, the sounds it had started in the replayed frames were let go, and started
  again only to be let go again one frame later. Now a replayed frame that starts the same sound as the first time keeps the sound
  that is already playing, and only sounds the replay no longer asks for are stopped.
- **The crash.** While replaying, the game tore down a piece of a character's graphics that it had already torn down the first
  time (going back brought the character back, but not that graphics memory). That graphics memory now goes back too.
- **The picture jumping back, and the effects that stayed on screen.** The replayed frames were being shown, and the graphics card
  could still be reading memory while it was put back. Now replayed frames aren't shown or waited for, the graphics card finishes
  its work before anything is put back, and it re-reads what was put back.
- **The short lock-ups** every ten seconds or so came from a measurement the build takes then; it no longer waits on the drawing
  threads while measuring.

The two stops near the start (the slow, detailed recording) are off by default now.

## Run 12: P16 (the same test on the new build)

The same as runs 2 to 11, one session, about 5 minutes. Get the newest build (Actions, newest green run on
`claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0018-smash4-rollback-sound-starts-render-present.patch` too.
The file `P16_sync.bat` comes with it (or unzip `Phase2_run12_bat_files.zip` into the folder with the new `Cemu.exe`). Keep
`P1_smash4_checksums.log` in Cemu's log folder.

1. Double-click `P16_sync.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle 64**, you as DK vs a
   level 9 CPU Mario. Once it starts, don't touch the controller.
2. About 4 seconds in, the game starts going back every frame. It should no longer stop for a few seconds at the start, and the
   sound effects should play (once each).
3. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump.
4. **If it freezes for more than a minute:** close Cemu (Task Manager if needed).
5. If it keeps going: let it play through the victory screen and the results back to the main menu, wait about a minute, close Cemu.

**Send back:** every `P16_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, any `smash4_dump_`, `smash4_rbdiff_` or
`smash4_crash_` files), zipped, and what you saw and heard: whether sound effects play, play twice or cut off; whether landing,
dash and shield effects still stay on screen; whether the picture still jumps back or stutters.

**What it decides:**
- Whether going back keeps working for the whole match with the graphics memory going back too.
- Whether sounds behave as in a normal match while going back every frame.
- Whether anything still left on screen comes from the graphics card's own memory (the next fix if so).

## Results: run 12 (P16), 2026-12-01

This time the game froze instead of crashing, and sooner. The new build had started putting back the memory the drawing
threads use as well, and in it sits a little "ready / done" flag that the game and one of its drawing threads pass between them.
Going back put an old value of that flag back while both sides were waiting on it, so each waited for the other forever.

The new build (patch 0019) puts back only the parts of that memory the game itself wrote, never the drawing threads' own flags
and counters, and gives the waiting threads a nudge after each step back so they look at their flags again. It also logs who asks
the graphics card to draw from memory that doesn't hold drawing commands (the long error dumps in `log.txt`).

## Run 13: P17 (the same test on the new build)

The same as runs 2 to 12, one session, about 5 minutes. Get the newest build (Actions, newest green run on
`claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0019-smash4-rollback-render-threads-cond-wake.patch` too.
The file `P17_sync.bat` comes with it (or unzip `Phase2_run13_bat_files.zip` into the folder with the new `Cemu.exe`). Keep
`P1_smash4_checksums.log` in Cemu's log folder.

1. Double-click `P17_sync.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle 64**, you as DK vs a
   level 9 CPU Mario. Once it starts, don't touch the controller.
2. About 4 seconds in, the game starts going back every frame.
3. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump.
4. **If it freezes for more than a minute:** close Cemu (Task Manager if needed).
5. If it keeps going: let it play through the victory screen and the results back to the main menu, wait about a minute, close Cemu.

**Send back:** every `P17_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, any `smash4_dump_`, `smash4_rbdiff_` or
`smash4_crash_` files), zipped, and what you saw and heard: whether sound effects play, play twice or cut off; whether landing,
dash and shield effects stay on screen; whether the picture jumps back or stutters.

**What it decides:**
- Whether going back keeps working for the whole match now.
- Whether sounds and effects behave as in a normal match while going back every frame.
- Who still asks the graphics card to draw from the wrong memory, if the error dumps remain.

## Results: run 13 (P17), 2026-12-01

Cemu crashed the first time the game went back. Putting back only half of the drawing threads' memory (the game's half) left one
drawing thread with a to-do list whose new entries had been taken away, and it read an entry that wasn't there.

The new build (patch 0020) stops putting that memory back at all, as in run 11, which played much further. Instead it fixes the
one thing that went wrong in run 11: when the game throws away a model's drawing data during frames that may be replayed, the
build now waits a few frames before really throwing it away, so a replay finds it still there.

## Run 14: P18 (the same test on the new build)

The same as runs 2 to 13, one session, about 5 minutes. Get the newest build (Actions, newest green run on
`claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0020-smash4-rollback-teardown-hold-render-out.patch` too.
The file `P18_sync.bat` comes with it (or unzip `Phase2_run14_bat_files.zip` into the folder with the new `Cemu.exe`). Keep
`P1_smash4_checksums.log` in Cemu's log folder.

1. Double-click `P18_sync.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle 64**, you as DK vs a
   level 9 CPU Mario. Once it starts, don't touch the controller.
2. About 4 seconds in, the game starts going back every frame.
3. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump.
4. **If it freezes for more than a minute:** close Cemu (Task Manager if needed).
5. If it keeps going: let it play through the victory screen and the results back to the main menu, wait about a minute, close Cemu.

**Send back:** every `P18_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, any `smash4_dump_`, `smash4_rbdiff_` or
`smash4_crash_` files), zipped, and what you saw and heard: whether sound effects play, play twice or cut off; whether landing,
dash and shield effects stay on screen; whether the picture jumps back or stutters.

**What it decides:**
- Whether going back keeps working for the whole match now.
- Whether sounds and effects behave as in a normal match while going back every frame.
- Who still asks the graphics card to draw from the wrong memory, if the error dumps come back.

## Results: run 14 (P18), 2026-12-01

Much better: the game went back 724 times (every frame from about 4 seconds in) and every replay came out exactly like the first
time, and the sound played right. It slowed down, which is expected when it goes back every single frame. Then Cemu crashed at
the same moment as in run 11 (about 16 seconds in, when DK hits Mario's shield): when a model is thrown away, the game lets go of
several drawing pieces one after the other; run 14's build kept the first of them for replays, and the game crashed on the next.

The new build (patch 0021) keeps all of them for a few frames, keeps the graphics card's drawing lists out of the replays, and
logs where the time of each step back goes.

## Run 15: P19 and P20 (the same test at full speed, then every frame)

The same match as runs 2 to 14, in two sessions of about 5 minutes. Get the newest build (Actions, newest green run on
`claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0021-smash4-rollback-destructor-releases-dl-blocks.patch` too.
The files `P19_sync_every4.bat` and `P20_sync.bat` come with it (or unzip `Phase2_run15_bat_files.zip` into the folder with the
new `Cemu.exe`). Keep `P1_smash4_checksums.log` in Cemu's log folder.

1. Double-click `P19_sync_every4.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle 64**, you as DK
   vs a level 9 CPU Mario. Once it starts, don't touch the controller. From about 4 seconds in, the game goes back every 4th frame;
   it should keep its full speed, so **watch the effects** (landing, dash, shield hits) and **listen to the sound**.
2. Let it play through the victory screen and the results back to the main menu, wait about a minute, close Cemu.
3. Double-click `P20_sync.bat` and do the same match again. This one goes back every frame: it will run slower; just let it play.
4. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump. **If it freezes for more than a
   minute:** close Cemu (Task Manager if needed). Then go on with the next step.

**Send back:** every `P19_` and `P20_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, any `smash4_dump_`,
`smash4_rbdiff_` or `smash4_crash_` files), zipped, and what you saw and heard in P19: whether effects appear and go away as in a
normal match, whether sounds play once, and whether the picture jumps or stutters.

**What it decides:**
- Whether the whole match runs now, past the shield hit at 16 seconds.
- Whether effects and sounds look and sound right at full speed while going back.
- Where the time of each step back goes (the next speed work).

## Results: run 15 (P19), 2026-12-01

The game went back 570 times, every replay exact, and got well past the shield hit at 16 seconds. Then it froze at about 42
seconds, and the sound with it: the effects system keeps a list of memory to give back a few frames later, and after going back
it gave the same piece of memory back twice, which broke the memory list. Sounds sometimes repeated because the build only
recognised two of the nine ways the game starts a sound, and the fighters use the others.

The new build (patch 0022) holds that memory back while the game might still go back, recognises all nine ways sounds start, and
logs what the game waits on while it replays frames (most of each step back is spent waiting).

## Run 16: P21 and P22 (the same test at full speed, then every frame)

The same as run 15, two sessions of about 5 minutes. Get the newest build (Actions, newest green run on
`claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0022-smash4-rollback-deferred-frees-sound-sites-waits.patch` too.
The files `P21_sync_every4.bat` and `P22_sync.bat` come with it (or unzip `Phase2_run16_bat_files.zip` into the folder with the
new `Cemu.exe`). Keep `P1_smash4_checksums.log` in Cemu's log folder.

1. Double-click `P21_sync_every4.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle 64**, you as DK
   vs a level 9 CPU Mario. Once it starts, don't touch the controller. From about 4 seconds in, the game goes back every 4th frame;
   **watch the effects** (landing, dash, shield hits) and **listen to the sound**.
2. Let it play through the victory screen and the results back to the main menu, wait about a minute, close Cemu.
3. Double-click `P22_sync.bat` and do the same match again. This one goes back every frame: it will run slower; just let it play.
4. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump. **If it freezes for more than a
   minute:** close Cemu (Task Manager if needed). Then go on with the next step.

**Send back:** every `P21_` and `P22_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, any `smash4_dump_`,
`smash4_rbdiff_` or `smash4_crash_` files), zipped, and what you saw and heard in P21: whether effects appear and go away as in a
normal match, whether sounds play once, and whether the picture jumps or stutters.

**What it decides:**
- Whether the whole match runs now, in both sessions.
- Whether sounds play once each while going back.
- What the game waits on while it replays frames (the speed work), and which effects still stay.

## Results: run 16 (P21), 2026-12-01

The game went back 553 times, every replay exact, and froze at about 38 seconds, this time while making an effect: the effects
system's memory list was already damaged. The build's new timing log also found where the slowdown comes from: during each step
back the game waited about 14 milliseconds for the drawing thread to draw the replayed frames, which are never shown.

The new build (patch 0023) skips drawing the replayed frames, and checks the game's memory lists before and after every step back,
so if they get damaged again the log says exactly when, and the build stops going back instead of letting the game freeze.

## Run 17: P23 and P24 (the same test at full speed, then every frame)

The same as run 16, two sessions of about 5 minutes. Get the newest build (Actions, newest green run on
`claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0023-smash4-rollback-skip-scene-render-heap-check.patch` too.
The files `P23_sync_every4.bat` and `P24_sync.bat` come with it (or unzip `Phase2_run17_bat_files.zip` into the folder with the
new `Cemu.exe`). Keep `P1_smash4_checksums.log` in Cemu's log folder.

1. Double-click `P23_sync_every4.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle 64**, you as DK
   vs a level 9 CPU Mario. Once it starts, don't touch the controller. From about 4 seconds in, the game goes back every 4th frame;
   **watch the effects** and the frame rate, **listen to the sound**.
2. Let it play through the victory screen and the results back to the main menu, wait about a minute, close Cemu.
3. Double-click `P24_sync.bat` and do the same match again. This one goes back every frame; just let it play.
4. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump. **If it freezes for more than a
   minute:** close Cemu (Task Manager if needed). Then go on with the next step.

**Send back:** every `P23_` and `P24_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, any `smash4_dump_`,
`smash4_rbdiff_` or `smash4_crash_` files), zipped, and what you saw and heard in both: the frame rate, whether effects appear and
go away as in a normal match, whether sounds play once.

**What it decides:**
- Whether skipping the replayed frames' drawing brings the frame rate back (P24 above all).
- If the memory lists get damaged again, when and where (the log line "HEAP DAMAGE").
- Whether the whole match runs in both sessions.

## Results: run 17 (P23), 2026-12-01

The memory check found the cause of the freezes: some memory the graphics card writes for effects was being left alone when the
game went back, but the effects system later reused that memory for its own bookkeeping, which then got damaged. The build then
stopped going back in the middle of a replay, which put the game out of step with the recording (DK fell off the stage) and cut
the sound; the damaged memory crashed the game ten seconds later.

The new build (patch 0024) puts that memory back too, repairs a damaged memory list on the spot if a step back ever leaves one,
only stops going back between replays (and then sets the sound straight), and no longer waits for the graphics card at the start
of each step back.

## Run 18: P25 and P26 (the same test at full speed, then every frame)

The same as run 17, two sessions of about 5 minutes. Get the newest build (Actions, newest green run on
`claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0024-smash4-rollback-gpu-writes-heap-repair-clean-stop.patch`
too. The files `P25_sync_every4.bat` and `P26_sync.bat` come with it (or unzip `Phase2_run18_bat_files.zip` into the folder with
the new `Cemu.exe`). Keep `P1_smash4_checksums.log` in Cemu's log folder.

1. Double-click `P25_sync_every4.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle 64**, you as DK
   vs a level 9 CPU Mario. Once it starts, don't touch the controller. From about 4 seconds in, the game goes back every 4th frame;
   **watch the effects** (landing and dash dust, wind, shield hits) and the frame rate, **listen to the sound**.
2. Let it play through the victory screen and the results back to the main menu, wait about a minute, close Cemu.
3. Double-click `P26_sync.bat` and do the same match again. This one goes back every frame; just let it play.
4. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump. **If it freezes for more than a
   minute:** close Cemu (Task Manager if needed). Then go on with the next step.

**Send back:** every `P25_` and `P26_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, any `smash4_dump_`,
`smash4_rbdiff_` or `smash4_crash_` files), zipped, and what you saw and heard in both: the frame rate, which effects stay on screen,
whether sounds play once, whether the match plays out as the recording (DK shouldn't fall).

**What it decides:**
- Whether the whole match now runs in step with the recording in both sessions.
- Whether the effects that stayed (dust, wind, shield hits) are gone.
- How much faster each step back is (the frame rate in P26).

## Results: run 18 (P25 and P26), 2026-12-01

P25 played the whole match in step with the recording, with the sound right all the way, but dust, wind and shield-hit effects
stayed on screen for good, even in the menus: the previous build put back some effects memory the graphics card writes, which
fixed the freezes but brought old effects back. P26 hung right after GO: the previous build also stopped waiting for the drawing
threads while replaying, and one of them tripped over work it was still doing.

The new build (patch 0025) leaves that effects memory alone again, but only while it still belongs to the same effect (that's
what caused the freezes), and waits for the drawing threads again while replaying.

## Run 19: P27 and P28 (the same test at full speed, then every frame)

The same as run 18, two sessions of about 5 minutes. Get the newest build (Actions, newest green run on
`claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0025-smash4-rollback-heap-ranges-by-block.patch` too. The files
`P27_sync_every4.bat` and `P28_sync.bat` come with it (or unzip `Phase2_run19_bat_files.zip` into the folder with the new
`Cemu.exe`). Keep `P1_smash4_checksums.log` in Cemu's log folder.

1. Double-click `P27_sync_every4.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle 64**, you as DK
   vs a level 9 CPU Mario. Once it starts, don't touch the controller. From about 4 seconds in, the game goes back every 4th frame;
   **watch the effects** (dust, wind, shield hits: do they go away, also on the results screen?) and **listen to the sound**.
2. Let it play through the victory screen and the results back to the main menu, wait about a minute, close Cemu.
3. Double-click `P28_sync.bat` and do the same match again. This one goes back every frame; just let it play.
4. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump. **If it freezes for more than a
   minute:** close Cemu (Task Manager if needed). Then go on with the next step.

**Send back:** every `P27_` and `P28_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, any `smash4_dump_`,
`smash4_rbdiff_` or `smash4_crash_` files), zipped, and what you saw and heard in both.

**What it decides:**
- Whether effects behave as in a normal match while going back.
- Whether the every-frame test gets through the match now.

## Results: run 19 (P27 and P28), 2026-12-01

Both tests at 4K played the whole match in step with the recording, with the sound right, even going back every single frame.
Effects still stay on screen, and going back every frame is still slow. The 1080p test crashed just after a step back, right
after the graphics card had been given some broken drawing commands; and the time each step back spends waiting turned out to be
the game waiting for the next screen refresh, not the graphics card.

The new build (patch 0026) refuses to hand broken drawing commands to the graphics card, stops the replays from waiting for the
next screen refresh, and logs more about what every part of the game waits on.

## Run 20: P29 and P30 (the same test at full speed, then every frame)

The same as run 19, two sessions of about 5 minutes. Get the newest build (Actions, newest green run on
`claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0026-smash4-rollback-bad-dl-display-waiters-waits.patch` too.
The files `P29_sync_every4.bat` and `P30_sync.bat` come with it (or unzip `Phase2_run20_bat_files.zip` into the folder with the
new `Cemu.exe`). Keep `P1_smash4_checksums.log` in Cemu's log folder. Any resolution is fine; 1080p is the better test (run 19's
crash was there).

1. Double-click `P29_sync_every4.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle 64**, you as DK
   vs a level 9 CPU Mario. Once it starts, don't touch the controller. From about 4 seconds in, the game goes back every 4th frame.
2. Let it play through the victory screen and the results back to the main menu, wait about a minute, close Cemu.
3. Double-click `P30_sync.bat` and do the same match again. This one goes back every frame: **say how smooth it is** now.
4. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump. **If it freezes for more than a
   minute:** close Cemu (Task Manager if needed). Then go on with the next step.

**Send back:** every `P29_` and `P30_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, any `smash4_dump_`,
`smash4_rbdiff_` or `smash4_crash_` files), zipped, the resolution you used, and what you saw and heard in both.

**What it decides:**
- How fast going back every frame is now (P30).
- Whether the crash after a step back is gone.
- What else the game waits on while it replays frames.

## Results: run 20 (P29 and P30), 2026-12-01

Going back now costs about 7 milliseconds instead of 19, and going back every frame ran visibly faster. P29 played the whole match.
In P30 the sound stopped for good early on and the game hung after the results: the sound system's own bookkeeping got out of step
with the replays, its list of playing sounds broke, and the sound thread went round it forever, taking the whole game with it.

The new build (patch 0027) leaves the sound system's own handles alone when going back, which should keep its list whole.

## Run 21: P31 and P32 (the same test at full speed, then every frame)

The same as run 20, two sessions of about 5 minutes. Get the newest build (Actions, newest green run on
`claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0027-smash4-rollback-untracked-sound-handles.patch` too. The
files `P31_sync_every4.bat` and `P32_sync.bat` come with it (or unzip `Phase2_run21_bat_files.zip` into the folder with the new
`Cemu.exe`). Keep `P1_smash4_checksums.log` in Cemu's log folder.

1. Double-click `P31_sync_every4.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle 64**, you as DK
   vs a level 9 CPU Mario. Once it starts, don't touch the controller. From about 4 seconds in, the game goes back every 4th frame.
2. Let it play through the victory screen and the results back to the main menu, wait about a minute, close Cemu.
3. Double-click `P32_sync.bat` and do the same match again (every frame). **Listen**: does the sound keep going all match? Let it go
   back to the main menu.
4. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump. **If it freezes for more than a
   minute:** close Cemu (Task Manager if needed). Then go on with the next step.

**Send back:** every `P31_` and `P32_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, any `smash4_dump_`,
`smash4_rbdiff_` or `smash4_crash_` files), zipped, and what you saw and heard in both.

**What it decides:**
- Whether the sound keeps going for the whole every-frame test, and the game gets back to the menus.

## Results: run 21 (P31 and P32), 2026-12-01

The sound now plays the whole match and the game gets back to the menus, even going back every frame. But once the game started
going back it played too fast (the new build had stopped it waiting for the screen at all, and on a 160 Hz display nothing else
held it back), and the effects still stayed on screen.

The new build (patch 0028) keeps the match at its normal speed whatever the display, and removes an effect properly before going
back past the moment it appeared, so it can't stay on screen.

## Run 22: P33 and P34 (the same test at full speed, then every frame)

The same as run 21, two sessions of about 5 minutes. Get the newest build (Actions, newest green run on
`claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0028-smash4-rollback-live-pacing-effect-kill.patch` too. The
files `P33_sync_every4.bat` and `P34_sync.bat` come with it (or unzip `Phase2_run22_bat_files.zip` into the folder with the new
`Cemu.exe`). Keep `P1_smash4_checksums.log` in Cemu's log folder.

1. Double-click `P33_sync_every4.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle 64**, you as DK
   vs a level 9 CPU Mario. Once it starts, don't touch the controller. From about 4 seconds in, the game goes back every 4th frame:
   **watch the effects** (dust, wind, shield hits: do they go away as in a normal match?) and the speed (it should look normal).
2. Let it play through the victory screen and the results back to the main menu, wait about a minute, close Cemu.
3. Double-click `P34_sync.bat` and do the same match again (every frame): **say how smooth it looks** and whether the speed is normal.
4. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump. **If it freezes for more than a
   minute:** close Cemu (Task Manager if needed). Then go on with the next step.

**Send back:** every `P33_` and `P34_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, any `smash4_dump_`,
`smash4_rbdiff_` or `smash4_crash_` files), zipped, and what you saw and heard in both.

**What it decides:**
- Whether the match runs at its normal speed while going back (60 game frames a second on any display).
- Whether the effects that stayed are gone.

## Results: run 22 (P33), 2026-12-01

P33 crashed after about 6 seconds. The new way of removing effects before going back left some of the game's memory half changed,
and the game tripped over it right after the step back.

The new build (patch 0029) puts that memory back too. In case something else is at fault, this run has two extra test files that
each turn one of the previous build's two changes off.

## Run 23: P35, P36, and if needed P37 and P38

The same match as before. Get the newest build (Actions, newest green run on `claude/msc-c-moveset-code-rbda9p`);
`patches-applied.txt` must list `0029-smash4-rollback-undo-kill-writes.patch` too. The files `P35_sync_every4.bat`, `P36_sync.bat`,
`P37_bisect_no_fxkill.bat` and `P38_bisect_no_pace.bat` come with it (or unzip `Phase2_run23_bat_files.zip` into the folder with the new
`Cemu.exe`). Keep `P1_smash4_checksums.log` in Cemu's log folder.

1. Double-click `P35_sync_every4.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle 64**, you as DK
   vs a level 9 CPU Mario. Once it starts, don't touch the controller. It goes back every 4th frame: **watch the effects** and the
   speed (it should look normal). Let it play through the results back to the main menu, wait about a minute, close Cemu.
2. Double-click `P36_sync.bat` and do the same match again (every frame): **say how smooth it looks** and whether the speed is normal.
3. **Only if P35 or P36 crashed or froze:** do the same match with `P37_bisect_no_fxkill.bat`, then with `P38_bisect_no_pace.bat`.
4. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump. **If it freezes for more than a
   minute:** close Cemu (Task Manager if needed). Then go on with the next step.

**Send back:** every `P35_` to `P38_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, any `smash4_dump_`,
`smash4_rbdiff_` or `smash4_crash_` files), zipped, and what you saw and heard in each.

**What it decides:**
- Whether the match runs at normal speed with the effects behaving, at every 4th frame and every frame.
- If not, which of the previous build's two changes is at fault (P37 / P38).

## Results: run 23 (P35 and P36), 2026-12-01

Both played the whole match without a crash. But going back every frame (P36), the screen almost never updated: the game was
drawing each new frame at the very moment it went back, and the build threw the drawing away as if it were a replay. The effects
still stay on screen.

The new build (patch 0030) remembers which frame each drawing belongs to, so only replays are thrown away, and logs more about
the effects.

## Run 24: P39, P40, and if needed P41

The same match as before. Get the newest build (Actions, newest green run on `claude/msc-c-moveset-code-rbda9p`);
`patches-applied.txt` must list `0030-smash4-rollback-presents-follow-kick.patch` too. The files `P39_sync_every4.bat`, `P40_sync.bat`
and `P41_bisect_present_all.bat` come with it (or unzip `Phase2_run24_bat_files.zip` into the folder with the new `Cemu.exe`). Keep
`P1_smash4_checksums.log` in Cemu's log folder.

1. Double-click `P39_sync_every4.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle 64**, you as DK
   vs a level 9 CPU Mario. Once it starts, don't touch the controller. Let it play through the results back to the main menu, wait
   about a minute, close Cemu.
2. Double-click `P40_sync.bat` and do the same match again (every frame): **say whether you see the match now, how smooth it looks,
   and whether the speed is normal**.
3. **Only if P40 still shows almost nothing:** do the same match with `P41_bisect_present_all.bat`.
4. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump. **If it freezes for more than a
   minute:** close Cemu (Task Manager if needed). Then go on with the next step.

**Send back:** every `P39_` to `P41_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, any `smash4_dump_`,
`smash4_rbdiff_` or `smash4_crash_` files), zipped, and what you saw and heard in each, including which effects stay.

**What it decides:**
- Whether going back every frame shows the match smoothly at normal speed.
- What the effect library still holds while effects stay (the logs).

## Results: run 24 (P39), 2026-12-01

The replays stayed exact, but the sound died at about 40 seconds, the game froze after the time-out, and going back got slow
again. Two older mistakes showed up together: the build had stopped recognising most of the fighters' sounds when replaying, so
every replay started its sounds anew until there were none left; and the previous build made each step back wait for the screen
while it drew the newest frame.

The new build (patch 0031) recognises the replayed sounds again, and draws the newest frame without making the step back wait for it.

## Run 25: P42 and P43 (the same test at full speed, then every frame)

The same as before, two sessions of about 5 minutes. Get the newest build (Actions, newest green run on
`claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0031-smash4-rollback-handle-words-wait-state.patch` too. The files
`P42_sync_every4.bat` and `P43_sync.bat` come with it (or unzip `Phase2_run25_bat_files.zip` into the folder with the new `Cemu.exe`).
Keep `P1_smash4_checksums.log` in Cemu's log folder.

1. Double-click `P42_sync_every4.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle 64**, you as DK
   vs a level 9 CPU Mario. Once it starts, don't touch the controller. **Listen**: does the sound last the whole match, sounds once
   each? Let it play through the results back to the main menu, wait about a minute, close Cemu.
2. Double-click `P43_sync.bat` and do the same match again (every frame): **say whether you see the match, how smooth it looks, the
   speed, and the sound**.
3. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump. **If it freezes for more than a
   minute:** close Cemu (Task Manager if needed). Then go on with the next step.

**Send back:** every `P42_` and `P43_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, any `smash4_dump_`,
`smash4_rbdiff_` or `smash4_crash_` files), zipped, and what you saw and heard in both.

**What it decides:**
- Whether the sound lasts and the game gets back to the menus, at every 4th frame and every frame.
- Whether going back every frame shows the match smoothly at normal speed.

## Results: run 25 (P42), 2026-12-02

The replays stayed exact, but the sound effects died within seconds and all sound at about 37 seconds, the picture was choppy, and
the game froze right after the match ended. The build drew the newest frame while it was going back, reading memory it had just
turned back; and its last step back, right at the end of the match, replayed the moment the results screen started loading.

The new build (patch 0032) finishes drawing the newest frame before going back, and never goes back past the moment the game
starts loading.

## Run 26: P44 and P45 (the same test at full speed, then every frame)

The same as before, two sessions of about 5 minutes (P43 isn't needed any more). Get the newest build (Actions, newest green run on
`claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0032-smash4-rollback-live-render-first-no-loading.patch` too. The
files `P44_sync_every4.bat` and `P45_sync.bat` come with it (or unzip `Phase2_run26_bat_files.zip` into the folder with the new
`Cemu.exe`). Keep `P1_smash4_checksums.log` in Cemu's log folder.

1. Double-click `P44_sync_every4.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle 64**, you as DK
   vs a level 9 CPU Mario. Once it starts, don't touch the controller. **Listen** (does the sound last the whole match?) and **watch**
   (smooth? normal speed?). Let it play through the results back to the main menu, wait about a minute, close Cemu.
2. Double-click `P45_sync.bat` and do the same match again (every frame): the same questions.
3. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump. **If it freezes for more than a
   minute:** close Cemu (Task Manager if needed). Then go on with the next step.

**Send back:** every `P44_` and `P45_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, any `smash4_dump_`,
`smash4_rbdiff_` or `smash4_crash_` files), zipped, and what you saw and heard in both.

**What it decides:**
- Whether the sound lasts, the play is smooth, and the game gets to the results and back to the menus, at every 4th frame and every frame.

## Results: run 26 (P44, P45), 2026-12-02

Both ran at full speed with the sound right and no effect staying, and both got through the results screen and back to the menu.
But the build's new rule (don't go back past the game's loading) tripped on every frame, so it never went back at all: this was the
game without rollbacks. The small drop every 10 seconds was the build's own check of which thread writes what, which it repeated
every 600 frames.

The new build (patch 0033) only counts real file loading (the game opening, reading or writing a file), makes that check much
cheaper, and keeps 0032's fix (draw the newest frame before going back), which this run couldn't test.

## Run 27: P46 and P47 (the same test at full speed, then every frame)

The same as before, two sessions of about 5 minutes. Get the newest build (Actions, newest green run on
`claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0033-smash4-rollback-file-commands-cheap-attribution.patch`
too. The files `P46_sync_every4.bat` and `P47_sync.bat` come with it (or unzip `Phase2_run27_bat_files.zip` into the folder with the
new `Cemu.exe`). Keep `P1_smash4_checksums.log` in Cemu's log folder.

1. Double-click `P46_sync_every4.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle 64**, you as DK
   vs a level 9 CPU Mario. Once it starts, don't touch the controller. **Listen** (does the sound last the whole match?) and **watch**
   (smooth? normal speed? any drop every 10 seconds? do effects stay?). Let it play through the results back to the main menu, wait
   about a minute, close Cemu.
2. Double-click `P47_sync.bat` and do the same match again (every frame): the same questions.
3. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump. **If it freezes for more than a
   minute:** close Cemu (Task Manager if needed). Then go on with the next step.

**Send back:** every `P46_` and `P47_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, any `smash4_dump_`,
`smash4_rbdiff_` or `smash4_crash_` files), zipped, and what you saw and heard in both.

**What it decides:**
- Whether rollbacks run again in the battle, and with them whether the sound lasts, the play is smooth, and the game gets to the
  results and back to the menus, at every 4th frame and every frame.
- Whether the drop every 10 seconds is gone.

## Results: run 27 (P46, P47), 2026-12-02

The build went back again (891 and 3557 times), the replays stayed exact, the sound lasted the whole match, both got back to the
menu, and the drop every 10 seconds was gone. But it ran at half speed (P46) and a third (P47): before each step back the build
waited for the newest frame to be drawn, looked for the wrong sign that it was, and so always waited its full 50 ms. The repeated
sounds came from the game starting its sounds through a short-lived handle that the build didn't follow, so each replayed frame
played its sounds again. The effects that stay aren't fixed yet.

The new build (patch 0034) looks for the right sign (and never waits more than 20 ms), and gives a replayed frame's sound its first
play's voice back instead of playing it again.

## Run 28: P48, P49 and P50 (full speed, every frame, then without the effect kills)

The same as before, three sessions of about 5 minutes. Get the newest build (Actions, newest green run on
`claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0034-smash4-rollback-render-wait-queue-stack-sound.patch` too.
The files `P48_sync_every4.bat`, `P49_sync.bat` and `P50_bisect_no_fxkill.bat` come with it (or unzip `Phase2_run28_bat_files.zip`
into the folder with the new `Cemu.exe`). Keep `P1_smash4_checksums.log` in Cemu's log folder.

1. Double-click `P48_sync_every4.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle 64**, you as DK
   vs a level 9 CPU Mario. Once it starts, don't touch the controller. **Listen** (does the sound last? any sound played twice?) and
   **watch** (normal speed? smooth? effects that stay, pop in and out, or flash a colour?). Let it play through the results back to
   the main menu, wait about a minute, close Cemu.
2. Double-click `P49_sync.bat` and do the same match again (every frame): the same questions.
3. Double-click `P50_bisect_no_fxkill.bat` and do the same match again (every 4th frame, effects not killed before a step back): the
   same questions, above all about the effects.
4. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump. **If it freezes for more than a
   minute:** close Cemu (Task Manager if needed). Then go on with the next step.

**Send back:** every `P48_`, `P49_` and `P50_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, any `smash4_dump_`,
`smash4_rbdiff_` or `smash4_crash_` files), zipped, and what you saw and heard in each.

**What it decides:**
- Whether the game keeps its speed with rollbacks (P48 near full speed, P49 as close as it gets) and the sounds play once.
- Whether killing the effects a step back takes back causes the popping and the colour flashes (P50 against P48), and whether the
  effects that stay come with or without the kills.

## Results: run 28 (P48, P49, P50), 2026-12-02

All three stayed exact and got back to the menu, but they ran slower than full speed for most of the match, every sound played
twice, and the effects stayed, with or without the build killing them first (P50), so the killing isn't what makes them stay. The
build waited for the newest frame to be drawn and shown before going back, and the showing part waits for the screen; the sounds
the build followed weren't the fighters' sounds at all.

The new build (patch 0035) only waits until the newest frame is drawn (not until the screen shows it), silences a sound that a
replayed frame starts a second time, and follows the game's drawing lists to find what keeps drawing the effects.

## Run 29: P51 and P52 (the same test at full speed, then every frame)

The same as before, two sessions of about 5 minutes. Get the newest build (Actions, newest green run on
`claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0035-smash4-rollback-render-present-ax-repeats.patch` too.
The files `P51_sync_every4.bat` and `P52_sync.bat` come with it (or unzip `Phase2_run29_bat_files.zip` into the folder with the new
`Cemu.exe`). Keep `P1_smash4_checksums.log` in Cemu's log folder.

1. Double-click `P51_sync_every4.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle 64**, you as DK
   vs a level 9 CPU Mario. Once it starts, don't touch the controller. **Listen** (any sound played twice? any sound missing or cut
   short?) and **watch** (full speed from the start? effects that stay or flash?). Let it play through the results back to the
   main menu, wait about a minute, close Cemu.
2. Double-click `P52_sync.bat` and do the same match again (every frame): the same questions.
3. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump. **If it freezes for more than a
   minute:** close Cemu (Task Manager if needed). Then go on with the next step.

**Send back:** every `P51_` and `P52_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, any `smash4_dump_`,
`smash4_rbdiff_` or `smash4_crash_` files), zipped, and what you saw and heard in both.

**What it decides:**
- Whether the game keeps full speed with rollbacks, whether the repeated sounds are gone (and no sound goes missing).
- What keeps drawing the effects that stay (the new lines in `smash4_probe.log`).

## Results: run 29 (P51, P52), 2026-12-02

Both stayed exact and got back to the menu, but the two new fixes never kicked in: the game doesn't start its sounds the way the
build watched for, and the render thread never does the step the new wait looked for. So the speed, the repeated sounds and the
stuck effects were as before. The build also showed that the game's drawing lists aren't what keeps the stuck effects on screen.

The new build (patch 0036) doesn't try another fix blind: it records how the game's sound engine talks to the system, what the
render thread is waiting on, and how much the game draws, and one session tests turning off the replayed frames' sound commands.

## Run 30: P53, P54 and P55 (rollbacks, no rollbacks, and a sound test)

Three sessions of about 5 minutes. Get the newest build (Actions, newest green run on `claude/msc-c-moveset-code-rbda9p`);
`patches-applied.txt` must list `0036-smash4-rollback-measure-calls-sound-commands.patch` too. The files `P53_sync_every4.bat`,
`P54_baseline_no_rollback.bat` and `P55_test_no_rerun_sound.bat` come with it (or unzip `Phase2_run30_bat_files.zip` into the folder
with the new `Cemu.exe`). Keep `P1_smash4_checksums.log` in Cemu's log folder.

1. Double-click `P53_sync_every4.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle 64**, you as DK
   vs a level 9 CPU Mario. Once it starts, don't touch the controller. Let it play through the results back to the main menu, wait
   about a minute, close Cemu. (It should look and sound like P51.)
2. Double-click `P54_baseline_no_rollback.bat` and do the same match again (no rollbacks: it should look and sound normal).
3. Double-click `P55_test_no_rerun_sound.bat` and do the same match again. **Listen**: are sounds still played twice? Is any sound
   missing, cut short, or stuck (a sound that goes on and on)?
4. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump. **If it freezes for more than a
   minute:** close Cemu (Task Manager if needed). Then go on with the next step.

**Send back:** every `P53_`, `P54_` and `P55_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, any `smash4_dump_`,
`smash4_rbdiff_` or `smash4_crash_` files), zipped, and what you heard in P55 (and anything odd in the others).

**What it decides:**
- How the game's sounds reach the system and whether the replayed frames' sound commands are what repeats them (P55).
- What the render thread waits on while the build waits for it, and which thread shows the frames.
- Whether the stuck effects come from extra draws or from stale picture data (P53's draw counts against P54's).

## Results: run 30 (P53, P54), 2026-12-02

P53 crashed about 14 seconds into the match, with no report from the build or from Cemu. P54 (no rollbacks) ran to the end
normally, so the crash comes with the rollbacks. P53's first 10 seconds of records did come in: the game's sound engine mixes its
sounds itself (so a repeated sound has to be stopped inside it), and the render thread waits at the start of each frame for the part
of the game that sends frames to the screen.

The new build (patch 0037) makes the new measurements safer, catches more kinds of crash with a dump file, and counts the drawing
of the live picture apart from the replayed frames'. P54 stays as the comparison, so run 31 has two sessions.

## Run 31: P56 and P57 (rollbacks with the counts, and a sound test)

About 5 minutes each. Get the newest build (Actions, newest green run on `claude/msc-c-moveset-code-rbda9p`);
`patches-applied.txt` must list `0037-smash4-rollback-safe-measurements-crash-reports.patch` too. The files `P56_sync_every4.bat` and
`P57_test_no_rerun_sound.bat` come with it (or unzip `Phase2_run31_bat_files.zip` into the folder with the new `Cemu.exe`). Keep
`P1_smash4_checksums.log` in Cemu's log folder.

1. Double-click `P56_sync_every4.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle 64**, you as DK
   vs a level 9 CPU Mario. Once it starts, don't touch the controller. Let it play through the results back to the main menu, wait
   about a minute, close Cemu.
2. Double-click `P57_test_no_rerun_sound.bat` and do the same match again. **Listen**: are sounds still played twice? Is any sound
   missing, cut short, or stuck (a sound that goes on and on)?
3. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump. Also open `%LOCALAPPDATA%\CemuSmash4Dumps`
   (paste it into Explorer's address bar) and send any file in it. **If it freezes for more than a minute:** close Cemu (Task Manager
   if needed). Then go on with the next step.

**Send back:** every `P56_` and `P57_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, any `smash4_dump_`,
`smash4_rbdiff_` or `smash4_crash_` files), any file in `%LOCALAPPDATA%\CemuSmash4Dumps`, zipped, and what you heard in P57 (and
anything odd in P56).

**What it decides:**
- Whether the replayed frames' sound commands are what repeats the sounds (P57), and what the render thread waits on.
- Whether the stuck effects come from extra draws (P56's live draws against P54's).
- If anything crashes again, where (the report and the dump).

## Results: run 31 (P56, P57), 2026-12-02

Both ran to the end in sync without a crash. In P57, where the replayed frames' sound commands were thrown away, the sound was
right: nothing played twice, nothing was cut short or stuck. The drawing counts showed that the picture draws the same as without
rollbacks; only the replayed frames' own drawing work (which goes straight to the graphics chip) comes on top.

The new build (patch 0038) throws away the replayed frames' sound commands by default (keeping any that differ, for when a real
online rollback corrects a guess), and skips the replayed frames' own drawing work, which may be what keeps the stuck effects.

## Run 32: P58 and P59 (the same test at full speed, then every frame)

Two sessions of about 5 minutes. Get the newest build (Actions, newest green run on `claude/msc-c-moveset-code-rbda9p`);
`patches-applied.txt` must list `0038-smash4-rollback-rerun-sound-draws-dropped.patch` too. The files `P58_sync_every4.bat` and
`P59_sync.bat` come with it (or unzip `Phase2_run32_bat_files.zip` into the folder with the new `Cemu.exe`). Keep
`P1_smash4_checksums.log` in Cemu's log folder.

1. Double-click `P58_sync_every4.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle 64**, you as DK
   vs a level 9 CPU Mario. Once it starts, don't touch the controller. **Listen** (any sound twice, missing, cut short or stuck?) and
   **watch** (do effects still get stuck or change colour? any effect missing or flickering?). Let it play through the results back
   to the main menu, wait about a minute, close Cemu.
2. Double-click `P59_sync.bat` and do the same match again (every frame): the same questions.
3. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump; also send any file in
   `%LOCALAPPDATA%\CemuSmash4Dumps`. **If it freezes for more than a minute:** close Cemu (Task Manager if needed). Then go on.

**Send back:** every `P58_` and `P59_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, any `smash4_dump_`,
`smash4_rbdiff_` or `smash4_crash_` files), zipped, and what you saw and heard in both.

**What it decides:**
- Whether the sound stays right by default (and at every frame).
- Whether skipping the replayed frames' own drawing work fixes the stuck and colour-changing effects.

## Results: run 32 (P58, P59), 2026-12-02

P58 sounded right but its effects were as before. P59 repeated sounds, ran slow, and crashed at the same point as P53: the music's
next piece was being read from the disc when the build went back past the moment it was asked for, and the music player asked again
while the first read was still going.

The new build (patch 0039) never goes back past a music read, throws away every replayed frame's sound commands in this test, and
measures more about the effects and the speed.

## Run 33: P60 and P61 (the same test at full speed, then every frame)

Two sessions of about 5 minutes. Get the newest build (Actions, newest green run on `claude/msc-c-moveset-code-rbda9p`);
`patches-applied.txt` must list `0039-smash4-rollback-stream-reads-sound-match-draw-wait.patch` too. The files `P60_sync_every4.bat`
and `P61_sync.bat` come with it (or unzip `Phase2_run33_bat_files.zip` into the folder with the new `Cemu.exe`). Keep
`P1_smash4_checksums.log` in Cemu's log folder.

1. Double-click `P60_sync_every4.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle 64**, you as DK
   vs a level 9 CPU Mario. Once it starts, don't touch the controller. **Listen** (any sound twice, missing, cut short or stuck? the
   music?) and **watch** (effects stuck or changing colour? speed?). Let it play through the results back to the main menu, wait
   about a minute, close Cemu.
2. Double-click `P61_sync.bat` and do the same match again (every frame): the same questions.
3. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump; also send any file in
   `%LOCALAPPDATA%\CemuSmash4Dumps`. **If it freezes for more than a minute:** close Cemu (Task Manager if needed). Then go on.

**Send back:** every `P60_` and `P61_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, any `smash4_dump_`,
`smash4_rbdiff_` or `smash4_crash_` files), zipped, and what you saw and heard in both.

**What it decides:**
- Whether P61 gets past frame 852 now, and whether the sound is right at every frame.
- Where the effects that stay come from (the display lists' and the GPU's counts), and how much time a later rollback point would save.

## Results: run 33 (P60, P61), 2026-12-02

Both ran to the end without crashing, and the sound was right in both. Both were slower than they should be at first (P60 for
about 39 seconds, P61 for about 16): while the build replayed frames, some of the replayed frames still put a picture on the screen,
and each one waited for the screen's next refresh. The effects were as before.

The new build (patch 0040) shows a picture only once per frame drawn, compares the replayed sounds more carefully (P61's check found
sounds that weren't really new), and tests one explanation for the stuck effects directly: drawing from effect memory that going
back had freed.

## Run 34: P62, P63 and P64 (every 4th frame, every frame, and every 4th frame with the effects test off)

Three sessions of about 5 minutes. Get the newest build (Actions, newest green run on `claude/msc-c-moveset-code-rbda9p`);
`patches-applied.txt` must list `0040-smash4-rollback-presents-per-render-sound-union-fx-free-binds.patch` too. The files
`P62_sync_every4.bat`, `P63_sync.bat` and `P64_sync_every4_fx_count.bat` come with it (or unzip `Phase2_run34_bat_files.zip` into
the folder with the new `Cemu.exe`). Keep `P1_smash4_checksums.log` in Cemu's log folder.

1. Double-click `P62_sync_every4.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle 64**, you as DK
   vs a level 9 CPU Mario. Once it starts, don't touch the controller. **Watch** (effects stuck or changing colour? any effect missing
   or flickering? is the speed right from the start?) and **listen** (any sound twice, missing or cut short?). Let it play through the
   results back to the main menu, wait about a minute, close Cemu.
2. Double-click `P63_sync.bat` and do the same match again (every frame): the same questions.
3. Double-click `P64_sync_every4_fx_count.bat` and do the same match again (as P62, with the effects test only counting): do the
   effects look different from P62?
4. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump; also send any file in
   `%LOCALAPPDATA%\CemuSmash4Dumps`. **If it freezes for more than a minute:** close Cemu (Task Manager if needed). Then go on.

**Send back:** every `P62_`, `P63_` and `P64_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, any `smash4_dump_`,
`smash4_rbdiff_` or `smash4_crash_` files), zipped, and what you saw and heard in each.

**What it decides:**
- Whether the speed is right from the start, at every 4th frame and at every frame.
- Whether the replayed frames' sound check finds nothing new at every frame.
- Whether the stuck effects come from drawing with effect memory a rollback freed (P62 against P64).

## Results: run 34 (P62, P63, P64), 2026-12-02

All three ran at full speed from the start, the sound was right and the results screen and menu were reached. The effects still got
stuck (more in P63) and some flashed red, green or blue; P64 looked the same as P62. The effects test in that build never ran: it
read the effect memory's list of free pieces from the wrong place and found none, so it had nothing to skip. Your note helps: stuck
effects lighting up when DK charges or rolls means they're drawn again whenever new effects are made.

The new build (patch 0041) fixes that test, adds a second one (the GPU's own particle data that Cemu keeps outside the game's memory),
and has a switch that hides the GPU's particles altogether, to tell whether the stuck effects are those.

## Run 35: P65, P66, P67 and P68 (the effect tests on, every frame, the tests only counting, no GPU particles)

Four sessions of about 5 minutes. Get the newest build (Actions, newest green run on `claude/msc-c-moveset-code-rbda9p`);
`patches-applied.txt` must list `0041-smash4-rollback-fx-free-chain-streamout-data.patch` too. The files `P65_sync_every4.bat`,
`P66_sync.bat`, `P67_sync_every4_fx_count.bat` and `P68_sync_every4_no_gpu_particles.bat` come with it (or unzip
`Phase2_run35_bat_files.zip` into the folder with the new `Cemu.exe`). Keep `P1_smash4_checksums.log` in Cemu's log folder.

1. Double-click `P65_sync_every4.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle 64**, you as DK
   vs a level 9 CPU Mario. Once it starts, don't touch the controller. **Watch** the effects: do any get stuck or flash colours? Which
   ones (dust, landing, shield hit, wind, the KO effect)? Are any effects missing or cut short that shouldn't be? **Listen** too. Let it
   play through the results back to the main menu, wait about a minute, close Cemu.
2. Double-click `P66_sync.bat` and do the same match again (every frame): the same questions.
3. Double-click `P67_sync_every4_fx_count.bat` (as P65, with the effect tests only counting): do the effects look like P62's, or like P65's?
4. Double-click `P68_sync_every4_no_gpu_particles.bat` (as P65, with the GPU's particles not drawn at all, so some effects will be
   missing on purpose): **do any effects still get stuck?** Which effects are missing?
5. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump; also send any file in
   `%LOCALAPPDATA%\CemuSmash4Dumps`. **If it freezes for more than a minute:** close Cemu (Task Manager if needed). Then go on.

**Send back:** every `P65_`, `P66_`, `P67_` and `P68_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, any
`smash4_dump_`, `smash4_rbdiff_` or `smash4_crash_` files), zipped, and what you saw and heard in each.

**What it decides:**
- Whether drawing from effect memory the game had freed is what leaves effects on screen (P65 against P67).
- Whether the stuck effects are the GPU's particles at all (P68).
- Whether the fixes hold at every frame (P66).

## Results: run 35 (P65, P66, P67, P68), 2026-12-02

All four ran at full speed with the sound right and reached the results screen and the menu, but the effects still got stuck and
flashed colours in all of them (more in P66, the KO effect too), and P68 (no GPU particles) looked the same as P65 and P67. Both ideas
behind that build are ruled out: the effects aren't drawn from memory the game had freed, and they aren't the GPU's particles. The logs
do show that when a frame is played again, the camera comes out very slightly different, and the effect library copies the camera
every frame. The new build (patch 0042) takes the next step: it records the memory at four moments of the match, so a run with
rollbacks can be compared with one without, byte by byte, to see exactly which memory a rollback leaves different.

## Run 36: P69, P70, P71 and P72 (no rollback, every 4th frame, every frame, no rollback again; memory recorded)

Four sessions of about 5 minutes, **in this order** (each of P70 - P72 reads the files an earlier one wrote). Get the newest build
(Actions, newest green run on `claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list
`0042-smash4-rollback-memory-dumps-locked-cache.patch` too. The files `P69_baseline_memory.bat`, `P70_sync_every4_memory.bat`,
`P71_sync_memory.bat` and `P72_baseline_memory_again.bat` come with it (or unzip `Phase2_run36_bat_files.zip` into the folder with the
new `Cemu.exe`). Keep `P1_smash4_checksums.log` in Cemu's log folder.

1. Double-click `P69_baseline_memory.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle 64**, you as
   DK vs a level 9 CPU Mario. Once it starts, don't touch the controller. No rollbacks here: effects should look normal. Let it play
   through the results back to the main menu, wait about a minute, close Cemu. The window should list four
   `P69_smash4_fxpages_s1_f....bin` files.
2. Double-click `P70_sync_every4_memory.bat` and do the same match again (a rollback every 4th frame): do the effects get stuck as in
   P65? It stops with a message if P69's files aren't there.
3. Double-click `P71_sync_memory.bat` (every frame): the same.
4. Double-click `P72_baseline_memory_again.bat` (no rollback again): do the effects look normal?
5. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump; also send any file in
   `%LOCALAPPDATA%\CemuSmash4Dumps`. **If it freezes for more than a minute:** close Cemu (Task Manager if needed). Then go on.

**Send back:** every `P69_`, `P70_`, `P71_` and `P72_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, the
`smash4_fxpages_` files, about 1 MB each, and any `smash4_dump_`, `smash4_rbdiff_` or `smash4_crash_` files), zipped, and what you saw
in each.

**What it decides:**
- Which memory a rollback leaves different from a run without rollbacks, page by page and byte by byte (P70 and P71 against P69),
  beyond what differs between two runs without rollbacks anyway (P69 against P72).
- Whether the game keeps anything in the locked caches across frames (outside the snapshot).

## Results: run 36 (P69, P70, P71, P72), 2026-12-02

All four ran and recorded the memory at the four moments. Two runs without rollbacks turned out to differ from each other almost as
much as a run with rollbacks does (timing), so most of what the files recorded is noise; the part that only rollbacks change is
small but grows during the match, mostly in the effects' memory. Two findings: the effects' memory gets more and more fragmented
with rollbacks, and with a rollback every frame (P71, like P66) the game's clean-up of finished models and effects was almost never
done; that was a bug in the rollback code (fixed now) and fits P66's extra stuck effects, like the KO effect. The new build (patch
0043) fixes it, records only what rollbacks change (P69 and P72 tell it what to ignore), and follows a few suspect values every frame.

## Run 37: P73, P74 and P75 (every 4th frame, every frame, no rollback; memory recorded without the noise)

Three sessions of about 5 minutes, **in this order**. Get the newest build (Actions, newest green run on
`claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0043-smash4-rollback-teardown-tag-dump-mask-word-trace.patch`
too. The files `P73_sync_every4_masked.bat`, `P74_sync_masked.bat` and `P75_baseline_trace.bat` come with it (or unzip
`Phase2_run37_bat_files.zip` into the folder with the new `Cemu.exe`). Keep `P1_smash4_checksums.log` and **all the `P69_` and `P72_`
files** in Cemu's log folder: these sessions compare themselves with them (each stops with a message if they're missing).

1. Double-click `P73_sync_every4_masked.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle 64**, you
   as DK vs a level 9 CPU Mario. Once it starts, don't touch the controller. **Watch** the effects: do they still get stuck and flash
   colours as in P65 / P70? Let it play through the results back to the main menu, wait about a minute, close Cemu.
2. Double-click `P74_sync_masked.bat` (a rollback every frame) and do the same match. **Compare with P66 / P71:** are there fewer stuck
   effects now? Does the blast-zone KO effect still stay?
3. Double-click `P75_baseline_trace.bat` (no rollback): effects should look normal.
4. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump; also send any file in
   `%LOCALAPPDATA%\CemuSmash4Dumps`. **If it freezes for more than a minute:** close Cemu (Task Manager if needed). Then go on.

**Send back:** every `P73_`, `P74_` and `P75_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, the `smash4_fxpages_`
files, and any `smash4_dump_`, `smash4_rbdiff_` or `smash4_crash_` files), zipped, and what you saw in each, P74 against P66 above all.

**What it decides:**
- Whether a rollback every frame still leaves more effects stuck than one every 4th frame (the fix in P74).
- The bytes of every page only rollbacks change (P73 / P74), and the same pages without rollbacks (P75).
- The frame where the effect-library word, the effect heap and the camera first differ from a run without rollbacks (the FW lines).

## Results: run 37 (P73, P74, P75), 2026-12-03

All three ran. You saw no difference in the effects in P74 against the earlier every-frame tests. The files show why: the effects'
memory still fills up with rollbacks. When an effect ends, the game frees its memory a few frames later; the rollback code holds
such a free back and makes it later, and a free it made just before a rollback was taken back by that rollback, which put the
memory back as it was before, with nothing left to free it again. The effects' memory then keeps blocks of dead particles for good
(their bytes never change again), more with a rollback every frame. The camera is a frame ahead right after each rollback and back in
step the next frame, so it isn't the cause. The new build (patch 0044) frees those blocks again after the rollback, at the same
moment as without rollbacks, and has a second rule to try in P78.

## Run 38: P76, P77 and P78 (every 4th frame, every frame, every 4th frame with the second rule)

Three sessions of about 5 minutes, **in this order**. Get the newest build (Actions, newest green run on
`claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0044-smash4-rollback-held-frees-made-again.patch` too. The files
`P76_sync_every4_frees.bat`, `P77_sync_frees.bat` and `P78_sync_every4_safe.bat` come with it (or unzip `Phase2_run38_bat_files.zip`
into the folder with the new `Cemu.exe`). Keep `P1_smash4_checksums.log` and **all the `P69_` and `P72_` files** in Cemu's log
folder: these sessions compare themselves with them (each stops with a message if they're missing). The `P73_` - `P75_` files can go.

1. Double-click `P76_sync_every4_frees.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle 64**,
   you as DK vs a level 9 CPU Mario. Once it starts, don't touch the controller. **Watch** the effects: do any still get stuck, light
   up when DK charges or rolls, flash red / green / blue? Let it play through the results back to the main menu, wait about a minute,
   close Cemu.
2. Double-click `P77_sync_frees.bat` (a rollback every frame) and do the same match. Compare with P74: fewer stuck effects?
3. Double-click `P78_sync_every4_safe.bat` (every 4th frame, the second rule) and do the same match. Compare with P76.
4. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump; also send any file in
   `%LOCALAPPDATA%\CemuSmash4Dumps`. **If it freezes for more than a minute:** close Cemu (Task Manager if needed). Then go on.

**Send back:** every `P76_`, `P77_` and `P78_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, the `smash4_fxpages_`
files, and any `smash4_dump_`, `smash4_rbdiff_` or `smash4_crash_` files), zipped, and what you saw in each (stuck effects or not,
P76 against P73 and P77 against P74 above all).

**What it decides:**
- Whether the effects' memory stops filling up with rollbacks (P76 / P77 against P75's, through the traced words and the dumps).
- Whether the stuck effects go with it; if they stay in P76 but not in P78, they come from the model clean-ups instead.

## Results: run 38 (P76, P77, P78), 2026-12-03

All three ran. You saw no difference: the same stuck effects in P76 and P78, and P77 like P74. The files show the fix did its job:
the effects' memory now stays exactly as in the run without rollbacks. So the stuck effects don't come from that, nor from the
model clean-ups (P78 changed those and nothing changed on screen). The new build (patch 0045) looks at what the game actually draws:
it follows each effect draw's data from frame to frame and notes the draws whose data never changes, and it writes down every draw
of a few frames so they can be compared with a run without rollbacks. P81 tries one quick change on the graphics side.

## Run 39: P79, P80 and P81 (every 4th frame with the draws recorded, no rollback with the draws recorded, every 4th frame with the GPU cache read again)

Three sessions of about 5 minutes, **in this order**. Get the newest build (Actions, newest green run on
`claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0045-smash4-rollback-draw-buffers-followed.patch` too. The files
`P79_sync_every4_draws.bat`, `P80_baseline_draws.bat` and `P81_sync_every4_gpuflush.bat` come with it (or unzip
`Phase2_run39_bat_files.zip` into the folder with the new `Cemu.exe`). Keep `P1_smash4_checksums.log` and **all the `P69_` and `P72_`
files** in Cemu's log folder (each session stops with a message if they're missing). The `P76_` - `P78_` files can go.

1. Double-click `P79_sync_every4_draws.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle 64**,
   you as DK vs a level 9 CPU Mario. Once it starts, don't touch the controller. Note roughly **when** stuck effects appear (the
   match clock) and what they look like. Let it play through the results back to the main menu, wait about a minute, close Cemu.
2. Double-click `P80_baseline_draws.bat` (no rollback) and do the same match: effects should look normal.
3. Double-click `P81_sync_every4_gpuflush.bat` (every 4th frame) and do the same match. **Compare with P79:** are the stuck effects
   still there, fewer, or gone? It may run slower; say so if it does.
4. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump; also send any file in
   `%LOCALAPPDATA%\CemuSmash4Dumps`. **If it freezes for more than a minute:** close Cemu (Task Manager if needed). Then go on.

**Send back:** every `P79_`, `P80_` and `P81_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, the `smash4_fxpages_`
and `smash4_draws_` files, and any `smash4_dump_`, `smash4_rbdiff_` or `smash4_crash_` files), zipped, and what you saw in each
(P81 against P79 above all).

**What it decides:**
- Whether the stuck effects are drawn from the game's memory (draws whose data stays the same frame after frame in P79 and not in
  P80, with their addresses) or come from the graphics side.
- Whether reading the whole GPU cache again after each rollback (P81) changes them.

## Results: run 39 (P79, P80, P81), 2026-12-03

All three ran. You saw the first stuck effect about 4 seconds in (after DK lands from Mario's down throw), P81 no better than P78,
and P81 slower. The files answer the question: the run with rollbacks draws dozens of extra things every frame that the run
without rollbacks doesn't (39 more at 20 seconds, 103 at 40, 151 at 60), more and more over the match, starting right at the
first rollback (4 seconds in). They are leftover copies of models the effects use: made in a frame that a rollback then replayed,
forgotten by the game's restored memory, but still registered with the part of the game that draws. P81's change to the graphics
side did nothing because the problem isn't there. The new build (patch 0046) gets rid of those copies right before each rollback,
the same way the game itself does when a model goes away.

## Run 40: P82 and P83 (every 4th frame and every frame, with the leftover models removed)

Two sessions of about 5 minutes, **in this order**. Get the newest build (Actions, newest green run on
`claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0046-smash4-rollback-forgotten-render-data.patch` too. The
files `P82_sync_every4_orphans.bat` and `P83_sync_every1_orphans.bat` come with it (or unzip `Phase2_run40_bat_files.zip` into the
folder with the new `Cemu.exe`). Keep `P1_smash4_checksums.log` and **all the `P69_` and `P72_` files** in Cemu's log folder (each
session stops with a message if they're missing). The `P76_` - `P81_` files can go (P79 / P80 are already here).

1. Double-click `P82_sync_every4_orphans.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle 64**,
   you as DK vs a level 9 CPU Mario. Once it starts, don't touch the controller. **Watch the effects:** do any still get stuck
   (about 4 seconds in, after Mario's down throw, was the first one last time)? If some do, note roughly when and what they look
   like. Let it play through the results back to the main menu, wait about a minute, close Cemu.
2. Double-click `P83_sync_every1_orphans.bat` (a rollback every frame: slower) and do the same match. Same
   question: stuck effects or not, and when.
3. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump; also send any file in
   `%LOCALAPPDATA%\CemuSmash4Dumps`. **If it freezes for more than a minute:** close Cemu (Task Manager if needed). Then go on.

**Send back:** every `P82_` and `P83_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, the `smash4_fxpages_` and
`smash4_draws_` files, and any `smash4_dump_`, `smash4_rbdiff_` or `smash4_crash_` files), zipped, and what you saw in each.

**What it decides:**
- Whether removing the leftover models before each rollback ends the stuck effects (P82's and P83's draws should then match P80's).
- If some stay: which ones are left, from the draw records, and whether they belong to the models' other parts (counted in the log).

## Results: run 40 (P82, P83), 2026-12-03

Both ran, and you saw no difference. The files agree: the new step did remove leftovers before each rollback, but not the ones on
screen. The extra things drawn are exactly as many as in run 39 (from about 30 seconds on, to the draw), and every one of them is
frozen: same shape, same data, never updated. So the next build stops guessing and asks the memory directly: when it writes down
a frame's drawing, it also looks up which parts of the game's memory point at each extra item, and what points at those, so the
owner of the leftovers shows up by address. P85 does the same without rollbacks, to compare.

## Run 41: P84 and P85 (every 4th frame and no rollback, with the owners of what's drawn looked up)

Two sessions of about 5 minutes, **in this order**. Get the newest build (Actions, newest green run on
`claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0047-smash4-rollback-draw-owners-searched.patch` too. The
files `P84_sync_every4_refs.bat` and `P85_baseline_refs.bat` come with it (or unzip `Phase2_run41_bat_files.zip` into the folder with
the new `Cemu.exe`). Keep `P1_smash4_checksums.log` and **all the `P69_` and `P72_` files** in Cemu's log folder (each session stops
with a message if they're missing). The `P82_` and `P83_` files can go.

1. Double-click `P84_sync_every4_refs.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle 64**,
   you as DK vs a level 9 CPU Mario. Once it starts, don't touch the controller. At about 20, 40 and 60 seconds into the match the
   game may pause for a second or two while it searches its memory: that's expected. Let it play through the results back to the
   main menu, wait about a minute, close Cemu.
2. Double-click `P85_baseline_refs.bat` (no rollback) and do the same match. Same short pauses.
3. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump; also send any file in
   `%LOCALAPPDATA%\CemuSmash4Dumps`. **If it freezes for more than a minute:** close Cemu (Task Manager if needed). Then go on.

**Send back:** every `P84_` and `P85_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, the `smash4_fxpages_`,
`smash4_draws_` and `smash4_refs_` files, and any `smash4_dump_`, `smash4_rbdiff_` or `smash4_crash_` files), zipped, and anything
you noticed (the stuck effects will still be there: this build only looks).

**What it decides:**
- Which objects in the game's memory hold the extra things drawn (by address, with what kind of object each is), against the
  run without rollbacks.
- Whether the leftovers the previous build removed are still hooked up to the drawing side afterwards.


## Results: run 41 (P84, P85), 2026-12-03

Both ran. This time the files name the owner. When the game shows a model, it adds the model's pieces to the engine's draw lists
(its "scenes"); when it hides one, it asks the engine to take them out again, and only then deletes the model. In a frame that a
rollback takes back, a model can be shown and then forgotten by the rollback without ever being hidden: the previous build deleted
those forgotten models, but nothing took them out of the draw lists, which live in memory the rollback doesn't restore. So the engine
kept drawing them from what was left in memory, frozen: those are the stuck effects. The draw lists at that spot still point at
exactly the pieces the previous build deleted, and the frozen items lie right next to them. (The model that got new parts every 20
frames does that without rollbacks too: that's normal.)

## Run 42: P86, P87 and P88 (the forgotten pieces taken out of the draw lists)

Three sessions of about 5 minutes, **in this order**. Get the newest build (Actions, newest green run on
`claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0048-smash4-rollback-instances-out-of-scenes.patch` too. The
files `P86_sync_every4_unscene.bat`, `P87_baseline_scenes.bat` and `P88_sync_every1_unscene.bat` come with it (or unzip
`Phase2_run42_bat_files.zip` into the folder with the new `Cemu.exe`). Keep `P1_smash4_checksums.log` and **all the `P69_` and `P72_`
files** in Cemu's log folder (each session stops with a message if they're missing). The `P84_` and `P85_` files can go.

1. Double-click `P86_sync_every4_unscene.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle 64**,
   you as DK vs a level 9 CPU Mario. Once it starts, don't touch the controller. At about 20, 40 and 60 seconds into the match the
   game may pause for a second or two while it searches its memory: that's expected. **Watch for the stuck effects** (the first one
   used to appear about 4 seconds in, after DK lands from Mario's down throw). Let it play through the results back to the main
   menu, wait about a minute, close Cemu.
2. Double-click `P87_baseline_scenes.bat` (no rollback) and do the same match.
3. Double-click `P88_sync_every1_unscene.bat` (a rollback every frame: slower) and do the same match. Watch for stuck effects
   again.
4. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump; also send any file in
   `%LOCALAPPDATA%\CemuSmash4Dumps`. **If it freezes for more than a minute:** close Cemu (Task Manager if needed). Then go on.

**Send back:** every `P86_`, `P87_` and `P88_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, the `smash4_fxpages_`,
`smash4_draws_` and `smash4_refs_` files, and any `smash4_dump_`, `smash4_rbdiff_` or `smash4_crash_` files), zipped, and what you
saw: whether any effect still got stuck in P86 or P88, and when.

**What it decides:**
- Whether taking the forgotten pieces out of the draw lists ends the stuck effects: P86's draws should then match P85's and P87's
  (about 137000 a window, not 150000 - 237000), and the draw lists stay the same size as without rollbacks.
- If some stay: whether they're pieces the rollback put back into a list (counted), or another kind of leftover.

## Results: run 42 (P86, P87, P88), 2026-12-03

All three ran. The stuck effects are gone: the build took the forgotten pieces out of the draw lists from the first minute, the
draw lists stayed the same size as without rollbacks, and every 10 seconds the game drew as many things as without rollbacks. But
effects still flicker and flash colours, and more rollbacks make it worse (every frame worse than every 4th; Mario's fireball too).
The game itself draws the same things in the same order; the effect library's own per-frame counter stays in step through every
rollback. What's left to look at is what the graphics side actually gets for those draws: Cemu keeps a copy of the game's
drawing data on the graphics card and only refreshes the parts the game says it changed, and the effects' GPU-made particles exist
only in that copy.

## Run 43: P89, P90, P91 and P92 (what the graphics card draws)

Four sessions of about 5 minutes, **in this order**. Get the newest build (Actions, newest green run on
`claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0049-smash4-rollback-buffer-cache-check.patch` too. The
files `P89_sync_every4_gpucheck.bat`, `P90_baseline_gpucheck.bat`, `P91_sync_every1_gpucheck.bat` and `P92_sync_every4_gpusync.bat`
come with it (or unzip `Phase2_run43_bat_files.zip` into the folder with the new `Cemu.exe`). Keep `P1_smash4_checksums.log` and
**all the `P69_` and `P72_` files** in Cemu's log folder (these sessions don't use the `P69_` / `P72_` files, later ones may). The
`P84_` to `P88_` files can go.

1. Double-click `P89_sync_every4_gpucheck.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle
   64**, you as DK vs a level 9 CPU Mario. Once it starts, don't touch the controller. It may run a little slower than run 42 (every
   draw is checked). **Watch the effects** (the shield's start, the dust, Mario's fireball): flicker and colour flashes, and roughly
   when. Let it play through the results back to the main menu, wait about a minute, close Cemu.
2. Double-click `P90_baseline_gpucheck.bat` (no rollback) and do the same match.
3. Double-click `P91_sync_every1_gpucheck.bat` (a rollback every frame: slower) and do the same match. Watch the effects again.
4. Double-click `P92_sync_every4_gpusync.bat` (as P89, but whatever the check finds out of date on the graphics card is refreshed
   before it's drawn) and do the same match. **Compare with P89:** is the flicker the same, less, or gone?
5. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump; also send any file in
   `%LOCALAPPDATA%\CemuSmash4Dumps`. **If it freezes for more than a minute:** close Cemu (Task Manager if needed). Then go on.

**Send back:** every `P89_`, `P90_`, `P91_` and `P92_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, the
`smash4_gpuseq_` files, and any `smash4_dump_`, `smash4_rbdiff_` or `smash4_crash_` files), zipped, and what you saw in each:
flicker or colour flashes, which effects, and whether P92 looked different from P89.

**What it decides:**
- Whether the graphics card draws out-of-date data after rollbacks: stale pages counted in P89 / P91 but not in P90 mean writes
  Cemu's copy missed (then P92 should look clean, and the fix is to report those writes); none anywhere means the card draws what
  the game wrote.
- In that case, the frame-by-frame list of effect draws (frames 240 - 840) against P90's shows what changes from frame to frame
  around a rollback: an effect missing for a frame, its data going back to an older frame's, or the GPU particles' buffers written
  or drawn out of turn.

## Results: run 43 (P89, P90, P91, P92), 2026-12-03

All four ran. The graphics card's copy of the game's data is fine (the run without rollbacks has as many out-of-date pages, and
P92's refresh changed nothing). The frame-by-frame list found the problem: every frame's effects are drawn exactly as without
rollbacks, except the one frame each rollback happens in. The rollback happens while the previous frame is still waiting to be
handed to the graphics card; the rollback rewinds the memory that frame's effects are drawn from, so that frame is drawn with the
effects of three frames earlier. With a rollback every 4th frame that's a flash of old particles and colours every 4th frame; with
one every frame, every frame shows effects three frames late, which is why they looked thinner and ended early in P91.

## Run 44: P93, P94 and P95 (the frame drawn before the rollback)

Three sessions of about 5 minutes, **in this order**. Get the newest build (Actions, newest green run on
`claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0050-smash4-rollback-present-before-restore.patch` too. The
files `P93_sync_every4_present_wait.bat`, `P94_sync_every1_present_wait.bat` and `P95_sync_every4_present_wait_fast.bat` come with
it (or unzip `Phase2_run44_bat_files.zip` into the folder with the new `Cemu.exe`). Keep `P1_smash4_checksums.log` and **all the
`P69_` and `P72_` files** in Cemu's log folder. The `P89_` to `P92_` files can go.

1. Double-click `P93_sync_every4_present_wait.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo
   Jungle 64**, you as DK vs a level 9 CPU Mario. Once it starts, don't touch the controller. **Watch the effects** (the shield's
   start, the dust, Mario's fireball, DK's forward air trail): flicker, colour flashes, effects lagging or replaying. Let it play
   through the results back to the main menu, wait about a minute, close Cemu.
2. Double-click `P94_sync_every1_present_wait.bat` (a rollback every frame: slower) and do the same match. Watch whether effects
   still look thinner or end early.
3. Double-click `P95_sync_every4_present_wait_fast.bat` (as P93, without the graphics check: full speed) and do the same match.
4. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump; also send any file in
   `%LOCALAPPDATA%\CemuSmash4Dumps`. **If it freezes for more than a minute:** close Cemu (Task Manager if needed). Then go on.

**Send back:** every `P93_`, `P94_` and `P95_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, the `smash4_gpuseq_`
files, and any `smash4_dump_`, `smash4_rbdiff_` or `smash4_crash_` files), zipped, and what you saw in each: whether effects still
flicker or flash colours, and whether they looked like the run without rollbacks.

**What it decides:**
- Whether waiting for the previous frame to be drawn ends the flicker: P93's and P94's frame lists should then match P90's in the
  rollback frames too, and the effects look normal.
- If the wait often runs out (counted), the frame can't be handed over while the rollback waits, and the next step keeps the
  rollback away from that frame's effect data instead.

## Results: run 44 (P93, P94, P95), 2026-12-03

All three ran at full speed and nothing crashed, but the effects still flickered, flashed colours and ended early, and P94 looked
like P91. The wait 0050 added almost never had anything to wait for: the previous frame had already been handed over at 99% of
the rollbacks, and the few waits there were ran out. So the frame drawn wrong isn't one waiting to be handed over. Looking again at
run 43's frame lists, effect by effect: the effects' particle data for a frame is written into one of three rotating buffers
before the frame is handed to the graphics card, and the rollback puts that buffer's older contents back before the card has drawn
it. The data is only ever read by the graphics card, so the fix (0051) simply leaves those buffers out of what a rollback restores.

## Run 45: P96, P97, P98 and P99 (the effect buffers left out of the rollback)

Four sessions of about 5 minutes, **in this order**. Get the newest build (Actions, newest green run on
`claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0051-smash4-rollback-eft-frame-buffers.patch` too. The files
`P96_sync_every4_eft_out.bat`, `P97_sync_every4_eft_kept.bat`, `P98_sync_every1_eft_out.bat` and
`P99_sync_every4_eft_out_fast.bat` come with it (or unzip `Phase2_run45_bat_files.zip` into the folder with the new `Cemu.exe`).
Keep `P1_smash4_checksums.log` and **all the `P69_` and `P72_` files** in Cemu's log folder. The `P93_` to `P95_` files can go.

1. Double-click `P96_sync_every4_eft_out.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle
   64**, you as DK vs a level 9 CPU Mario. Once it starts, don't touch the controller. **Watch the effects** (the shield's start,
   the dust, Mario's fireball, DK's forward air trail): flicker, colour flashes, effects lagging, replaying or ending early. Let it
   play through the results back to the main menu, wait about a minute, close Cemu.
2. Double-click `P97_sync_every4_eft_kept.bat` (the same with the fix turned off, to compare) and do the same match. It should
   look like P93.
3. Double-click `P98_sync_every1_eft_out.bat` (a rollback every frame) and do the same match. Watch whether effects still look
   thinner or end early.
4. Double-click `P99_sync_every4_eft_out_fast.bat` (as P96, without the graphics check) and do the same match.
5. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump; also send any file in
   `%LOCALAPPDATA%\CemuSmash4Dumps`. **If it freezes for more than a minute:** close Cemu (Task Manager if needed). Then go on.

**Send back:** every `P96_`, `P97_`, `P98_` and `P99_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, the
`smash4_gpuseq_` files, and any `smash4_dump_`, `smash4_rbdiff_` or `smash4_crash_` files), zipped, and what you saw in each:
whether effects still flicker, flash colours or end early, and whether P96 / P98 looked different from P97.

**What it decides:**
- Whether the restore rewriting the effect buffers is the cause: P96's and P98's frame lists should match P90's in the rollback
  frames too (P97's shouldn't), and the effects look normal.
- If the restore frames still differ, the `0051:` line's counts (the command manager's state and the graphics commands not yet
  sent at each restore) show where that frame was, and the next step drains it before the restore instead.

## Results: run 45 (P96, P97, P98, P99), 2026-12-03

All four ran through. The fix in 0051 didn't take effect where it mattered: it looked for exactly three buffers of each of two
sizes, and the effect heap holds six of the larger size (the effects' particle data), so it skipped that size and only the
smaller ring (the camera view data) was left out. The frame lists confirm it: the rollback frames still draw the particle data
the rollback put back, as before, and the frames between them match P90. The new counters also show that at each rollback the
graphics work for the wrong frame hadn't been handed to the graphics card yet, so waiting for the card first can't help; leaving
the right buffers out should. 0052 picks the buffers by watching which ones the effect draws actually use, and names all six.

## Run 46: P100, P101, P102 and P103 (the effect buffers the draws use left out of the rollback)

Four sessions of about 5 minutes, **in this order**. Get the newest build (Actions, newest green run on
`claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0052-smash4-rollback-eft-frame-buffers-by-binds.patch` too.
The files `P100_sync_every4_eft_bound.bat`, `P101_sync_every4_eft_named.bat`, `P102_sync_every1_eft_bound.bat` and
`P103_sync_every4_eft_bound_fast.bat` come with it (or unzip `Phase2_run46_bat_files.zip` into the folder with the new
`Cemu.exe`). Keep `P1_smash4_checksums.log` and **all the `P69_` and `P72_` files** in Cemu's log folder. The `P96_` to `P99_`
files can go.

1. Double-click `P100_sync_every4_eft_bound.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo
   Jungle 64**, you as DK vs a level 9 CPU Mario. Once it starts, don't touch the controller. **Watch the effects** (the shield's
   start, the dust, Mario's fireball, DK's forward air trail): flicker, colour flashes, effects lagging, replaying or ending early.
   Let it play through the results back to the main menu, wait about a minute, close Cemu.
2. Double-click `P101_sync_every4_eft_named.bat` (the same, with the particle buffers named by their addresses from run 45) and do
   the same match.
3. Double-click `P102_sync_every1_eft_bound.bat` (a rollback every frame) and do the same match. Watch whether effects still look
   thinner or end early.
4. Double-click `P103_sync_every4_eft_bound_fast.bat` (as P100, without the graphics check) and do the same match.
5. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump; also send any file in
   `%LOCALAPPDATA%\CemuSmash4Dumps`. **If it freezes for more than a minute:** close Cemu (Task Manager if needed). Then go on.

**Send back:** every `P100_`, `P101_`, `P102_` and `P103_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, the
`smash4_gpuseq_` files, and any `smash4_dump_`, `smash4_rbdiff_` or `smash4_crash_` files), zipped, and what you saw in each:
whether effects still flicker, flash colours or end early, and whether P100 / P102 looked different from run 45's P96 / P98.

**What it decides:**
- Whether the restore rewriting the particle buffers is the cause: the `0052:` lines should show the three blocks at
  `0x47F71A00` / `0x48055300` / `0x48138C00` left out with binds, and P100's and P102's frame lists should match P90's in the
  rollback frames too, with the effects looking normal. P101 shows the same if the binds pick the right blocks.
- What the other three blocks of that size are: the `0052:` candidates line names what points at each and whether any draw uses it.

## Results: run 46 (P100, P101, P102, P103), 2026-12-03

0052 worked: the effects look right in all four sessions. The logs show it found the particle buffers by watching which ones the
effect draws use, and left them out of the rollback from the first effects on; the frame lists confirm that the frames right after
a rollback now draw the right particles. What's left: thin streaks now and then after rolls, DK's charge, throws and dashes, and one
large white flash at about 36 seconds in P100. In the frame lists, one or two small buffers still come out wrong right after each
rollback: the trails behind moves and dust, each kept in its own small buffer whose length grows as the trail does. They go wrong
the same way the particle buffers did. 0053 keeps every effect buffer the next frame is about to draw exactly as it was before the
rollback, whatever buffer it is. The white flash was later than the part of the match the frame lists covered; this run covers 4 to
44 seconds.

## Run 47: P104, P105, P106 and P107 (the effect buffers of the next frame kept)

Four sessions of about 5 minutes, **in this order**. Get the newest build (Actions, newest green run on
`claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0053-smash4-rollback-eft-pending-buffers-kept.patch` too.
The files `P104_sync_every4_eft_keep.bat`, `P105_sync_every4_eft_count.bat`, `P106_sync_every1_eft_keep.bat` and
`P107_baseline_gpuseq.bat` come with it (or unzip `Phase2_run47_bat_files.zip` into the folder with the new `Cemu.exe`). Keep
`P1_smash4_checksums.log` and **all the `P69_` and `P72_` files** in Cemu's log folder. The `P100_` to `P103_` files can go.

1. Double-click `P104_sync_every4_eft_keep.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle
   64**, you as DK vs a level 9 CPU Mario. Once it starts, don't touch the controller. **Watch the effects**, the trails and dust
   after rolls, dashes, throws and DK's charge: thin streaks, flashes. If you see a streak or the white flash, **note the match
   timer** at that moment. Let it play through the results back to the main menu, wait about a minute, close Cemu.
2. Double-click `P105_sync_every4_eft_count.bat` (the same with the new change only counting, to compare: it should look like
   P100) and do the same match.
3. Double-click `P106_sync_every1_eft_keep.bat` (a rollback every frame) and do the same match.
4. Double-click `P107_baseline_gpuseq.bat` (no rollbacks: the picture to compare the others with) and do the same match.
5. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump; also send any file in
   `%LOCALAPPDATA%\CemuSmash4Dumps`. **If it freezes for more than a minute:** close Cemu (Task Manager if needed). Then go on.

**Send back:** every `P104_`, `P105_`, `P106_` and `P107_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, the
`smash4_gpuseq_` files (about 20 MB each this time), and any `smash4_dump_`, `smash4_rbdiff_` or `smash4_crash_` files), zipped,
and what you saw in each: streaks and flashes, with the match timer where you noted it, and whether P104 / P106 looked different
from P105.

**What it decides:**
- Whether the trail buffers are the streaks: the `0053:` lines should show the ranges each rollback changed written back (P104,
  P106) or only counted (P105), and P104 / P106 should have no streaks while P105 does.
- The white flash: with the match timer and frame lists to 44 seconds, the frame it's in can be found and compared with P107.

## Results: run 47 (P104, P105, P106, P107), 2026-12-03

**Rollback now looks right.** With a rollback every 4th frame (P104) and every frame (P106) there were no effect problems at all:
no streaks, no white flash, nothing stuck or replayed, and the game ran at full speed. P105, with the new change only counting,
still had the streaks and the flash, and the logs show the change at work in P104 / P106: at every rollback it put back the small
effect buffers (the trails) the next frame was about to draw, and nothing went wrong with them afterwards. The flash is most likely a
burst of new effects at about 35 seconds whose buffers a rollback had reset in P105. The match itself stayed identical to the
run without rollbacks in all four sessions.

What's next is no longer about how a rollback looks: testing rollbacks that correct a wrong guess (as real netplay does), then
the network side. The plan is in `rollback-netplay.md`, "What's left before real netplay". No new sessions for now. The `P104_`
to `P106_` files can go; keep the `P107_` files (the new baseline without rollbacks), `P1_smash4_checksums.log` and the `P69_` /
`P72_` files.

## Run 48: P108, P109, P110 and P111 (rollbacks that correct a wrong guess)

No new build: the one from run 47 (`patches-applied.txt` ends with
`0053-smash4-rollback-eft-pending-buffers-kept.patch`, Actions run 47085432905). Netplay guesses that the other player's input
stays what it was; when it changes, the frames played on that wrong guess are rolled back and played again with the real input.
Until now every rollback replayed the same input. In these sessions, whenever DK's input on the tape changes, the build plays the
next 2 (P108, P111) or 4 (P109) frames on the old input, then goes back and plays them with the real one. So the guessed frames
can start moves, sounds and effects that the real timeline doesn't have, which must vanish cleanly. The match itself still has to
end up exactly like P1.

Unzip `Phase2_run48_bat_files.zip` into the folder with `Cemu.exe` (or take the files from the build). Four sessions of about 5
minutes, **in this order**. Keep `P1_smash4_checksums.log`, the `P107_` files and the `P69_` / `P72_` files in Cemu's log folder;
the `P104_` to `P106_` files can go.

1. Double-click `P108_mispredict2_gpuseq.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo Jungle
   64**, you as DK vs a level 9 CPU Mario. Once it starts, don't touch the controller. **Watch and listen**: a sound played twice,
   cut short or wrong; an effect that pops in and vanishes, or plays twice; a hit spark or dust where nothing happened; the
   controller rumbling twice; DK jerking or snapping into place. **Note the match timer** at anything you see or hear. Let it
   play through the results back to the main menu, wait about a minute, close Cemu. It records the effect draws, so it may run a
   little slower than normal.
2. Double-click `P109_mispredict4_gpuseq.bat` (the same with 4 frames on the wrong guess) and do the same match: is it worse?
3. Double-click `P110_sync_every4_depth4.bat` (rollbacks 4 frames deep every 4th frame, always with the right input: it should
   look and sound like a match without rollbacks) and do the same match.
4. Double-click `P111_mispredict2_play.bat` (P108 with only the settings netplay would use, nothing recorded) and do the same
   match: what you see and hear, and whether it keeps full speed.
5. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump; also send any file in
   `%LOCALAPPDATA%\CemuSmash4Dumps`. **If it freezes for more than a minute:** close Cemu (Task Manager if needed). Then go on.

**Send back:** every `P108_`, `P109_`, `P110_` and `P111_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, the
`smash4_gpuseq_` files of P108 / P109, and any `smash4_dump_`, `smash4_rbdiff_` or `smash4_crash_` files), zipped, and what you saw
and heard in each, with the match timer where you noted it.

**Settings:**

| Session | Mode | Frames back | Diagnostics |
|---|---|---|---|
| P108 | mispredict, `RB_DELAY=2`, `RB_GAP=0` | 2 | G checksum against P1 with the fight's values every frame; GPU effect draws, frames 240 - 2640, against P107 |
| P109 | mispredict, `RB_DELAY=4`, `RB_GAP=0` | 4 | as P108 |
| P110 | sync, `RB_DEPTH=4`, `RB_EVERY=4` | 4 | G checksum against P1; byte check on |
| P111 | mispredict, `RB_DELAY=2`, `RB_GAP=0` | 2 | G checksum against P1 only |

All four: `RB_EFFECTS=rewind`, `DRAWTRACK=0`, `DRAWREFS=0`; P108, P109 and P111 also `RB_CHECK=0` (the recommended play settings).
`RB_GAP=0` lets a new wrong guess start right after the last one is corrected, as in netplay.

**What it decides:**
- The match: a G mismatch against P1 means a corrected frame didn't come out right; the values lines name the field.
- Sound: the 600-frame lines count re-run sound commands "not in the recorded run" (caller `0x03677FEC`). In these sessions those
  are the corrected timeline's new sounds and should go through; the guessed run's sounds that the real one doesn't have should
  stop. A sound heard twice or cut at a noted time points at 0038 / 0039.
- Effects: the guessed run's effects that the real one doesn't make must be killed (0028) and their memory freed (0044); 0053's
  write-back of the next frame's buffers must not keep a guessed frame's trails. Effects popping or trails left behind point there;
  the effect draws against P107 show it frame by frame.
- Particles: 0041 keeps the GPU particles' motion of the guessed run (a visual difference only); P108 / P109 against P107 show how
  far it goes.
- P110 against P104 / P106: whether depth 4 is as clean as depth 2 with the right input, so P109's problems can be told apart
  from depth's.
- Rumble isn't handled in rollbacks yet: a rumble heard twice is expected and noted for later.

## Results: run 48 (P108, P109, P110, P111), 2026-12-03

**The wrong-guess test barely ran, and going back 4 frames broke the picture.** In P108, P109 and P111 the build stopped rolling
back after 1 - 3 seconds of rollbacks: a correction would have gone back past one of the music's file reads, which
an older safety rule doesn't allow, and when a wrong guess can't be corrected the test stops rolling back for the rest of the match.
So what you watched was mostly a match without rollbacks, which is why nothing looked wrong; the corrections that did run came out
exactly right. In P109 and P111 the last wrong guess then stayed in, so the match went its own way from there (the logs' first
mismatch, at frame 294). P110's flashes and late shield effects were real: going back 3 frames or more, the
game's graphics engine was sent the drawing commands of another frame (it keeps only three frames' worth and reuses them in turn),
which also caused the crash; P109 had the same errors in its few rollbacks. The P108 / P109 effect recordings weren't written because
of the early stop, not anything you did. On rumble: thanks; the next build counts whether the battle uses rumble at all.

The new build (0054) puts back the drawing commands a deeper rollback needs and lets rollbacks go past the music's reads safely
(they wait for the read to finish instead of being skipped). Run 49 checks both. The `P108_` to `P111_` files can go; keep
`P1_smash4_checksums.log`, the `P107_` files and the `P69_` / `P72_` files.

## Run 49: P112, P113, P114 and P115 (deeper rollbacks and wrong guesses through the whole match)

Four sessions of about 5 minutes, **in this order**. Get the newest build (Actions, newest green run on
`claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0054-smash4-rollback-display-lists-stream-wait.patch` too.
The files `P112_sync_every4_depth4.bat`, `P113_mispredict2_play.bat`, `P114_mispredict4_gpuseq.bat` and
`P115_sync_every4_depth7.bat` come with it (or unzip `Phase2_run49_bat_files.zip` into the folder with the new `Cemu.exe`). Keep
`P1_smash4_checksums.log`, the `P107_` files and the `P69_` / `P72_` files in Cemu's log folder.

1. Double-click `P112_sync_every4_depth4.bat` (P110 again, with the fix). Set up the same match as in C8: Smash, 1 minute timed,
   items off, **Kongo Jungle 64**, you as DK vs a level 9 CPU Mario. Once it starts, don't touch the controller. **Watch and
   listen**: flashes of light, effects such as the shield coming back late, the music skipping, stopping, stuttering or repeating a
   bit, or a crash. **Note the match timer** at anything you see or hear. Let it play through the results back to the main menu,
   wait about a minute, close Cemu.
2. Double-click `P113_mispredict2_play.bat` (the wrong-guess test, 2 frames, through the whole match this time, with the settings
   netplay would use) and do the same match: sounds played twice, cut short or wrong, effects popping in and out or playing twice,
   DK jerking or snapping into place, the music, and whether it keeps full speed.
3. Double-click `P114_mispredict4_gpuseq.bat` (the same 4 frames deep, with recordings; it may run a little slower) and do the same
   match: is it worse than P113?
4. Double-click `P115_sync_every4_depth7.bat` (rollbacks 7 frames deep, the deepest netplay would go) and do the same match: as P112,
   and whether it keeps full speed.
5. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump; also send any file in
   `%LOCALAPPDATA%\CemuSmash4Dumps`. **If it freezes for more than a minute:** close Cemu (Task Manager if needed). Then go on.

**Send back:** every `P112_`, `P113_`, `P114_` and `P115_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, the
`smash4_gpuseq_` file of P114 (about 20 MB), and any `smash4_dump_`, `smash4_rbdiff_` or `smash4_crash_` files), zipped, and what you
saw and heard in each, with the match timer where you noted it.

**Settings:**

| Session | Mode | Frames back | Diagnostics |
|---|---|---|---|
| P112 | sync, `RB_DEPTH=4`, `RB_EVERY=4` | 4 | G checksum against P1; byte check on |
| P113 | mispredict, `RB_DELAY=2`, `RB_GAP=0` | 2 | G checksum against P1 only (play settings) |
| P114 | mispredict, `RB_DELAY=4`, `RB_GAP=0` | 4 | G against P1 with the fight's values every frame; GPU effect draws, frames 240 - 2640, against P107 |
| P115 | sync, `RB_DEPTH=7`, `RB_EVERY=4` | 7 | G checksum against P1 (play settings) |

All four: `RB_EFFECTS=rewind`, `RB_DL_KEEP=1`, `RB_SKIP_STREAM=wait` (0054's defaults, written out), `DRAWTRACK=0`, `DRAWREFS=0`;
P113 - P115 also `RB_CHECK=0`.

**What it decides:**
- Depth: P112 / P114 / P115 without flashes, late effects, "Detected error in GPU command buffer" dumps or bad display-list calls,
  with the `0054:` lines showing the lists written back (differing copies at depth 4 and 7, none needed at depth 2).
- The music: rollbacks now go back past its reads (the `0054:` lines count them). If the game's own stream state goes back with a
  restore, the music would skip, stop or repeat; if not, it plays on. P113 / P114 should run their corrections to the end of the
  match (windows in the thousands, no "rollbacks stop") with no G mismatch before the match's end.
- The corrections themselves, now through a whole match: sounds, effects and the picture with the guess taken back.
- Speed at depth 7 (P115): the frame times and the restore / re-run costs in the logs.
- Rumble: the HLE census line's "rumble (0054):" part says whether the battle calls a motor function.

## Results: run 49 (P112, P113, P114, P115), 2026-12-03

**The music is fixed; going back 4 or 7 frames still flashes, and now we know why.** The music played right in all four sessions,
with the rollbacks going back past its file reads (the old rule skipped those), and P114 corrected its wrong guesses through the
whole match. P113 looked and sounded right, but its corrections stopped at frame 2034 (about a third of the match): the test's own
measuring, which runs for 3 frames every 10 seconds, made one save point unusable just when a wrong guess began there, and a guess
that can't be corrected stops the test's rollbacks. Not the game; the next build doesn't start a wrong guess at such a frame.

The flashes, popping and late effects (the fireball's trail), and in P115 the damage and timer numbers showing their raw images and
DK looking choppy, have one cause in the logs: when the game goes back, the first thing it re-runs rebuilds a frame's drawing
commands in the same slot where the graphics engine is still reading the commands of the frame on screen next. The game keeps three
slots and uses them in turn, so this happens when the rollback goes back 4 or 7 frames (1 more than a multiple of 3) and never at 2,
which is why P113 was clean. The last build's fix wrote old commands back into that very slot, so it couldn't help. The game kept
full speed in all four; P115's choppiness isn't dropped frames (every frame was shown), most likely the same wrong commands drawn
for that frame at every rollback (half the frames at 7 deep every 4th frame), but that is not confirmed. On rumble: the battle rumbles only
through the Wii Remote / Pro Controller start / stop call (never the GamePad's pattern call, which only gets one stop at the end),
and the re-runs repeat it; you felt nothing wrong, which fits a repeated start or stop.

The new build (0055) has the re-runs build their drawing commands somewhere else whenever they would land on the commands still
being drawn, and drops the old write-back. Run 50 checks it at 4 and 7 frames, and the wrong-guess test through a whole match. The
`P112_` to `P115_` files can go; keep `P1_smash4_checksums.log`, the `P107_` files and the `P69_` / `P72_` files.

## Run 50: P116, P117, P118 and P119 (deeper rollbacks with the drawing commands kept)

Four sessions of about 5 minutes, **in this order**. Get the newest build (Actions, newest green run on
`claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0055-smash4-rollback-display-lists-redirect.patch` too.
The files `P116_sync_every4_depth4.bat`, `P117_mispredict4_play.bat`, `P118_sync_every4_depth7.bat` and
`P119_mispredict2_play.bat` come with it (or unzip `Phase2_run50_bat_files.zip` into the folder with the new `Cemu.exe`). Keep
`P1_smash4_checksums.log`, the `P107_` files and the `P69_` / `P72_` files in Cemu's log folder.

1. Double-click `P116_sync_every4_depth4.bat` (P112 again, with the new fix). Set up the same match as in C8: Smash, 1 minute
   timed, items off, **Kongo Jungle 64**, you as DK vs a level 9 CPU Mario. Once it starts, don't touch the controller. **Watch and
   listen**: flashes of light, effects popping or trailing late (like the fireball), the music, or a crash. **Note the match timer**
   at anything you see or hear. Let it play through the results back to the main menu, wait about a minute, close Cemu.
2. Double-click `P117_mispredict4_play.bat` (P114 again: the wrong-guess test 4 frames deep, with the play settings) and do the
   same match: flashes, popping or late effects, sounds played twice or cut short, DK jerking or snapping into place, the music,
   full speed.
3. Double-click `P118_sync_every4_depth7.bat` (P115 again: 7 frames deep) and do the same match: as P116, plus the damage and timer
   numbers flashing their raw images, DK looking choppy, and full speed.
4. Double-click `P119_mispredict2_play.bat` (P113 again: 2 frames, through the whole match this time) and do the same match: as P113.
5. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump; also send any file in
   `%LOCALAPPDATA%\CemuSmash4Dumps`. **If it freezes for more than a minute:** close Cemu (Task Manager if needed). Then go on.

**Send back:** every `P116_`, `P117_`, `P118_` and `P119_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, and any
`smash4_dump_`, `smash4_rbdiff_` or `smash4_crash_` files), zipped, and what you saw and heard in each, with the match timer where
you noted it.

**Settings:**

| Session | Mode | Frames back | Diagnostics |
|---|---|---|---|
| P116 | sync, `RB_DEPTH=4`, `RB_EVERY=4` | 4 | G checksum against P1; byte check on (as P112) |
| P117 | mispredict, `RB_DELAY=4`, `RB_GAP=0` | 4 | G checksum against P1 only (play settings) |
| P118 | sync, `RB_DEPTH=7`, `RB_EVERY=4` | 7 | G checksum against P1 (play settings) |
| P119 | mispredict, `RB_DELAY=2`, `RB_GAP=0` | 2 | G checksum against P1 only (play settings) |

All four: `RB_EFFECTS=rewind`, `RB_DL_REDIRECT=1`, `RB_DL_KEEP=1`, `RB_SKIP_STREAM=wait` (0055's and 0054's defaults, written
out), `DRAWTRACK=0`, `DRAWREFS=0`; P117 - P119 also `RB_CHECK=0`.

**What it decides:**
- The display lists: P116 / P117 / P118 without "Detected error in GPU command buffer" dumps in `log.txt` and with the `0055:`
  lines' "not a packet" at 0, re-run lists built in the scratch buffer at depth 4 and 7, the command manager's calls into the
  pending lists above 0, "a whole list a re-run pass built" at 0 (if not 0, the command manager does draw re-run lists and the
  redirect is the wrong model), and the pending lists unchanged at the batches' ends.
- What the user sees: if the flashes, popping, late effects, HUD images and choppiness are gone, they were the stale lists. If some
  stay with the dumps gone, the next suspect is other per-frame data the re-runs rewrite under the frame being drawn (uniform blocks,
  skinning), not the lists.
- P119: corrections through the whole match (no "rollbacks stop"; the `0055:` lines count the windows put off for an unparked save
  point), and no G mismatch with P1 before the match's end.
- Speed: full speed at 7 frames, as in run 49.

## Results: run 50 (P116), 2026-12-03

**P116 froze about 5 seconds into the match, and the cause was the last build's fix itself.** "P116 froze entirely after 5s."
The crash dump shows the graphics thread reading a drawing command that still held the game's placeholder value instead of the
address of what it should draw. The game writes those commands with a placeholder first and fills in the real address a moment
later. The last build kept a copy of each frame's drawing commands as they were written and, at the end of every rollback, wrote the
copy back over the commands still waiting to be drawn wherever they differed; the copy was taken before the game filled in the
addresses, so it put the placeholders back, and the graphics thread followed one into memory that isn't there. P116's run used that
write-back (it was on in all four run 50 files), so P117 - P119 would most likely have crashed the same way; don't run them.

The other half of the last build (re-runs building their drawing commands somewhere else, so they don't overwrite the ones being
drawn) isn't what crashed, as far as the dump and the code show, but P116 crashed before the log's first count, so whether it
removes the flashes isn't known yet. The new build (0056) turns the write-back off (it only compares now) and logs the first 12
rollbacks of a session one by one, so even an early crash leaves the counts. The `P116_` files can go; keep
`P1_smash4_checksums.log`, the `P107_` files and the `P69_` / `P72_` files.

## Run 51: P120, P121, P122 and P123 (the crash fixed; the drawing-commands fix with and without it)

Four sessions of about 5 minutes, **in this order**. Get the newest build (Actions, newest green run on
`claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0056-smash4-rollback-display-lists-keep-count.patch` too.
The files `P120_sync_every4_depth4.bat`, `P121_sync_every4_depth4_noredirect.bat`, `P122_mispredict2_play.bat` and
`P123_mispredict4_play.bat` come with it (or unzip `Phase2_run51_bat_files.zip` into the folder with the new `Cemu.exe`). The run 50
files `P117_` - `P119_` aren't needed: delete them (they'd crash like P116). Keep `P1_smash4_checksums.log`, the `P107_` files and
the `P69_` / `P72_` files in Cemu's log folder.

1. Double-click `P120_sync_every4_depth4.bat` (P116 again, with the crash fixed). Set up the same match as in C8: Smash, 1 minute
   timed, items off, **Kongo Jungle 64**, you as DK vs a level 9 CPU Mario. Once it starts, don't touch the controller. **Watch and
   listen**: flashes of light, effects popping or trailing late (like the fireball), the music, or a crash or freeze. **Note the
   match timer** at anything you see or hear. Let it play through the results back to the main menu, wait about a minute, close Cemu.
2. Double-click `P121_sync_every4_depth4_noredirect.bat` (P120 without the drawing-commands fix, for comparison) and do the same
   match. Flashes are expected here; note roughly how often you see them compared with P120.
3. Double-click `P122_mispredict2_play.bat` (P113 again, 2 frames on each wrong guess: clean in run 49, so it checks that nothing
   broke it) and do the same match: sounds played twice or cut short, effects popping, DK jerking or snapping into place, the music,
   full speed.
4. Double-click `P123_mispredict4_play.bat` (P114 again, 4 frames on each wrong guess) and do the same match: as P122, plus flashes
   and late effects.
5. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump; also send any file in
   `%LOCALAPPDATA%\CemuSmash4Dumps`. **If it freezes for more than a minute:** close Cemu (Task Manager if needed). Then go on.

**Send back:** every `P120_`, `P121_`, `P122_` and `P123_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, and any
`smash4_dump_`, `smash4_rbdiff_` or `smash4_crash_` files), zipped, and what you saw and heard in each, with the match timer where
you noted it.

**Settings:**

| Session | Mode | Frames back | Display lists | Diagnostics |
|---|---|---|---|---|
| P120 | sync, `RB_DEPTH=4`, `RB_EVERY=4` | 4 | redirect on | G checksum against P1; byte check on (as P116) |
| P121 | sync, `RB_DEPTH=4`, `RB_EVERY=4` | 4 | redirect off (the control) | as P120 |
| P122 | mispredict, `RB_DELAY=2`, `RB_GAP=0` | 2 | redirect on | G checksum against P1 only (play settings) |
| P123 | mispredict, `RB_DELAY=4`, `RB_GAP=0` | 4 | redirect on | G checksum against P1 only (play settings) |

All four: `RB_EFFECTS=rewind`, `RB_DL_KEEP=count` (0056's default: compared, never written back), `RB_SKIP_STREAM=wait`,
`DRAWTRACK=0`, `DRAWREFS=0`; P122 and P123 also `RB_CHECK=0`. Depth 7 (run 50's P118) waits until depth 4 is clean.

**What it decides:**
- The crash: P120 - P123 play through without it. If P120 still crashes and P121 doesn't, the redirect is the cause; the `0056:`
  batch lines (the first 12 rollbacks) say what the command manager called during each.
- The display lists: P120 / P123 without "Detected error in GPU command buffer" dumps in `log.txt` and with "not a packet" at 0;
  re-run lists built in the scratch buffer; "a whole list a re-run pass built" at 0 (if not, the command manager draws re-run lists
  and the redirect is the wrong model); the pending lists unchanged during the batches. P121 shows the same counts without the
  redirect (the dumps of run 49 expected).
- What the user sees: P120 clean where P121 flashes means the redirect is the fix. Both flashing with the dumps gone points at other
  per-frame data the re-runs rewrite under the frame being drawn (uniform blocks, skinning).
- P122: as clean as P113, corrections through the whole match, no G mismatch with P1 before the match's end. P123: the same 4 deep.
- The builders: the `0056: display list ... ended by thread` lines name the thread building the list at `0x0E206260`.

## Results: run 51 (P120, P121, P122), 2026-12-03

**Going back 4 frames still breaks, with and without the last fix; going back 2 frames is fine.** P120 crashed after about 5 seconds
the same way P116 did, so the last build's explanation (the write-back) was wrong. The dumps show the graphics side drawing the
frame on screen next while the first replayed frame writes its own drawing commands over it: with the "build somewhere else" fix on,
the game still writes a few placeholder blocks straight into the commands being drawn (the crash), and with it off (P121) it writes
the whole frame's commands there (the flashes you saw, then after about 50 seconds the graphics driver ran out of memory, at the same
moment run 48's P110 died). P122 (2 frames, wrong guesses through the whole match) played clean to the end, with no gameplay
difference from P1 before the match's end.

The new build (0057) stops the graphics side reading from the area being rewritten: when a rollback starts, it copies the drawing
commands the graphics side hasn't drawn yet and hands it those copies until the rollback ends. Going back fewer than 4 frames stays as
it was in P122. It also counts the placeholder blocks everywhere, to settle how the game writes them. The `P120_` - `P122_` files
can go; keep `P1_smash4_checksums.log`, the `P107_` files and the `P69_` / `P72_` files.

## Run 52: P124, P125, P126 and P127 (the graphics side given copies during a rollback)

Four sessions of about 5 minutes, **in this order**. Get the newest build (Actions, newest green run on
`claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0057-smash4-rollback-display-list-call-copies.patch` too.
The files `P124_sync_every4_depth4.bat`, `P125_mispredict2_play.bat`, `P126_mispredict4_play.bat` and
`P127_sync_every4_depth4_check.bat` come with it (or unzip `Phase2_run52_bat_files.zip` into the folder with the new `Cemu.exe`).
Delete `P123_mispredict4_play.bat` from run 51 (it would crash like P120). Keep `P1_smash4_checksums.log`, the `P107_` files and the
`P69_` / `P72_` files in Cemu's log folder.

1. Double-click `P124_sync_every4_depth4.bat` (P120 again, with the new fix). Set up the same match as in C8: Smash, 1 minute
   timed, items off, **Kongo Jungle 64**, you as DK vs a level 9 CPU Mario. Once it starts, don't touch the controller. **Watch and
   listen**: flashes of light, effects popping or trailing late (like the fireball), the damage and timer numbers flashing, the
   music, or a crash or freeze (P121 froze about 50 s in, after a fireball). **Note the match timer** at anything you see or hear.
   Let it play through the results back to the main menu, wait about a minute, close Cemu.
2. Double-click `P125_mispredict2_play.bat` (P122 again: 2 frames on each wrong guess, the check that nothing broke) and do the same
   match: sounds played twice or cut short, effects popping, DK jerking or snapping into place, the music, full speed.
3. Double-click `P126_mispredict4_play.bat` (4 frames on each wrong guess) and do the same match: as P125, plus flashes and late
   effects.
4. Double-click `P127_sync_every4_depth4_check.bat` (a check for the logs: P124 with the re-runs' commands always built elsewhere,
   as in P120, but with the new copies) and do the same match. It may flash or crash; note what you see and when.
5. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump; also send any file in
   `%LOCALAPPDATA%\CemuSmash4Dumps`. **If it freezes for more than a minute:** close Cemu (Task Manager if needed). Then go on.

**Send back:** every `P124_`, `P125_`, `P126_` and `P127_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, and any
`smash4_dump_`, `smash4_rbdiff_` or `smash4_crash_` files), zipped, and what you saw and heard in each, with the match timer where
you noted it.

**Settings:**

| Session | Mode | Frames back | Display lists | Diagnostics |
|---|---|---|---|---|
| P124 | sync, `RB_DEPTH=4`, `RB_EVERY=4` | 4 | `DL_CALL=1`, `DL_REDIRECT=auto` (in place), `DL_KEEP=count` | G checksum against P1; byte check on |
| P125 | mispredict, `RB_DELAY=2`, `RB_GAP=0` | 2 | as P124 (`auto`: redirected) | G checksum against P1 only (play settings) |
| P126 | mispredict, `RB_DELAY=4`, `RB_GAP=0` | 4 | as P124 (in place) | G checksum against P1 only (play settings) |
| P127 | sync, `RB_DEPTH=4`, `RB_EVERY=4` | 4 | `DL_CALL=1`, `DL_REDIRECT=1`, `DL_KEEP=on` | as P124 |

All four: `RB_EFFECTS=rewind`, `RB_SKIP_STREAM=wait`, `DRAWTRACK=0`, `DRAWREFS=0`; P125 and P126 also `RB_CHECK=0`.

**What it decides:**
- The fix: P124 and P126 play through with no crash, no "Detected error in GPU command buffer" in `log.txt`, no flashes; the
  `0056:` batch lines and the `0057:` lines show the command manager's calls into the pending lists given their copies and no call
  handing the GPU placeholder words. If P124 still flashes with the copies used, something besides the lists (uniform blocks,
  skinning) is read under the re-runs.
- Depth 2: P125 as clean as P122.
- H1 / H2: `0057:` lines. No live list ending with placeholder words and P127's "while a re-run pass ... built its list ... the
  pending list ... changed" lines with placeholder words means the game writes them past GX2's write pointer (H2); live lists ending
  with placeholders that calls outside rollbacks never hand the GPU means the game fills them later (H1).
- Depth 7 (run 50's P118) after this, if depth 4 is clean.

## Results: run 52 (P124, P125, P126, P127), 2026-12-04

**Going back 4 frames no longer crashes or flashes; the effects are still choppy.** All four sessions played the whole match: no
crash or freeze, no late effects, no flashes, the damage and timer numbers right, no gameplay difference from P1 before the match's
end. P125 (2 frames) had no issue at all. P124, P126 (4 frames) and P127 had choppy effects and the shield bubble flashing; P127
also showed wrong effect colours now and then. The logs show no graphics errors in any of them.

P127's counts settle how the game writes the placeholder blocks that crashed P116 and P120: it writes them straight into the area
of the frame being drawn (past where Cemu thinks the commands end), not later. 0057's copies keep the graphics side away from them.

The choppy effects (reading from the logs and the code, not confirmed): the effect library keeps three buffers that it uses in
turn, one per frame, like the drawing commands' three areas. Going back 4 frames, the first replayed frame writes its effects into
the buffer of the frame the graphics side is about to draw, so that frame can show effects from 3 frames earlier for a moment; going
back 2 frames, each replayed frame writes its own buffer again. The new build (0058) copies the three buffers when a rollback starts,
and the frames still to be drawn use the copy. The `P124_` - `P127_` files can go; keep `P1_smash4_checksums.log`, the `P107_` files
and the `P69_` / `P72_` files.

## Run 53: P128, P129, P130 and P131 (the effect buffers copied during a rollback)

Four sessions of about 5 minutes, **in this order**. Get the newest build (Actions, newest green run on
`claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0058-smash4-rollback-effect-ring-copies.patch` too.
The files `P128_sync_every4_depth4.bat`, `P129_mispredict2_play.bat`, `P130_mispredict4_play.bat` and
`P131_sync_every4_depth7.bat` come with it (or unzip `Phase2_run53_bat_files.zip` into the folder with the new `Cemu.exe`).
Keep `P1_smash4_checksums.log`, the `P107_` files and the `P69_` / `P72_` files in Cemu's log folder.

1. Double-click `P128_sync_every4_depth4.bat` (P124 again, with the new fix). Set up the same match as in C8: Smash, 1 minute
   timed, items off, **Kongo Jungle 64**, you as DK vs a level 9 CPU Mario. Once it starts, don't touch the controller. **Watch**
   the effects most of all: choppy or stuttering effects, the shield bubble flashing, colours going wrong for a moment, effects
   popping or trailing late; also flashes of light, the damage and timer numbers, the music, a crash or freeze. **Note the match
   timer** at anything you see or hear. Let it play through the results back to the main menu, wait about a minute, close Cemu.
2. Double-click `P129_mispredict2_play.bat` (P125 again: 2 frames on each wrong guess, the check that nothing broke) and do the same
   match: sounds played twice or cut short, effects popping, the shield bubble, DK jerking or snapping into place, the music, full
   speed.
3. Double-click `P130_mispredict4_play.bat` (4 frames on each wrong guess) and do the same match: as P128, plus sounds and DK's
   movement.
4. Double-click `P131_sync_every4_depth7.bat` (7 frames back, not played since run 50's P118) and do the same match: as P128, and
   whether the game keeps its full speed. Note anything at all and when.
5. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump; also send any file in
   `%LOCALAPPDATA%\CemuSmash4Dumps`. **If it freezes for more than a minute:** close Cemu (Task Manager if needed). Then go on.

**Send back:** every `P128_`, `P129_`, `P130_` and `P131_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, and any
`smash4_dump_`, `smash4_rbdiff_` or `smash4_crash_` files), zipped, and what you saw and heard in each, with the match timer where
you noted it.

**Settings:**

| Session | Mode | Frames back | Display lists, effect rings | Diagnostics |
|---|---|---|---|---|
| P128 | sync, `RB_DEPTH=4`, `RB_EVERY=4` | 4 | `DL_CALL=1`, `DL_REDIRECT=auto` (in place), `DL_KEEP=count`, `EFT_RINGCOPY=auto` (copied) | G checksum against P1; byte check on |
| P129 | mispredict, `RB_DELAY=2`, `RB_GAP=0` | 2 | as P128 (`auto`: redirected, rings not copied) | G checksum against P1 only (play settings) |
| P130 | mispredict, `RB_DELAY=4`, `RB_GAP=0` | 4 | as P128 | G checksum against P1 only (play settings) |
| P131 | sync, `RB_DEPTH=7`, `RB_EVERY=4` | 7 | as P128 | G checksum against P1 only (play settings) |

All four: `RB_EFFECTS=rewind`, `RB_SKIP_STREAM=wait`, `DRAWTRACK=0`, `DRAWREFS=0`; P129 - P131 also `RB_CHECK=0`.

**Why depth 7 now:** run 52's logs are clean at 4 frames (no crash, no GPU error, no gameplay difference); what is left there is the
effects, and the reading puts 7 frames back on the same ring reuse (K - 7 and K - 5 write the blocks of K - 1 and K - 2), so 0058
targets both. P131 also checks speed (a 7-frame batch with the copies). If P128 still shows choppy effects, P131 is read for crashes
and speed only.

**What it decides:**
- The effects: P128 and P130 without choppy effects or the shield flashing means the rings were the cause. The `0058:` lines: copies
  at every 4-frame rollback, "words in the pending lists' copies moved" non-zero (the binds are in the display lists) or "other
  threads" binds moved (the command manager binds them). Copies made and binds moved but the effects still choppy: something else
  per frame (the stream-out particles, 0053's ranges) is read under the re-runs.
- Depth 2: P129 as clean as P125 (no copies there with `auto`).
- Depth 7: P131 plays through at full speed, no crash or GPU error.

## Results: run 53 (P128, P129, P130, P131), 2026-12-04

**Going back 4 frames now looks right apart from a one-frame effect problem; 7 frames is too slow.** All four sessions played the
whole match with no crash and no gameplay difference from P1 before the match's end. P128 (4 frames), P129 (2 frames) and P130 (4
frames on wrong guesses) had no flashing, streaks or choppy effects; in all three an effect is sometimes black (the dust) or in a
wrong place (DK's back-air trail, a hit ring) for its first frame. P130 also played the fireball's hit sound twice. P131 (7 frames)
ran at 55 fps with DK jittery, the HUD garbled and effects stretched.

What the logs show: every black dust you sent from P128 comes one frame before the moment the build tears down a model that the
rollback took back (the dust's own mesh), which happens before the replay while the graphics side still has two frames to draw with
it. That isn't fixed yet; the new build logs what it needs to fix it. The doubled sound came from a correction moving the hit by a
frame; the new build recognises a sound the guessed run already made in a nearby frame. The 2-frame misplaced ring came from the
effect buffers being rewritten during a correction; the new build copies them in every correction. 7 frames back costs about 15 ms
per rollback against about 11 at 4 frames, too much to fit in a frame: rollbacks stay at 4 frames for now. The `P128_` - `P131_`
files can go; keep `P1_smash4_checksums.log`, the `P107_` files and the `P69_` / `P72_` files.

## Run 54: P132, P133, P134 and P135 (effect copies in corrections, sounds across the rollback)

Three sessions of about 5 minutes and a short check, **in this order**. Get the newest build (Actions, newest green run on
`claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0059-smash4-rollback-correction-copies-sound-window.patch`
too. The files `P132_sync_every4_depth4.bat`, `P133_mispredict2_play.bat`, `P134_mispredict4_play.bat` and
`P135_sync_every4_depth4_orphans_off.bat` come with it (or unzip `Phase2_run54_bat_files.zip` into the folder with the new
`Cemu.exe`). Delete `P131_sync_every4_depth7.bat` (7 frames is on hold). Keep `P1_smash4_checksums.log`, the `P107_` files and the
`P69_` / `P72_` files in Cemu's log folder.

1. Double-click `P132_sync_every4_depth4.bat` (P128 again). Set up the same match as in C8: Smash, 1 minute timed, items off,
   **Kongo Jungle 64**, you as DK vs a level 9 CPU Mario. Once it starts, don't touch the controller. **Watch** for an effect that is
   black or in the wrong place for a frame when it appears (the dust when Mario lands or rolls or DK dashes, DK's back-air trail, the
   hit and shield rings) and **note the match timer** each time (a screenshot with the timer is best); also flashes, streaks, choppy
   effects, the HUD, the music, a crash or freeze. Let it play through the results back to the main menu, wait about a minute, close
   Cemu.
2. Double-click `P133_mispredict2_play.bat` (2 frames on each wrong guess) and do the same match: as P132, plus sounds played twice
   or cut short, DK jerking or snapping into place, the music, full speed.
3. Double-click `P134_mispredict4_play.bat` (4 frames on each wrong guess) and do the same match: above all, any sound played twice
   (the fireball's hit in P130), with the match timer; and as P133.
4. Double-click `P135_sync_every4_depth4_orphans_off.bat`: a check, not a fix. One of the older fixes is off, so **effects will get
   stuck on screen and pile up**: ignore that. Only watch the dust when Mario lands or rolls or DK dashes: is it ever black for a
   frame? About 30 seconds of the match is enough; then close Cemu.
5. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump; also send any file in
   `%LOCALAPPDATA%\CemuSmash4Dumps`. **If it freezes for more than a minute:** close Cemu (Task Manager if needed). Then go on.

**Send back:** every `P132_`, `P133_`, `P134_` and `P135_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, and any
`smash4_dump_`, `smash4_rbdiff_` or `smash4_crash_` files), zipped, and what you saw and heard in each, with the match timer (or
screenshots with it) where you noted something.

**Settings:**

| Session | Mode | Frames back | Effect copies, sound | Diagnostics |
|---|---|---|---|---|
| P132 | sync, `RB_DEPTH=4`, `RB_EVERY=4` | 4 | `EFT_RINGCOPY=auto` (copied), `SND_WINDOW=1` | G checksum against P1; byte check on |
| P133 | mispredict, `RB_DELAY=2`, `RB_GAP=0` | 2 | as P132 (copied in every correction) | G checksum against P1 only (play settings) |
| P134 | mispredict, `RB_DELAY=4`, `RB_GAP=0` | 4 | as P132 | G checksum against P1 only (play settings) |
| P135 | sync, `RB_DEPTH=4`, `RB_EVERY=4` | 4 | as P132, `RB_ORPHANS=0` (0046 off) | G checksum against P1 only (play settings) |

All four: `RB_EFFECTS=rewind`, `DL_CALL=1`, `DL_REDIRECT=auto`, `DL_KEEP=count`, `RB_SKIP_STREAM=wait`, `DRAWTRACK=0`, `DRAWREFS=0`;
P133 - P135 also `RB_CHECK=0`.

**Why no 7-frame session:** P131's batch takes 14.8 ms against 10.7 at 4 frames, so it can't keep 60 fps on this PC, and its HUD and
stretched effects have no explanation yet. Rollbacks are capped at 4 frames until the batch is cheaper.

**What it decides:**
- The dust: in P132, each black frame the user notes (timer -> frame 220 + elapsed x 60) next to an RT line in
  `smash4_checksums.log` confirms 0046's teardowns; P135 without black dust (stuck effects aside) confirms it outright. The RT lines'
  `vt` fields name the instances' destroy calls for the fix.
- The misplaced effects in corrections: P133 without them; the `0059:` lines show copies in corrections and ranges moved.
- The sound: P134 without a doubled sound; the sound engine's line counts "failed as moved".
- Depth 2: P133 as clean as P129 otherwise.

## Results: run 54 (P132, P133, P134, P135), 2026-12-04

**The doubled sound is fixed; the one-frame effect problems remain; going back 4 frames every 4th frame with the byte check on is
just too slow.** All four sessions played to the end with no crash and no gameplay difference from P1 before the match's end. P134
no longer played the fireball's hit sound twice. All four still show an effect in the wrong place for a frame; P135 (the teardown
off) showed no black dust. P132 ran at 54 - 59 fps.

What the logs show: your 0:25.33 screenshot (an attack trail on the ground left of DK) comes one frame before the build tears down
a model the rollback took back, as the black dust did in run 53: the model's mesh is deleted while the graphics side still has two
frames to draw with it, and the replay's new mesh can take its memory. The new build keeps those meshes 4 frames longer. P135 (no
teardowns) still had a misplaced effect, so there is at least one other cause, not found yet. P132 took 10.95 ms per rollback against
P128's 10.66; no single part grew, and the same build change cost nothing in P134 against P130, so P132 sits right at the limit
of your frame time with the byte check on. Without it (the play settings) the rollbacks take 10.1 - 10.3 ms, the level that ran at
full speed; run 55 uses the play settings and times every part of a rollback. The `P132_` - `P135_` files can go; keep
`P1_smash4_checksums.log`, the `P107_` files and the `P69_` / `P72_` files.

## Run 55: P136, P137, P138 and P139 (the models' meshes kept until drawn, the play settings)

**Superseded by run 56 (below): don't run these.** The `P136_` - `P139_` files and `Phase2_run55_bat_files.zip` can be deleted.

Four sessions of about 5 minutes, **in this order**. Get the newest build (Actions, newest green run on
`claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0060-smash4-rollback-deferred-instance-release.patch` too.
The files `P136_sync_every4_depth4_play.bat`, `P137_mispredict2_play.bat`, `P138_mispredict4_play.bat` and
`P139_sync_every4_depth4_play_light_heap_check.bat` come with it (or unzip `Phase2_run55_bat_files.zip` into the folder with the
new `Cemu.exe`). Keep `P1_smash4_checksums.log`, the `P107_` files and the `P69_` / `P72_` files in Cemu's log folder.

1. Double-click `P136_sync_every4_depth4_play.bat` (P132 with the play settings). Set up the same match as in C8: Smash, 1 minute
   timed, items off, **Kongo Jungle 64**, you as DK vs a level 9 CPU Mario. Once it starts, don't touch the controller. **Watch**
   for an effect that is black or in the wrong place for a frame when it appears (the dust when Mario lands or rolls or DK dashes,
   DK's back-air trail, attack trails, the hit and shield rings) and **note the match timer** each time (a screenshot with the timer
   is best); and **the speed**: if the fps counter dips below 60, note the timer and how low. Also flashes, streaks, a sound played
   twice, the HUD, the music, a crash or freeze. Let it play through the results back to the main menu, wait about a minute, close
   Cemu.
2. Double-click `P137_mispredict2_play.bat` (2 frames on each wrong guess) and do the same match: as P136, plus sounds played twice
   or cut short, DK jerking or snapping into place.
3. Double-click `P138_mispredict4_play.bat` (4 frames on each wrong guess) and do the same match: as P137.
4. Double-click `P139_sync_every4_depth4_play_light_heap_check.bat` (P136 with fewer safety checks) and do the same match: above
   all the speed, against P136; and anything P136 showed.
5. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump; also send any file in
   `%LOCALAPPDATA%\CemuSmash4Dumps`. **If it freezes for more than a minute:** close Cemu (Task Manager if needed). Then go on.

**Send back:** every `P136_`, `P137_`, `P138_` and `P139_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, and any
`smash4_dump_`, `smash4_rbdiff_` or `smash4_crash_` files), zipped, and what you saw and heard in each, with the match timer (or
screenshots with it) where you noted something, and the fps where it dipped.

**Settings:**

| Session | Mode | Frames back | Meshes kept, heap checks | Diagnostics |
|---|---|---|---|---|
| P136 | sync, `RB_DEPTH=4`, `RB_EVERY=4` | 4 | `RB_RD_DEFER=4`, heap checks as before | G checksum against P1 only (play settings) |
| P137 | mispredict, `RB_DELAY=2`, `RB_GAP=0` | 2 | as P136 | as P136 |
| P138 | mispredict, `RB_DELAY=4`, `RB_GAP=0` | 4 | as P136 | as P136 |
| P139 | sync, `RB_DEPTH=4`, `RB_EVERY=4` | 4 | `RB_RD_DEFER=4`, `RB_HEAP_CHECK=restore` (one a rollback) | as P136 |

All four: `RB_EFFECTS=rewind`, `DL_CALL=1`, `DL_REDIRECT=auto`, `DL_KEEP=count`, `EFT_RINGCOPY=auto`, `SND_WINDOW=1`,
`RB_SKIP_STREAM=wait`, `DRAWTRACK=0`, `DRAWREFS=0`, `RB_CHECK=0`. No 7-frame session (capped at 4).

**What it decides:**
- The deferred release: no black dust and fewer misplaced effects in P136 - P138. Each one still seen (timer -> frame 220 +
  elapsed x 60) is checked against the RT lines (now with each LOD's `+0x4` / `+0x8` words) and the `0060 (CEMU_SMASH4_RB_RD_DEFER=4)`
  lines (instances taken off, released, deleted, waiting): one next to an RT line means something else the teardown releases; one
  far from any is the other cause.
- The speed: P136's fps against P132's 54 - 59 (byte check off now); the `0060:` lines give every part of a rollback (the restore's
  parts, every heap check, the batch's end, the saves) to choose the next cut. P139 against P136 shows what the heap checks cost.

## Run 56: P140, P141, P142, P143 and P144 (run 55 again, with the logs finding the misplaced effects)

Run 56 replaces run 55: the same four sessions with the new build, whose logs now look for the one-frame misplaced or black effects
by themselves, plus a short check of that detector. Delete the `P136_` - `P139_` files. Get the newest build (Actions, newest green
run on `claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list `0061-smash4-rollback-misplaced-effect-detection.patch`
too. The files `P140_sync_every4_depth4_play.bat`, `P141_mispredict2_play.bat`, `P142_mispredict4_play.bat`,
`P143_sync_every4_depth4_play_light_heap_check.bat` and `P144_sync_every4_depth4_detector_check.bat` come with it (or unzip
`Phase2_run56_bat_files.zip` into the folder with the new `Cemu.exe`). Keep `P1_smash4_checksums.log`, the `P107_` files and the
`P69_` / `P72_` files in Cemu's log folder.

1. Double-click `P140_sync_every4_depth4_play.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo
   Jungle 64**, you as DK vs a level 9 CPU Mario. Once it starts, don't touch the controller. **Watch the speed**: if the fps counter
   dips below 60, note the match timer and how low. You don't have to hunt for misplaced effects any more (the logs do), but note
   any you happen to see, with the timer. Also flashes, streaks, a sound played twice, the HUD, the music, a crash or freeze. Let it
   play through the results back to the main menu, wait about a minute, close Cemu.
2. Double-click `P141_mispredict2_play.bat` (2 frames on each wrong guess) and do the same match: as P140, plus sounds played twice
   or cut short, DK jerking or snapping into place.
3. Double-click `P142_mispredict4_play.bat` (4 frames on each wrong guess) and do the same match: as P141.
4. Double-click `P143_sync_every4_depth4_play_light_heap_check.bat` (P140 with fewer safety checks) and do the same match: above
   all the speed, against P140.
5. Double-click `P144_sync_every4_depth4_detector_check.bat`: a short check of the logs, not a fix. Run 54's behaviour is back on
   purpose, so a misplaced or black effect for a frame is expected. Play until the match timer reads about **0:20**, then close Cemu.
6. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump; also send any file in
   `%LOCALAPPDATA%\CemuSmash4Dumps`. **If it freezes for more than a minute:** close Cemu (Task Manager if needed). Then go on.

**Send back:** every `P140_` - `P144_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, and any `smash4_dump_`,
`smash4_rbdiff_` or `smash4_crash_` files), zipped, and what you saw and heard in each, with the match timer where you noted
something, and the fps where it dipped.

**Settings:**

| Session | Mode | Frames back | Meshes kept, heap checks | Diagnostics |
|---|---|---|---|---|
| P140 | sync, `RB_DEPTH=4`, `RB_EVERY=4` | 4 | `RB_RD_DEFER=4`, heap checks as before | G checksum against P1; `FXJUMP=1` |
| P141 | mispredict, `RB_DELAY=2`, `RB_GAP=0` | 2 | as P140 | as P140 |
| P142 | mispredict, `RB_DELAY=4`, `RB_GAP=0` | 4 | as P140 | as P140 |
| P143 | sync, `RB_DEPTH=4`, `RB_EVERY=4` | 4 | `RB_RD_DEFER=4`, `RB_HEAP_CHECK=restore` | as P140 |
| P144 | sync, `RB_DEPTH=4`, `RB_EVERY=4` | 4 | `RB_RD_DEFER=0` (run 54's), heap checks as before | as P140; to about 0:20 |

All five: `RB_EFFECTS=rewind`, `DL_CALL=1`, `DL_REDIRECT=auto`, `DL_KEEP=count`, `EFT_RINGCOPY=auto`, `SND_WINDOW=1`,
`RB_SKIP_STREAM=wait`, `DRAWTRACK=0`, `DRAWREFS=0`, `RB_CHECK=0`. No 7-frame session (capped at 4).

**What it decides:**
- The detector: P144 should have FJ lines (`smash4_checksums.log`) at about frame 2299 - 2301 (0:25.33), "in torn-down instance";
  if it has none there, the detector misses what the user saw in run 54. Its quiet lines and counts in P141 / P142 (long stretches
  without rollbacks) give its noise.
- The deferred release: P140 - P142 without FJ lines "in torn-down instance" (and none at 0:25.33); every other FJ line after a
  restore is a misplaced effect with its frame, timer and buffer, to tell you where to look, and to fix next.
- The speed: P140's fps against P132's 54 - 59 (byte check off now); the `0060:` lines give each part of a rollback, the `0061` line
  the detector's own cost; P143 against P140 shows what the heap checks cost.

## Results: run 56 (P140, P141, P142, P143, P144), 2026-12-04

**0060 ends the black dust; the logs' new detector didn't see it, and its lines were mostly noise.** All five sessions ran with no
crash and no gameplay difference from P1 before the match's end. You saw no black dust and no flashes in P140 - P143 (0060 on), and
the black dust several times in P144 (0060 off, run 54's behaviour). P141 and P142 ran at 60 fps with occasional single-frame dips
and no doubled or cut sounds and no snapping; P140 ran at 54 - 60, and P143 (the lighter heap check) no differently.

What the logs show:
- The detector's FJ lines were the same with and without the dust: the same line at 0:25.35 (frame 2299, an effect buffer read
  from 0058's copy) in P140, P143 and P144, and the same share of rollbacks with a teardown had a line in P144 (32 of 113) as in
  P140 (51 of 182).
  Its "built" bytes are leftovers and its "drawn" bytes a sane position: the game fills some effect buffers after their draw call,
  which the graphics side reads later anyway. In P141, where many frames are far from a rollback, the flags far from one outnumber
  those right after one (458 to 65 in the match), so they don't come from the rollbacks. None of them was in a torn-down model.
- The detector never looked at the dust's memory in a way that could see it: no line in the models' instances, whose memory a new
  model can take over once the instance is released. The new build watches those instances directly.
- Speed: in the match the game's side of a frame waited about 9.3 ms for the graphics side in P140 (9.1 in P143), so the rollbacks
  (2.4 ms to restore, then 4 frames re-run at about 1.1 ms each, about 6.7 ms every 4th frame) fit; the detector cost about 0.5 ms
  a frame on the graphics thread and 0.7 ms on the GPU thread, which is where the dips are likely to come from (not confirmed).
  Run 57's P148 runs P145 without the detector to show it.

The `P140_` - `P144_` files can go; keep `P1_smash4_checksums.log`, the `P107_` files and the `P69_` / `P72_` files.

## Run 57: P145, P146, P147 and P148 (the detector's noise cut, the dust's memory watched)

Get the newest build (Actions, newest green run on `claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list
`0062-smash4-rollback-detector-noise-instance-watch.patch` too. The files `P145_sync_every4_depth4_play.bat`,
`P146_mispredict2_play.bat`, `P147_sync_every4_depth4_dust_check.bat` and `P148_sync_every4_depth4_speed_check.bat` come with it (or
unzip `Phase2_run57_bat_files.zip` into the folder with the new `Cemu.exe`). Keep `P1_smash4_checksums.log`, the `P107_` files and
the `P69_` / `P72_` files in Cemu's log folder.

1. Double-click `P145_sync_every4_depth4_play.bat`. Set up the same match as in C8: Smash, 1 minute timed, items off, **Kongo
   Jungle 64**, you as DK vs a level 9 CPU Mario. Once it starts, don't touch the controller. Watch the speed (if the fps counter
   dips below 60, note the match timer and how low) and note any effect black or in the wrong place for a frame, with the timer.
   Also flashes, streaks, a sound played twice, the HUD, the music, a crash or freeze. Let it play through the results back to the
   main menu, wait about a minute, close Cemu.
2. Double-click `P146_mispredict2_play.bat` (2 frames on each wrong guess) and do the same match: as P145, plus sounds played twice
   or cut short, DK jerking or snapping into place.
3. Double-click `P147_sync_every4_depth4_dust_check.bat`: a check of the logs, not a fix. As in P144 the black dust is expected;
   note the match timer each time you see it. **Stop early: once the match timer reads 0:20 or less (about 40 seconds into the
   match), close Cemu yourself** - the session doesn't stop on its own, and the window says so too.
4. Double-click `P148_sync_every4_depth4_speed_check.bat` (P145 with the logs' detector off) and do the same match: only the speed,
   against P145.
5. **If Cemu closes or crashes:** the .bat window still renames the logs and any crash dump; also send any file in
   `%LOCALAPPDATA%\CemuSmash4Dumps`. **If it freezes for more than a minute:** close Cemu (Task Manager if needed). Then go on.

**Send back:** every `P145_` - `P148_` file (`smash4_probe.log`, `smash4_checksums.log`, `log.txt`, and any `smash4_dump_`,
`smash4_rbdiff_` or `smash4_crash_` files), zipped, and what you saw and heard in each, with the match timer where you noted
something, and the fps where it dipped.

**Settings:**

| Session | Mode | Frames back | Meshes kept | Diagnostics |
|---|---|---|---|---|
| P145 | sync, `RB_DEPTH=4`, `RB_EVERY=4` | 4 | `RB_RD_DEFER=4` | G checksum against P1; `FXJUMP=1` (0062: the effect heap, the instances watched) |
| P146 | mispredict, `RB_DELAY=2`, `RB_GAP=0` | 2 | as P145 | as P145 |
| P147 | sync, `RB_DEPTH=4`, `RB_EVERY=4` | 4 | `RB_RD_DEFER=0` (as P144) | as P145; to 0:20 |
| P148 | sync, `RB_DEPTH=4`, `RB_EVERY=4` | 4 | `RB_RD_DEFER=4` | G checksum against P1; `FXJUMP=0` |

All four: `RB_EFFECTS=rewind`, `DL_CALL=1`, `DL_REDIRECT=auto`, `DL_KEEP=count`, `EFT_RINGCOPY=auto`, `SND_WINDOW=1`,
`RB_SKIP_STREAM=wait`, `DRAWTRACK=0`, `DRAWREFS=0`, `RB_CHECK=0`, heap checks as before.

**What it decides:**
- The dust: P147's FR lines (`smash4_checksums.log`) say whether the graphics side reads a released model's memory after the
  release and whether the bytes changed by then, at the frames whose timers you note; P145's (0060 on) should show no changed reads.
- The noise: P145 / P146's FJ lines after the cut. Any left after a restore is a candidate for a real misplaced effect.
- The speed: P148 against P145, and the 0061 line's costs (now the effect heap only).

## Results: run 57 (P145, P146, P147, P148), 2026-12-04

What the user saw: P145 no black dust, 54 - 60 fps, the one-frame misplaced effects still there (DK's back-air trail at 0:04);
P146 the same at a steady 60; P147 the black dust at 0:54.50, 0:49.90, 0:37.03, 0:35.96, 0:35.03 and later (0060 off, as
expected); P148 54 - 60 fps, the misplaced first frames still there.

The logs (frame = 220 + (60 - seconds left) x 60):
- **The dust follows the teardowns.** The five dust times are frames 550, 826, 1598, 1662 and 1718; each is one frame before a
  0046 teardown (RT lines at 551, 827, 1599, 1663, 1719, instances `0x4173e440`, `0x41745440`, `0x41794440` / `0x41798900`,
  `0x417900c0`). The `+0x4` / `+0x8` words were 0 at every teardown.
- **Why 0062's watch saw nothing (FR 0).** It watched 20 - 31 released instances per 600 frames and counted no GPU read of them.
  Cemu gives a shader whose uniform-block reads all use fixed offsets (the models' shaders) its uniforms in a "remapped" mode
  that reads the bytes straight from memory, and the hook 0049 added never passed those blocks on; so the watch couldn't see the
  models' reads at all. 0063 passes them on (and the textures while the watch runs). That is by reading Cemu's code; run 58's
  P154 confirms it if FR lines appear at the dust frames.
- **0061 / 0062's remaining FJ lines are noise.** In the match they were all effect-heap attribute buffers (sizes `0x50` and
  `0x80`, one pixel shader), in bursts of about 50 at the same frames in P145 and P146 (600, 2000, 2900, 3200, 3300, 3800); in
  P146 186 came in quiet frames against 36 after restores. No line fell near 0:04 (frames 3560 - 3600), so the detector doesn't
  see the back-air trail. It isn't worth keeping on: 0063 keeps only 0062's watch (`CEMU_SMASH4_FXJUMP=watch`) and adds a direct
  check instead (below).
- **The speed.** Live frames a wall second, frames 1200 - 3600: P145 57.1 - 58.9, P148 (no detector) 57.8 - 59.6, P146 59.9 -
  60.0. So the dips aren't the detector. A sync batch (4 frames back every 4th frame) took 10.2 - 10.7 ms on average, 6.1 - 6.7
  ms 2 frames back (P146): the restore 2.4 ms (heap check before 0.64, 0025's ranges 0.62, pages 0.39, copies 0.17, the rest
  small; after the restore 0.2 + 0.29 more of heap checks) and four re-run passes of about 1.9 ms each (step 0.78, save 0.33,
  the draw side the rest). The draw side waits about 9 ms a frame for the render in sync sessions, so the logic thread has about
  7.7 ms of its own work a frame; a 10.5 ms batch every 4th frame runs past the frame's room.

## Run 58: P149 - P154, by themselves (the frame rate cut, the draws written, unattended runs)

New build: patches 0001 - 0064 (`cemu/README.md`, "The frame rate, and the draws written (0063)" and "Unattended runs (0064)").
This run runs itself: one file starts every session in turn and makes one zip at the end.

**Steps:**
1. Unzip `Phase2_run58_bat_files.zip` and put every file in it (`RUN58.bat`, `smash4_auto.ps1`, `P149_...` to `P154_...`) next
   to the new `Cemu.exe`. `tape_C8.bin` and `P1_smash4_checksums.log` stay in Cemu's log folder, as before.
2. Double-click `RUN58.bat`. It finds Smash 4 in Cemu's folders by itself; if it can't, it asks you to drag the game's
   `cross_f.rpx` (in the game's `code` folder) onto its window once.
3. **The first time only, about 3 minutes with you:** the window explains it, then Cemu starts the game by itself. Set up the
   C8 match by hand (Smash, 1 minute timed, items off, Kongo Jungle 64, you as DK vs a level 9 CPU Mario); if the rules already
   say 1 minute and items off, don't open the rules. Go calmly: after each new screen appears, wait 2 seconds before pressing
   anything, and press each button once. Don't touch the controller during the match. After it, if a results screen stays up,
   press A once. Then leave it: Cemu closes by itself about 2 minutes after the match. Your menu presses are kept in
   `menutape_C8.bin` in the log folder; later runs start by themselves with it.
4. **Then walk away.** P150 - P154 start the game, go through the menus, play the match, come back to the menus and close Cemu
   on their own (about 25 minutes in all). If one of them doesn't start its match by itself, the window says so, and from there
   each session needs you as in earlier runs (it tells you what to do).
5. At the end the window says which file to send: `Run58_results.zip`, next to `Cemu.exe`. Send that one file, and anything you
   noticed if you watched.

**The sessions:**

| Session | Mode | What it measures |
|---|---|---|
| P149 | no rollback (`RB=save`); the first time, the menus recorded | the reference: every draw of live frames 2290 - 2310 and 3560 - 3600 (0:04, the back-air trail) written with its bytes |
| P150 | sync, 4 frames back every 4th frame, 0063's cuts | the speed: presents late per 600 frames, batches by wall time |
| P151 | as P150 with run 57's costs (`RB_RERUN_SAVES=all`, `RB_HEAP_CHECK=on`) | the cuts' gain, same build |
| P152 | mispredict, `RB_DELAY=4`, `RB_GAP=0`, 0063's cuts | the realistic case's speed |
| P153 | as P150, the same draws written, `FXJUMP=watch` | the misplaced first frames: its draws against P149's |
| P154 | as P153 with `RB_RD_DEFER=0`, to frame 2620 (0:20) | the dust: FR lines now that the models' uniform blocks are seen |

All of them: `RB_EFFECTS=rewind`, `DL_CALL=1`, `DL_REDIRECT=auto`, `DL_KEEP=count`, `EFT_RINGCOPY=auto`, `SND_WINDOW=1`,
`RB_SKIP_STREAM=wait`, `DRAWTRACK=0`, `DRAWREFS=0`, `RB_CHECK=0`; the G checksum against P1 on every frame. P150, P152 - P154:
`RB_RERUN_SAVES=reach`, `RB_HEAP_CHECK=restore`.

**What it decides:**
- The frame rate: the `0063: presents` line every 600 frames in P150 / P152 (late presents, those next to a restore, batches by
  wall time) against P151's. The aim is no late present at sync depth 4 every 4th frame and in mispredict 4.
- The misplaced first frames: `tools/rollback/compare_fxdraws.py P153_smash4_fxdraws_s1.txt P149_smash4_fxdraws_s1.txt` lists
  every draw P153 made that P149 didn't, with the bytes it drew from; one right after a restore at 0:04 is the back-air trail.
- The dust's path: P154's FR lines at frames 550, 826, ... (one before each teardown) name what the graphics side read.
- Whether the unattended run works: each session's `_smash4_done.txt` and the `[auto]` lines in its probe log (the scenes, the
  menu tape's reads replayed, left live and missed).

## Research after run 57 (no tests): the batch's time, the misplaced first frames, the particles' random course, cleanup

**Where a sync batch's time goes** (run 57's P148, 4 frames back every 4th frame, 886 batches; medians from its `K` / `KT` lines
and 0060's `ms each` lines; `cemu/README.md`, "Where a pass's time goes (0065)"):

| Part | ms | Cut |
|---|---|---|
| the heap walk before the restore (0023) | 0.73 | shared with 0025 since 0063 |
| 0025's ranges | 0.63 | 0063: from the same walk (about 0.6 off) |
| the kills, teardowns, 0041 / 0053, 0058 / 0059's copies, lists | 0.45 | - |
| the pages put back (about 565) | 0.39 | already only the pages written since (incremental) |
| the heap checks after the restore and the batch (`RB_HEAP_CHECK=on`) | 0.5 | `RB_HEAP_CHECK=restore` (run 58 / 59) |
| four re-run steps | 2.85 | can't: the game's simulation |
| four re-run saves (each mostly the write watch, 0.3) | 1.22 | 0063's merged saves keep one (about 0.9 off); 0065's buffer a little more |
| the rest of the four passes, the parked render threads, the others | about 3.7 | 0065 splits it |
| the batch | 10.0 (mispredict 2: 6.2) | about 8 expected with 0063 (unconfirmed) |

The budget is about 9 ms (the frame's 16.7 ms less the logic thread's own 7.7 ms). Ideas checked and dropped: skipping re-run
draw sides (they compute the collision, joint matrices and camera the next step reads, run 1's P2, and build display lists live
renders call later: 35 - 69 calls per 600 frames in P148); skipping the re-run passes' GX2 calls (the same lists); the park
(0.01 ms a park); a barrier on the command manager (up to 2 vsyncs a rollback, earlier). Emulator rollbacks elsewhere (GGPO
games, Brawlback on Dolphin, RetroArch's run-ahead) all re-run whole frames and stay under budget with a cheap state copy; here
the copy is already incremental (dirty pages from the write watch), so what's left is the game's own work per re-run pass.
Still open, for after run 59's split: what the 0.8 ms of each re-run pass outside the step and the save is (the draw side's own
work, a wait, or the host between thread slices), and whether the write watch's reset (about 0.35 ms a save) can be cheaper
(fewer regions, or the reset only for the pages it returned).

**The misplaced first frames (DK's back-air trail).** No new logs this round. Three candidates, and how run 59's P159 against
P155 (`tools/rollback/compare_fxdraws.py`) tells them apart:
- a stale ring slot: the effect's first draw after a restore reads a ring block the pending frames still held (0058's copies);
  its bytes then match P155's draw of an earlier frame (the tool's nearest match is a frame or two before);
- a pre-rollback transform: the emitter's spawn matrix taken from the bone matrices the draw side computed before the restore
  (matches P155's draw of the frame the rollback started at);
- a pending frame's matrix: the spawn read from the frame on its way to the screen (matches the frame before the live one).
A fix goes behind a setting once one of these matches; none can be told apart without P159's draws.

**The particles' random course (a design, not built).** The gameplay is identical (G lines), but the particles' own random
numbers (the effect library's) aren't found yet. Plan: (1) find it with a hunt like 0011's: over a few live frames, the words in
the effect heap and the effect library's data that change every frame with particles alive, tested against the generators the
library could use (a 32-bit LCG, xorshift128's four words), and logged with who wrote them (the attribution); (2) reseed it at
each pass's start from (the session's seed, the frame), in live and re-run passes alike (`CEMU_SMASH4_FX_RESEED=1`, off by
default), so the same frame draws the same particles in any run; (3) check with FXDRAWS that P155 and a rollback session then
draw byte-identical particle frames. Risk: a generator also used by the gameplay would change the match (the G lines show it at
once).

**Cleanup before phase 3 (notes only, nothing removed):**
- dead: 0024's `RB_SKIP_DRAW_WAIT` (hung in run 18, never on), 0050's `RB_PRESENT_WAIT` (never helped), 0031's `RB_PRESENTS=kick`
  (0040 replaced it), 0061's `FXJUMP=1 / 2` (noise in run 57; keep `watch` until the dust and the misplaced frames are closed),
  `PROBE2_OFF` / `HASH_EVERY` / `CHECKSUM_BLOCKS` (every session sets them the same way: make that the default);
- diagnostics to fold into one optional log (`CEMU_SMASH4_DIAG`): GPUCHECK, GPUSEQ, DRAWREC, DRAWREFS, DRAWTRACK (0045),
  FXDUMP, FXWORDS, GAMEPLAY_VALUES, FXDRAWS (keep until the misplaced frames are closed), 0011's hunt and watched words,
  0013 - 0015's traces, 0021 / 0022 / 0026's waits, 0039's draw-wait timing, 0060's part timing, 0063's presents, 0065's split;
- defaults to settle with run 59: `RB_HEAP_CHECK=restore`, `RB_RERUN_SAVES=reach` (then drop `all`), `RB_CHECK=0` for play;
- folding: 0001 - 0065 into a few patches by subject (determinism; the snapshot and the re-run; effects; display lists and the
  GPU; sound; diagnostics), the settings above as their defaults.

## Run 59: P155 - P161, by hand (replaces run 58; the pass split)

Run 59 replaces run 58: the same sessions under new numbers, on the build with 0065 (`cemu/README.md`, "Where a pass's time
goes (0065)"), plus mispredict 2. Every session is a double-click as before run 58: no RUN file, no PowerShell, no menu tape.

Get the newest build (Actions, newest green run on `claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list
`0065-smash4-rollback-pass-split.patch`. Unzip `Phase2_run59_bat_files.zip` (the bats only) into the folder with the new
`Cemu.exe`. Keep `tape_C8.bin` and `P1_smash4_checksums.log` in Cemu's log folder.

Each session: double-click it, set up the same match as in C8 (Smash, 1 minute timed, items off, **Kongo Jungle 64**, you as DK
vs a level 9 CPU Mario), don't touch the controller once it starts, let it play through the results back to the main menu, wait
about a minute, close Cemu. The window renames the logs to `P15x_...`. P160 is the exception: close Cemu once the match timer
reads 0:20.

| Session | Mode | What it tests | Watch for |
|---|---|---|---|
| P155 | no rollback (`RB=save`), FXDRAWS 2290 - 2310 and 3560 - 3600 | the reference for P159's draws | nothing should be off: it's the plain game |
| P156 | sync, 4 back every 4th frame, 0063's cuts (`RERUN_SAVES=reach`, `HEAP_CHECK=restore`) | the speed with the cuts; 0065's split | fps dips below 60 (note the timer) |
| P157 | as P156 with run 57's costs (`RERUN_SAVES=all`, `HEAP_CHECK=on`) | what 0063's cuts gain (0065's buffer is in both) | the same; it may dip more |
| P158 | mispredict, `RB_DELAY=4`, `RB_GAP=0`, the cuts | the realistic case's speed | dips, DK snapping, a sound twice |
| P159 | as P156, FXDRAWS as P155, `FXJUMP=watch` | the misplaced first frames against P155 | an effect in the wrong place for a frame (the timer; 0:04 is the back air) |
| P160 | as P159 without FXDRAWS, `RB_RD_DEFER=0`, by hand to 0:20 | the dust's path (FR lines) | the black dust is expected here |
| P161 | mispredict, `RB_DELAY=2`, `RB_GAP=0`, the cuts | the shallow realistic case, with the split | dips (run 57's P146 held 60) |

All of them: `RB_EFFECTS=rewind`, `DL_CALL=1`, `DL_REDIRECT=auto`, `DL_KEEP=count`, `EFT_RINGCOPY=auto`, `SND_WINDOW=1`,
`RB_SKIP_STREAM=wait`, `RB_RD_DEFER=4` (P160: 0), `DRAWTRACK=0`, `DRAWREFS=0`, `RB_CHECK=0`; the G checksum against P1 on every
frame. Send every `P155_` to `P161_` file, zipped.

**What it decides:**
- The frame rate: `0063: presents` in P156 / P158 / P161 against P157 (late presents, batches by wall time), and `KT` / `K` lines.
- Where the rest of a pass goes: `0065: the logic thread's time between marks`, re-run passes: `step -> step return` is the step,
  `step return -> saved` the save, and the pairs from `saved` round to `step` the draw side, its wait and the loop. The biggest of
  those is the next cut.
- The misplaced first frames: `compare_fxdraws.py P159_smash4_fxdraws_s1.txt P155_smash4_fxdraws_s1.txt` (the three candidates
  above).
- The dust's path: P160's FR lines one frame before each teardown.

## Results: run 59 (P155 - P161), 2026-12-05

The user: P156 59 - 60 fps (mostly 60), P157 52 - 59 (mostly 55), P158 58 - 60 (mostly 60), P159 had the misplaced effect as
expected, P160 the black dust (expected: `RB_RD_DEFER=0`), P161 55 - 60 (mostly 60).

- **Gameplay**: the G checksum matched P1's on every match frame in every session. The first mismatches are after the match (frame
  3949 / 3950 in P155, P156, P157, P159 and P161, the post-match scene; 4505 in P158); P160 (stopped at 0:20) has none.
- **0063's cuts work**: depth 4 every 4th frame, batch median 9.97 ms with run 57's costs (P157) against 7.69 ms with the cuts
  (P156); the re-run saves 1.23 against 0.36 ms. Batches by wall time mostly 8 - 12 ms in P157, 6 - 10 ms in P156; late presents
  (over 20 ms) 11 - 40 per 600 frames in P157, 4 - 22 in P156.
- **0065's split**: a re-run pass is its draw side 0.63 - 0.73 ms, the step 0.59 - 0.64 ms and the save 0.10 ms. Run 57's
  unexplained 0.8 ms is the re-run draw side's own guest work (state the next step reads: it can't be skipped). A live pass's draw
  wait is 9.1 - 9.4 ms (the logic thread waiting for the render: room the batch uses).
- **Why P156 dips to 59**: its late presents follow the batches of 10 ms and more, which cluster in frames 348 - 784, where every
  part of the batch is slower at once (the host busy, not one part of the batch).
- **The 600-frame hitch**: every session, P155 (no rollback) included, has a 30 - 61 ms present at frames 830, 1430, 2030, 2630 and
  3230: 0033's attribution sampling again every 600 frames (`RB_ATTRIB_EVERY`, first at 230). About one present over 41.7 ms
  per 600 frames.
- **Why P161 (mispredict 2) reads 55 while P158 holds 58 - 60**: P161's batches are 5.14 ms every 2 frames, and its late-present
  counts are the same as P155's: the dips the user saw are most likely the attribution hitches above. There was no per-present
  frame log to prove it: 0066 adds one (`LP` lines). P158 had few long batches (15).
- **The misplaced first frames** (`compare_fxdraws.py P159_smash4_fxdraws_s1.txt P155_smash4_fxdraws_s1.txt`, windows 2290 - 2310
  and 3560 - 3600): 13,828 draws compared, 294 differ; by GPU frames since the last restore 37 / 48 / 32 / **177** (0 / 1 / 2 / 3).
  Outside the third GPU frame after a restore the effect draws match byte for byte, so the particles' random course isn't it (no
  reseed needed). The third frame is the one the command manager draws from draw side K during the batch: its effect draws bind
  the view ring's block (K - 4) mod 3, K - 1's, through the restored state's block pointer (other threads' binds during the batch,
  then 0058's copy of that block), and 0059's ranges hold the bytes as they were at the restore rather than as the draw side built
  them. Of the three candidates it's **the stale ring slot** (not a pre-rollback transform, not the pending frame's matrix).
  Not effect-related and still open: a few draws differ on every frame (vs `107013fd...` / ps `7627c6...`, attribute buffer +0x480).
- **The black dust** (P160's FR lines): the GPU reads a released instance's vertex uniform block at restore + 0 to + 2 GPU frames,
  its bytes overwritten after the release (`4.601e-41 0 0 0`): freed memory reused before the frames on their way to the screen
  were drawn. 0060's deferral (`RB_RD_DEFER=4`, the default) is the fix; nothing new needed.

## Run 60: P162 - P168, by hand (the effect fix, the hitch test)

On the build with 0066 (`cemu/README.md`, "Effects from draw side K's block, late presents named (0066)"). Get the newest build
(Actions, newest green run on `claude/msc-c-moveset-code-rbda9p`); `patches-applied.txt` must list
`0066-smash4-rollback-ring-shift-late-presents.patch`. Unzip `Phase2_run60_bat_files.zip` (the bats only) into the folder with the
new `Cemu.exe`. Keep `tape_C8.bin` and `P1_smash4_checksums.log` in Cemu's log folder.

Each session: double-click it, set up the same match as in C8 (Smash, 1 minute timed, items off, **Kongo Jungle 64**, you as DK
vs a level 9 CPU Mario), don't touch the controller once it starts, let it play through the results back to the main menu, wait
about a minute, close Cemu. The window renames the logs to `P16x_...`.

| Session | Mode | What it tests | Watch for |
|---|---|---|---|
| P162 | no rollback (`RB=save`), FXDRAWS 2290 - 2310 and 3560 - 3600 | the reference for P163's and P168's draws | nothing should be off |
| P163 | sync, 4 back every 4th frame, 0063's cuts, FXDRAWS, `FXJUMP=watch`, `RB_EFT_RINGSHIFT=view`, `RB_EFT_RANGES_AT=kick` | the effect fix against P162 (P159 without it) | an effect in the wrong place or black for a frame (0:04 is the back air) |
| P164 | sync, 4 back every 4th frame, `RERUN_SAVES=reach`, `HEAP_CHECK=sample`, the fix on | the speed with the fix and the sampled heap check | fps under 60 (with the timer) |
| P165 | P164 with `RB_ATTRIB_EVERY=0` | the hitch test: no attribution repeat every 600 frames | the same; the dips should be fewer |
| P166 | mispredict, `RB_DELAY=4`, `RB_GAP=0`, P165's settings | the realistic case | dips, DK snapping, a sound twice, an effect off |
| P167 | mispredict, `RB_DELAY=2`, `RB_GAP=0`, P165's settings | the shallow realistic case (P161 read 55) | dips |
| P168 | P163 with `RB_EFT_RINGSHIFT=all` | whether the emitter rings need the shift too | as P163 |

All of them: `RB_EFFECTS=rewind`, `DL_CALL=1`, `DL_REDIRECT=auto`, `DL_KEEP=count`, `EFT_RINGCOPY=auto`, `SND_WINDOW=1`,
`RB_SKIP_STREAM=wait`, `RB_RD_DEFER=4`, `DRAWTRACK=0`, `DRAWREFS=0`, `RB_CHECK=0`; the G checksum against P1 on every frame.
Send every `P162_` to `P168_` file, zipped.

**What it decides:**
- The effect fix: `compare_fxdraws.py P163_smash4_fxdraws_s1.txt P162_smash4_fxdraws_s1.txt` (and P168's): the unmatched draws in
  the third GPU frame after a restore (177 in P159) should be gone; the `0066:` line counts the binds moved, and the ranges taken
  from a kick image and how many differed from the restore's bytes.
- The frame rate: the `LP` lines (frame, ms, frames since a restore, attribution) in P164 against P165: if the hitches are the
  attribution's, P165 has none at 830, 1430, ...; `0063: presents` and the `0060:` line's `sample:8, skipped N` for the heap check.
- Whether mispredict 2 and 4 hold 60 with the hitch gone (P166, P167).

## Results: run 60 (P163 - P168), 2026-12-05

P162 (the reference) wasn't sent; run 59's P155 (no rollback, the same tape, 0065's build) is the reference below. The user: P163
still had the misplaced back-air trail at 0:04; P164 59 - 60 fps with a 55 fps stutter at the match's start; P165 a steady 60 but
55 in the first moments of the match; P166 and P167 the same as P165; P168 59 - 60; the first-frame effect bug in every session.

- **Gameplay**: the G checksum matched P1's on every match frame in every session (first mismatch 3950 in P163, P165, P167 and P168,
  4508 in P164 and P166: both after the match).
- **The ring shift (0066) never ran.** `0066: ... moved to draw side K's block 0, in it already 0, no live block known 248 - 528`
  a window in P163, `rings known 0` at every restore (148 a window); P168 (`all`) knew the emitter rings (77 - 146 a window) but not
  the view ring, and moved nothing either. It took the target from the logic thread's live binds, and the logic thread never binds
  the view ring.
- **What the misplaced draws read** (`compare_fxdraws.py` P168 against P155, 3555 - 3600: 9,021 draws, 325 differ). The effect
  draws of frame 3576 (sync: the rollback at 3576 restores the save of 3572 and re-runs 3573 - 3576) bind the view ring's block
  `0x47E45F00`, the one frame 3572 (and 3575) used, read from 0058's copy (109 uniform blocks with the bytes of the frame before);
  P155 binds `0x47EA9C00` there. Their emitter-ring buffers (`0x47F71880`, `0x47F72xxx`) are 3576's own, the bytes the same (they
  show as different only because 0058's copy moves their address). So the stale data is the view ring's block: the other thread
  that binds the view ring draws frame K after K's step return, during the batch, through the effect library's pointer, which the
  restore has rewound to the saved frame's block. The view ring is the right ring, K the right frame, the copy holds the right bytes;
  0066 had no target because it learned it from the wrong thread. 0067 learns it from the other threads' own live binds.
- **The kick images (`RANGES_AT=kick`) changed nothing**: no range's bytes at the kick differed from the restore's (0 of 615 - 3224 a
  window).
- **The 600-frame stutter was the attribution's repeat**: `LP` lines at 832 - 834, 1431 - 1434, 2034, 2634, 3232 - 3234 (attribution 1,
  or 4 - 5 GPU frames after the restore next to it) in P163, P164 and P168; none in P165 - P167 (`RB_ATTRIB_EVERY=0`).
- **The dip at the match's start is the first attribution**: in every session four presents of 41 - 88 ms at frames 230 - 232 with
  the attribution sampling (`LP 230 41.3 99 1`, `LP 232 83.9 99 1` ...): 198 ms of write-watch reads over MEM2, MEM1 and the
  foreground bucket (`attribution done (399 thread switches, 333 write watch reads, 198 ms)`). The first rollback (frame 240) adds one
  present of 25 - 33 ms; the first batches (frames 240 - 400) take 8.2 - 8.5 ms (median) against 7.4 - 7.6 after (5.7 against 5.1 in
  mispredict 2), the snapshot and the caches warming up. Not shader compiles (no LP lines without a rollback or attribution near) and
  not the game: the LP lines after the match (4492 - 4521, no restore near) are the results screen's loading, in every session.
- **The heap check sampled (`sample`) saved nothing**: heap check before 0.11 ms but 0025's ranges 1.06 ms (it walks the heaps itself
  when 0023's walk is left out) against 0.83 + 0.37 ms with `restore` (P163).
- Batches: sync depth 4 7.4 - 7.6 ms median (P163 - P165, P168), mispredict 4 7.4 (P166), mispredict 2 5.1 (P167).
- P163's draws also differ from P168's and P155's on every frame (shaders `268bd7ee...`, `ccfaf3fd...`, the same in GPU frames 0 - 3
  after a restore): not the rollback; P168 doesn't have them.

## Run 61: P169 - P174, by hand (the ring shift learned, the start hitch)

On the build with 0067 (`cemu/README.md`, "The ring shift learned, the start-of-match hitch (0067)"). The bats come in the Cemu
build's artifact: get the newest green run on `claude/msc-c-moveset-code-rbda9p` (Actions); `patches-applied.txt` must list
`0067-smash4-rollback-ring-shift-learned-start-hitch.patch` and `bats-included.txt` the six `P169_` to `P174_` bats. Keep
`tape_C8.bin` and `P1_smash4_checksums.log` in Cemu's log folder.

Each session: double-click it, set up the same match as in C8 (Smash, 1 minute timed, items off, **Kongo Jungle 64**, you as DK
vs a level 9 CPU Mario), don't touch the controller once it starts, let it play through the results back to the main menu, wait
about a minute, close Cemu. The window renames the logs to `P1xx_...`.

| Session | Mode | What it tests | Watch for |
|---|---|---|---|
| P169 | sync, 4 back every 4th frame, 0067's defaults, `RB_EFT_RINGSHIFT=view`, FXDRAWS 2290 - 2310 and 3560 - 3600, `FXJUMP=watch` | the effect fix (the diagnostic: `0067:` lines, the draws against P170) | DK's back-air trail at 0:04 in the right place on its first frame; any effect off for a frame |
| P170 | no rollback (`RB=save`), FXDRAWS as P169 | the same build's reference for P169's draws | nothing should be off |
| P171 | sync, 4 back every 4th frame, 0067's defaults, the ring shift | the speed with the first attribution over the regions only | 60 from the match's start (the 55 dip should be shorter or gone) |
| P172 | P171 with `RB_ATTRIB_AT=120` | the first attribution in the countdown instead of at the match's start | a stutter in the countdown is expected; 60 from the GO |
| P173 | mispredict, `RB_DELAY=4`, `RB_GAP=0`, P171's settings | the realistic case | dips, DK snapping, a sound twice, an effect off |
| P174 | mispredict, `RB_DELAY=2`, `RB_GAP=0`, P171's settings | the shallow realistic case | dips |

0067's defaults, written out in the bats: `RB_RERUN_SAVES=reach`, `RB_HEAP_CHECK=restore`, `RB_ATTRIB_FIRST=regions`,
`RB_ATTRIB_EVERY=0`. All of them also: `RB_EFFECTS=rewind`, `DL_CALL=1`, `DL_REDIRECT=auto`, `DL_KEEP=count`, `EFT_RINGCOPY=auto`,
`SND_WINDOW=1`, `RB_SKIP_STREAM=wait`, `RB_RD_DEFER=4`, `DRAWTRACK=0`, `DRAWREFS=0`, `RB_CHECK=0`; the G checksum against P1 on
every frame. Send every `P169_` to `P174_` file, zipped.

**What it decides:**
- The effect fix: `compare_fxdraws.py P169_smash4_fxdraws_s1.txt P170_smash4_fxdraws_s1.txt`: the view blocks of the frame drawn
  during each batch (`0x47E45F00` against `0x47EA9C00` at 3576 in run 60) should now match; `0067: ring shift at the restore of
  frame ...` lines show each ring's votes and the block chosen, `0067: ring shift, the batch's other-thread ring binds: moved N`.
- The start: the `LP` lines at 230 - 232 (and at 120 - 122 in P172) against run 60's four of 41 - 88 ms; `attribution done (...)`
  for its time; the G checksum for P172 (an earlier attribution must leave out the same ranges).
- Whether all four rollback sessions hold 60 with 0067's defaults.

## Results: run 61 (P169 - P174), 2026-12-05

The user: P169 still had the first-frame effects in the wrong place; P170 (the reference) normal; P171 60 fps from the match's
start; P172 an extremely short stutter in the countdown and 60 after; P173 no dips, 60 the whole time, only the occasional
first-frame effect distance; P174 the same as P173. **The frame rate is solved**: 0067's defaults stay the defaults (all four were
written out in the bats) and `RB_ATTRIB_AT` stays available. The first-frame effect position is the one problem left.

- **Gameplay**: the G checksum matched P1's on every match frame in every session (first mismatch 3950 in P169 - P171, 3949 in
  P172 - P174: both after the match).
- **0067 learned the view ring and moved nothing.** The votes were clean in every window (frame 600: `0x47F0D900 236/0/0`,
  `0x47E45F00 0/244/0`, `0x47EA9C00 0/0/242`: each block bound by other threads at one live kick count mod 3 only), a block was
  chosen at every restore from frame 255 on, and every logged batch said `moved 0, in the block already 4`.
- **What the misplaced draws read** (`compare_fxdraws.py` and the view block of each drawn frame, P169 against P170, the same build
  without rollbacks, 2290 - 2310 and 3560 - 3600). In every frame drawn during a batch (GPU frame 3 after the restore; 22 of 22 in the
  two windows, 110 draws with the shaders `f9dfbe5a...`, `b52acbeb...`, `e30a4f84...` among them) the effects bind the view ring's block
  of the frame drawn before it, through 0058's copy; P170 binds the next block. 3574: P169 `0x47F0D900` (copy `#54c0`, the same bytes as
  3573's view) against P170 `0x47E45F00`; 2290, 2294, 2298, ... and 3578, 3582, ... the same, one block back each time. Every other
  frame's view block matches P170's. The same frames' emitter-ring buffers are the frame's own (P170's addresses).
- **The mechanism.** Live, the thread that binds the view ring draws frame f after the live kick of f + 1, so at live kick count k
  it binds the block of frame k - 1 (that is what 0067's votes record). During a batch, frame K (the restore's frame) is drawn
  before kick K + 1, and 0067 chose the block voted at K's own kick count: K - 1's block. The one the reference binds for K is the
  block voted at the next kick count, (K + 1) mod 3: for 3575, `0x47E45F00`, what P170 bound. The draws were "in the block already"
  because the restored pointer at depth 4 also points at K - 4's block, and K - 4 = K - 1 mod 3: that is why run 60's reading
  ("the restored pointer") fitted the same data, and why 0067's choice changed nothing.
- **Not the rollback**: P169 and P170 also differ in about 90 particle attribute buffers a window in GPU frames 0 - 2 after a
  restore (`ae`); P169's bytes there are run 59's P155's (no rollback) and P170's particles took another random course.
- **Speed.** The first attribution over the regions took 38 - 51 ms (198 in run 60) and gave one present of 35 - 39 ms at frame 232
  (`LP 232 ... 99 1`) and one of 25 - 32 at the first rollback (240). P172 (`RB_ATTRIB_AT=120`): no present over 25 ms in the
  countdown (42 ms of attribution spread over the frames), then 6 of 30 - 32 ms over 276 - 360. Late presents in the match: P169 11,
  P170 1, P171 7, P172 9, P173 7, P174 2, all single (25 - 39 ms). Batches (median): 7.6 - 7.7 ms at depth 4 every 4th frame and in
  mispredict 4, 5.3 in mispredict 2. The `LP` lines after 4492 are the results screen's loading.

## Run 62: P175 - P179, by hand (the ring shift one kick ahead)

On the build with 0068 (`cemu/README.md`, "The ring shift one kick ahead (0068)"). The bats come in the Cemu build's artifact: get the
newest green run on `claude/msc-c-moveset-code-rbda9p` (Actions); `patches-applied.txt` must list
`0068-smash4-rollback-ring-shift-lead.patch` and `bats-included.txt` the five `P175_` to `P179_` bats. Keep `tape_C8.bin` and
`P1_smash4_checksums.log` in Cemu's log folder.

Each session: double-click it, set up the same match as in C8 (Smash, 1 minute timed, items off, **Kongo Jungle 64**, you as DK
vs a level 9 CPU Mario), don't touch the controller once it starts, let it play through the results back to the main menu, wait
about a minute, close Cemu. The window renames the logs to `P1xx_...`.

| Session | Mode | What it tests | Watch for |
|---|---|---|---|
| P175 | sync, 4 back every 4th frame, the defaults, `RB_EFT_RINGSHIFT=view`, `RB_EFT_RINGSHIFT_LEAD=1`, FXDRAWS 2290 - 2310 and 3560 - 3600, `FXJUMP=watch` | the effect fix (the diagnostic: `0067:` / `0068` lines, the draws against P176) | DK's back-air trail at 0:04 and every effect's first frame in the right place |
| P176 | no rollback (`RB=save`), FXDRAWS as P175 | the same build's reference for P175's and P179's draws | nothing should be off |
| P177 | mispredict, `RB_DELAY=4`, `RB_GAP=0`, the defaults, the ring shift | the realistic case with the fix | first-frame effect distance; 60 fps |
| P178 | mispredict, `RB_DELAY=2`, `RB_GAP=0`, the defaults, the ring shift | the shallow realistic case with the fix | first-frame effect distance; 60 fps |
| P179 | P175 with `RB_EFT_RINGSHIFT_LEAD=0` (0067's choice) | the control: the first frames should still be off here | first-frame effects off as in P169 |

The defaults, written out in the bats: `RB_RERUN_SAVES=reach`, `RB_HEAP_CHECK=restore`, `RB_ATTRIB_FIRST=regions`,
`RB_ATTRIB_EVERY=0`. All of them also: `RB_EFFECTS=rewind`, `DL_CALL=1`, `DL_REDIRECT=auto`, `DL_KEEP=count`, `EFT_RINGCOPY=auto`,
`SND_WINDOW=1`, `RB_SKIP_STREAM=wait`, `RB_RD_DEFER=4`, `DRAWTRACK=0`, `DRAWREFS=0`, `RB_CHECK=0`; the G checksum against P1 on
every frame. Send every `P175_` to `P179_` file, zipped.

**What it decides:**
- The effect fix: the view block of each frame drawn during a batch, P175 against P176, should now be P176's (it was one block back
  in P169), and P179's still one back; `0067: ring shift at the restore of frame ...` lines show `lead 1` and the key, `0067: ring
  shift, the batch's other-thread ring binds: moved N ... (0068: the first 0x... -> 0x...)` the binds moved (they should be moved now,
  not "in the block already").
- Whether the copy of the chosen block (0058's, made at the restore) holds the drawn frame's whole view: the moved draws' bytes against
  P176's. If the block is right and the bytes still differ, the copy is taken too early for that block.
- Whether P177 and P178 lose the occasional first-frame distance and keep 60.

## Results: run 62 (P175 - P176), 2026-12-05

The user: "P175 still had the first frame effect bug". Only P175 and P176 (the reference) were sent.

- **Gameplay**: the G checksum matched P1's on every match frame in both (first mismatch 3950, after the match, the same hashes in
  both).
- **0068 acted**: from the 5th batch on every logged batch said `moved 4, in the block already 0` (`0068: the first 0x47f0d900 ->
  0x47e45f00`, then the next block, and so on round the ring); 2,662 binds moved over the session.
- **What the moved draws read** (the view block's bytes in each draw, P175 against P176, 2290 - 2310 and 3560 - 3600). Every frame not
  drawn during a batch (GPU frames 0 - 2 after a restore) read the view bytes of P176's same frame. Every frame drawn during a batch
  (13: 2290, 2294, ... 2306, 3574, 3578, ... 3598) read 0058's copy of the block 0068 chose, and those bytes are frame K - 3's view:
  P176's frame K - 3, and P175's own frame K - 3 (3578 read `f295534f` / `8ce4a78b` / `d5cc77e2`, 3575's three views, the same block);
  9 of 13 shown so, the other 4 have no effect draws three frames before inside the windows. Run 61's (0067, unshifted) were K - 1's.
- **Why**: 0058 copies the rings at the restore, and both runs' bytes are what the chosen block held then: its last use, three frames
  before (0068's block) or one (the restored pointer's). The view ring's bytes are written by a render thread (the attribution's
  `r` writes into each view block, thread `0x115C6E20`), the thread that binds them, when it draws the frame, after the next live
  kick. At the restore (live kick K done, frame K not drawn yet) frame K's view is in no block, so no block's copy made there can hold
  it: shifting the bind can't work. During the batch that thread draws K, writes K's view into the ring (where the restored pointer
  says) and binds it, and 0058 moves the bind to the copy, so the GPU reads the copy's older bytes. This is the first-frame bug:
  0058's copy is right for the pending frames' lists (written before the restore) and wrong for the view written after it.
- Speed: P175 16 single late presents in the match (25 - 41 ms, FXDRAWS writing), P176 1.

## Run 63: P180 - P184, by hand (the view as the bind finds it)

On the build with 0069 (`cemu/README.md`, "The view as the bind finds it (0069)"). The bats come in the Cemu build's artifact: get
the newest green run on `claude/msc-c-moveset-code-rbda9p` (Actions); `patches-applied.txt` must list
`0069-smash4-rollback-view-bind-fresh.patch` and `bats-included.txt` the five `P180_` to `P184_` bats. Keep `tape_C8.bin` and
`P1_smash4_checksums.log` in Cemu's log folder.

Each session: double-click it, set up the same match as in C8 (Smash, 1 minute timed, items off, **Kongo Jungle 64**, you as DK
vs a level 9 CPU Mario), don't touch the controller once it starts, let it play through the results back to the main menu, wait
about a minute, close Cemu. The window renames the logs to `P1xx_...`.

| Session | Mode | What it tests | Watch for |
|---|---|---|---|
| P180 | sync, 4 back every 4th frame, the defaults, `RB_EFT_VIEWBIND=fresh` (no ring shift), FXDRAWS 2290 - 2310 and 3560 - 3600, `FXJUMP=watch` | the effect fix (the diagnostic: `0069:` lines, the draws against P181) | DK's back-air trail at 0:04 and every effect's first frame in the right place |
| P181 | no rollback (`RB=save`), FXDRAWS as P180 | the same build's reference for P180's and P184's draws | nothing should be off |
| P182 | mispredict, `RB_DELAY=4`, `RB_GAP=0`, the defaults, `RB_EFT_VIEWBIND=fresh` | the realistic case with the fix | first-frame effect distance; 60 fps |
| P183 | mispredict, `RB_DELAY=2`, `RB_GAP=0`, the defaults, `RB_EFT_VIEWBIND=fresh` | the shallow realistic case with the fix | first-frame effect distance; 60 fps |
| P184 | P180 with `RB_EFT_VIEWBIND=ring` (the bind left on the ring, no copy) | the other way of reading the fresh view | the same as P180 |

The defaults, written out in the bats: `RB_RERUN_SAVES=reach`, `RB_HEAP_CHECK=restore`, `RB_ATTRIB_FIRST=regions`,
`RB_ATTRIB_EVERY=0`. All of them also: `RB_EFFECTS=rewind`, `DL_CALL=1`, `DL_REDIRECT=auto`, `DL_KEEP=count`, `EFT_RINGCOPY=auto`,
`SND_WINDOW=1`, `RB_SKIP_STREAM=wait`, `RB_RD_DEFER=4`, `DRAWTRACK=0`, `DRAWREFS=0`, `RB_CHECK=0`; the G checksum against P1 on
every frame. Send every `P180_` to `P184_` file, zipped.

**What it decides:**
- The effect fix: the view bytes of each frame drawn during a batch in P180 (read from the fresh copy: `c` in the fxdraws file, the
  ring address it copies) against P181's same frame: they should now be equal. `0069: the batch of frame K's first other-thread view
  bind 0x...+size: the ring's bytes #h, 0058's copy of it #h` gives the hash of the view as the render thread wrote it (fxdraws' hash:
  look for it in P181's frame K) and of the copy the bind used to get; `their ring bytes changed after the bind N` should be 0 (else
  the view is written after the bind and `ring` is the one to keep).
- P184 the same with the ring itself; the session end's `0069:` line counts fresh copies, reuses, no room, binds left on the ring.
- Whether P182 and P183 lose the occasional first-frame distance and keep 60.

## Results: run 63 (P180 - P184), 2026-12-05

The user: "P180 fixed the trail and seemingly fixed the first frame effect issue altogether. P181 was normal. P182 had no
incorrect effects and was at 60fps the entire time. P183 was exactly like P182. P184 seemed about the same as P180 but with very
slight 1 frame drops occasionally." **0069's `RB_EFT_VIEWBIND=fresh` fixes the first-frame effects.**

- **Gameplay**: the G checksum matched P1's on every match frame in all five (first mismatch 3950, 3949 in P184, after the match;
  P181, without rollbacks, mismatches P1 at 3950 with the same hashes, so it's the tape's end against P1's post-match frames, not the
  rollback; P183's count keeps rising in the menus after the match, the others' stop: menus only).
- **The view, exact** (the view buffers of each frame drawn during a batch, P180 against P181, 2290 - 2310 and 3560 - 3600): 12 such
  frames, 41 view buffers, 149 draws: **41 of 41 have P181's bytes for the same frame** (run 62: 0 of 13 frames, all K - 3's), every one
  read from a fresh copy. P184 (`ring`): 41 of 41 the same, read from the ring. The draws that still differ from P181 (1,260 of 13,823
  in P180, 709 in P184) are spread evenly over GPU frames 0 - 3 after a restore (303 / 329 / 305 / 323), none extra in the frame drawn
  during the batch: the particles' random course and the shaders that differ between runs without rollbacks too (run 60).
- **0069's counts** (the session's sums): P180 fresh copies 1,339, reused 1,339, no room 0, changed after the bind 0; P182 576 / 576 /
  0 / 0; P183 950 / 950 / 0 / 0; P184 binds left on the ring 2,678, nothing copied. No batch log ever showed a copy changed after its
  bind: the render thread writes the view, then binds it. 0059's range copies never lacked room with the 64 KiB kept (P180 13,147
  ranges, no room 0).
- **Speed**: late presents in the match P180 7, P181 2, P182 4, P183 2, P184 13, all single (25 - 44 ms), the first at 232 (the first
  attribution, 47 - 54 ms) in all. Batches (median / p99): P180 7.60 / 10.6 ms, P184 7.47 / 10.7, P182 7.67 / 10.3, P183 5.11 / 7.3.
  P184's drops are its 13 late presents (pairs 3 frames apart: 1537 / 1540, 2745 / 2748, 2785 / 2788, 3601 / 3604 ...); its batches
  were no slower than P180's, so the logs don't show `ring` costing more on the CPU side: its count is inside the range of earlier
  sessions with the same settings (P169 11, P175 16). Not chased further: `fresh` is the one kept (it doesn't rely on the ring staying
  unwritten until the GPU reads it, and it measured the same).

## Phase 2 status (after run 63)

Phase 2's goal (every effect bug and frame-rate problem fixed before netplay) is met on the test that has been run all along (Kongo
Jungle 64, DK vs a level 9 Mario, the C8 tape): sync 4 back every 4th frame and mispredict 2 and 4 keep the gameplay identical to the
run without rollbacks, at 60 fps, with no effect, sound or HUD problem the user can see.

| Problem | Fixed by | Shown in |
|---|---|---|
| crashes, flashes, HUD garbage at 4 frames back | 0057 (the pending lists' copies), 0058 (the rings' copies) | runs 52, 53 |
| choppy effects | 0058 | run 53 |
| a sound played twice in a correction | 0059 | run 54 on |
| the black dust | 0060 (`RB_RD_DEFER=4`) | run 56 (back with it off: P144); none since |
| the stutter every 600 frames | 0067 (no attribution repeats) | runs 60, 61 |
| the 55 fps at the match's start | 0067 (the first attribution over the regions only) | run 61 |
| misplaced effects on their first frame | 0069 (`RB_EFT_VIEWBIND=fresh`), default in 0070 | run 63 |

Still open, none of them blocking phase 3:
- **One present of 26 - 44 ms at frame 232** (the first attribution, about 50 ms over three frames). The user doesn't see it.
  `RB_ATTRIB_AT=120` moves it into the countdown. In netplay a correction can't be skipped while the attribution samples (phase 3
  keeps GekkoNet from predicting then).
- **A handful of single late presents** (2 - 13 a match, 25 - 44 ms), with and without rollbacks (P181 2). Not felt in P180 - P183.
- **Draws that differ between any two runs** (the particles' random course; shaders `268bd7ee...` / `ccfaf3fd...` in some runs): the
  same with and without rollbacks, never in the G checksum. Two PCs will show slightly different particles; gameplay is unaffected.
- **The mismatch at 3949 / 3950**: after the match, in the run without rollbacks too: P1's post-match frames, not a rollback problem.
  Rollbacks stop at the match's end.
- **Coverage**: one stage, two fighters, items off, no Final Smash. A load mid-match (a Final Smash, an item's model) parks a frame
  (0055) and a correction can't go back past it. Phase 3's netplay sessions and phase 5's hardening cover the rest.
- **Depth**: 4 at most (7 frames back takes ~15 ms a batch and garbles the HUD).

## Run 64: P185 - P187, by hand (the defaults, confirmed)

On the build with 0070 (`cemu/README.md`, "The final defaults (0070)"). Optional: it confirms that the defaults alone give run 63's
result. The bats come in the Cemu build's artifact: get the newest green run on `claude/msc-c-moveset-code-rbda9p` (Actions);
`patches-applied.txt` must list `0070-smash4-rollback-final-defaults.patch` and `bats-included.txt` the three `P185_` to `P187_` bats.
Keep `tape_C8.bin` and `P1_smash4_checksums.log` in Cemu's log folder; keep run 63's `P181_` files (the reference for P185's draws).

Each session: double-click it, set up the same match as in C8 (Smash, 1 minute timed, items off, **Kongo Jungle 64**, you as DK
vs a level 9 CPU Mario), don't touch the controller once it starts, let it play through the results back to the main menu, wait
about a minute, close Cemu.

| Session | Mode | What it tests | Watch for |
|---|---|---|---|
| P185 | sync, 4 back every 4th frame, nothing else set, FXDRAWS 2290 - 2310 and 3560 - 3600 | the defaults: the view exact (against run 63's P181) | any effect off for a frame; 60 fps |
| P186 | mispredict, `RB_DELAY=4`, `RB_GAP=0`, nothing else set | the realistic case on the defaults | effects, sound, DK snapping, 60 fps |
| P187 | mispredict, `RB_DELAY=2`, `RB_GAP=0`, nothing else set | the shallow realistic case on the defaults | the same |

Besides the mode, the bats set only the test's own settings (the seeds, the tape, the G checksum against P1, the dumps) and, in
P185, FXDRAWS. Send every `P185_` to `P187_` file, zipped.

**What it decides:** the G checksum identical to P1's through the match in all three; P185's batch-frame views equal to P181's (41 of
41 in run 63); the startup log's `0069: ... (CEMU_SMASH4_RB_EFT_VIEWBIND=fresh, 0070's default)`, byte check, draw tracking and the
refs file off; the late presents as in run 63.

### Run 64's results

The user: "P185: No issues whatsoever. P186: No issues whatsoever. P187: No issues whatsoever." **0070's defaults alone give run
63's result.**

- **Gameplay**: the G checksum matched P1's on every match frame in all three (first mismatch 3950, 3949 in P187: after the match,
  as in every run since P155). P186 `RB 1 totals`: 421 rollbacks, 1,684 frames rerun, g_mismatches 0, byte_diffs 0, skipped 0;
  P187: 701 rollbacks, 1,402 frames rerun, 0 / 0 / 0. Saves 0.34 ms, restores 1.8 - 2.1 ms, reruns 0.68 - 0.70 ms a frame.
- **The defaults**: each startup log shows `0069: ... (CEMU_SMASH4_RB_EFT_VIEWBIND=fresh, 0070's default)` with no bat setting it.
  Fresh copies: P185 81 / reused 81, P186 81 / 81, P187 92 / 92; no room 0 and left on the ring 0 in all three.
- **Draws** (`compare_fxdraws.py P185 P181`): 1,321 of 13,823 differ from P181, spread evenly over GPU frames 0 - 3 after a
  restore (318 / 345 / 320 / 338), none extra in the frame drawn during a batch: the same picture as P180 in run 63 (1,260; the
  particles' random course and the shaders that differ between runs without rollbacks too).
- **Speed**: frame time average 16.6 - 16.7 ms in all three. 0063's present counts (over 20 / 25 / 41.7 ms, to session frame 4200):
  P185 45 / 11 / 1, P186 44 / 9 / 0, P187 23 / 2 / 0; run 63 on the same settings: P180 42 / 7 / 0, P182 21 / 4 / 0, P183 24 / 2 / 1;
  P181 (no rollbacks) 14 / 2 / 0. The same as run 63; none the user saw.

**Phase 2 is complete.** Next: phase 3 (`docs/rollback-phase3.md`), stage 0 (the fold) first.
