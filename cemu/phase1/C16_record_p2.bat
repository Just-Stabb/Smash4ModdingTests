@echo off
rem Rollback phase 1 tapes, session C16 (for phase 3 stage 2's N3): record a match on Kongo Jungle 64 where you play player 2
rem Put this file in the same folder as the new Cemu.exe (the first Cemu folder, the one with tape_C8.bin) and double-click it. It
rem starts Cemu with the test settings, waits for you to close Cemu, then renames the logs to C16_... for you. Full steps:
rem rollback-phase3.md, "Run 70".
setlocal
cd /d "%~dp0"
if not exist "Cemu.exe" (
  echo This file has to be in the same folder as Cemu.exe. Move it there and double-click it again.
  pause
  exit /b 1
)
set "LOGDIR=%APPDATA%\Cemu"
if exist "%~dp0portable\" set "LOGDIR=%~dp0portable"
if exist "%LOGDIR%\tape_C16.bin" (
  echo tape_C16.bin is already in Cemu's log folder. Move it away first if you want to record it again.
  pause
  exit /b 1
)
set CEMU_SMASH4_SEED=0x12345678
set CEMU_SMASH4_CLOCKSEED=0x9ABCDEF0
set CEMU_SMASH4_PROBE2_OFF=1
set CEMU_SMASH4_HASH_EVERY=0
set CEMU_SMASH4_TAPE=record
set CEMU_SMASH4_TAPE_FILE=tape_C16.bin
set CEMU_SMASH4_CHECKSUM=1
set CEMU_SMASH4_DUMP_GAMEPLAY=1
echo.
echo Session C16: record a match on Kongo Jungle 64 as player 2 (Mario), for N3
echo Set up the match: Smash, 1 minute timed, items off, Kongo Jungle 64; player 1 DK with the controller you played C8 with (a
echo human player: leave it alone), player 2 Mario, a human player, with ANOTHER controller (e.g. Cemu's controller 2 if C8 was
echo controller 1, the GamePad). Play Mario through the match (move around, attack DK, jump on the platforms).
echo When you're back at the main menu, wait about a minute, then close Cemu.
echo This window renames the logs when Cemu closes: leave it open.
echo.
rem a dump left from an earlier session would be taken for this one's: set it aside
for %%D in ("%LOGDIR%\smash4_dump_*.bin") do move /Y "%%~fD" "%LOGDIR%\earlier_%%~nxD" >nul
start "" /wait "%~dp0Cemu.exe"
echo Cemu closed. Renaming the logs in %LOGDIR% ...
for %%F in (smash4_probe.log smash4_checksums.log log.txt) do (
  if exist "%LOGDIR%\%%F" (
    move /Y "%LOGDIR%\%%F" "%LOGDIR%\C16_%%F" >nul
    echo   C16_%%F
  ) else (
    echo   %%F not found
  )
)
for %%D in ("%LOGDIR%\smash4_dump_*.bin") do (
  move /Y "%%~fD" "%LOGDIR%\C16_%%~nxD" >nul
  echo   C16_%%~nxD
)
echo.
echo Done. Copy tape_C16.bin from here into the second Cemu's log folder (its portable folder), then N3_host.bat and N3_join.bat.
echo The files are in %LOGDIR%
pause
