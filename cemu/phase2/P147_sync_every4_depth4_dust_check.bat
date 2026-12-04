@echo off
rem Rollback phase 2, run 57, session P147: the black dust check: P145 with the meshes released right away (as P144), until the timer reads 0:20, Kongo Jungle 64 tape
rem Put this file in the same folder as the new Cemu.exe (the build with patches 0001 to 0062)
rem and double-click it. It starts Cemu with the test settings, waits for you to close Cemu, then renames
rem the logs to P147_... for you. Full steps: rollback-phase2.md, "Run 57".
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
rem 0057 - 0060's defaults, written out: during a rollback the graphics side draws copies of the frames' drawing commands
rem taken before it, and copies of the effects' buffers from 3 frames back and in every correction; the re-runs build their own
rem in place from 4 frames back (in the scratch buffer below that); the lists compared at the end of each rollback, not written
rem back; a rollback waits for the music's file reads; a re-run's sound that the guessed run made in another of the rollback's
rem frames isn't played again; the models a rollback takes back keep their meshes 4 frames longer, until the frames already on
rem their way to the screen are drawn
set CEMU_SMASH4_RB_DL_CALL=1
set CEMU_SMASH4_RB_DL_REDIRECT=auto
set CEMU_SMASH4_RB_DL_KEEP=count
set CEMU_SMASH4_RB_EFT_RINGCOPY=auto
set CEMU_SMASH4_RB_SND_WINDOW=1
set CEMU_SMASH4_RB_SKIP_STREAM=wait
set CEMU_SMASH4_RB_RD_DEFER=4
rem 0061 / 0062: the logs look for effects drawn from the wrong bytes by themselves (the effect heap; the game's writes after a
rem draw call no longer counted), and watch the models a rollback takes back for the graphics side's reads after their release
set CEMU_SMASH4_FXJUMP=1
rem the recommended play settings: no draw tracking, no byte check
set CEMU_SMASH4_DRAWTRACK=0
set CEMU_SMASH4_DRAWREFS=0
set CEMU_SMASH4_RB_CHECK=0
rem the check: 0060's wait is off, so a torn-down model's mesh is released before the frames on their way to the screen are drawn
rem (the black dust in P144); 0062's FR lines show what the graphics side reads from it after the release
set CEMU_SMASH4_RB_RD_DEFER=0
echo.
echo Session P147: the black dust check: P145 with the meshes released right away (as P144), until the timer reads 0:20, Kongo Jungle 64 tape
echo Set up the same match as in C8: Smash, 1 minute timed, items off, Kongo Jungle 64, you as DK vs a level 9 CPU Mario.
echo What to look for: this is a check of the logs, not a fix: as in P144 the models a rollback takes back lose their meshes right away, so the black dust is expected. Each time you see it, note the match timer.
echo HOW LONG - this differs from the next two lines: do not wait for the menu. Once the match timer reads 0:20 or less (about 40 seconds into the match), close Cemu yourself - the session does not stop on its own.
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
    move /Y "%LOGDIR%\%%F" "%LOGDIR%\P147_%%F" >nul
    echo   P147_%%F
  ) else (
    echo   %%F not found
  )
)
for %%D in ("%LOGDIR%\smash4_dump_*.bin" "%LOGDIR%\smash4_rbdiff_*.bin" "%LOGDIR%\smash4_crash_*.dmp" "%LOGDIR%\smash4_gpuseq_*.txt") do (
  move /Y "%%~fD" "%LOGDIR%\P147_%%~nxD" >nul
  echo   P147_%%~nxD
)
echo.
echo Done. Next: P148_sync_every4_depth4_speed_check.bat, P145 with the logs' detector off, for the speed.
echo The files are in %LOGDIR%
pause
