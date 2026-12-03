@echo off
rem Rollback phase 2, run 50, session P116: P112 again with the new fix: every 4th frame go back 4 frames and play them again, Kongo Jungle 64 tape
rem Put this file in the same folder as the new Cemu.exe (the build with patches 0001 to 0055)
rem and double-click it. It starts Cemu with the test settings, waits for you to close Cemu, then renames
rem the logs to P116_... for you. Full steps: rollback-phase2.md, "Run 50".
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
set CEMU_SMASH4_RB=sync
set CEMU_SMASH4_RB_DEPTH=4
set CEMU_SMASH4_RB_EVERY=4
set CEMU_SMASH4_RB_EFFECTS=rewind
rem the gameplay checksum compared with P1's on every frame
set CEMU_SMASH4_CHECKSUM_REF=P1_smash4_checksums.log
rem 0055's and 0054's defaults, written out: a re-run's display lists kept off the lists still being drawn, those lists checked
rem at the end of each rollback, and a rollback waits for the music's file reads instead of being skipped
set CEMU_SMASH4_RB_DL_REDIRECT=1
set CEMU_SMASH4_RB_DL_KEEP=1
set CEMU_SMASH4_RB_SKIP_STREAM=wait
rem the byte check stays on here, as in P112
set CEMU_SMASH4_DRAWTRACK=0
set CEMU_SMASH4_DRAWREFS=0
echo.
echo Session P116: P112 again with the new fix: every 4th frame go back 4 frames and play them again, Kongo Jungle 64 tape
echo Set up the same match as in C8: Smash, 1 minute timed, items off, Kongo Jungle 64, you as DK vs a level 9 CPU Mario.
echo What to look for: flashes of light, effects popping or trailing late (like the fireball), the music skipping or stopping, or a crash. It should look and sound like a match without rollbacks.
echo Once the match starts, don't touch the controller. Let it play through the victory screen and the results
echo (if it stays on a results screen, press A to go on) back to the main menu, wait about a minute there, then close Cemu.
echo This window renames the logs when Cemu closes: leave it open.
echo.
rem dumps left from an earlier session would be taken for this one's: set them aside
for %%D in ("%LOGDIR%\smash4_dump_*.bin" "%LOGDIR%\smash4_rbdiff_*.bin" "%LOGDIR%\smash4_crash_*.dmp" "%LOGDIR%\smash4_gpuseq_*.txt") do move /Y "%%~fD" "%LOGDIR%\earlier_%%~nxD" >nul
start "" /wait "%~dp0Cemu.exe"
echo Cemu closed. Renaming the logs in %LOGDIR% ...
for %%F in (smash4_probe.log smash4_checksums.log log.txt) do (
  if exist "%LOGDIR%\%%F" (
    move /Y "%LOGDIR%\%%F" "%LOGDIR%\P116_%%F" >nul
    echo   P116_%%F
  ) else (
    echo   %%F not found
  )
)
for %%D in ("%LOGDIR%\smash4_dump_*.bin" "%LOGDIR%\smash4_rbdiff_*.bin" "%LOGDIR%\smash4_crash_*.dmp" "%LOGDIR%\smash4_gpuseq_*.txt") do (
  move /Y "%%~fD" "%LOGDIR%\P116_%%~nxD" >nul
  echo   P116_%%~nxD
)
echo.
echo Done. Next: P117_mispredict4_play.bat, the misprediction test 4 frames deep.
echo The files are in %LOGDIR%
pause
