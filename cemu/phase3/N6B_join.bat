@echo off
rem Rollback phase 3 stage 2 (two Cemus on one PC), run 82, session N6B (run 81's N5B with the delay cap raised to 8; run 80's N4 over a worse simulated link: a ping of about 200 ms with jitter (another continent, a busy Wi-Fi)), the guest's side (port 2): N3 with you playing Mario by hand in the guest window; the host replays C8 as DK; simulated link 100 ms (+- 25, 2 percent)
rem Put this file in the second Cemu folder (a portable copy of the new Cemu.exe, the build with patches 0101 to 0127; its own
rem folder named portable next to Cemu.exe) and double-click it after N6B_host.bat. It starts that Cemu with the test settings, waits
rem for you to close it, then renames its logs to N6BJ_... for you. Full steps: rollback-phase3.md, "Run 82" (set-up: "Run 70").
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
  echo put this bat in that folder and run it there. Full steps: rollback-phase3.md, "Run 82" ^(set-up: "Run 70"^).
  pause
  exit /b 1
)
if exist "%LOGDIR%\smash4_net_host.lock" (
  echo This is the host's folder ^(N6B_host.bat is running here^). Put N6B_join.bat in the second Cemu folder and run it there.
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
rem 0137: the input delay from the link (the default, CEMU_SMASH4_NET_DELAY=auto): at the battle's opening each side sets its
rem own delay to its one-way trip in frames (GekkoNet's round trip / 2), at least 2, at most 8 here (CEMU_SMASH4_NET_DELAY_MAX, default 4): about 6 - 7
rem on this simulated link, so the other side's inputs mostly come before their frame and fewer frames are rolled back.
rem N4F_join.bat was N4 with the delay fixed at 2 (runs 70 - 78)
set CEMU_SMASH4_NET_DELAY=auto
rem run 82: the cap raised from 4 so the delay covers the whole one-way trip (run 81: the frames past 4 were rolled back, 3 - 4+ deep)
set CEMU_SMASH4_NET_DELAY_MAX=8
echo.
echo Session N6B, the guest (port 2): N3 with you playing Mario by hand in the guest window; the host replays C8 as DK; simulated link 100 ms (+- 25, 2 percent)
echo Run N6B_host.bat in the first Cemu folder first (its Cemu waits at the battle's first frame for this one).
echo Here: click into this Cemu's window and set up the same match as in the host's window (the same stage, rules, fighters and
echo colours, the same controllers in the same slots) and start it: both battles then run together.
echo You play Mario here with %CTRL% (%PAD%: the controller you played C16 with) during the match, in this window.
echo After the match: through the victory screen and the results back to the main menu, wait about a minute, then close this Cemu.
echo What to look for: as N3; are DK and Mario smooth in both windows; and how Mario feels to play (0137: input delay about 6 - 7 frames, run 81 had 4, the probe log's "[net] 0137: input delay" line, plus the simulated link, a ping of about 200 ms with jitter (another continent, a busy Wi-Fi)): does he answer late, snap after a correction, stutter? Both windows at 60?
echo This window renames the logs when Cemu closes: leave it open.
echo.
rem files left from an earlier session would be taken for this one's: set them aside
for %%D in ("%LOGDIR%\smash4_dump_*.bin" "%LOGDIR%\smash4_rbdiff_*.bin" "%LOGDIR%\smash4_crash_*.dmp" "%LOGDIR%\smash4_gpuseq_*.txt" "%LOGDIR%\smash4_net_result.txt" "%LOGDIR%\smash4_net_replay.bin") do move /Y "%%~fD" "%LOGDIR%\earlier_%%~nxD" >nul 2>nul
start "" /wait "%~dp0Cemu.exe"
echo Cemu closed. Renaming the logs in %LOGDIR% ...
for %%F in (smash4_probe.log smash4_checksums.log log.txt smash4_net_result.txt smash4_net_replay.bin) do (
  if exist "%LOGDIR%\%%F" (
    move /Y "%LOGDIR%\%%F" "%LOGDIR%\N6BJ_%%F" >nul
    echo   N6BJ_%%F
  ) else (
    echo   %%F not found
  )
)
for %%D in ("%LOGDIR%\smash4_dump_*.bin" "%LOGDIR%\smash4_rbdiff_*.bin" "%LOGDIR%\smash4_crash_*.dmp" "%LOGDIR%\smash4_gpuseq_*.txt") do (
  move /Y "%%~fD" "%LOGDIR%\N6BJ_%%~nxD" >nul
  echo   N6BJ_%%~nxD
)
echo.
if exist "%LOGDIR%\N6BJ_smash4_net_result.txt" (
  echo How the netplay session went ^(N6BJ_smash4_net_result.txt^):
  type "%LOGDIR%\N6BJ_smash4_net_result.txt"
  echo.
)
echo Done. Send the N6BJ_ files from here together with the host's N6BH_ files.
echo The files are in %LOGDIR%
pause
