@echo off
rem Rollback phase 1, session C1: record a match
rem Put this file in the same folder as the new Cemu.exe (the build with patches 0001 + 0002 + 0003)
rem and double-click it. It starts Cemu with the test settings, waits for you to close Cemu, then renames
rem the logs to C1_... for you. Full steps: rollback-phase1.md.
setlocal
cd /d "%~dp0"
if not exist "Cemu.exe" (
  echo This file has to be in the same folder as Cemu.exe. Move it there and double-click it again.
  pause
  exit /b 1
)
set "LOGDIR=%APPDATA%\Cemu"
if exist "%~dp0portable\" set "LOGDIR=%~dp0portable"

set CEMU_SMASH4_SEED=0x12345678
set CEMU_SMASH4_CLOCKSEED=0x9ABCDEF0
set CEMU_SMASH4_PROBE2_OFF=1
set CEMU_SMASH4_HASH_EVERY=0
set CEMU_SMASH4_TAPE=record
set CEMU_SMASH4_TAPE_FILE=tape_C1.bin

echo.
echo Session C1: record a match
echo Set up the match (Smash, 1 minute timed, items off, Battlefield, you as DK vs a level 9 CPU Mario) and play it out.
echo When you're back at the main menu, wait about a minute, then close Cemu.
echo This window renames the logs when Cemu closes: leave it open.
echo.
start "" /wait "%~dp0Cemu.exe"
echo Cemu closed. Renaming the logs in %LOGDIR% ...
for %%F in (smash4_probe.log smash4_checksums.log log.txt) do (
  if exist "%LOGDIR%\%%F" (
    move /Y "%LOGDIR%\%%F" "%LOGDIR%\C1_%%F" >nul
    echo   C1_%%F
  ) else (
    echo   %%F not found
  )
)
echo.
echo Done. Next: C2_replay.bat.
echo The files are in %LOGDIR%
pause
