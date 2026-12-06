@echo off
rem Rollback phase 3 stage 2 (two Cemus on one PC), run 70, session N2, the guest's side (port 2): N1 with a simulated link of 50 ms each way (+- 10 ms, 1 percent lost): GekkoNet predicts and corrects
rem Put this file in the second Cemu folder (a portable copy of the new Cemu.exe, the build with patches 0101 to 0127; its own
rem folder named portable next to Cemu.exe) and double-click it after N2_host.bat. It starts that Cemu with the test settings, waits
rem for you to close it, then renames its logs to N2J_... for you. Full steps: rollback-phase3.md, "Run 70".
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
  echo put this bat in that folder and run it there. Full steps: rollback-phase3.md, "Run 70".
  pause
  exit /b 1
)
if exist "%LOGDIR%\smash4_net_host.lock" (
  echo This is the host's folder ^(N2_host.bat is running here^). Put N2_join.bat in the second Cemu folder and run it there.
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
rem the gameplay checksum compared with P1's on every frame, if P1's log was copied here
if exist "%LOGDIR%\P1_smash4_checksums.log" set CEMU_SMASH4_CHECKSUM_REF=P1_smash4_checksums.log
rem 0125 - 0127: two Cemus on this PC play one match over UDP (GekkoNet's game session): the host is port 1, the guest port 2;
rem each side sends its own player's pad (32 bytes a frame) and both games read the same pads. Input delay 2 frames, prediction
rem window 6. Before the battle's first frame both sides agree (the build, the game's code and gameplay files, the seeds, the match:
rem stage, fighters, rules) or refuse with the reason; GekkoNet compares every frame's gameplay checksum (a desync ends the session
rem with both checksums, the frame's values and a dump). The confirmed inputs and checksums are recorded (smash4_net_replay.bin:
rem N_replay.bat plays it back on one Cemu). smash4_net_result.txt says how it went (and a message on screen)
set CEMU_SMASH4_NET=join
set CEMU_SMASH4_NET_PORT=7001
set CEMU_SMASH4_NET_PEER=127.0.0.1:7000
rem this side plays nobody: player 2 is the CPU, as in C8
set CEMU_SMASH4_NET_LOCAL_PAD=none
rem the simulated link: every packet this side sends held back 50 ms (+- 10), 1 percent lost (the other side the same): corrections
set CEMU_SMASH4_NET_SIM=50,10,1
echo.
echo Session N2, the guest (port 2): N1 with a simulated link of 50 ms each way (+- 10 ms, 1 percent lost): GekkoNet predicts and corrects
echo Run N2_host.bat in the first Cemu folder first (its Cemu waits at the battle's first frame for this one).
echo Here: click into this Cemu's window and set up the same match as in the host's window (the same stage, rules, fighters and
echo colours, the same controllers in the same slots) and start it: both battles then run together.
echo This side plays nobody (player 2 is the CPU): don't touch the controllers during the match.
echo After the match: through the victory screen and the results back to the main menu, wait about a minute, then close this Cemu.
echo What to look for: as N1, and in the windows: an effect in the wrong place or twice, a sound twice, a fighter snapping, a stutter (the corrections: GekkoNet re-runs 2 - 4 frames when the other side's input comes late). Note the timer for anything you see.
echo This window renames the logs when Cemu closes: leave it open.
echo.
rem files left from an earlier session would be taken for this one's: set them aside
for %%D in ("%LOGDIR%\smash4_dump_*.bin" "%LOGDIR%\smash4_rbdiff_*.bin" "%LOGDIR%\smash4_crash_*.dmp" "%LOGDIR%\smash4_gpuseq_*.txt" "%LOGDIR%\smash4_net_result.txt" "%LOGDIR%\smash4_net_replay.bin") do move /Y "%%~fD" "%LOGDIR%\earlier_%%~nxD" >nul 2>nul
start "" /wait "%~dp0Cemu.exe"
echo Cemu closed. Renaming the logs in %LOGDIR% ...
for %%F in (smash4_probe.log smash4_checksums.log log.txt smash4_net_result.txt smash4_net_replay.bin) do (
  if exist "%LOGDIR%\%%F" (
    move /Y "%LOGDIR%\%%F" "%LOGDIR%\N2J_%%F" >nul
    echo   N2J_%%F
  ) else (
    echo   %%F not found
  )
)
for %%D in ("%LOGDIR%\smash4_dump_*.bin" "%LOGDIR%\smash4_rbdiff_*.bin" "%LOGDIR%\smash4_crash_*.dmp" "%LOGDIR%\smash4_gpuseq_*.txt") do (
  move /Y "%%~fD" "%LOGDIR%\N2J_%%~nxD" >nul
  echo   N2J_%%~nxD
)
echo.
if exist "%LOGDIR%\N2J_smash4_net_result.txt" (
  echo How the netplay session went ^(N2J_smash4_net_result.txt^):
  type "%LOGDIR%\N2J_smash4_net_result.txt"
  echo.
)
echo Done. Send the N2J_ files from here together with the host's N2H_ files.
echo The files are in %LOGDIR%
pause
