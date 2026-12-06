@echo off
rem Rollback phase 3 stage 2 (two Cemus on one PC), run 70, session N1, the host's side (port 1): the host replays the C8 tape as DK, Mario is the level 9 CPU; no simulated latency
rem Put this file in the same folder as the new Cemu.exe (the build with patches 0101 to 0127): the first Cemu folder, the one with
rem tape_C8.bin and P1's logs. N1_join.bat is the other side: it goes in the second Cemu folder (a portable copy). Double-click this
rem one first, then N1_join.bat. Each starts its Cemu with the test settings, waits for you to close it, then renames the logs to
rem N1H_... (this side) and N1J_... (the other). Full steps: rollback-phase3.md, "Run 70".
setlocal
cd /d "%~dp0"
if not exist "Cemu.exe" (
  echo This file has to be in the same folder as Cemu.exe. Move it there and double-click it again.
  pause
  exit /b 1
)
set "LOGDIR=%APPDATA%\Cemu"
if exist "%~dp0portable\" set "LOGDIR=%~dp0portable"
if not exist "%LOGDIR%\tape_C8.bin" (
  echo tape_C8.bin isn't in Cemu's log folder. It's the tape C8_record.bat made in phase 1: put it back there.
  pause
  exit /b 1
)
if not exist "%LOGDIR%\P1_smash4_checksums.log" (
  echo P1_smash4_checksums.log isn't in Cemu's log folder. Run P1_truth.bat first: this session compares itself with it.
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
set CEMU_SMASH4_TAPE=replay
set CEMU_SMASH4_TAPE_FILE=tape_C8.bin
rem the gameplay checksum compared with P1's on every frame
set CEMU_SMASH4_CHECKSUM_REF=P1_smash4_checksums.log
rem 0125 - 0127: two Cemus on this PC play one match over UDP (GekkoNet's game session): the host is port 1, the guest port 2;
rem each side sends its own player's pad (32 bytes a frame) and both games read the same pads. Input delay 2 frames, prediction
rem window 6. Before the battle's first frame both sides agree (the build, the game's code and gameplay files, the seeds, the match:
rem stage, fighters, rules) or refuse with the reason; GekkoNet compares every frame's gameplay checksum (a desync ends the session
rem with both checksums, the frame's values and a dump). The confirmed inputs and checksums are recorded (smash4_net_replay.bin:
rem N_replay.bat plays it back on one Cemu). smash4_net_result.txt says how it went (and a message on screen)
rem this side replays the C8 tape as player 1 (DK): the tape's pad is this side's (its log line "this side's pad")
set CEMU_SMASH4_NET=host
set CEMU_SMASH4_NET_PORT=7000
set CEMU_SMASH4_NET_PEER=127.0.0.1:7001
rem marks this folder as the host's while it runs (the join bat refuses to run here)
echo host> "%LOGDIR%\smash4_net_host.lock"
echo.
echo Session N1, the host (port 1): the host replays the C8 tape as DK, Mario is the level 9 CPU; no simulated latency
echo 1. Here: set up the same match as in C8: Smash, 1 minute timed, items off, Kongo Jungle 64, DK with the controller you played
echo    C8 with, vs a level 9 CPU Mario (as C8). Start it. At the battle's first frame this Cemu waits for the
echo    other one (up to 10 minutes; the window doesn't move).
echo 2. Double-click N1_join.bat in the second Cemu folder and set up the same match there (the same controllers in the same
echo    slots); once its battle starts, both play. Don't touch the controllers during the match.
echo    The second Cemu's side plays nobody: Mario is the CPU in both windows.
echo 3. Let it play through the victory screen and the results (press A to go on if a results screen stays) back to the main
echo    menu in both windows, wait about a minute, then close both Cemus.
echo What to look for: both windows at full speed (60), the same match in both (DK's moves, the CPU's, the timer), "Netplay: connected" at the start and "ended ... with no desync" at the end (smash4_net_result.txt, below when Cemu closes); a "Netplay: DESYNC" message is the one thing that fails the test (note the timer).
echo This window renames the logs when Cemu closes: leave it open.
echo.
rem files left from an earlier session would be taken for this one's: set them aside
for %%D in ("%LOGDIR%\smash4_dump_*.bin" "%LOGDIR%\smash4_rbdiff_*.bin" "%LOGDIR%\smash4_crash_*.dmp" "%LOGDIR%\smash4_gpuseq_*.txt" "%LOGDIR%\smash4_net_result.txt" "%LOGDIR%\smash4_net_replay.bin") do move /Y "%%~fD" "%LOGDIR%\earlier_%%~nxD" >nul 2>nul
start "" /wait "%~dp0Cemu.exe"
del "%LOGDIR%\smash4_net_host.lock" >nul 2>&1
echo Cemu closed. Renaming the logs in %LOGDIR% ...
for %%F in (smash4_probe.log smash4_checksums.log log.txt smash4_net_result.txt smash4_net_replay.bin) do (
  if exist "%LOGDIR%\%%F" (
    move /Y "%LOGDIR%\%%F" "%LOGDIR%\N1H_%%F" >nul
    echo   N1H_%%F
  ) else (
    echo   %%F not found
  )
)
for %%D in ("%LOGDIR%\smash4_dump_*.bin" "%LOGDIR%\smash4_rbdiff_*.bin" "%LOGDIR%\smash4_crash_*.dmp" "%LOGDIR%\smash4_gpuseq_*.txt") do (
  move /Y "%%~fD" "%LOGDIR%\N1H_%%~nxD" >nul
  echo   N1H_%%~nxD
)
echo.
if exist "%LOGDIR%\N1H_smash4_net_result.txt" (
  echo How the netplay session went ^(N1H_smash4_net_result.txt^):
  type "%LOGDIR%\N1H_smash4_net_result.txt"
  echo.
)
echo Done. Wait for N1_join.bat's window to finish too. Next: N2_host.bat and N2_join.bat.
echo The files are in %LOGDIR%
pause
