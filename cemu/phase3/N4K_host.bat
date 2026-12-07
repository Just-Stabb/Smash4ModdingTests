@echo off
rem Rollback phase 3 stage 2 (two Cemus on one PC), run 70, session N4K (run 80's A/B: N4 with run 72's draw path, CEMU_SMASH4_RB_CM_KEEP=0 and CEMU_SMASH4_RB_LAST_RENDER=0, the guards on), the host's side (port 1): N3 with you playing Mario by hand in the guest window; the host replays C8 as DK; simulated link 50 ms (+- 10, 1 percent)
rem Put this file in the same folder as the new Cemu.exe (the build with patches 0101 to 0127): the first Cemu folder, the one with
rem tape_C8.bin and P1's logs. N4K_join.bat is the other side: it goes in the second Cemu folder (a portable copy). Double-click this
rem one first, then N4K_join.bat. Each starts its Cemu with the test settings, waits for you to close it, then renames the logs to
rem N4KH_... (this side) and N4KJ_... (the other). Full steps: rollback-phase3.md, "Run 70".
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
rem the simulated link: every packet this side sends held back 50 ms (+- 10), 1 percent lost (the other side the same): corrections
set CEMU_SMASH4_NET_SIM=50,10,1
rem 0136: the pad records carry no frame tag (the default): GekkoNet rolls back only the frames it mispredicted.
rem N4T_host.bat is the same session with CEMU_SMASH4_NET_TAG=frame (0125 - 0135's rollback on every predicted frame)
set CEMU_SMASH4_NET_TAG=input
rem 0137: the input delay from the link (the default, CEMU_SMASH4_NET_DELAY=auto): at the battle's opening each side sets its
rem own delay to its one-way trip in frames (GekkoNet's round trip / 2), at least 2, at most 4 (CEMU_SMASH4_NET_DELAY_MAX): about 4
rem on this simulated link, so the other side's inputs mostly come before their frame and fewer frames are rolled back.
rem N4F_host.bat is the same session with the delay fixed at 2 (runs 70 - 78)
set CEMU_SMASH4_NET_DELAY=auto
rem 0138 A/B (N4K): run 72's draw path with today's guards, the rest as N4 (the delay auto). NU's command buffer isn't kept with
rem the save points (CEMU_SMASH4_RB_CM_KEEP=0, as 0130: a restore leaves the live frames' scene in it, so every live frame's present
rem draws: run 72 was smooth) and the batch's last re-run render isn't made (CEMU_SMASH4_RB_LAST_RENDER=0: with the half not put back
rem the live render's present is shown, as 0130). A stale node the restored state points at (run 72's crash after DK's KO, at the
rem group node's child call) is stopped by 0131's guard and a stale draw item (run 74's) by 0133's walk check
rem (CEMU_SMASH4_RB_CM_GUARD, on): the rest of that list isn't drawn for that frame instead of a crash. N4_host.bat is the same
rem session with the default draw path (0131's put-back, 0133's last render)
set CEMU_SMASH4_RB_CM_KEEP=0
set CEMU_SMASH4_RB_LAST_RENDER=0
set CEMU_SMASH4_RB_CM_GUARD=1
rem marks this folder as the host's while it runs (the join bat refuses to run here)
echo host> "%LOGDIR%\smash4_net_host.lock"
echo.
echo Session N4K (N4 with run 72's draw path and today's guards), the host (port 1): N3 with you playing Mario by hand in the guest window; the host replays C8 as DK; simulated link 50 ms (+- 10, 1 percent)
echo 1. Here: set up the same match as in C8: Smash, 1 minute timed, items off, Kongo Jungle 64, DK with the controller you played
echo    C8 with, Mario as a second human player with the controller you played C16 with (not a CPU). Start it. At the battle's first frame this Cemu waits for the
echo    other one (up to 10 minutes; the window doesn't move).
echo 2. Double-click N4K_join.bat in the second Cemu folder and set up the same match there (the same controllers in the same
echo    slots); once its battle starts, both play. Don't touch the controllers during the match.
echo    In the guest's window you play Mario by hand with the controller you played C16 with (Cemu's controller 3, kpad1: N3's
echo    guest log says the C16 tape is on it; N4K_join.bat reads it from N3J_smash4_probe.log). DK's C8 tape is on Cemu's controller 2 (kpad0).
echo 3. Let it play through the victory screen and the results (press A to go on if a results screen stays) back to the main
echo    menu in both windows, wait about a minute, then close both Cemus.
echo What to look for: as N3; are DK and Mario smooth in both windows (compare with N4); does it get past DK's KOs without a crash; flashes or missing pieces for a frame; and how Mario feels to play (0137: input delay about 4 frames, the probe log's "[net] 0137: input delay" line, plus the simulated 50 ms): does he answer late, snap after a correction, stutter? Both windows at 60?
echo This window renames the logs when Cemu closes: leave it open.
echo.
rem files left from an earlier session would be taken for this one's: set them aside
for %%D in ("%LOGDIR%\smash4_dump_*.bin" "%LOGDIR%\smash4_rbdiff_*.bin" "%LOGDIR%\smash4_crash_*.dmp" "%LOGDIR%\smash4_gpuseq_*.txt" "%LOGDIR%\smash4_net_result.txt" "%LOGDIR%\smash4_net_replay.bin") do move /Y "%%~fD" "%LOGDIR%\earlier_%%~nxD" >nul 2>nul
start "" /wait "%~dp0Cemu.exe"
del "%LOGDIR%\smash4_net_host.lock" >nul 2>&1
echo Cemu closed. Renaming the logs in %LOGDIR% ...
for %%F in (smash4_probe.log smash4_checksums.log log.txt smash4_net_result.txt smash4_net_replay.bin) do (
  if exist "%LOGDIR%\%%F" (
    move /Y "%LOGDIR%\%%F" "%LOGDIR%\N4KH_%%F" >nul
    echo   N4KH_%%F
  ) else (
    echo   %%F not found
  )
)
for %%D in ("%LOGDIR%\smash4_dump_*.bin" "%LOGDIR%\smash4_rbdiff_*.bin" "%LOGDIR%\smash4_crash_*.dmp" "%LOGDIR%\smash4_gpuseq_*.txt") do (
  move /Y "%%~fD" "%LOGDIR%\N4KH_%%~nxD" >nul
  echo   N4KH_%%~nxD
)
echo.
if exist "%LOGDIR%\N4KH_smash4_net_result.txt" (
  echo How the netplay session went ^(N4KH_smash4_net_result.txt^):
  type "%LOGDIR%\N4KH_smash4_net_result.txt"
  echo.
)
echo Done. Wait for N4K_join.bat's window to finish too. Next: N_replay.bat (N1), then zip and send.
echo The files are in %LOGDIR%
pause
