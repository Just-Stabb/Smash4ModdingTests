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
you have one. All three are **overwritten** each time Cemu starts the game. So after each session, close
Cemu and rename them with the session's name: `C1_smash4_probe.log`, `C1_smash4_checksums.log`,
`C1_log.txt`, and so on. The tape (`tape_C1.bin`) lands in the same folder; don't rename it.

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

## C1: record

Open a command prompt (Start, type `cmd`), then:

```
cd /d C:\path\to\the\new\cemu\folder
set CEMU_SMASH4_SEED=0x12345678
set CEMU_SMASH4_CLOCKSEED=0x9ABCDEF0
set CEMU_SMASH4_PROBE2_OFF=1
set CEMU_SMASH4_HASH_EVERY=0
set CEMU_SMASH4_TAPE=record
set CEMU_SMASH4_TAPE_FILE=tape_C1.bin
Cemu.exe
```

Play the match out normally. Then go through the results screen back to the main menu and wait about a minute
there, then close Cemu. Rename the logs `C1_...`.

## C2: replay

A new command prompt. The same lines, but `replay` instead of `record`, plus one more line:

```
cd /d C:\path\to\the\new\cemu\folder
set CEMU_SMASH4_SEED=0x12345678
set CEMU_SMASH4_CLOCKSEED=0x9ABCDEF0
set CEMU_SMASH4_PROBE2_OFF=1
set CEMU_SMASH4_HASH_EVERY=0
set CEMU_SMASH4_TAPE=replay
set CEMU_SMASH4_TAPE_FILE=tape_C1.bin
set CEMU_SMASH4_CHECKSUM_REF=C1_smash4_checksums.log
Cemu.exe
```

Set up the same match the same way. **Once the match starts, don't touch the controller.** The tape plays
your C1 inputs: DK should do what you did. The tape also presses what you pressed on the results screen. When
it runs out, the controller works again. Once you're back at the main menu, wait about a minute, then close
Cemu. Rename the logs `C2_...`.

## C3: replay again

Exactly as C2, except the last `set` line compares with C2:

```
set CEMU_SMASH4_CHECKSUM_REF=C2_smash4_checksums.log
```

Rename the logs `C3_...`.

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
