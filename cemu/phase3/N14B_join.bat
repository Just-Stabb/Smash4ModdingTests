@echo off
rem Rollback phase 3 stage 2 (two Cemus on one PC), run 90, session N14B (N13A again with 0146: 0145's defaults on N12A's ~200 ms link (the free countdown, the start held until a stable round trip, the input delay auto: 4 expected); 0146 keeps the effect manager's end marker off the pending display lists, checks the GPU's display list calls before they're run and ends the session on a stopped GPU; otherwise N13A: 0143's late input on, N10B's draw path, Cemu's own VSync)
rem Put this file in the second Cemu folder (a portable copy of the new Cemu.exe, the build with patches 0101 to 0146; its own
rem folder named portable next to Cemu.exe) and double-click it after N14B_host.bat. It starts that Cemu with the test settings, waits
rem for you to close it, then renames its logs to N14BJ_... for you. Full steps: rollback-phase3.md, "Run 90" (set-up: "Run 70").
setlocal
cd /d "%~dp0"
if not exist "Cemu.exe" (
  echo This file has to be in the same folder as Cemu.exe. Move it there and double-click it again.
  pause
  exit /b 1
)
set "LOGDIR=%APPDATA%\Cemu"
if exist "%~dp0portable\" set "LOGDIR=%~dp0portable"
if not exist "%~dp0portable\" (
  echo This Cemu has no folder named portable next to Cemu.exe: it would share its settings and logs with the first one.
  echo Set up the second Cemu once, before N1: a second folder next to the first Cemu's, e.g. Cemu_guest, with the same build
  echo unzipped into it ^(Cemu.exe, resources, gameProfiles, the bats^) and an empty folder named portable inside it. Copy into that
  echo portable folder, from the first Cemu's settings folder ^(its portable folder, or %APPDATA%\Cemu^): settings.xml, keys.txt if it's
  echo there, and the folders controllerProfiles and graphicPacks ^(not the logs, tapes or caches^). Start the second Cemu once by
  echo double-clicking its Cemu.exe: if Smash 4 isn't in its game list with its update, set Options, General settings, MLC path to the
  echo first Cemu's mlc01 folder ^(where the update and DLC are installed^) and its game paths as the first one's; then close it. Then
  echo put this bat in that folder and run it there. Full steps: rollback-phase3.md, "Run 90" ^(set-up: "Run 70"^).
  pause
  exit /b 1
)
if exist "%LOGDIR%\smash4_net_host.lock" (
  echo This is the host's folder ^(N14B_host.bat is running here^). Put N14B_join.bat in the second Cemu folder and run it there.
  pause
  exit /b 1
)
set CEMU_SMASH4_SEED=0x12345678
set CEMU_SMASH4_CLOCKSEED=0x9ABCDEF0
set CEMU_SMASH4_PROBE2_OFF=1
set CEMU_SMASH4_HASH_EVERY=0
set CEMU_SMASH4_CHECKSUM=1
rem the memory checksum (F lines) over the RNG only: the G lines decide, and the snapshot has its own checks
set CEMU_SMASH4_REGIONS=rng:0x105759C0:0x40
set CEMU_SMASH4_CHECKSUM_BLOCKS=0
set CEMU_SMASH4_DUMP_GAMEPLAY=1
set CEMU_SMASH4_GAMEPLAY_VALUES=60
set CEMU_SMASH4_RB_ATTRIB_AT=120
set CEMU_SMASH4_RB_EFFECTS=rewind
rem 0125 - 0127: two Cemus on this PC play one match over UDP (GekkoNet's game session): the host is port 1, the guest port 2;
rem each side sends its own player's pad (32 bytes a frame) and both games read the same pads. Input delay 2 frames, prediction
rem window 6. Before the battle's first frame both sides agree (the build, the game's code and gameplay files, the seeds, the match:
rem stage, fighters, rules) or refuse with the reason; GekkoNet compares every frame's gameplay checksum (a desync ends the session
rem with both checksums, the frame's values and a dump). The confirmed inputs and checksums are recorded (smash4_net_replay.bin:
rem N_replay.bat plays it back on one Cemu). smash4_net_result.txt says how it went (and a message on screen)
set CEMU_SMASH4_NET=join
set CEMU_SMASH4_NET_PORT=7001
set CEMU_SMASH4_NET_PEER=127.0.0.1:7000
rem this side's pad: the one you played C16 with, the C16 tape's pad in N3 (this folder's N3J_smash4_probe.log, its line "[net] this
rem side's pad: kpad1 (the tape's reads ...)": kpad1, Cemu's controller 3); kpad1 when that log isn't here. KPAD channel N is Cemu's
rem controller N + 2, vpad0 the GamePad. It can't be the host's: the C8 tape's pad, kpad0 (Cemu's controller 2; the host's log line
rem "this side's pad"), else the barrier refuses ("pad: both sides play on kpad0"). Another pad: set PAD below by hand
set "PAD=kpad1"
if exist "%LOGDIR%\N3J_smash4_probe.log" for %%P in (vpad0 kpad0 kpad1 kpad2 kpad3 kpad4 kpad5 kpad6) do findstr /l /c:"[net] this side's pad: %%P (the tape's" "%LOGDIR%\N3J_smash4_probe.log" >nul 2>&1 && set "PAD=%%P"
set "CTRL=the GamePad"
if /i not "%PAD%"=="vpad0" set /a CN=%PAD:kpad=%+2 >nul
if /i not "%PAD%"=="vpad0" set "CTRL=Cemu's controller %CN%"
set CEMU_SMASH4_NET_LOCAL_PAD=%PAD%
rem the simulated link: every packet this side sends held back 100 ms (+- 25, 2 percent lost) (the other side the same): corrections
set CEMU_SMASH4_NET_SIM=100,25,2
rem 0136: the pad records carry no frame tag (the default): GekkoNet rolls back only the frames it mispredicted.
rem N4T_join.bat (run 79) was N4 with CEMU_SMASH4_NET_TAG=frame (0125 - 0135's rollback on every predicted frame)
set CEMU_SMASH4_NET_TAG=input
rem 0145 (run 89): the countdown without lockstep (CEMU_SMASH4_NET_COUNTDOWN=free, the default for host / join; lockstep is 0144's
rem start, the laggy "3, 2, 1, GO!" of run 88). The players get control in battle frame 221 (CEMU_SMASH4_NET_CONTROL_AT, the frame
rem FighterManager::start_battle turns the fighters' input on): every pad record before it is "at rest" on both sides, so neither side
rem waits for the other's inputs in the countdown and nothing is rolled back there. From frame 221 to about 232 the two sides run in
rem lockstep (the start's file resource heap changes end about frame 230: run 66's countdown crash was a rollback across them);
rem rollbacks from frame 232 (CEMU_SMASH4_RB_FROM's default with the free countdown), or from the last heap change's frame + 4 if
rem later. Before the battle's first frame runs, GekkoNet's start is held (at least 750 ms, CEMU_SMASH4_NET_HOLD_MS) until the link's
rem round trip is steady; the input delay is decided there and both sides agree the moment they start, so they run the countdown
rem side by side. The lines below are 0145's defaults, written out.
set CEMU_SMASH4_NET_COUNTDOWN=free
set CEMU_SMASH4_NET_HOLD_MS=750
rem 0145: the input delay auto (CEMU_SMASH4_NET_DELAY=auto, the default for host / join), decided in the hold from the link's
rem round trip: the fewest frames (2 at least, CEMU_SMASH4_NET_DELAY_MIN; 6 at most, _MAX) that leave at most 2.4 frames of the
rem one-way trip to rollbacks (CEMU_SMASH4_NET_ROLLBACK_MARGIN): 2 up to a round trip of about 147 ms, 3 to 180, 4 to 213, 5 to 247.
rem This link's round trip is about 200 ms: 4 (runs 87 / 88: rollbacks about 3.1 frames deep on average at 4, 4.7 at 2).
rem The prediction window 6 (CEMU_SMASH4_NET_WINDOW; 6 is the default, 8 the most).
set CEMU_SMASH4_NET_DELAY=auto
set CEMU_SMASH4_NET_DELAY_MIN=2
set CEMU_SMASH4_NET_DELAY_MAX=6
set CEMU_SMASH4_NET_ROLLBACK_MARGIN=2.4
set CEMU_SMASH4_NET_WINDOW=6
rem 0143 (run 87, less delay): the late input on (CEMU_SMASH4_NET_LATE=on, the default with CEMU_SMASH4_NET_TAG=input). The input
rem delay is now the press-to-use: this side's record goes to GekkoNet at the game's read of the pad, in the step of the frame that
rem read it (GekkoNet's own delay 3 = 4 - 1), and lands at that frame + 4; the other side's records that come after the frame's
rem boundary but before its step are taken off a side channel (a late catch: "[net] 0143: late catch" lines, LC lines in the
rem checksums log; GekkoNet's correction of such a frame finds it already ran with them: LN lines, no re-run). 0142 added the
rem record at the boundary after the read: a press took the delay + 1 frames (run 86's delay 3: 4).
set CEMU_SMASH4_NET_LATE=on
rem 0140 (run 84): the per-bone buffers' guard and scan, the bone-bound parts' counts (the 600-frame "0140:" lines), at
rem their defaults.
set CEMU_SMASH4_RB_BONEBUF_GUARD=on
set CEMU_SMASH4_RB_BONEBUF_SCAN=on
set CEMU_SMASH4_RB_BONE_REDO=count
rem 0141 (run 85): the bone-bound parts' palettes counted (the 600-frame "0141:" lines). Run 85's waits were 0 (every palette
rem was rewritten before the render after a batch), so the wait is off now: count, 0142's default.
set CEMU_SMASH4_RB_FACE_WAIT=count
rem 0142: run 85's N9A guest crashed at frame 2671 in a model's teardown: the first word of its +0x2A0 (an object in the
rem rendering area) was 1 and its vtable was read through it. The teardown's and the model destructors' vtable loads are checked
rem now: a bad one is left, not released (counted; "[rb] 0142: a model's member not released" lines). The game's frees of the
rem rendering heap (NU's graphics allocator) while rollbacks run, and those in the probe's own releases, are held until no
rem rollback can reach them, their bytes poisoned (0xDEADB10C) and compared when freed ("written after its free" lines name a
rem stale writer); a second free is a double free, not made; a free a restore took back that the re-run doesn't make again is
rem given back to the game. The crash report lists the objects the registers point at and the guest's call chain; the checksums
rem log gets a TD line for every release the probe makes. The faces: which palette epoch the GPU drew each face part with against
rem its body (the 600-frame "0142:" lines). All at their defaults but the quarantine: poisoned here (on); 0144 made keep
rem (not poisoned) the default for host / join sessions, so it is written out.
set CEMU_SMASH4_RB_TEARDOWN_GUARD=on
set CEMU_SMASH4_RB_QUARANTINE=on
set CEMU_SMASH4_RB_QUARANTINE_MB=16
set CEMU_SMASH4_RB_FACE_GPU=on
rem The draw path is run 86's N10B's (run 72's): in run 86, N10A on the default path (0131's put-back, 0133's last render) crashed
rem on the guest at frame 2366 and looked more jittery; N10B finished on both sides with no desync and no crash, no jitter was seen,
rem and its 0131 / 0133 guards stopped nothing. NU's command buffer isn't kept with the save points (CEMU_SMASH4_RB_CM_KEEP=0: a
rem restore leaves the live frames' scene in it, so every live frame's present draws), the batch's last re-run render isn't made
rem (CEMU_SMASH4_RB_LAST_RENDER=0), and a stale node or draw item is stopped by 0131's / 0133's guards (CEMU_SMASH4_RB_CM_GUARD=1).
rem 0144: this is now the default for host / join sessions (the three lines below are those defaults, written out): 0131's
rem put-back made NU's command manager retire its constant-buffer update nodes a second time (a buffer released once too
rem often and deleted while still in use: the N7A / N9A / N10A crashes). The probe counts such retires on every path (the
rem 600-frame "0144:" lines, "retired again": 0 expected here).
rem The same in N14A and N14B (both sides)
set CEMU_SMASH4_RB_CM_KEEP=0
set CEMU_SMASH4_RB_LAST_RENDER=0
set CEMU_SMASH4_RB_CM_GUARD=1
rem 0144's fix for 0131's put-back (each update node retired once), at its default: used only with CEMU_SMASH4_RB_CM_KEEP=1
set CEMU_SMASH4_RB_CM_RETIRE_FIX=on
rem 0146 (run 89's N13C guest crash: Cemu died on the GPU thread at battle frame 1685, a display list call whose size was 0xCAFEBEEF,
rem the effect manager's end marker: after each frame's effect list the game writes 16 such words where its next list would go, and
rem in a re-run pass, whose lists the probe builds elsewhere, that place is inside a display list the GPU hasn't drawn yet). The
rem marker isn't written over such a list in a re-run pass (CEMU_SMASH4_RB_MARKER=on); every display list call the GPU is handed is
rem checked first, and one that is too big, isn't in memory or runs past its list isn't run: counted, the first 16 logged
rem (CEMU_SMASH4_GPU_IB_GUARD=on); a GPU that finishes nothing for 10 s ends the session with "the GPU stopped" in
rem smash4_net_result.txt and on screen instead of a frozen window (CEMU_SMASH4_RB_GPU_STALL_MS=10000). The three lines below are
rem 0146's defaults, written out (the same in N14A and N14B, both sides).
set CEMU_SMASH4_RB_MARKER=on
set CEMU_SMASH4_GPU_IB_GUARD=on
set CEMU_SMASH4_RB_GPU_STALL_MS=10000
echo.
echo Session N14B, the guest (port 2): N3 with you playing Mario by hand in the guest window; the host replays C8 as DK; simulated link 100 ms (+- 25, 2 percent), delay auto (4 expected), window 6
echo Run N14B_host.bat in the first Cemu folder first (its Cemu waits at the battle's first frame for this one).
echo Here: click into this Cemu's window and set up the same match as in the host's window (the same stage, rules, fighters and
echo colours, the same controllers in the same slots) and start it: both battles then run together (after a hold of a second or two).
echo You play Mario here with %CTRL% (%PAD%: the controller you played C16 with) during the match, in this window.
echo After the match: through the victory screen and the results back to the main menu, wait about a minute, then close this Cemu.
echo What to look for: the match through the results on both sides with no crash and no freeze; the countdown at a steady 60 and play as N13A (the "[net] 0145: the start:" line: the input delay 4 expected). In the probe logs, the 600-frame "0146:" lines: markers over a pending list not written (some), "handing the GPU placeholder words 0", "not run 0" and "command buffer errors 0"; no "[rb] 0146: an indirect buffer" line and no "Detected error in GPU command buffer" in log.txt. If a side stops anyway, its smash4_net_result.txt says why ("the GPU stopped" is 0146's).
echo This window renames the logs when Cemu closes: leave it open.
echo.
rem files left from an earlier session would be taken for this one's: set them aside
for %%D in ("%LOGDIR%\smash4_dump_*.bin" "%LOGDIR%\smash4_rbdiff_*.bin" "%LOGDIR%\smash4_crash_*.dmp" "%LOGDIR%\smash4_gpuseq_*.txt" "%LOGDIR%\smash4_net_result.txt" "%LOGDIR%\smash4_net_replay.bin") do move /Y "%%~fD" "%LOGDIR%\earlier_%%~nxD" >nul 2>nul
start "" /wait "%~dp0Cemu.exe"
echo Cemu closed. Renaming the logs in %LOGDIR% ...
for %%F in (smash4_probe.log smash4_checksums.log log.txt smash4_net_result.txt smash4_net_replay.bin) do (
  if exist "%LOGDIR%\%%F" (
    move /Y "%LOGDIR%\%%F" "%LOGDIR%\N14BJ_%%F" >nul
    echo   N14BJ_%%F
  ) else (
    echo   %%F not found
  )
)
for %%D in ("%LOGDIR%\smash4_dump_*.bin" "%LOGDIR%\smash4_rbdiff_*.bin" "%LOGDIR%\smash4_crash_*.dmp" "%LOGDIR%\smash4_gpuseq_*.txt") do (
  move /Y "%%~fD" "%LOGDIR%\N14BJ_%%~nxD" >nul
  echo   N14BJ_%%~nxD
)
echo.
if exist "%LOGDIR%\N14BJ_smash4_net_result.txt" (
  echo How the netplay session went ^(N14BJ_smash4_net_result.txt^):
  type "%LOGDIR%\N14BJ_smash4_net_result.txt"
  echo.
)
echo Done. Send the N14BJ_ files from here together with the host's N14BH_ files.
echo The files are in %LOGDIR%
pause
