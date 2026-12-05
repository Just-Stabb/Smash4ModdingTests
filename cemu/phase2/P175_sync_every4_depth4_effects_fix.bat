@echo off
rem Rollback phase 2, run 62, session P175: the effect fix: every 4th frame go back 4 frames, 0068's ring shift one kick ahead, the windows' draws written, Kongo Jungle 64 tape
rem Put this file in the same folder as the new Cemu.exe (the build with patches 0001 to 0068)
rem and double-click it. It starts Cemu with the test settings, waits for you to close Cemu, then renames
rem the logs to P175_... for you. Full steps: rollback-phase2.md, "Run 62".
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
rem 0057 - 0060's defaults, written out
set CEMU_SMASH4_RB_DL_CALL=1
set CEMU_SMASH4_RB_DL_REDIRECT=auto
set CEMU_SMASH4_RB_DL_KEEP=count
set CEMU_SMASH4_RB_EFT_RINGCOPY=auto
set CEMU_SMASH4_RB_SND_WINDOW=1
set CEMU_SMASH4_RB_SKIP_STREAM=wait
set CEMU_SMASH4_RB_RD_DEFER=4
rem the recommended play settings: no draw tracking, no byte check, the logs' detector off
set CEMU_SMASH4_DRAWTRACK=0
set CEMU_SMASH4_DRAWREFS=0
set CEMU_SMASH4_RB_CHECK=0
set CEMU_SMASH4_FXJUMP=0
rem 0067's defaults, written out: re-run saves merged, the heaps walked before each restore, the first attribution (frame 230)
rem over the snapshot's regions only, no repeats every 600 frames
set CEMU_SMASH4_RB_RERUN_SAVES=reach
set CEMU_SMASH4_RB_HEAP_CHECK=restore
set CEMU_SMASH4_RB_ATTRIB_FIRST=regions
set CEMU_SMASH4_RB_ATTRIB_EVERY=0
rem 0063: every draw of the live frames 2290 - 2310 and 3560 - 3600 (0:04, DK's back air in P145) written with its bytes
set CEMU_SMASH4_FXDRAWS=2290-2310,3560-3600
rem 0068's effect fix: the batch's other-thread binds into the view ring go to the block other threads bind live one kick after
rem the restore's (the frame drawn during the batch is drawn before the next kick); the first moved bind of 12 batches is logged
set CEMU_SMASH4_RB_EFT_RINGSHIFT=view
set CEMU_SMASH4_RB_EFT_RINGSHIFT_LEAD=1
rem 0062's watch of the models a rollback takes back, without 0061's FJ check
set CEMU_SMASH4_FXJUMP=watch
echo.
echo Session P175: the effect fix: every 4th frame go back 4 frames, 0068's ring shift one kick ahead, the windows' draws written, Kongo Jungle 64 tape
echo Set up the same match as in C8: Smash, 1 minute timed, items off, Kongo Jungle 64, you as DK vs a level 9 CPU Mario.
echo What to look for, if you watch: DK's back-air trail at about 0:04 and every effect's first frame - in the right place now? Any effect in the wrong place or black for a frame, with the timer.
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
    move /Y "%LOGDIR%\%%F" "%LOGDIR%\P175_%%F" >nul
    echo   P175_%%F
  ) else (
    echo   %%F not found
  )
)
for %%D in ("%LOGDIR%\smash4_dump_*.bin" "%LOGDIR%\smash4_rbdiff_*.bin" "%LOGDIR%\smash4_crash_*.dmp" "%LOGDIR%\smash4_gpuseq_*.txt" "%LOGDIR%\smash4_fxdraws_*.txt") do (
  move /Y "%%~fD" "%LOGDIR%\P175_%%~nxD" >nul
  echo   P175_%%~nxD
)
echo.
echo Done. Next: P176_reference.bat.
echo The files are in %LOGDIR%
pause
