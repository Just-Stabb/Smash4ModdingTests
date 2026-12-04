@echo off
rem Rollback phase 2, run 58, session P153: the effects check: P150 with the draws of the windows P149 wrote written too, and the released models watched, Kongo Jungle 64 tape
rem Put this file in the same folder as the new Cemu.exe (the build with patches 0001 to 0064)
rem and double-click it. It starts Cemu with the test settings, waits for you to close Cemu, then renames
rem the logs to P153_... for you. Full steps: rollback-phase2.md, "Run 58".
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
rem 0063's frame-rate cuts: re-run saves no later rollback lands on merged (the default), the heaps walked only before each restore
set CEMU_SMASH4_RB_RERUN_SAVES=reach
set CEMU_SMASH4_RB_HEAP_CHECK=restore
rem 0063: every draw of the live frames 2290 - 2310 and 3560 - 3600 (0:04, DK's back air in P145) written with its bytes
set CEMU_SMASH4_FXDRAWS=2290-2310,3560-3600
rem 0062's watch of the models a rollback takes back (with 0063: the models' own uniform blocks and textures seen too),
rem without 0061's FJ check
set CEMU_SMASH4_FXJUMP=watch
if /i "%~1"=="auto" (set "S4MT=replay" & goto auto)
if /i "%~1"=="record" (set "S4MT=record" & goto auto)
echo.
echo Session P153: the effects check: P150 with the draws of the windows P149 wrote written too, and the released models watched, Kongo Jungle 64 tape
echo Set up the same match as in C8: Smash, 1 minute timed, items off, Kongo Jungle 64, you as DK vs a level 9 CPU Mario.
echo What to look for, if you watch: whether the game keeps its full speed; an effect black or in the wrong place for a frame, with the timer. The logs count both by themselves.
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
    move /Y "%LOGDIR%\%%F" "%LOGDIR%\P153_%%F" >nul
    echo   P153_%%F
  ) else (
    echo   %%F not found
  )
)
for %%D in ("%LOGDIR%\smash4_dump_*.bin" "%LOGDIR%\smash4_rbdiff_*.bin" "%LOGDIR%\smash4_crash_*.dmp" "%LOGDIR%\smash4_gpuseq_*.txt" "%LOGDIR%\smash4_fxdraws_*.txt") do (
  move /Y "%%~fD" "%LOGDIR%\P153_%%~nxD" >nul
  echo   P153_%%~nxD
)
echo.
echo Done. Next: P154_sync_every4_depth4_dust_check.bat.
echo The files are in %LOGDIR%
pause
goto :eof
:auto
rem unattended: RUN58.bat calls this file with "auto" (the menus replayed from menutape_C8.bin) or, the first time, "record"
rem (you set up the match and the menus are recorded); the probe writes smash4_done.txt when the run is over and
rem smash4_auto.ps1 then closes Cemu
set CEMU_SMASH4_MENUTAPE=%S4MT%
set CEMU_SMASH4_MENUTAPE_FILE=menutape_C8.bin
set CEMU_SMASH4_AUTO_EXIT=30
if not defined S4GAME (
  echo Run RUN58.bat, not this file, for the automatic run.
  exit /b 2
)
echo.
echo Session P153, %S4MT%: the effects check: P150 with the draws of the windows P149 wrote written too, and the released models watched, Kongo Jungle 64 tape
for %%D in ("%LOGDIR%\smash4_dump_*.bin" "%LOGDIR%\smash4_rbdiff_*.bin" "%LOGDIR%\smash4_crash_*.dmp" "%LOGDIR%\smash4_gpuseq_*.txt" "%LOGDIR%\smash4_fxdraws_*.txt") do move /Y "%%~fD" "%LOGDIR%\earlier_%%~nxD" >nul
if exist "%LOGDIR%\smash4_done.txt" del "%LOGDIR%\smash4_done.txt"
start "" "%~dp0Cemu.exe" -g "%S4GAME%"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0smash4_auto.ps1" -Mode Wait -LogDir "%LOGDIR%" -Minutes 12
set "S4RC=%errorlevel%"
for %%F in (smash4_probe.log smash4_checksums.log log.txt smash4_done.txt) do (
  if exist "%LOGDIR%\%%F" move /Y "%LOGDIR%\%%F" "%LOGDIR%\P153_%%F" >nul
)
for %%D in ("%LOGDIR%\smash4_dump_*.bin" "%LOGDIR%\smash4_rbdiff_*.bin" "%LOGDIR%\smash4_crash_*.dmp" "%LOGDIR%\smash4_gpuseq_*.txt" "%LOGDIR%\smash4_fxdraws_*.txt") do move /Y "%%~fD" "%LOGDIR%\P153_%%~nxD" >nul
exit /b %S4RC%
