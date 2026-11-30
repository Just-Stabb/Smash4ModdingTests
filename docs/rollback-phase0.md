# Rollback phase 0: the checklist

Phase 0 of the rollback plan (`docs/rollback-netplay.md`) measures Cemu, tries Smash4PC, and then
picks the host: (A) a patched Cemu or (B) the Smash4PC recompiled build. Everything runs on your PC.
Do the parts in order. Part A uses the Cemu build you already have; B needs the new build; C is
Smash4PC.

Before you start, write down your PC: CPU model, RAM, GPU, Windows version.

## Settings (parts A and B)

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
- the host CPU time all of Cemu's guest threads take per battle frame (the number the gate uses);
- the same time for each thread;
- whether a main-loop pass ever runs two logic steps;
- which thread reads the pads;
- what Cemu's GPU thread writes into the game's memory during a battle;
- how long saving and restoring the battle's memory takes on your PC.

## Part C: the Smash4PC spike

Smash4PC (github.com/josiahg2502-glitch/Smash4PC) is a native Windows build of Smash 4, made by
translating the game's code into C++ ahead of time. Its ready-made download is built from the
**unmodified** executable. It refuses any other `cross_f.rpx` ("this RPX is not the executable the
port was generated from"). So the modpack needs a build of its own, made on your PC from your
modpack's `cross_f.rpx`.

It needs Windows 10/11 (64-bit), a GPU with Vulkan 1.3 and, to build it, about 16 GB of RAM. It
reads your Wii U dump in Cemu's layout (`code\`, `content\`, `meta\`): the game `0005000010144F00`,
the update `0005000E10144F00` (v304) and the DLC `0005000C10144F00`. In Cemu these are under your
MLC folder: `mlc01\usr\title\00050000\10144f00`, `...\0005000e\10144f00`, `...\0005000c\10144f00`.

Keep a text file of what happens at each step. A crash's last screen or message and the step it
happened at matter as much as the logs.

**C1, get the release.** From the Releases page, download `Smash4PC-v0.1.2-Windows.zip`. Unzip it
somewhere outside Program Files, e.g. `C:\S4PC\release`.

**C2, vanilla first.** This needs a **clean** update folder whose `code\cross_f.rpx` is the
unmodified one, with no modpack files in `content\`. Check the executable in PowerShell:
`Get-FileHash -Algorithm SHA1 "<update folder>\code\cross_f.rpx"`. The unmodified one is
`A4CC56D89726C480637C20BEA992A9AFE8EE9AD9`.
- Use a backup of the update from before you modded it, or dump it again with Dumpling.
- If you have no clean update, skip C2 and say so.

Then:
1. Run `Smash 4 PC.exe`, choose PLAY, and give it the game, clean update and DLC folders.
2. Play one match: any two vanilla fighters on Battlefield.
3. Press Esc for the in-game menu and turn on its frame counter. Note what it shows during the match.
4. Quit. Copy `smash.log` (next to the program) to `C2_smash.log`.

**C3, build it with the modpack's executable.** About an hour or more, mostly unattended.
1. Install Git for Windows and Python 3 (python.org, tick "Add python.exe to PATH").
2. Make `C:\S4PC\toolchain` and unzip three tools into it, so these exist:
   - `C:\S4PC\toolchain\llvm-mingw\bin\clang.exe`: from github.com/mstorsjo/llvm-mingw Releases, the
     `llvm-mingw-...-ucrt-x86_64.zip`. Rename its folder to `llvm-mingw`.
   - `C:\S4PC\toolchain\Ninja\ninja.exe`: from github.com/ninja-build/ninja Releases, `ninja-win.zip`.
   - `C:\S4PC\toolchain\CMake\bin\cmake.exe`: from cmake.org/download, the "Windows x64 ZIP". Rename
     its folder to `CMake`.
3. In PowerShell:
   ```
   cd C:\S4PC
   git clone https://github.com/josiahg2502-glitch/Smash4PC upstream
   cd upstream
   git checkout f145e7fc14d0be2caf712cc4080f9deb3e7ab6aa
   mkdir third_party\stb
   $stb = "https://raw.githubusercontent.com/nothings/stb/f58f558c120e9b32c217290b80bad1a0729fbb2c"
   Invoke-WebRequest "$stb/stb_image.h" -OutFile third_party\stb\stb_image.h
   Invoke-WebRequest "$stb/stb_truetype.h" -OutFile third_party\stb\stb_truetype.h
   cd C:\S4PC
   ```
   The `stb` lines work around a missing folder that breaks fresh builds (their issue #11).
4. Copy the modpack's executable (the `code\cross_f.rpx` Cemu loads, in your update folder) to
   `C:\S4PC\modpack_cross_f.rpx`. Note its SHA1 (`Get-FileHash` as above).
5. Build (`-BaseRpx none` skips the optional v1.0 build):
   ```
   powershell -ExecutionPolicy Bypass -File .\upstream\tools\windows\build-smash.ps1 -Rpx C:\S4PC\modpack_cross_f.rpx -BaseRpx none *>&1 | Tee-Object C:\S4PC\C3_build.log
   ```
   It fetches and builds its libraries, builds the translator, translates the executable, and
   compiles it. The result is in `C:\S4PC\Play`: `smash.exe`, `smash-compat.exe` and the launcher
   `Smash 4 PC.exe`. If it stops with an error, the end of `C3_build.log` says where. The translator's
   step (lines with `entries:` and `rpx sha256`) matters most: that's where the modpack's extra code
   is read.
   - Never share or upload `C:\S4PC\generated` or the built programs: they contain the game's code.

**C4, run the modpack.** Run it from a command prompt, so the folders are exactly the ones Cemu uses:

```
cd /d C:\S4PC\Play
set SMASH_LOG=C:\S4PC\C4_smash.log
smash.exe --dlc "<DLC folder>" "<your modded update folder>" "<game folder>"
```

- The update folder must be the one holding the modpack's `cross_f.rpx` (step 4).
- If your modpack's data isn't inside that update folder, add `--mod "<that folder>"` before the
  other folders. That's the case for a Cemu graphic pack or an SDCafiine-style folder: give the folder
  that holds `content\`.

**C5, one match.**
1. Smash mode, 2 minutes, you against one CPU, the same added fighter as A1 on the Minecraft World
   stage. Turn on the frame counter (Esc).
2. Note how far it gets:
   - Does the title screen come up?
   - Are the added fighters and the stage on the select screens?
   - Does the match load, and play to the end?
   - Results screen?
3. Compare it with Cemu: the fighter's model and effects, the stage, menus, sounds. Take a screenshot
   or a short clip of anything that looks wrong or different.

**Optional: frame times for both programs.** Download PresentMon (the console `PresentMon-...-x64.exe`)
from github.com/GameTechDev/PresentMon Releases. During a match, in a command prompt run as
administrator:

```
PresentMon-...-x64.exe --process_name smash.exe --output_file C:\S4PC\C5_presentmon.csv --timed 60 --terminate_after_timed
```

(`--process_name Cemu.exe` and `B1_presentmon.csv` for Cemu.) It records 60 seconds of frame times.
Also note smash.exe's CPU % in Task Manager > Details during the match.

## What to send back

| from | files and notes |
|---|---|
| your PC | CPU model, RAM, GPU, Windows version; Cemu's CPU mode; the graphic packs that were on |
| A | `A1_smash4_probe.log`, `A1_log.txt`, `A2_...`, `A3_...` (6 files); the fighter and stage you used |
| B | `B1_smash4_probe.log`, `B1_log.txt`, `B2_...` (4 files); whether you needed `CEMU_SMASH4_SNAP=0`; `B1_presentmon.csv` if made |
| C2 | `C2_smash.log`; what the frame counter showed; or "skipped: no clean update" |
| C3 | the SHA1 of the modpack's `cross_f.rpx`; whether the build finished; if not, `C3_build.log` (or its last 100 lines) |
| C4 / C5 | `C4_smash.log`; how far it got (the list in C5); the frame counter; screenshots / clips; `C5_presentmon.csv` and the CPU % if made |

If something fails part-way, send what you have and say where it stopped. A failure is a result too.

## How the results decide

The full rule is in `docs/rollback-netplay.md`, "Phase 0: how the results decide". In short:
- Cemu stays the host (A) unless its CPU time per battle frame (B1's `guest threads` average) is over
  about 8 ms **and** Smash4PC builds, runs the modpack, and plays C5's match correctly.
- If Cemu is too slow and Smash4PC can't run the modpack, we stop and rethink.
