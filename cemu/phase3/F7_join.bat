@echo off
rem Online matches of 3 - 4 players (F7, patch 0220; docs/multiplayer-design.md, stage A1): netplay on 3 or 4 PCs with one invite
rem code, no VPN and no IP address; this PC JOINS (player 2, 3 or 4). Every PC runs an F7 bat: F7_host.bat on the host's, this one on
rem every other. Put this file in the same folder as the new Cemu.exe (the build with patches 0101 to 0220) and double-click it; it asks
rem how many players (the same number on every PC). When you press ONLINE on the game's main menu, Cemu opens its "Netplay room (join)"
rem window: paste the host's invite code there and press Connect. The game waits at the Online button until every player is in and
rem every PC is connected to every other one; Cancel goes back to the main menu. The host sets the whole match up (every player's
rem fighter, the rules, the stage). When Cemu closes, the logs are renamed to F7J_... and zipped (F7J_logs.zip) for you to send. The
rem guide: docs/friend-beta-guide.md ("Test bat: F7, 3 - 4 players"). A dry run on one PC: F7_host.bat in one Cemu folder, this bat in
rem two or three more (each with a "portable" folder), the code pasted from the host's window.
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
  echo A host bat ^(F2 - F4 or F7^) is running with this Cemu's settings folder: %LOGDIR%
  echo On one PC every player needs its own Cemu folder with a "portable" folder next to its Cemu.exe ^(see the guide^).
  echo If no host is running, delete smash4_net_host.lock in that folder and try again.
  pause
  exit /b 1
)
set "PFX=F7J"
echo.
echo ================================================================================
echo  Smash 4 netplay, F7: 3 - 4 players. YOU JOIN ^(player 2, 3 or 4^)
echo ================================================================================
echo.
rem 0220: the room's size, the same on every PC (the room waits for that many players; the battle is a session of that many)
choice /c 34 /n /m "How many players in this room, 3 or 4 (the same on every PC)? Press 3 or 4: "
if errorlevel 2 (set "S4N=4") else (set "S4N=3")
echo A room of %S4N% players.
rem ---- the match's settings: the same on every PC (F7_host.bat and F7_join.bat set the same lines but the role) ----
rem no settings file (smash4_rollback.ini) next to Cemu.exe is read: only these lines
set "CEMU_SMASH4_INI=%~dp0F7_no_settings_file.ini"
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
rem 0220: a room of 3 - 4 PCs (docs/multiplayer-design.md, stage A1): the host sets the whole match up (MATCH=copy): its own fighter
rem in P1 on its own controller, the other players' fighters in P2 - P4 (CPU panels it picks for them), the rules and the stage; every
rem guest's game takes the host's set-up at the character select's confirm (the guest's own picks are overwritten). Player N is P(N) on
rem every PC: the host P1, the guests P2 - P4 in the order they joined. Each PC plays its own player on its own controller (Controller 1);
rem the others play here on stand-ins (KPAD 1 - 3: Cemu makes Controllers 2 - 4 for them, nobody plays them, not saved)
set CEMU_SMASH4_NET_MATCH=copy
set CEMU_SMASH4_NET_MATCH_WAIT=120
set CEMU_SMASH4_NET_STAGE=
set CEMU_SMASH4_NET_OTHER_PANEL=cpu
rem 0157 / 0220: the Online button goes straight to the Smash character select (Normal: 4 places), not the 1on1 one
set CEMU_SMASH4_NET_ENTRY=online
set CEMU_SMASH4_NET_CSS=normal
rem 0220: a player who leaves mid-match: their fighter stands still for the rest of the match on every PC (their input neutral from a
rem frame all the PCs agree on); the others play on. A desync ends the match on every PC, naming the two players
set CEMU_SMASH4_NET_LEAVE=play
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
rem ---- this side: a guest (players 2 - 4, in the order they joined): it joins the host's room with the invite code ----
set CEMU_SMASH4_NET=join
rem (to skip the paste: the host's code on this line, e.g. set CEMU_SMASH4_NET_CODE=the code; it is never written to the logs)
set CEMU_SMASH4_NET_CODE=
set CEMU_SMASH4_NET_PLAYERS=%S4N%
rem 0164: the room window opens at the Online button (not at the game's start); Cancel goes back to the main menu
set CEMU_SMASH4_NET_ROOM=online
set CEMU_SMASH4_NET_ROOM_CANCEL=menu
rem 0162 / 0173: the connections: iroh, every PC to every other one (the guests learn each other from the host); direct when the
rem routers allow it, else through n0's public relay. No port to open, no address typed or shown. Kept for the whole Cemu run
set CEMU_SMASH4_NET_TRANSPORT=iroh
set CEMU_SMASH4_NET_PORT=
set CEMU_SMASH4_NET_PEER=
set CEMU_SMASH4_NET_RELAY=
set CEMU_SMASH4_NET_IROH_PATH=auto
set CEMU_SMASH4_NET_IROH_DISCOVERY=on
set CEMU_SMASH4_NET_IROH_PORTMAP=on
rem no With Friends room (F6): its settings empty
set CEMU_SMASH4_NET_FRIENDS_PROBE=
set CEMU_SMASH4_NET_FRIENDS_ROLE=
set CEMU_SMASH4_ROOM_MATCH=
rem the controllers (Cemu's input settings): Controller 1 your own, a "Wii U Pro Controller"; Controllers 2 - 4 not set (Cemu makes them)
set "PADS=ok"
findstr /C:"Wii U Pro Controller" "%LOGDIR%\controllerProfiles\controller0.xml" >nul 2>nul || set "PADS="
if not defined PADS (
  echo.
  echo WARNING: in Cemu's input settings Controller 1 should be "Wii U Pro Controller" on your own controller.
  echo It doesn't look set that way here ^(%LOGDIR%\controllerProfiles^). Set it in Cemu: Options, Input settings.
  echo If it doesn't match the other players', the match is refused with a message saying which.
)
set "PADS2="
for %%C in (1 2 3) do findstr /C:"Wii U Pro Controller" "%LOGDIR%\controllerProfiles\controller%%C.xml" >nul 2>nul && set "PADS2=1"
if defined PADS2 (
  echo.
  echo WARNING: one of Controllers 2 - 4 is set in Cemu's input settings ^(a Wii U Pro Controller^). Those three are the other players' stand-ins: Cemu
  echo makes them itself when they are not set. Turn them off: close this window and Cemu, start Cemu.exe on its own, go to
  echo   Options, Input settings, the "Controller 2" tab ^(then 3, 4^), "Emulated controller": Disabled.
  echo If you keep one: don't press anything on it during the match.
)
echo.
echo No VPN and no address: the host sends you an invite code ^(a line of letters and numbers^). When you press ONLINE on the
echo game's main menu, a "Netplay room ^(join^)" window opens: paste the code there ^(Ctrl+V or Paste^) and press Connect.
echo The game waits at the Online button until all %S4N% players are in and every PC is connected to every other one; then it
echo goes on to the character select. Cancel goes back to the main menu. If Windows asks whether Cemu may use the network,
echo allow it ^(private networks is enough^).
echo.
echo 1. Start Super Smash Bros. for Wii U in the Cemu window that opens now. On the main menu press ONLINE ^(not Smash^).
echo    The bottom of the Cemu window says which player you are ^(player 2, 3 or 4: the order you joined in^).
echo 2. In the character select press A on YOUR controller and pick any fighter: the host picks every player's fighter,
echo    yours too ^(tell them which one you want^). Start, pick any stage.
echo    The picture stops with "Netplay: waiting for the host's match" until the host has set the match up ^(2 minutes at most^).
echo 3. Play: you are P2, P3 or P4 ^(your player number^) on your controller. After the results ^(press A for your own
echo    player only^) go back to the character select for another match, or close Cemu. Write down the first odd thing you
echo    see: a freeze, a desync message, a wrong fighter or player.
echo    If a player leaves mid-match their fighter stands still to the end. A desync ends the match for everybody.
echo    The host leaving closes the room for everybody.
echo This window renames and zips the logs when Cemu closes: leave it open.
echo.
rem files left from an earlier session would be taken for this one's: set them aside
for %%D in ("%LOGDIR%\smash4_dump_*.bin" "%LOGDIR%\smash4_rbdiff_*.bin" "%LOGDIR%\smash4_crash_*.dmp" "%LOGDIR%\smash4_gpuseq_*.txt" "%LOGDIR%\smash4_net_result.txt" "%LOGDIR%\smash4_net_replay.bin" "%LOGDIR%\%PFX%_*") do move /Y "%%~fD" "%LOGDIR%\earlier_%%~nxD" >nul 2>nul
start "" /wait "%~dp0Cemu.exe"
echo Cemu closed. Renaming the logs in %LOGDIR% ^(%PFX%_^) ...
for %%F in (smash4_probe.log smash4_checksums.log log.txt smash4_net_result.txt smash4_net_replay.bin) do (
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
echo.
if exist "%LOGDIR%\%PFX%_smash4_net_result.txt" (
  echo How the netplay session went ^(%PFX%_smash4_net_result.txt^):
  type "%LOGDIR%\%PFX%_smash4_net_result.txt"
  echo.
)
rem the logs zipped for sending (a crash's .dmp left out: it can be large; we ask for it if we need it), under a temporary name
rem (.partial.zip) renamed when done (0181: a window closed mid-zip leaves no finished-looking zip)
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
