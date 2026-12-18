@echo off
rem Patch 0229's present path with rollbacks: which Vulkan present mode keeps the low delay without the stutter next to a restore.
rem Every run is R229's run 3 (the loop-top order on, Cemu's own rollback test: every 4th frame 2 frames back and played again,
rem each batch byte-checked) with one change, the present mode (CEMU_SMASH4_VSYNC, 0143): 1 = mailbox (the newest frame at each
rem refresh, no tearing, no queue), 2 = fifo with Cemu's queue limit of 1, 3 = Cemu's own VSync setting (as R229's run 3). 0063's
rem late presents, 0186's present times and the [lt] "0229:" step -> swap line compare them. Put this file in the same folder as
rem the new Cemu.exe (the build with patches 0101 to 0230) and double-click it once for each run. Each run's logs are renamed
rem R230_MAILBOX_... / R230_FIFO1_... / R230_CEMU_... and zipped for you to send.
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
echo  Smash 4, the present mode with rollbacks: mailbox, fifo with a queue of 1, Cemu's own
echo ================================================================================
echo.
choice /c 123 /n /m "Which run: mailbox (press 1), fifo with a queue of 1 (press 2), Cemu's own setting (press 3)? "
if errorlevel 3 (set "PFX=R230_CEMU") else if errorlevel 2 (set "PFX=R230_FIFO1") else (set "PFX=R230_MAILBOX")
rem no settings file (smash4_rollback.ini) next to Cemu.exe is read: only these lines
set "CEMU_SMASH4_INI=%~dp0R230_no_settings_file.ini"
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
set CEMU_SMASH4_RB=sync
set CEMU_SMASH4_RB_CHECK=1
set CEMU_SMASH4_VSYNC=
if "%PFX%"=="R230_MAILBOX" set CEMU_SMASH4_VSYNC=mailbox
if "%PFX%"=="R230_FIFO1" set CEMU_SMASH4_VSYNC=fifo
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
if "%PFX%"=="R230_MAILBOX" echo This run: the rollback test with the present mode MAILBOX.
if "%PFX%"=="R230_FIFO1" echo This run: the rollback test with the present mode FIFO, at most 1 frame queued.
if "%PFX%"=="R230_CEMU" echo This run: the rollback test with Cemu's own VSync setting ^(as R229's run 3^).
echo Keep the display at the same refresh rate for all three runs ^(120 Hz, as the last R229 run^), Cemu windowed.
echo 1. Start Super Smash Bros. for Wii U in the Cemu window that opens now. Press Smash ^(not Online^).
echo 2. Set the rules: Time, 2 minutes, items off, Battlefield. Play Mario yourself against a level 9 CPU Donkey Kong.
echo 3. Play the whole battle to the results, back to the character select, then close Cemu. Write down if the controls feel
echo    snappier or slower than the other runs, and how much the picture stutters ^(or tears^).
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
