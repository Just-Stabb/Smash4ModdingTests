@echo off
rem Rollback phase 2, run 48, session P108: the misprediction test: 2 frames on a wrong guess at each input change, then corrected, Kongo Jungle 64 tape
rem Put this file in the same folder as the new Cemu.exe (the build with patches 0001 to 0053)
rem and double-click it. It starts Cemu with the test settings, waits for you to close Cemu, then renames
rem the logs to P108_... for you. Full steps: rollback-phase2.md, "Run 48".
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
set CEMU_SMASH4_RB=mispredict
rem whenever DK's input changes, the next 2 frames are played on the old input - a wrong guess, as netplay repeats the
rem last input it has - then the game goes back and plays them again with the real input
set CEMU_SMASH4_RB_DELAY=2
rem a new wrong guess can start right after the last one is corrected, as in netplay
set CEMU_SMASH4_RB_GAP=0
set CEMU_SMASH4_RB_EFFECTS=rewind
rem the gameplay checksum compared with P1's on every frame: a guessed frame that changes the match shows as a G mismatch
set CEMU_SMASH4_CHECKSUM_REF=P1_smash4_checksums.log
rem the fight's values on every frame, so a G mismatch can be read field by field
set CEMU_SMASH4_GAMEPLAY_VALUES=1
rem the recommended play settings: no draw tracking, no byte check
set CEMU_SMASH4_DRAWTRACK=0
set CEMU_SMASH4_DRAWREFS=0
set CEMU_SMASH4_RB_CHECK=0
rem 0049: the effect draws of the GPU frames of live frames 240 to 2640 written to smash4_gpuseq_s1.txt, to compare with P107's
set CEMU_SMASH4_GPUCHECK=1
set CEMU_SMASH4_GPUSEQ=240-2640
echo.
echo Session P108: the misprediction test: 2 frames on a wrong guess at each input change, then corrected, Kongo Jungle 64 tape
echo Set up the same match as in C8: Smash, 1 minute timed, items off, Kongo Jungle 64, you as DK vs a level 9 CPU Mario.
echo What to look for: a sound played twice, cut short or a wrong sound, an effect that pops in and vanishes or plays twice, a hit spark or dust where nothing happened, the controller rumbling twice, or DK jerking or snapping into place.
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
    move /Y "%LOGDIR%\%%F" "%LOGDIR%\P108_%%F" >nul
    echo   P108_%%F
  ) else (
    echo   %%F not found
  )
)
for %%D in ("%LOGDIR%\smash4_dump_*.bin" "%LOGDIR%\smash4_rbdiff_*.bin" "%LOGDIR%\smash4_crash_*.dmp" "%LOGDIR%\smash4_gpuseq_*.txt") do (
  move /Y "%%~fD" "%LOGDIR%\P108_%%~nxD" >nul
  echo   P108_%%~nxD
)
echo.
echo Done. Next: P109_mispredict4_gpuseq.bat, the same with 4 frames on the wrong guess.
echo The files are in %LOGDIR%
pause
