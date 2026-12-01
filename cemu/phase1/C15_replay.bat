@echo off
rem Rollback phase 1, run 5, session C15: replay the same tape again, compared with C14 as it runs
rem Put this file in the same folder as the new Cemu.exe (the build with patches 0001 to 0006)
rem and double-click it. It starts Cemu with the test settings, waits for you to close Cemu, then renames
rem the logs to C15_... for you. Full steps: rollback-phase1.md, "Run 5".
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
  echo tape_C8.bin isn't in Cemu's log folder. It's the tape C8_record.bat made in run 3: put it back there.
  pause
  exit /b 1
)
if not exist "%LOGDIR%\C14_smash4_checksums.log" (
  echo C14_smash4_checksums.log isn't in Cemu's log folder. Run C14_replay.bat first.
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
set CEMU_SMASH4_DUMP_AT=0,3600,3940,3950,3990
set CEMU_SMASH4_DUMP_GAMEPLAY=1
set CEMU_SMASH4_GAMEPLAY_VALUES=10
set CEMU_SMASH4_REMAKE_HOLD=30
set CEMU_SMASH4_CHECKSUM_REF=C14_smash4_checksums.log
echo.
echo Session C15: replay the Kongo Jungle 64 tape from run 3 (C8), compared with C14
echo Set up the same match as in C8: Smash, 1 minute timed, items off, Kongo Jungle 64, you as DK vs a level 9 CPU Mario.
echo Once the match starts, don't touch the controller. Let it play through the victory screen and the results
echo (if it stays on a results screen, press A to go on) back to the main menu, wait about a minute there, then close Cemu.
echo This window renames the logs when Cemu closes: leave it open.
echo.
rem a dump left from an earlier session would be taken for this one's: set it aside
for %%D in ("%LOGDIR%\smash4_dump_*.bin") do move /Y "%%~fD" "%LOGDIR%\earlier_%%~nxD" >nul
start "" /wait "%~dp0Cemu.exe"
echo Cemu closed. Renaming the logs in %LOGDIR% ...
for %%F in (smash4_probe.log smash4_checksums.log log.txt) do (
  if exist "%LOGDIR%\%%F" (
    move /Y "%LOGDIR%\%%F" "%LOGDIR%\C15_%%F" >nul
    echo   C15_%%F
  ) else (
    echo   %%F not found
  )
)
for %%D in ("%LOGDIR%\smash4_dump_*.bin") do (
  move /Y "%%~fD" "%LOGDIR%\C15_%%~nxD" >nul
  echo   C15_%%~nxD
)
echo.
echo Done. That was the last session: zip the C13_ to C15_ files and send them.
echo The files are in %LOGDIR%
pause
