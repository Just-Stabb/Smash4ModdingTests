@echo off
rem Rollback phase 3 stage 1 (GekkoNet), run 69, session P200: GekkoNet's stress session with corrections in the countdown (run 66's crash): 4 frames back on every frame from frame 123, the tape as DK's input, Kongo Jungle 64 tape
rem Put this file in the same folder as the new Cemu.exe (the build with patches 0101 to 0124)
rem and double-click it. It starts Cemu with the test settings, waits for you to close Cemu, then renames
rem the logs to P200_... for you. Full steps: rollback-phase3.md, "Run 69".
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
set CEMU_SMASH4_TAPE=replay
set CEMU_SMASH4_TAPE_FILE=tape_C8.bin
set CEMU_SMASH4_CHECKSUM=1
rem the memory checksum (F lines) over the RNG only: the G lines decide, and the snapshot has its own checks
set CEMU_SMASH4_REGIONS=rng:0x105759C0:0x40
set CEMU_SMASH4_CHECKSUM_BLOCKS=0
set CEMU_SMASH4_DUMP_GAMEPLAY=1
set CEMU_SMASH4_GAMEPLAY_VALUES=60
rem 0120 - 0124: a GekkoNet session drives the rollbacks (GekkoStressSession: one Cemu, the tape as player 1's input; the CPU
rem Mario plays as always). On every frame GekkoNet loads the state of 4 frames back, re-runs them with the inputs it holds and
rem compares their checksums with the first run's: a difference is GekkoNet's desync (logged, the checksums and a dump written,
rem the session ends)
set CEMU_SMASH4_NET=stress
set CEMU_SMASH4_NET_CHECK=4
rem the first attribution in the countdown (frames 120 - 122); corrections from frame 123, in the countdown, as run 66 had them:
rem 0122 must decline the ones that go back past the file resource heap's allocations or frees at the countdown's end (no crash)
set CEMU_SMASH4_RB_ATTRIB_AT=120
set CEMU_SMASH4_RB_FROM=123
set CEMU_SMASH4_RB_EFFECTS=rewind
rem the gameplay checksum compared with P1's on every frame
set CEMU_SMASH4_CHECKSUM_REF=P1_smash4_checksums.log
rem 0123: a batch re-runs an even number of draw passes (one frame further back where needed): run 67's P194 garbled the HUD,
rem drew DK choppy and crashed after 3581 frames with an odd number. Its log line: "0123: NU's command buffer" every 600 frames
rem 0124: after a batch left odd (run 68's P199: its first batch at frame 126, a render thread busy at save point 123) the next ones
rem go back past the seam (two frames) or one frame further anyway, so the half comes back: P199 stayed on the other half all match.
rem The same 600-frame line adds "0124: slips N, recovered N"
rem everything else at the defaults (0101 - 0124): nothing else is set (CEMU_SMASH4_RB isn't: the GekkoNet session drives the rollbacks)
echo.
echo Session P200: GekkoNet's stress session with corrections in the countdown (run 66's crash): 4 frames back on every frame from frame 123, the tape as DK's input, Kongo Jungle 64 tape
echo Set up the same match as in C8: Smash, 1 minute timed, items off, Kongo Jungle 64, you as DK vs a level 9 CPU Mario.
echo What to look for, if you watch: the HUD (garbled in run 67 and in run 68's P199, this session's settings), DK choppy or laggy, an effect in the wrong place or black for a frame, a sound twice, DK snapping, above all whether it gets past GO! (run 66 crashed there), a stutter in the countdown, and whether the game keeps its full speed (60): this session re-runs 4 frames on every frame (3, and 0123's one more). Note the timer for anything you see.
echo Once the match starts, don't touch the controller. Let it play through the victory screen and the results
echo (if it stays on a results screen, press A to go on) back to the main menu, wait about a minute there, then close Cemu.
echo This window renames the logs when Cemu closes: leave it open.
echo.
rem dumps left from an earlier session would be taken for this one's: set them aside
for %%D in ("%LOGDIR%\smash4_dump_*.bin" "%LOGDIR%\smash4_rbdiff_*.bin" "%LOGDIR%\smash4_crash_*.dmp" "%LOGDIR%\smash4_gpuseq_*.txt" "%LOGDIR%\smash4_fxdraws_*.txt") do move /Y "%%~fD" "%LOGDIR%\earlier_%%~nxD" >nul
start "" /wait "%~dp0Cemu.exe"
echo Cemu closed. Renaming the logs in %LOGDIR% ...
for %%F in (smash4_probe.log smash4_checksums.log log.txt) do (
  if exist "%LOGDIR%\%%F" (
    move /Y "%LOGDIR%\%%F" "%LOGDIR%\P200_%%F" >nul
    echo   P200_%%F
  ) else (
    echo   %%F not found
  )
)
for %%D in ("%LOGDIR%\smash4_dump_*.bin" "%LOGDIR%\smash4_rbdiff_*.bin" "%LOGDIR%\smash4_crash_*.dmp" "%LOGDIR%\smash4_gpuseq_*.txt" "%LOGDIR%\smash4_fxdraws_*.txt") do (
  move /Y "%%~fD" "%LOGDIR%\P200_%%~nxD" >nul
  echo   P200_%%~nxD
)
echo.
echo Done. Next: P201_net_stress.bat.
echo The files are in %LOGDIR%
pause
