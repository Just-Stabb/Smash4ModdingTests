@echo off
rem Stage 0 of docs/multiplayer-design.md (patch 0220's measuring run, M4): what a battle of 4 fighters costs a rollback against a 1v1,
rem on one PC with no network. Cemu's own rollback test (CEMU_SMASH4_RB=sync: every 4th frame the game goes back 2 frames and plays
rem them again, as a netplay misprediction does) runs a local Smash battle of CPUs only; the logs' save, restore, re-run and draw times
rem (the [rb] session totals, 0060 / 0065 / 0186 / 0202's lines) are then compared between the two battles. Put this file in the same
rem folder as the new Cemu.exe (the build with patches 0101 to 0220) and double-click it TWICE: once for the 1v1 (press 2), once for the 4
rem fighters (press 4). Each run's logs are renamed M4_2F_... / M4_4F_... and zipped (M4_2F_logs.zip / M4_4F_logs.zip) for you to send.
rem Run it on a fast PC and on a slow one if you can (the host-class and guest-class PCs of logs0209).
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
echo  Smash 4, stage 0's measuring run ^(M4^): a rollback's cost with 2 and with 4 fighters
echo ================================================================================
echo.
choice /c 24 /n /m "Which battle now: 2 fighters (press 2) or 4 fighters (press 4)? "
if errorlevel 2 (set "PFX=M4_4F") else (set "PFX=M4_2F")
rem no settings file (smash4_rollback.ini) next to Cemu.exe is read: only these lines
set "CEMU_SMASH4_INI=%~dp0M4_no_settings_file.ini"
rem the same seeds every run (the two battles comparable)
set CEMU_SMASH4_SEED=0x12345678
set CEMU_SMASH4_CLOCKSEED=0x9ABCDEF0
set CEMU_SMASH4_PROBE2_OFF=1
set CEMU_SMASH4_HASH_EVERY=0
set CEMU_SMASH4_CHECKSUM=1
rem the memory checksum (F lines) over the RNG only: the G lines decide, and the snapshot has its own checks
set CEMU_SMASH4_REGIONS=rng:0x105759C0:0x40
set CEMU_SMASH4_CHECKSUM_BLOCKS=0
set CEMU_SMASH4_DUMP_GAMEPLAY=1
set CEMU_SMASH4_GAMEPLAY_VALUES=60
rem the rollbacks: from battle frame 240, every 4th frame 2 frames back and played again (logs0209's batches were 1.9 frames deep)
set CEMU_SMASH4_RB=sync
set CEMU_SMASH4_RB_DEPTH=2
set CEMU_SMASH4_RB_EVERY=4
set CEMU_SMASH4_RB_FROM=240
set CEMU_SMASH4_RB_EFFECTS=rewind
set CEMU_SMASH4_RB_ATTRIB_AT=120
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
if "%PFX%"=="M4_2F" echo This run: 2 FIGHTERS. Smash, 2 minutes timed, items off, Battlefield: a level 9 CPU Donkey Kong vs a level 9 CPU Mario.
if "%PFX%"=="M4_4F" echo This run: 4 FIGHTERS. Smash, 2 minutes timed, items off, Battlefield: level 9 CPUs Donkey Kong, Mario, Link and Pikachu.
echo 1. Start Super Smash Bros. for Wii U in the Cemu window that opens now. Press Smash ^(not Online^).
echo 2. Set the rules: Time, 2 minutes, items off. Make every fighter a CPU at level 9 ^(no human player^), the fighters above,
echo    every other panel empty. Pick Battlefield ^(not Random^).
echo 3. Don't touch the controller while the battle runs. Let it play to the results ^(press A there if it waits^), back to
echo    the character select, then close Cemu.
echo 4. Run this file again for the other battle ^(2 or 4 fighters^), on the same PC with nothing else running.
echo The bottom of the Cemu window shows "[rb]" lines while the rollbacks run. Write down if the picture stutters.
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
