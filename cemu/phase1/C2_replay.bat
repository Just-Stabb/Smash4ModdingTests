@echo off
rem Rollback phase 1, session C2: replay the tape, compared with C1
rem Put this file in the same folder as the new Cemu.exe (the build with patches 0001 + 0002 + 0003)
rem and double-click it. It starts Cemu with the test settings, waits for you to close Cemu, then renames
rem the logs to C2_... for you. Full steps: rollback-phase1.md.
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
  echo tape_C1.bin isn't in Cemu's log folder. Run C1_record.bat first.
  pause
  exit /b 1
)
if not exist "%LOGDIR%\C1_smash4_checksums.log" (
  echo C1_smash4_checksums.log isn't in Cemu's log folder. Run C1_record.bat first.
  pause
  exit /b 1
)
set CEMU_SMASH4_SEED=0x12345678
set CEMU_SMASH4_CLOCKSEED=0x9ABCDEF0
set CEMU_SMASH4_PROBE2_OFF=1
set CEMU_SMASH4_HASH_EVERY=0
set CEMU_SMASH4_TAPE=replay
set CEMU_SMASH4_TAPE_FILE=tape_C1.bin
set CEMU_SMASH4_CHECKSUM_REF=C1_smash4_checksums.log
echo.
echo Session C2: replay the tape, compared with C1
echo Set up the same match the same way. Once it starts, don't touch the controller: the tape plays your C1 inputs.
echo When you're back at the main menu, wait about a minute, then close Cemu.
echo This window renames the logs when Cemu closes: leave it open.
echo.
rem a dump left from an earlier session would be taken for this one's: set it aside
for %%D in ("%LOGDIR%\smash4_dump_*.bin") do move /Y "%%~fD" "%LOGDIR%\earlier_%%~nxD" >nul
start "" /wait "%~dp0Cemu.exe"
echo Cemu closed. Renaming the logs in %LOGDIR% ...
for %%F in (smash4_probe.log smash4_checksums.log log.txt) do (
  if exist "%LOGDIR%\%%F" (
    move /Y "%LOGDIR%\%%F" "%LOGDIR%\C2_%%F" >nul
    echo   C2_%%F
  ) else (
    echo   %%F not found
  )
)
for %%D in ("%LOGDIR%\smash4_dump_*.bin") do (
  move /Y "%%~fD" "%LOGDIR%\C2_%%~nxD" >nul
  echo   C2_%%~nxD
)
echo.
echo Done. Next: C3_replay.bat.
echo The files are in %LOGDIR%
pause
