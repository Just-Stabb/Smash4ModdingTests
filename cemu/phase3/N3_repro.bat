@echo off
rem Rollback phase 3 stage 2, run 72: run 71's N3 crash (the guest's Vulkan device lost 28 frames after DK's KO) on one Cemu. It plays
rem N3's recording back (both players' confirmed inputs, every frame's checksum) and makes the guest's corrections again: DK's
rem (port 1's) records arrive late as the guest's checksum log says (its KB lines: the same rollbacks at the same frames, back to the
rem same save points, the re-runs on the same mispredicted inputs), or late by a random 1 - 3 frames. Every frame is still checked
rem against the recording once its real inputs ran. Put this file in the SECOND Cemu folder (the guest's, where N3_join.bat ran: its
rem portable folder has N3J_smash4_checksums.log) and double-click it. It asks which variant, starts Cemu, waits for you to close it,
rem then renames the logs to R72A_... (B, C, D). Full steps: rollback-phase3.md, "Run 72".
rem Needs the build with 0130 (patches-applied.txt up to 0130): N3's recording was made on run 71's build (0101 - 0128), and 0129 alone
rem refused it ("the recording's build or setup differs: build: ...").
setlocal
cd /d "%~dp0"
if not exist "Cemu.exe" (
  echo This file has to be in the same folder as Cemu.exe. Move it there and double-click it again.
  pause
  exit /b 1
)
set "LOGDIR=%APPDATA%\Cemu"
if exist "%~dp0portable\" set "LOGDIR=%~dp0portable"
if not exist "%LOGDIR%\N3J_smash4_checksums.log" (
  echo N3J_smash4_checksums.log isn't in this Cemu's log folder ^(%LOGDIR%^). Put this bat in the second Cemu folder ^(the guest's,
  echo where N3_join.bat ran^) and run it there.
  pause
  exit /b 1
)
if not exist "%LOGDIR%\N3H_smash4_net_replay.bin" (
  echo N3H_smash4_net_replay.bin isn't in this Cemu's log folder ^(%LOGDIR%^). Copy it here from the first Cemu's log folder ^(the
  echo host's^), with N3H_smash4_checksums.log, then double-click this file again.
  pause
  exit /b 1
)
echo Which variant?
echo   A: the guest's corrections ^(N3J's KB lines^), the GPU protections off: as run 71 ^(the one to run first^)
echo   B: the guest's corrections, the GPU protections on ^(0129's draw guard and robust pipelines^)
echo   C: DK's records late by 1 - 3 frames ^(random, seed 1^), the protections off
echo   D: both players' records late by 2 - 4 frames, the protections off
set "V="
set /p "V=A, B, C or D (Enter: A)? "
if "%V%"=="" set "V=A"
if /i "%V%"=="a" set "V=A"
if /i "%V%"=="b" set "V=B"
if /i "%V%"=="c" set "V=C"
if /i "%V%"=="d" set "V=D"
if not "%V%"=="A" if not "%V%"=="B" if not "%V%"=="C" if not "%V%"=="D" (
  echo Not A, B, C or D.
  pause
  exit /b 1
)
set "S=R72%V%"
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
if exist "%LOGDIR%\N3H_smash4_checksums.log" set "CEMU_SMASH4_CHECKSUM_REF=N3H_smash4_checksums.log"
rem 0127: N3's recording played back (both players' pads from it; no tape, no other Cemu); 0129: mispredicting, as a game session does
set CEMU_SMASH4_NET=replay
set "CEMU_SMASH4_NET_REPLAY=N3H_smash4_net_replay.bin"
rem 0130: the recording comes from run 71's build (0101 - 0128): its patch list and build time are let through (logged, and named in
rem smash4_net_result.txt); the game's files, GekkoNet, the settings and the match still have to agree, and every frame is still checked
rem against the recording ("the replay differs from its recording at frame N" if this build plays it differently)
set CEMU_SMASH4_NET_REPLAY_BUILD=any
rem 0136: N3's recording carries the frame tag in its pad records (0125 - 0135): played in that mode (else refused: "tag: ...")
set CEMU_SMASH4_NET_TAG=frame
set CEMU_SMASH4_NET_REPLAY_PREDICT=port1
if "%V%"=="A" set "CEMU_SMASH4_NET_REPLAY_SCHEDULE=N3J_smash4_checksums.log"
if "%V%"=="B" set "CEMU_SMASH4_NET_REPLAY_SCHEDULE=N3J_smash4_checksums.log"
if "%V%"=="C" set CEMU_SMASH4_NET_REPLAY_LAG=1,3,1
if "%V%"=="D" set CEMU_SMASH4_NET_REPLAY_PREDICT=both
if "%V%"=="D" set CEMU_SMASH4_NET_REPLAY_LAG=2,4,1
rem 0129: a checkpoint before every draw (VK_NV_device_diagnostic_checkpoints) and VK_EXT_device_fault: when the device is lost the
rem probe log and the checksum log name the frame, the last restore, the last command buffers and draws, the driver's fault
set CEMU_SMASH4_GPU_CHECKPOINTS=draw
set CEMU_SMASH4_GPU_DIAG=1
rem the protections: off (A, C, D: garbage draws logged but made, pipelines as Cemu makes them) or on (B: not made, robust pipelines)
set CEMU_SMASH4_GPU_GUARD=log
set CEMU_SMASH4_GPU_ROBUST=0
if "%V%"=="B" set CEMU_SMASH4_GPU_GUARD=1
if "%V%"=="B" set CEMU_SMASH4_GPU_ROBUST=1
echo.
echo Session %S%: N3's recording played back on this Cemu alone, variant %V%
echo N3's recording is from run 71's build: this build plays it anyway ^(CEMU_SMASH4_NET_REPLAY_BUILD=any^); smash4_net_result.txt
echo names what was let through.
echo Set up the same match as in N3 (Smash, 1 minute timed, items off, Kongo Jungle 64, DK and Mario in the same slots with the
echo same controllers as in the host's window) and start it. Don't touch the controllers.
echo What to look for: whether this Cemu stops with a Vulkan error around 28 frames after DK's KO (about 10 seconds into the match),
echo as the guest did in N3. If it does, note the time and close the error. If not, smash4_net_result.txt (below when Cemu closes)
echo says "ended ... with no desync" or "the replay finished"; "the replay differs from its recording at frame N" names the first
echo frame that came out differently. Let it play through the victory screen and the results back to the main menu, wait about a
echo minute, then close Cemu. This window renames the logs when Cemu closes: leave it open.
echo.
rem files left from an earlier session would be taken for this one's: set them aside
for %%D in ("%LOGDIR%\smash4_dump_*.bin" "%LOGDIR%\smash4_rbdiff_*.bin" "%LOGDIR%\smash4_crash_*.dmp" "%LOGDIR%\smash4_gpuseq_*.txt" "%LOGDIR%\smash4_net_result.txt" "%LOGDIR%\smash4_net_replay.bin") do move /Y "%%~fD" "%LOGDIR%\earlier_%%~nxD" >nul 2>nul
start "" /wait "%~dp0Cemu.exe"
echo Cemu closed. Renaming the logs in %LOGDIR% ...
for %%F in (smash4_probe.log smash4_checksums.log log.txt smash4_net_result.txt smash4_net_replay.bin) do (
  if exist "%LOGDIR%\%%F" (
    move /Y "%LOGDIR%\%%F" "%LOGDIR%\%S%_%%F" >nul
    echo   %S%_%%F
  ) else (
    echo   %%F not found
  )
)
for %%D in ("%LOGDIR%\smash4_dump_*.bin" "%LOGDIR%\smash4_rbdiff_*.bin" "%LOGDIR%\smash4_crash_*.dmp" "%LOGDIR%\smash4_gpuseq_*.txt") do (
  move /Y "%%~fD" "%LOGDIR%\%S%_%%~nxD" >nul
  echo   %S%_%%~nxD
)
echo.
if exist "%LOGDIR%\%S%_smash4_net_result.txt" (
  echo How the replay went ^(%S%_smash4_net_result.txt^):
  type "%LOGDIR%\%S%_smash4_net_result.txt"
  echo.
)
echo If Cemu stopped with a Vulkan error, also note the time and look in Windows' Event Viewer ^(Windows Logs, System^) for an
echo nvlddmkm entry at that time ^(its Event ID: 153, 13, 4101 ...^).
echo Done. Zip every %S%_ file and send them ^(with the Event Viewer entry if there is one^).
echo The files are in %LOGDIR%
pause
