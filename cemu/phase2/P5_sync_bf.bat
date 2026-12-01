@echo off
rem Rollback phase 2, run 1, session P5: the sync test on Battlefield: every frame, go back 2 frames and play them again, Battlefield tape C1
rem Put this file in the same folder as the new Cemu.exe (the build with patches 0001 to 0007)
rem and double-click it. It starts Cemu with the test settings, waits for you to close Cemu, then renames
rem the logs to P5_... for you. Full steps: rollback-phase2.md, "Run 1".
setlocal
cd /d "%~dp0"
if not exist "Cemu.exe" (
  echo This file has to be in the same folder as Cemu.exe. Move it there and double-click it again.
  pause
  exit /b 1
)
set "LOGDIR=%APPDATA%\Cemu"
if exist "%~dp0portable\" set "LOGDIR=%~dp0portable"
if not exist "%LOGDIR%\tape_C1.bin" (
  echo tape_C1.bin isn't in Cemu's log folder. It's the tape C1_record.bat made in phase 1: put it back there.
  pause
  exit /b 1
)
set CEMU_SMASH4_SEED=0x12345678
set CEMU_SMASH4_CLOCKSEED=0x9ABCDEF0
set CEMU_SMASH4_PROBE2_OFF=1
set CEMU_SMASH4_HASH_EVERY=0
set CEMU_SMASH4_TAPE=replay
set CEMU_SMASH4_TAPE_FILE=tape_C1.bin
set CEMU_SMASH4_CHECKSUM=1
rem the memory checksum (F lines) over the RNG only: the G lines decide, and the snapshot has its own checks
set CEMU_SMASH4_REGIONS=rng:0x105759C0:0x40
set CEMU_SMASH4_CHECKSUM_BLOCKS=0
set CEMU_SMASH4_DUMP_GAMEPLAY=1
set CEMU_SMASH4_GAMEPLAY_VALUES=60
set CEMU_SMASH4_RB=sync
set CEMU_SMASH4_RB_DEPTH=2
rem compared with phase 1's C7 or C6 as it runs when its log is still there: equal up to the match's end
if exist "%LOGDIR%\C6_smash4_checksums.log" set CEMU_SMASH4_CHECKSUM_REF=C6_smash4_checksums.log
if exist "%LOGDIR%\C7_smash4_checksums.log" set CEMU_SMASH4_CHECKSUM_REF=C7_smash4_checksums.log
echo.
echo Session P5: the sync test on Battlefield: every frame, go back 2 frames and play them again, Battlefield tape C1
echo Set up the same match as in C1: Smash, 1 minute timed, items off, Battlefield, you as DK vs a level 9 CPU Mario.
echo Once the match starts, don't touch the controller. Let it play through the victory screen and the results
echo (if it stays on a results screen, press A to go on) back to the main menu, wait about a minute there, then close Cemu.
echo This window renames the logs when Cemu closes: leave it open.
echo.
rem dumps left from an earlier session would be taken for this one's: set them aside
for %%D in ("%LOGDIR%\smash4_dump_*.bin" "%LOGDIR%\smash4_rbdiff_*.bin") do move /Y "%%~fD" "%LOGDIR%\earlier_%%~nxD" >nul
start "" /wait "%~dp0Cemu.exe"
echo Cemu closed. Renaming the logs in %LOGDIR% ...
for %%F in (smash4_probe.log smash4_checksums.log log.txt) do (
  if exist "%LOGDIR%\%%F" (
    move /Y "%LOGDIR%\%%F" "%LOGDIR%\P5_%%F" >nul
    echo   P5_%%F
  ) else (
    echo   %%F not found
  )
)
for %%D in ("%LOGDIR%\smash4_dump_*.bin" "%LOGDIR%\smash4_rbdiff_*.bin") do (
  move /Y "%%~fD" "%LOGDIR%\P5_%%~nxD" >nul
  echo   P5_%%~nxD
)
echo.
echo Done. That was the last session. Zip every P1_ to P5_ file and send them.
echo The files are in %LOGDIR%
pause
