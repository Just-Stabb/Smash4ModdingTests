@echo off
rem Rollback phase 3 stage 2 (two Cemus on one PC), run 84, session N8A (run 83's N7A again (the same link, 0139's auto delay) with patch 0140: run 83's N7A crash fixed, the head / face parts probe; run 80's N4 over a worse simulated link: a ping of about 200 ms with jitter (another continent, a busy Wi-Fi)), the host's side (port 1): N3 with you playing Mario by hand in the guest window; the host replays C8 as DK; simulated link 100 ms (+- 25, 2 percent)
rem Put this file in the same folder as the new Cemu.exe (the build with patches 0101 to 0140): the first Cemu folder, the one with
rem tape_C8.bin and P1's logs. N8A_join.bat is the other side: it goes in the second Cemu folder (a portable copy). Double-click this
rem one first, then N8A_join.bat. Each starts its Cemu with the test settings, waits for you to close it, then renames the logs to
rem N8AH_... (this side) and N8AJ_... (the other). Full steps: rollback-phase3.md, "Run 84" (set-up: "Run 70").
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
rem the simulated link: every packet this side sends held back 100 ms (+- 25, 2 percent lost) (the other side the same): corrections
set CEMU_SMASH4_NET_SIM=100,25,2
rem 0136: the pad records carry no frame tag (the default): GekkoNet rolls back only the frames it mispredicted.
rem N4T_host.bat (run 79) was N4 with CEMU_SMASH4_NET_TAG=frame (0125 - 0135's rollback on every predicted frame)
set CEMU_SMASH4_NET_TAG=input
rem 0139: the input delay from the link (the default, CEMU_SMASH4_NET_DELAY=auto) by Orca's rule: at the battle's opening
rem each side sets its own delay to the fewest frames (at least 1, CEMU_SMASH4_NET_DELAY_MIN; at most 6, CEMU_SMASH4_NET_DELAY_MAX)
rem that leave at most 1.75 frames of its one-way trip (GekkoNet's round trip / 2) to rollbacks (CEMU_SMASH4_NET_ROLLBACK_MARGIN;
rem 0 = run 82's rule, the whole trip in delay): about 4 - 5 on this simulated link (run 82: 6 - 7), so Mario answers about 2 frames
rem sooner and the frames of the trip past the delay (up to 1.75, more with the jitter) are rolled back.
rem N6B_host.bat (run 82) was this session with the delay covering the whole trip (at most 8)
set CEMU_SMASH4_NET_DELAY=auto
rem 0140: run 83's N7A guest crashed at frame 2874 in a model's destructor (its per-bone buffers' release called through a
rem stale object): such an object is now left, not released, counted and logged ("[rb] 0140: ... not released"; on by default,
rem CEMU_SMASH4_RB_BONEBUF_GUARD), and at every live save the per-bone buffers of the models the probe knows are checked
rem (CEMU_SMASH4_RB_BONEBUF_SCAN). Run 83's "face or head parts would sometimes lag behind slightly": the parts bound to one
rem bone (face, eyes) are counted per render, after a batch apart (CEMU_SMASH4_RB_BONE_REDO=count: drawn as the game does; the
rem 600-frame "0140:" lines). Run 83's N7A: the guest crashed at frame 2874 (fixed here); delays 5 / 4.
set CEMU_SMASH4_RB_BONEBUF_GUARD=on
set CEMU_SMASH4_RB_BONEBUF_SCAN=on
set CEMU_SMASH4_RB_BONE_REDO=count
rem marks this folder as the host's while it runs (the join bat refuses to run here)
echo host> "%LOGDIR%\smash4_net_host.lock"
echo.
echo Session N8A, the host (port 1): N3 with you playing Mario by hand in the guest window; the host replays C8 as DK; simulated link 100 ms (+- 25, 2 percent)
echo 1. Here: set up the same match as in C8: Smash, 1 minute timed, items off, Kongo Jungle 64, DK with the controller you played
echo    C8 with, Mario as a second human player with the controller you played C16 with (not a CPU). Start it. At the battle's first frame this Cemu waits for the
echo    other one (up to 10 minutes; the window doesn't move).
echo 2. Double-click N8A_join.bat in the second Cemu folder and set up the same match there (the same controllers in the same
echo    slots); once its battle starts, both play. Don't touch the controllers during the match.
echo    In the guest's window you play Mario by hand with the controller you played C16 with (Cemu's controller 3, kpad1: N3's
echo    guest log says the C16 tape is on it; N8A_join.bat reads it from N3J_smash4_probe.log). DK's C8 tape is on Cemu's controller 2 (kpad0).
echo 3. Let it play through the victory screen and the results (press A to go on if a results screen stays) back to the main
echo    menu in both windows, wait about a minute, then close both Cemus.
echo What to look for: as N3; are DK and Mario smooth in both windows; and how Mario feels to play (0139: input delay about 4 - 5 frames by Orca's rule, run 82 had 6 - 7, the probe log's "[net] 0137: input delay" line; its "[net] 0139: press" lines say how many frames each press took to reach the game, plus the simulated link, a ping of about 200 ms with jitter (another continent, a busy Wi-Fi)): does he answer late, snap after a correction, stutter? Both windows at 60; with 0140: does Cemu keep running to the end (run 83's N7A guest crashed at frame 2874), and do DK's and Mario's face or head parts stay with their bodies or now and then lag behind (run 83)? A clip of the guest's window helps?
echo This window renames the logs when Cemu closes: leave it open.
echo.
rem files left from an earlier session would be taken for this one's: set them aside
for %%D in ("%LOGDIR%\smash4_dump_*.bin" "%LOGDIR%\smash4_rbdiff_*.bin" "%LOGDIR%\smash4_crash_*.dmp" "%LOGDIR%\smash4_gpuseq_*.txt" "%LOGDIR%\smash4_net_result.txt" "%LOGDIR%\smash4_net_replay.bin") do move /Y "%%~fD" "%LOGDIR%\earlier_%%~nxD" >nul 2>nul
start "" /wait "%~dp0Cemu.exe"
del "%LOGDIR%\smash4_net_host.lock" >nul 2>&1
echo Cemu closed. Renaming the logs in %LOGDIR% ...
for %%F in (smash4_probe.log smash4_checksums.log log.txt smash4_net_result.txt smash4_net_replay.bin) do (
  if exist "%LOGDIR%\%%F" (
    move /Y "%LOGDIR%\%%F" "%LOGDIR%\N8AH_%%F" >nul
    echo   N8AH_%%F
  ) else (
    echo   %%F not found
  )
)
for %%D in ("%LOGDIR%\smash4_dump_*.bin" "%LOGDIR%\smash4_rbdiff_*.bin" "%LOGDIR%\smash4_crash_*.dmp" "%LOGDIR%\smash4_gpuseq_*.txt") do (
  move /Y "%%~fD" "%LOGDIR%\N8AH_%%~nxD" >nul
  echo   N8AH_%%~nxD
)
echo.
if exist "%LOGDIR%\N8AH_smash4_net_result.txt" (
  echo How the netplay session went ^(N8AH_smash4_net_result.txt^):
  type "%LOGDIR%\N8AH_smash4_net_result.txt"
  echo.
)
echo Done. Wait for N8A_join.bat's window to finish too. Next: N_replay.bat (N1), then zip and send.
echo The files are in %LOGDIR%
pause
