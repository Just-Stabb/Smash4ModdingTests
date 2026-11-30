@echo off
rem Rollback phase 1, session C8: record a match on Kongo Jungle 64 (moving platforms)
rem Put this file in the same folder as the new Cemu.exe (the build with patches 0001 + 0002 + 0003 + 0004)
rem and double-click it. It starts Cemu with the test settings, waits for you to close Cemu, then renames
rem the logs to C8_... for you. Full steps: rollback-phase1.md.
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
set CEMU_SMASH4_TAPE_FILE=tape_C8.bin
set CEMU_SMASH4_CHECKSUM=1
set CEMU_SMASH4_DUMP_AT=0,1800,3600
set CEMU_SMASH4_DUMP_GAMEPLAY=1
echo.
echo Session C8: record a new match on Kongo Jungle 64
echo Set up the match (Smash, 1 minute timed, items off, Kongo Jungle 64, you as DK vs a level 9 CPU Mario) and play it out.
echo Use the moving platforms and the barrel under the stage if you can.
echo When you're back at the main menu, wait about a minute, then close Cemu.
echo This window renames the logs when Cemu closes: leave it open.
echo.
rem a dump left from an earlier session would be taken for this one's: set it aside
for %%D in ("%LOGDIR%\smash4_dump_*.bin") do move /Y "%%~fD" "%LOGDIR%\earlier_%%~nxD" >nul
start "" /wait "%~dp0Cemu.exe"
echo Cemu closed. Renaming the logs in %LOGDIR% ...
for %%F in (smash4_probe.log smash4_checksums.log log.txt) do (
  if exist "%LOGDIR%\%%F" (
    move /Y "%LOGDIR%\%%F" "%LOGDIR%\C8_%%F" >nul
    echo   C8_%%F
  ) else (
    echo   %%F not found
  )
)
for %%D in ("%LOGDIR%\smash4_dump_*.bin") do (
  move /Y "%%~fD" "%LOGDIR%\C8_%%~nxD" >nul
  echo   C8_%%~nxD
)
echo.
echo Done. Next: C9_replay.bat.
echo The files are in %LOGDIR%
pause
