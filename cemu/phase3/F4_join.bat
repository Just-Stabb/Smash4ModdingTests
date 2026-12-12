@echo off
rem The friend kit (F4, patches 0101 - 0164: F3's matches over iroh instead of Radmin VPN, 0162): netplay on two PCs with an invite
rem code, no VPN and no IP address; this PC joins the host. Put this file in the same folder as the new Cemu.exe (the build with patches
rem 0101 to 0164) and double-click it. When you press ONLINE on the game's main menu (0164: not at the game's start), Cemu opens its
rem "Netplay room (join)" window (the role is this bat's: the window's Host / Join pick is skipped): paste the host's invite code there
rem and press Connect. The game waits at the Online button until you are connected; Cancel goes back to the main menu. When Cemu closes, the logs are renamed to F4J_... and
rem zipped (F4J_logs.zip) for you to send. The guide: friend-beta-guide.txt (in the same download) or docs/friend-beta-guide.md.
setlocal
cd /d "%~dp0"
if not exist "Cemu.exe" (
  echo This file has to be in the same folder as Cemu.exe. Move it there and double-click it again.
  pause
  exit /b 1
)
rem Cemu's settings and logs folder: "portable" next to Cemu.exe; else this folder if it has settings.xml (an install from before
rem Cemu 2.0-89); else %APPDATA%\Cemu
set "LOGDIR=%APPDATA%\Cemu"
if exist "%~dp0settings.xml" set "LOGDIR=%~dp0"
if exist "%~dp0settings.xml" set "LOGDIR=%LOGDIR:~0,-1%"
if exist "%~dp0portable\" set "LOGDIR=%~dp0portable"
if not exist "%LOGDIR%\" mkdir "%LOGDIR%"
if exist "%LOGDIR%\smash4_net_host.lock" (
  echo F2_host.bat, F3_host.bat or F4_host.bat is running with this Cemu's settings folder: %LOGDIR%
  echo On one PC the guest needs its own Cemu folder with a "portable" folder next to its Cemu.exe ^(see the guide^).
  echo If no host is running, delete smash4_net_host.lock in that folder and try again.
  pause
  exit /b 1
)
echo ================================================================================
echo  Smash 4 netplay, friend kit F4: YOU JOIN
echo ================================================================================
echo.
echo No Radmin VPN and no address: the host sends you an invite code ^(a line of letters and numbers^).
echo When you press ONLINE on the game's main menu, a "Netplay room (join)" window opens ^(nothing pops up before that^):
echo paste the code there ^(Ctrl+V or Paste^) and press Connect. The game waits at the Online button until you are in.
echo It says "Connected ^(direct^)" or "Connected ^(relay^)", the game goes on to the character select and the window hides itself.
echo Cancel goes back to the main menu. Pressing Online again later ^(after a match^) reuses the connection.
echo If Windows asks whether Cemu may use the network, allow it ^(private networks is enough^).
rem ---- the match's settings: the same on both PCs (F4.bat, F4_host.bat and F4_join.bat set the same lines but the role) ----
rem no settings file (smash4_rollback.ini) next to Cemu.exe is read: only these lines
set "CEMU_SMASH4_INI=%~dp0F4_no_settings_file.ini"
rem the battle's seeds: this match's own (0188): the host's stage message carries a seed made from both PCs' link nonces and the
rem set-up's number, so each match has its own random events and both PCs the same. To force one seed every match (a test):
rem set CEMU_SMASH4_SEED=0x12345678
rem set CEMU_SMASH4_CLOCKSEED=0x9ABCDEF0
set CEMU_SMASH4_SEED=match
set CEMU_SMASH4_CLOCKSEED=match
set CEMU_SMASH4_PROBE2_OFF=1
set CEMU_SMASH4_HASH_EVERY=0
rem the gameplay checksum every frame (what GekkoNet compares to find a desync), the memory checksum over the RNG only
set CEMU_SMASH4_CHECKSUM=1
set CEMU_SMASH4_REGIONS=rng:0x105759C0:0x40
set CEMU_SMASH4_CHECKSUM_BLOCKS=0
rem a desync's dump: the gameplay objects only (a few MB)
set CEMU_SMASH4_DUMP_GAMEPLAY=1
set CEMU_SMASH4_GAMEPLAY_VALUES=60
set CEMU_SMASH4_RB_ATTRIB_AT=120
set CEMU_SMASH4_RB_EFFECTS=rewind
rem nothing from the phase 2 / 3 test bats: no tape, no reference checksums, no simulated link
set CEMU_SMASH4_TAPE=
set CEMU_SMASH4_TAPE_FILE=
set CEMU_SMASH4_CHECKSUM_REF=
set CEMU_SMASH4_NET_SIM=
set CEMU_SMASH4_NET_REPLAY=
rem 0147: each PC's own controller (Cemu's Controller 1) plays its own player; the other PC's player, whose inputs come over the
rem network, plays here on a stand-in (CEMU_SMASH4_NET_PADS=remap; the stand-in: the next controller Cemu has, auto). 0155: with no
rem Controller 2 set in Cemu, Cemu makes one for it (a Wii U Pro Controller nobody plays, not saved): one controller per PC. A
rem Controller 2 that is set (the keyboard, the way before 0155) stays the stand-in
set CEMU_SMASH4_NET_PADS=remap
set CEMU_SMASH4_NET_LOCAL_PAD=auto
set CEMU_SMASH4_NET_OTHER_PAD=auto
set CEMU_SMASH4_NET_VIRTUAL_PAD=auto
rem 0147: the results screen: each side confirms only for its own player (the other's panel doesn't wait)
set CEMU_SMASH4_NET_RESULTS=auto
rem 0148 - 0149: each side picks only its own fighter on its own controller; at the character select's confirm the picks are
rem exchanged over a match link open from the start (F4, 0162: a channel of the iroh connection, no port): the host's player in P1,
rem the guest's in P2, the host's rules on both PCs; each side holds up to 2 minutes for the other (copy: the host sets all)
rem 0150: each player's own name tag goes with its pick (its controls and its name): both PCs install both players' controls and
rem show both names; the name tags' controls ids stay none in the match, so netplay matches don't add to name-tag records
set CEMU_SMASH4_NET_MATCH=pick
set CEMU_SMASH4_NET_MATCH_WAIT=120
rem 0152: each player picks his own stage too, on his own PC (no hold at the character select: each goes on to his own stage
rem select); after both stage selects the picks go over, the one who picked first waits for the other, and the stage played is
rem drawn from the two picks (the same on both PCs); back at the character select after a match each PC finds its own picks
set CEMU_SMASH4_NET_STAGE=each
rem 0155: only your own player joins the character select (your one controller); the other player's place is a CPU panel (P2)
rem showing their latest pick, and whether they are choosing or ready shows at the top of the window; the match puts them there
set CEMU_SMASH4_NET_OTHER_PANEL=cpu
rem 0157: netplay matches start from the main menu's Online button (no Nintendo Network prompt, no login, no Online menu: it goes
rem straight to the 1on1 character select, then the stage select and the match); the Smash button and everything under it stay the
rem game's own, local (matches there are never netplay ones); back from the 1on1 select goes to the main menu
set CEMU_SMASH4_NET_ENTRY=online
set CEMU_SMASH4_NET_CSS=1on1
rem 0158: a netplay match's tie (Time, or Stock with a time limit) goes to Sudden Death in a netplay session of its own (lockstep for its
rem first second, then rollbacks as in the match); before 0158 the session ended with the timer and nobody could move
set CEMU_SMASH4_NET_SUDDEN_DEATH=session
set CEMU_SMASH4_NET_SD_FROM=60
rem run 90's netplay settings (0136 - 0146's defaults, written out): the records untagged, the free countdown, the start held until
rem the link's round trip is steady, the input delay decided there (auto: 2 to 6 frames), the prediction window 6, the late input
set CEMU_SMASH4_NET_TAG=input
set CEMU_SMASH4_NET_COUNTDOWN=free
set CEMU_SMASH4_NET_HOLD_MS=750
set CEMU_SMASH4_NET_DELAY=auto
set CEMU_SMASH4_NET_WINDOW=6
set CEMU_SMASH4_NET_LATE=on
rem the replay of the match (smash4_net_replay.bin), recorded on both sides
set CEMU_SMASH4_NET_RECORD=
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
rem ---- this side: the guest (port 2, the P2 player): it joins the host's room with the invite code pasted into the room window ----
set CEMU_SMASH4_NET=join
rem (to skip the paste: the host's code on this line, e.g. set CEMU_SMASH4_NET_CODE=the code; it is never written to the logs)
set CEMU_SMASH4_NET_CODE=
rem 0164: the room window opens at the Online button (not at the game's start); Cancel goes back to the main menu (smash: to the Smash page)
set CEMU_SMASH4_NET_ROOM=online
set CEMU_SMASH4_NET_ROOM_CANCEL=menu
rem 0162: the connection: iroh (an invite code instead of Radmin VPN and an IP address; direct between the two PCs when their routers
rem allow it, else through n0's public relay). No port to open, no address typed or shown. The battles and the match link are
rem channels of the one connection, kept for the whole Cemu run
set CEMU_SMASH4_NET_TRANSPORT=iroh
set CEMU_SMASH4_NET_PORT=
set CEMU_SMASH4_NET_PEER=
set CEMU_SMASH4_NET_RELAY=
set CEMU_SMASH4_NET_IROH_PATH=auto
set CEMU_SMASH4_NET_IROH_DISCOVERY=on
set CEMU_SMASH4_NET_IROH_PORTMAP=on
rem the controllers (Cemu's input settings): Controller 1 your own, a "Wii U Pro Controller" (0155: Controller 2 not needed)
set "PADS=ok"
findstr /C:"Wii U Pro Controller" "%LOGDIR%\controllerProfiles\controller0.xml" >nul 2>nul || set "PADS="
if not defined PADS (
  echo.
  echo WARNING: in Cemu's input settings Controller 1 should be "Wii U Pro Controller" on your own controller.
  echo It doesn't look set that way here ^(%LOGDIR%\controllerProfiles^). Set it in Cemu: Options, Input settings.
  echo If it doesn't match the other side's, the match is refused with a message saying which.
)
rem 0156: run 96 had Controller 2 still set on both PCs, so the one-controller way (the virtual Controller 2) never ran
findstr /C:"Wii U Pro Controller" "%LOGDIR%\controllerProfiles\controller1.xml" >nul 2>nul && (
  echo.
  echo WARNING: Controller 2 is still set in Cemu ^(the keyboard, from the two-controller way^).
  echo While it is set, the one-controller way is off: Cemu uses it as the other player's stand-in.
  echo To turn it off: close this window and Cemu, then start Cemu.exe on its own and go to
  echo   Options, Input settings, the "Controller 2" tab, "Emulated controller": Disabled, then close that window.
  echo   ^(Or, with Cemu closed, rename %LOGDIR%\controllerProfiles\controller1.xml to controller1.xml.off^)
  echo Then start this file again: this message is gone when Controller 2 is off.
  echo If you keep it: don't press A on it in the character select.
)
echo.
echo Paste the host's invite code into Cemu's room window when it opens ^(when you press ONLINE^).
echo 1. Start Super Smash Bros. for Wii U in the Cemu window that opens now. On the main menu press ONLINE
echo    ^(not Smash: Smash stays your own local game^). Once connected it goes straight to the 1on1 character select:
echo    no Nintendo Network message, no login. Back from that select goes to the main menu.
echo 2. Press A on YOUR controller and pick YOUR fighter and colour. Only you join: one controller is enough.
echo    P2 is the host's place: a CPU panel with their last pick ^(leave it; the match puts the host in P1, you in P2^).
echo    Your own name tag is fine ^(both PCs use its controls; netplay matches don't count in its records^).
echo 3. Start, pick any stage. The battle is the host's rules and stage, you in P2 with your controller.
echo    If the host isn't ready yet, the picture stops with "Netplay: waiting for the host's match" ^(2 minutes at most^).
echo 4. Play. After the results ^(press A for your own player only^) go back to the menu, then close Cemu.
echo    A tie ^(Time, or Stock with a time limit^) goes to Sudden Death, played over the netplay link too.
echo This window renames and zips the logs when Cemu closes: leave it open.
echo.
rem files left from an earlier session would be taken for this one's: set them aside
for %%D in ("%LOGDIR%\smash4_dump_*.bin" "%LOGDIR%\smash4_rbdiff_*.bin" "%LOGDIR%\smash4_crash_*.dmp" "%LOGDIR%\smash4_gpuseq_*.txt" "%LOGDIR%\smash4_net_result.txt" "%LOGDIR%\smash4_net_replay.bin" "%LOGDIR%\F4J_*") do move /Y "%%~fD" "%LOGDIR%\earlier_%%~nxD" >nul 2>nul
start "" /wait "%~dp0Cemu.exe"
echo Cemu closed. Renaming the logs in %LOGDIR% ...
for %%F in (smash4_probe.log smash4_checksums.log log.txt smash4_net_result.txt smash4_net_replay.bin) do (
  if exist "%LOGDIR%\%%F" (
    move /Y "%LOGDIR%\%%F" "%LOGDIR%\F4J_%%F" >nul
    echo   F4J_%%F
  ) else (
    echo   %%F not found
  )
)
for %%D in ("%LOGDIR%\smash4_dump_*.bin" "%LOGDIR%\smash4_rbdiff_*.bin" "%LOGDIR%\smash4_crash_*.dmp" "%LOGDIR%\smash4_gpuseq_*.txt") do (
  move /Y "%%~fD" "%LOGDIR%\F4J_%%~nxD" >nul
  echo   F4J_%%~nxD
)
echo.
if exist "%LOGDIR%\F4J_smash4_net_result.txt" (
  echo How the netplay session went ^(F4J_smash4_net_result.txt^):
  type "%LOGDIR%\F4J_smash4_net_result.txt"
  echo.
)
rem the logs zipped for sending (a crash's .dmp left out: it can be large; we ask for it if we need it)
rem 0181: zipped under a temporary name (.partial.zip) and renamed when done: a window closed mid-zip leaves no finished-looking zip
del "%LOGDIR%\F4J_logs.zip" >nul 2>nul
del "%LOGDIR%\F4J_logs.partial.zip" >nul 2>nul
powershell -NoProfile -Command "try { Get-ChildItem -LiteralPath '%LOGDIR%' -Filter 'F4J_*' | Where-Object { $_.Extension -ne '.dmp' -and $_.Extension -ne '.zip' } | Compress-Archive -DestinationPath '%LOGDIR%\F4J_logs.partial.zip' -Force -ErrorAction Stop; Move-Item -LiteralPath '%LOGDIR%\F4J_logs.partial.zip' -Destination '%LOGDIR%\F4J_logs.zip' -Force -ErrorAction Stop } catch { exit 1 }" >nul 2>nul
if exist "%LOGDIR%\F4J_logs.zip" (
  echo Send this file: %LOGDIR%\F4J_logs.zip
  explorer /select,"%LOGDIR%\F4J_logs.zip"
) else (
  echo Couldn't zip the logs. Send the F4J_ files in %LOGDIR% ^(not the .dmp ones unless asked^).
)
echo Done.
pause
