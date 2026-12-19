@echo off
rem Patch 0233's pacing check: the emulated vsync from 0233's steady clock on any refresh rate. Before 0233 a 160 Hz display's
rem vblanks paced the game ("match emulated display": frames 12.5 / 18.75 ms apart, never 16.7); 0233 measures the display at the
rem game's start and paces the game from a drift-free 60 Hz timer (or locks to every Nth vblank on a 60 / 120 / 240 Hz display), with
rem mailbox (else fifo with one frame in flight) as the present mode. Every 600 emulated vsyncs smash4_probe.log gets a "[pace]" line
rem (the source, the emulated vsyncs' and presents' intervals, the display's vblanks), also in normal play. Pick a run:
rem 1 = 0233's pacing (CEMU_SMASH4_PACE=auto), a normal match, no rollbacks; 2 = the same pacing with Cemu's own rollback test (R229's
rem run 3: every 4th frame 2 frames back and played again, each batch byte-checked); 3 = Cemu's own pacing as before 0233
rem (CEMU_SMASH4_PACE=display) with the same rollbacks. Put this file in the same folder as the new Cemu.exe (the build with patches
rem 0101 to 0233) and double-click it once for each run. Each run's logs are renamed R233_AUTO_... / R233_AUTO_RB_... /
rem R233_DISPLAY_RB_... and zipped for you to send.
setlocal
cd /d "%~dp0"
if not exist "Cemu.exe" (
  echo This file has to be in the same folder as Cemu.exe. Move it there and double-click it again.
  pause
  exit /b 1
)
set "LOGDIR=%APPDATA%\Cemu"
if exist "%~dp0settings.xml" set "LOGDIR=%~dp0"
if exist "%~dp0settings.xml" set "LOGDIR=%LOGDIR:~0,-1%"
if exist "%~dp0portable\" set "LOGDIR=%~dp0portable"
if not exist "%LOGDIR%\" mkdir "%LOGDIR%"
echo.
echo ================================================================================
echo  Smash 4, patch 0233's pacing check: the game's frames at an even 60 a second on any refresh rate
echo ================================================================================
echo.
choice /c 123 /n /m "Which run: the new pacing (press 1), the new pacing with rollbacks (press 2), the old pacing with rollbacks (press 3)? "
if errorlevel 3 (set "PFX=R233_DISPLAY_RB") else if errorlevel 2 (set "PFX=R233_AUTO_RB") else (set "PFX=R233_AUTO")
rem no settings file (smash4_rollback.ini) next to Cemu.exe is read: only these lines
set "CEMU_SMASH4_INI=%~dp0R233_no_settings_file.ini"
set CEMU_SMASH4_SEED=0x12345678
set CEMU_SMASH4_CLOCKSEED=0x9ABCDEF0
set CEMU_SMASH4_PROBE2_OFF=1
set CEMU_SMASH4_HASH_EVERY=0
set CEMU_SMASH4_CHECKSUM=1
set CEMU_SMASH4_REGIONS=rng:0x105759C0:0x40
set CEMU_SMASH4_CHECKSUM_BLOCKS=0
set CEMU_SMASH4_DUMP_GAMEPLAY=1
set CEMU_SMASH4_GAMEPLAY_VALUES=60
set CEMU_SMASH4_LOOPTOP=1
set CEMU_SMASH4_RB=
set CEMU_SMASH4_RB_CHECK=
if not "%PFX%"=="R233_AUTO" set CEMU_SMASH4_RB=sync
if not "%PFX%"=="R233_AUTO" set CEMU_SMASH4_RB_CHECK=1
rem 0233: the pace (auto: 0233's clock, the display measured; display: Cemu's own as before 0233), its rate and lead at their defaults,
rem the present mode 0233's (CEMU_SMASH4_VSYNC unset)
set CEMU_SMASH4_PACE=auto
if "%PFX%"=="R233_DISPLAY_RB" set CEMU_SMASH4_PACE=display
set CEMU_SMASH4_PACE_HZ=
set CEMU_SMASH4_PACE_LEAD_MS=
set CEMU_SMASH4_VSYNC=
set CEMU_SMASH4_NET_CLOCK=
rem 0231: the slow-pass diagnostic (its defaults), the set-up's threads (half the PC's, 4 at most), the mirror kept and made before
rem the battle, 0142's eviction by a sort, the netplay linger on the passes (not used here: no netplay)
set CEMU_SMASH4_SLOW_PASS_MS=25
set CEMU_SMASH4_SLOW_PASS_MAX=200
set CEMU_SMASH4_RB_SETUP_THREADS=
set CEMU_SMASH4_RB_MIRROR_KEEP=on
set CEMU_SMASH4_RB_MIRROR_EARLY=on
set CEMU_SMASH4_RB_QUARANTINE_EVICT=sort
set CEMU_SMASH4_NET_LINGER=frames
set CEMU_SMASH4_RB_DEPTH=2
set CEMU_SMASH4_RB_EVERY=4
set CEMU_SMASH4_RB_FROM=240
set CEMU_SMASH4_RB_EFFECTS=rewind
set CEMU_SMASH4_RB_ATTRIB_AT=120
set CEMU_SMASH4_RB_SKIP_RENDER=
set CEMU_SMASH4_RB_SKIP_CHECK=
rem no tape, no reference checksums, no netplay
set CEMU_SMASH4_TAPE=
set CEMU_SMASH4_TAPE_FILE=
set CEMU_SMASH4_CHECKSUM_REF=
set CEMU_SMASH4_NET=
set CEMU_SMASH4_NET_TRANSPORT=
set CEMU_SMASH4_NET_SIM=
set CEMU_SMASH4_NET_REPLAY=
set CEMU_SMASH4_NET_PLAYERS=
set CEMU_SMASH4_NET_FRIENDS_PROBE=
set CEMU_SMASH4_ROOM_MATCH=
rem run 84 - 90's guards and fixes at run 90's settings (0140 - 0146): the per-bone buffers, the teardowns, the freed memory held
rem while rollbacks can reach it, the faces, NU's command buffer path, the effect manager's end marker, the GPU's display list calls
rem checked (0147: a call into a pending list cut at that list's end), a stopped GPU ending the session after 10 s
set CEMU_SMASH4_RB_BONEBUF_GUARD=on
set CEMU_SMASH4_RB_BONEBUF_SCAN=on
set CEMU_SMASH4_RB_BONE_REDO=count
set CEMU_SMASH4_RB_FACE_WAIT=count
set CEMU_SMASH4_RB_TEARDOWN_GUARD=on
set CEMU_SMASH4_RB_QUARANTINE=on
set CEMU_SMASH4_RB_QUARANTINE_MB=16
set CEMU_SMASH4_RB_FACE_GPU=on
set CEMU_SMASH4_RB_CM_KEEP=0
set CEMU_SMASH4_RB_LAST_RENDER=0
set CEMU_SMASH4_RB_CM_GUARD=1
set CEMU_SMASH4_RB_CM_RETIRE_FIX=on
set CEMU_SMASH4_RB_MARKER=on
set CEMU_SMASH4_GPU_IB_GUARD=on
set CEMU_SMASH4_RB_GPU_STALL_MS=10000
echo.
if "%PFX%"=="R233_AUTO" echo This run: the new pacing ^(0233's clock^), a normal match, no rollbacks.
if "%PFX%"=="R233_AUTO_RB" echo This run: the new pacing with the rollback test ^(the picture may stutter a little: expected^).
if "%PFX%"=="R233_DISPLAY_RB" echo This run: the old pacing ^(Cemu's own, as before 0233^) with the rollback test.
echo Set the display back to its normal 160 Hz and keep it there for all three runs, Cemu windowed, Cemu's VSync setting as you
echo normally have it ^(not off^). Don't move the Cemu window to another monitor during a run.
echo 1. Start Super Smash Bros. for Wii U in the Cemu window that opens now. Press Smash ^(not Online^).
echo 2. Set the rules: Time, 2 minutes, items off, Battlefield. Play Mario yourself against a level 9 CPU Donkey Kong.
echo 3. Play the whole battle to the results, back to the character select, then close Cemu. Write down how smooth the picture
echo    was ^(any stutter or judder, how often^), if the controls felt snappier or slower than the other runs, and anything odd.
echo 4. Run this file again for the other runs ^(1, 2 and 3^), on the same PC with nothing else running.
echo This window renames and zips the logs when Cemu closes: leave it open.
echo.
rem files left from an earlier session would be taken for this one's: set them aside
for %%D in ("%LOGDIR%\smash4_dump_*.bin" "%LOGDIR%\smash4_rbdiff_*.bin" "%LOGDIR%\smash4_crash_*.dmp" "%LOGDIR%\smash4_gpuseq_*.txt" "%LOGDIR%\%PFX%_*") do move /Y "%%~fD" "%LOGDIR%\earlier_%%~nxD" >nul 2>nul
start "" /wait "%~dp0Cemu.exe"
echo Cemu closed. Renaming the logs in %LOGDIR% ^(%PFX%_^) ...
for %%F in (smash4_probe.log smash4_checksums.log log.txt) do (
  if exist "%LOGDIR%\%%F" (
    move /Y "%LOGDIR%\%%F" "%LOGDIR%\%PFX%_%%F" >nul
    echo   %PFX%_%%F
  ) else (
    echo   %%F not found
  )
)
for %%D in ("%LOGDIR%\smash4_dump_*.bin" "%LOGDIR%\smash4_rbdiff_*.bin" "%LOGDIR%\smash4_crash_*.dmp" "%LOGDIR%\smash4_gpuseq_*.txt") do (
  move /Y "%%~fD" "%LOGDIR%\%PFX%_%%~nxD" >nul
  echo   %PFX%_%%~nxD
)
del "%LOGDIR%\%PFX%_logs.zip" >nul 2>nul
del "%LOGDIR%\%PFX%_logs.partial.zip" >nul 2>nul
powershell -NoProfile -Command "try { Get-ChildItem -LiteralPath '%LOGDIR%' -Filter '%PFX%_*' | Where-Object { $_.Extension -ne '.dmp' -and $_.Extension -ne '.zip' } | Compress-Archive -DestinationPath '%LOGDIR%\%PFX%_logs.partial.zip' -Force -ErrorAction Stop; Move-Item -LiteralPath '%LOGDIR%\%PFX%_logs.partial.zip' -Destination '%LOGDIR%\%PFX%_logs.zip' -Force -ErrorAction Stop } catch { exit 1 }" >nul 2>nul
if exist "%LOGDIR%\%PFX%_logs.zip" (
  echo Send this file: %LOGDIR%\%PFX%_logs.zip
  explorer /select,"%LOGDIR%\%PFX%_logs.zip"
) else (
  echo Couldn't zip the logs. Send the %PFX%_ files in %LOGDIR% ^(not the .dmp ones unless asked^).
)
echo Done.
pause
