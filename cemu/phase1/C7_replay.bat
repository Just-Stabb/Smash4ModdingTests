@echo off
rem Rollback phase 1, session C7: replay the Battlefield tape again, compared with C6 as it runs
rem Put this file in the same folder as the new Cemu.exe (the build with patches 0001 + 0002 + 0003 + 0004)
rem and double-click it. It starts Cemu with the test settings, waits for you to close Cemu, then renames
rem the logs to C7_... for you. Full steps: rollback-phase1.md.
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
  echo tape_C1.bin isn't in Cemu's log folder. Run C1_record.bat first: it was recorded in run 1.
  pause
  exit /b 1
)
if not exist "%LOGDIR%\C6_smash4_checksums.log" (
  echo C6_smash4_checksums.log isn't in Cemu's log folder. Run C6_replay.bat first.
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
set CEMU_SMASH4_DUMP_AT=0,1800,3600
set CEMU_SMASH4_DUMP_GAMEPLAY=1
set CEMU_SMASH4_CHECKSUM_REF=C6_smash4_checksums.log
echo.
echo Session C7: replay the Battlefield tape again, compared with C6 as it runs
echo Set up the same match as in C1 (Battlefield, DK vs a level 9 CPU Mario). Once it starts, don't touch the controller.
echo When you're back at the main menu, wait about a minute, then close Cemu.
echo This window renames the logs when Cemu closes: leave it open.
echo.
rem a dump left from an earlier session would be taken for this one's: set it aside
for %%D in ("%LOGDIR%\smash4_dump_*.bin") do move /Y "%%~fD" "%LOGDIR%\earlier_%%~nxD" >nul
start "" /wait "%~dp0Cemu.exe"
echo Cemu closed. Renaming the logs in %LOGDIR% ...
for %%F in (smash4_probe.log smash4_checksums.log log.txt) do (
  if exist "%LOGDIR%\%%F" (
    move /Y "%LOGDIR%\%%F" "%LOGDIR%\C7_%%F" >nul
    echo   C7_%%F
  ) else (
    echo   %%F not found
  )
)
for %%D in ("%LOGDIR%\smash4_dump_*.bin") do (
  move /Y "%%~fD" "%LOGDIR%\C7_%%~nxD" >nul
  echo   C7_%%~nxD
)
echo.
echo Done. Next: C8_record.bat (a new match, on Kongo Jungle 64).
echo The files are in %LOGDIR%
pause
