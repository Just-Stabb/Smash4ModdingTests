@echo off
rem Rollback phase 3 stage 2, run 70: plays a netplay session's recording back on this Cemu alone (GekkoNet's replay session: the
rem confirmed inputs of both players and every frame's checksum; it stops at the first checksum that differs). Put this file in the
rem first Cemu folder (the host's: the recordings are N1H_smash4_net_replay.bin ...) and double-click it. It asks which session,
rem starts Cemu, waits for you to close it, then renames the logs to N1R_... (the session's name and R). Full steps: rollback-phase3.md, "Run 70".
setlocal
cd /d "%~dp0"
if not exist "Cemu.exe" (
  echo This file has to be in the same folder as Cemu.exe. Move it there and double-click it again.
  pause
  exit /b 1
)
set "LOGDIR=%APPDATA%\Cemu"
if exist "%~dp0portable\" set "LOGDIR=%~dp0portable"
set "S="
set /p "S=Which session's recording to play back (N1, N2, N3, N4, N4T, N4F or N4K; Enter: N1)? "
if "%S%"=="" set "S=N1"
if not exist "%LOGDIR%\%S%H_smash4_net_replay.bin" (
  echo %S%H_smash4_net_replay.bin isn't in Cemu's log folder ^(%LOGDIR%^). Run %S%_host.bat first ^(it writes it when its match ends^).
  pause
  exit /b 1
)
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
set CEMU_SMASH4_RB_ATTRIB_AT=120
set CEMU_SMASH4_RB_EFFECTS=rewind
rem the gameplay checksum compared with the host's on every frame (the same match from the same inputs)
if exist "%LOGDIR%\%S%H_smash4_checksums.log" set "CEMU_SMASH4_CHECKSUM_REF=%S%H_smash4_checksums.log"
rem 0127: the recording played back (GekkoReplaySession): both players' pads from it; no tape, no other Cemu
set CEMU_SMASH4_NET=replay
set "CEMU_SMASH4_NET_REPLAY=%S%H_smash4_net_replay.bin"
rem 0136: a recording is played in the mode it was made in (a recording of the other mode is refused: "tag: here ..., there ..."):
rem N4T_host.bat's with the frame tag, the others (0136 and later) without
set CEMU_SMASH4_NET_TAG=input
if /i "%S%"=="N4T" set CEMU_SMASH4_NET_TAG=frame
echo.
echo Session %S%R: %S%'s recording played back on this Cemu alone
echo Set up the same match as in %S% (Smash, 1 minute timed, items off, Kongo Jungle 64, DK and Mario in the same slots with the
echo same controllers as in the host's window; Mario the level 9 CPU for N1 and N2) and start it. Don't touch the controllers.
echo What to look for: the match plays as it did in %S% and smash4_net_result.txt (below when Cemu closes) says "ended ... with no
echo desync" or "the replay finished"; "the replay differs from its recording at frame N" names the first frame that came out
echo differently (that frame's values and a dump are written).
echo Let it play through the victory screen and the results back to the main menu, wait about a minute, then close Cemu.
echo This window renames the logs when Cemu closes: leave it open.
echo.
rem files left from an earlier session would be taken for this one's: set them aside
for %%D in ("%LOGDIR%\smash4_dump_*.bin" "%LOGDIR%\smash4_rbdiff_*.bin" "%LOGDIR%\smash4_crash_*.dmp" "%LOGDIR%\smash4_gpuseq_*.txt" "%LOGDIR%\smash4_net_result.txt" "%LOGDIR%\smash4_net_replay.bin") do move /Y "%%~fD" "%LOGDIR%\earlier_%%~nxD" >nul 2>nul
start "" /wait "%~dp0Cemu.exe"
echo Cemu closed. Renaming the logs in %LOGDIR% ...
for %%F in (smash4_probe.log smash4_checksums.log log.txt smash4_net_result.txt smash4_net_replay.bin) do (
  if exist "%LOGDIR%\%%F" (
    move /Y "%LOGDIR%\%%F" "%LOGDIR%\%S%R_%%F" >nul
    echo   %S%R_%%F
  ) else (
    echo   %%F not found
  )
)
for %%D in ("%LOGDIR%\smash4_dump_*.bin" "%LOGDIR%\smash4_rbdiff_*.bin" "%LOGDIR%\smash4_crash_*.dmp" "%LOGDIR%\smash4_gpuseq_*.txt") do (
  move /Y "%%~fD" "%LOGDIR%\%S%R_%%~nxD" >nul
  echo   %S%R_%%~nxD
)
echo.
if exist "%LOGDIR%\%S%R_smash4_net_result.txt" (
  echo How the netplay session went ^(%S%R_smash4_net_result.txt^):
  type "%LOGDIR%\%S%R_smash4_net_result.txt"
  echo.
)
echo Done. Zip every N1H_, N1J_, N2H_, N2J_, N3H_, N3J_, N4H_, N4J_ and %S%R_ file ^(both Cemu folders^) and send them.
echo The files are in %LOGDIR%
pause
