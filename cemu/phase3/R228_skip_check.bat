@echo off
rem Patch 0228's check (a test, not for play): do the re-run passes' new draw-side skips change the game's state? Cemu's own rollback
rem test (CEMU_SMASH4_RB=sync: every 4th frame the game goes back 3 frames and plays them again) runs a local battle of CPUs with the byte
rem check on (CEMU_SMASH4_RB_CHECK=1: after each batch the state is compared, byte for byte, with the first run's, which ran without
rem skips). CEMU_SMASH4_RB_SKIP_CHECK=1 makes the batches take turns: no skip, every skip (CEMU_SMASH4_RB_SKIP_RENDER=all: the test tier
rem too) and each function alone; the [rb] "0228:" line every 600 frames counts the batches and the differing ones by turn. Put this file
rem in the same folder as the new Cemu.exe (the build with patches 0101 to 0229) and double-click it. The logs are renamed R228_... and
rem zipped (R228_logs.zip) for you to send. The loop-top order (0229) is off here, so this run checks 0228 alone.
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
echo  Smash 4, patch 0228's check: the re-run passes' draw-side skips against the byte check
echo ================================================================================
echo.
set "PFX=R228"
rem no settings file (smash4_rollback.ini) next to Cemu.exe is read: only these lines
set "CEMU_SMASH4_INI=%~dp0R228_no_settings_file.ini"
set CEMU_SMASH4_SEED=0x12345678
set CEMU_SMASH4_CLOCKSEED=0x9ABCDEF0
set CEMU_SMASH4_PROBE2_OFF=1
set CEMU_SMASH4_HASH_EVERY=0
set CEMU_SMASH4_CHECKSUM=1
set CEMU_SMASH4_REGIONS=rng:0x105759C0:0x40
set CEMU_SMASH4_CHECKSUM_BLOCKS=0
set CEMU_SMASH4_DUMP_GAMEPLAY=1
set CEMU_SMASH4_GAMEPLAY_VALUES=60
rem the rollbacks: from battle frame 240, every 4th frame 3 frames back and played again, each batch byte-checked
set CEMU_SMASH4_RB=sync
set CEMU_SMASH4_RB_DEPTH=3
set CEMU_SMASH4_RB_EVERY=4
set CEMU_SMASH4_RB_FROM=240
set CEMU_SMASH4_RB_EFFECTS=rewind
set CEMU_SMASH4_RB_ATTRIB_AT=120
set CEMU_SMASH4_RB_CHECK=1
rem 0228: every skip (the test tier too), the batches taking turns; 0229 off (0228 alone)
set CEMU_SMASH4_RB_SKIP_RENDER=all
set CEMU_SMASH4_RB_SKIP_CHECK=1
set CEMU_SMASH4_LOOPTOP=0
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
echo This run: Smash, 2 minutes timed, items off, Battlefield: a level 9 CPU Donkey Kong vs a level 9 CPU Mario.
echo 1. Start Super Smash Bros. for Wii U in the Cemu window that opens now. Press Smash ^(not Online^).
echo 2. Set the rules: Time, 2 minutes, items off. Make both fighters CPUs at level 9 ^(no human player^), every other panel
echo    empty. Pick Battlefield ^(not Random^).
echo 3. Don't touch the controller while the battle runs. Let it play to the results ^(press A there if it waits^), back to
echo    the character select, then close Cemu.
echo The byte check makes each rollback slower: the picture may stutter. That is expected in this test.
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
