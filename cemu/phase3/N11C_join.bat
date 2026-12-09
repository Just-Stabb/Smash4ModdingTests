@echo off
rem Rollback phase 3 stage 2 (two Cemus on one PC), run 87, session N11C (less delay at the display: N11A with the present mode immediate on both sides, CEMU_SMASH4_VSYNC=immediate: a frame goes to the screen without waiting for the display's refresh; 0143's late input on, the input delay fixed at 4; N10B's draw path, as run 86 decided; run 80's N4 over a worse simulated link: a ping of about 200 ms with jitter (another continent, a busy Wi-Fi)), the guest's side (port 2): N3 with you playing Mario by hand in the guest window; the host replays C8 as DK; simulated link 100 ms (+- 25, 2 percent)
rem Put this file in the second Cemu folder (a portable copy of the new Cemu.exe, the build with patches 0101 to 0144; its own
rem folder named portable next to Cemu.exe) and double-click it after N11C_host.bat. It starts that Cemu with the test settings, waits
rem for you to close it, then renames its logs to N11CJ_... for you. Full steps: rollback-phase3.md, "Run 87" (set-up: "Run 70").
setlocal
cd /d "%~dp0"
if not exist "Cemu.exe" (
  echo This file has to be in the same folder as Cemu.exe. Move it there and double-click it again.
  pause
  exit /b 1
)
set "LOGDIR=%APPDATA%\Cemu"
if exist "%~dp0portable\" set "LOGDIR=%~dp0portable"
if not exist "%~dp0portable\" (
  echo This Cemu has no folder named portable next to Cemu.exe: it would share its settings and logs with the first one.
  echo Set up the second Cemu once, before N1: a second folder next to the first Cemu's, e.g. Cemu_guest, with the same build
  echo unzipped into it ^(Cemu.exe, resources, gameProfiles, the bats^) and an empty folder named portable inside it. Copy into that
  echo portable folder, from the first Cemu's settings folder ^(its portable folder, or %APPDATA%\Cemu^): settings.xml, keys.txt if it's
  echo there, and the folders controllerProfiles and graphicPacks ^(not the logs, tapes or caches^). Start the second Cemu once by
  echo double-clicking its Cemu.exe: if Smash 4 isn't in its game list with its update, set Options, General settings, MLC path to the
  echo first Cemu's mlc01 folder ^(where the update and DLC are installed^) and its game paths as the first one's; then close it. Then
  echo put this bat in that folder and run it there. Full steps: rollback-phase3.md, "Run 87" ^(set-up: "Run 70"^).
  pause
  exit /b 1
)
if exist "%LOGDIR%\smash4_net_host.lock" (
  echo This is the host's folder ^(N11C_host.bat is running here^). Put N11C_join.bat in the second Cemu folder and run it there.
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
rem 0125 - 0127: two Cemus on this PC play one match over UDP (GekkoNet's game session): the host is port 1, the guest port 2;
rem each side sends its own player's pad (32 bytes a frame) and both games read the same pads. Input delay 2 frames, prediction
rem window 6. Before the battle's first frame both sides agree (the build, the game's code and gameplay files, the seeds, the match:
rem stage, fighters, rules) or refuse with the reason; GekkoNet compares every frame's gameplay checksum (a desync ends the session
rem with both checksums, the frame's values and a dump). The confirmed inputs and checksums are recorded (smash4_net_replay.bin:
rem N_replay.bat plays it back on one Cemu). smash4_net_result.txt says how it went (and a message on screen)
set CEMU_SMASH4_NET=join
set CEMU_SMASH4_NET_PORT=7001
set CEMU_SMASH4_NET_PEER=127.0.0.1:7000
rem this side's pad: the one you played C16 with, the C16 tape's pad in N3 (this folder's N3J_smash4_probe.log, its line "[net] this
rem side's pad: kpad1 (the tape's reads ...)": kpad1, Cemu's controller 3); kpad1 when that log isn't here. KPAD channel N is Cemu's
rem controller N + 2, vpad0 the GamePad. It can't be the host's: the C8 tape's pad, kpad0 (Cemu's controller 2; the host's log line
rem "this side's pad"), else the barrier refuses ("pad: both sides play on kpad0"). Another pad: set PAD below by hand
set "PAD=kpad1"
if exist "%LOGDIR%\N3J_smash4_probe.log" for %%P in (vpad0 kpad0 kpad1 kpad2 kpad3 kpad4 kpad5 kpad6) do findstr /l /c:"[net] this side's pad: %%P (the tape's" "%LOGDIR%\N3J_smash4_probe.log" >nul 2>&1 && set "PAD=%%P"
set "CTRL=the GamePad"
if /i not "%PAD%"=="vpad0" set /a CN=%PAD:kpad=%+2 >nul
if /i not "%PAD%"=="vpad0" set "CTRL=Cemu's controller %CN%"
set CEMU_SMASH4_NET_LOCAL_PAD=%PAD%
rem the simulated link: every packet this side sends held back 100 ms (+- 25, 2 percent lost) (the other side the same): corrections
set CEMU_SMASH4_NET_SIM=100,25,2
rem 0136: the pad records carry no frame tag (the default): GekkoNet rolls back only the frames it mispredicted.
rem N4T_join.bat (run 79) was N4 with CEMU_SMASH4_NET_TAG=frame (0125 - 0135's rollback on every predicted frame)
set CEMU_SMASH4_NET_TAG=input
rem 0139: the input delay fixed at 4 frames (CEMU_SMASH4_NET_DELAY=4; 0139's auto picked 4 / 4 on this link in run 84's
rem N8A); 0142's other settings below at their defaults.
set CEMU_SMASH4_NET_DELAY=4
rem 0143 (run 87, less delay): the late input on (CEMU_SMASH4_NET_LATE=on, the default), as N11A: a press used 4 frames after the
rem game's read of it (GekkoNet's own delay 3), the other side's late records taken off the side channel (late catches)
rem 0143: the display. CEMU_SMASH4_VSYNC=immediate: Vulkan's present mode immediate instead of the one Cemu's VSync setting picks
rem (Cemu's log line "Smash 4 (0143): CEMU_SMASH4_VSYNC=immediate"; the surface may not offer it: Cemu's own then, logged). A frame
rem is shown as soon as it's drawn, without waiting for the display's refresh: less delay, maybe tearing; the game's pacing is
rem Cemu's VSync setting's as before (its timer, or the display's vblank with "match emulated display"). Each side's 600-frame
rem "[display] ... 0143: the host's display path" lines (the PC's path, the "host" of the emulation) time the game's present to
rem the screen (presents shown within 1 / 2 / 3+ presents): the A / B with N11A
set CEMU_SMASH4_NET_LATE=on
set CEMU_SMASH4_VSYNC=immediate
rem 0140 (run 84): the per-bone buffers' guard and scan, the bone-bound parts' counts (the 600-frame "0140:" lines), at
rem their defaults.
set CEMU_SMASH4_RB_BONEBUF_GUARD=on
set CEMU_SMASH4_RB_BONEBUF_SCAN=on
set CEMU_SMASH4_RB_BONE_REDO=count
rem 0141 (run 85): the bone-bound parts' palettes counted (the 600-frame "0141:" lines). Run 85's waits were 0 (every palette
rem was rewritten before the render after a batch), so the wait is off now: count, 0142's default.
set CEMU_SMASH4_RB_FACE_WAIT=count
rem 0142: run 85's N9A guest crashed at frame 2671 in a model's teardown: the first word of its +0x2A0 (an object in the
rem rendering area) was 1 and its vtable was read through it. The teardown's and the model destructors' vtable loads are checked
rem now: a bad one is left, not released (counted; "[rb] 0142: a model's member not released" lines). The game's frees of the
rem rendering heap (NU's graphics allocator) while rollbacks run, and those in the probe's own releases, are held until no
rem rollback can reach them, their bytes poisoned (0xDEADB10C) and compared when freed ("written after its free" lines name a
rem stale writer); a second free is a double free, not made; a free a restore took back that the re-run doesn't make again is
rem given back to the game. The crash report lists the objects the registers point at and the guest's call chain; the checksums
rem log gets a TD line for every release the probe makes. The faces: which palette epoch the GPU drew each face part with against
rem its body (the 600-frame "0142:" lines). All at their defaults but the quarantine: poisoned here (on); 0144 made keep
rem (not poisoned) the default for host / join sessions, so it is written out.
set CEMU_SMASH4_RB_TEARDOWN_GUARD=on
set CEMU_SMASH4_RB_QUARANTINE=on
set CEMU_SMASH4_RB_QUARANTINE_MB=16
set CEMU_SMASH4_RB_FACE_GPU=on
rem The draw path is run 86's N10B's (run 72's): in run 86, N10A on the default path (0131's put-back, 0133's last render) crashed
rem on the guest at frame 2366 and looked more jittery; N10B finished on both sides with no desync and no crash, no jitter was seen,
rem and its 0131 / 0133 guards stopped nothing. NU's command buffer isn't kept with the save points (CEMU_SMASH4_RB_CM_KEEP=0: a
rem restore leaves the live frames' scene in it, so every live frame's present draws), the batch's last re-run render isn't made
rem (CEMU_SMASH4_RB_LAST_RENDER=0), and a stale node or draw item is stopped by 0131's / 0133's guards (CEMU_SMASH4_RB_CM_GUARD=1).
rem 0144: this is now the default for host / join sessions (the three lines below are those defaults, written out): 0131's
rem put-back made NU's command manager retire its constant-buffer update nodes a second time (a buffer released once too
rem often and deleted while still in use: the N7A / N9A / N10A crashes). The probe counts such retires on every path (the
rem 600-frame "0144:" lines, "retired again": 0 expected here).
rem The same in N11A, N11B and N11C (both sides)
set CEMU_SMASH4_RB_CM_KEEP=0
set CEMU_SMASH4_RB_LAST_RENDER=0
set CEMU_SMASH4_RB_CM_GUARD=1
rem 0144's fix for 0131's put-back (each update node retired once), at its default: used only with CEMU_SMASH4_RB_CM_KEEP=1
set CEMU_SMASH4_RB_CM_RETIRE_FIX=on
echo.
echo Session N11C, the guest (port 2): N3 with you playing Mario by hand in the guest window; the host replays C8 as DK; simulated link 100 ms (+- 25, 2 percent)
echo Run N11C_host.bat in the first Cemu folder first (its Cemu waits at the battle's first frame for this one).
echo Here: click into this Cemu's window and set up the same match as in the host's window (the same stage, rules, fighters and
echo colours, the same controllers in the same slots) and start it: both battles then run together.
echo You play Mario here with %CTRL% (%PAD%: the controller you played C16 with) during the match, in this window.
echo After the match: through the victory screen and the results back to the main menu, wait about a minute, then close this Cemu.
echo What to look for: as N11A, with the present mode immediate: does Mario answer sooner than in N11A, do the windows tear (a line across a moving picture), is either window choppier? Both windows still at 60 (only the present mode changes, not how the game is paced), both sides to the end with no desync. A clip of the guest's window helps. 0144: the probe log's 600-frame "0144:" lines should count 0 update nodes retired again.
echo This window renames the logs when Cemu closes: leave it open.
echo.
rem files left from an earlier session would be taken for this one's: set them aside
for %%D in ("%LOGDIR%\smash4_dump_*.bin" "%LOGDIR%\smash4_rbdiff_*.bin" "%LOGDIR%\smash4_crash_*.dmp" "%LOGDIR%\smash4_gpuseq_*.txt" "%LOGDIR%\smash4_net_result.txt" "%LOGDIR%\smash4_net_replay.bin") do move /Y "%%~fD" "%LOGDIR%\earlier_%%~nxD" >nul 2>nul
start "" /wait "%~dp0Cemu.exe"
echo Cemu closed. Renaming the logs in %LOGDIR% ...
for %%F in (smash4_probe.log smash4_checksums.log log.txt smash4_net_result.txt smash4_net_replay.bin) do (
  if exist "%LOGDIR%\%%F" (
    move /Y "%LOGDIR%\%%F" "%LOGDIR%\N11CJ_%%F" >nul
    echo   N11CJ_%%F
  ) else (
    echo   %%F not found
  )
)
for %%D in ("%LOGDIR%\smash4_dump_*.bin" "%LOGDIR%\smash4_rbdiff_*.bin" "%LOGDIR%\smash4_crash_*.dmp" "%LOGDIR%\smash4_gpuseq_*.txt") do (
  move /Y "%%~fD" "%LOGDIR%\N11CJ_%%~nxD" >nul
  echo   N11CJ_%%~nxD
)
echo.
if exist "%LOGDIR%\N11CJ_smash4_net_result.txt" (
  echo How the netplay session went ^(N11CJ_smash4_net_result.txt^):
  type "%LOGDIR%\N11CJ_smash4_net_result.txt"
  echo.
)
echo Done. Send the N11CJ_ files from here together with the host's N11CH_ files.
echo The files are in %LOGDIR%
pause
