@echo off
rem The With Friends room on two PCs (F6, patch 0183; docs/with-friends-piggyback.md 18): the game's own Online menu -> With Friends,
rem over our iroh link. This PC JOINS: it pastes the host's invite code and Joins the host in the With Friends list. Both PCs start their F6 bat (one F6_host.bat, one F6_join.bat). When the game starts, Cemu's
rem "Netplay room" window opens: the host's shows an invite code (already on the clipboard), which the other player pastes into theirs.
rem Then the host presses ONLINE, With Friends, Create Room; the guest presses ONLINE, With Friends and Joins the host in the list.
rem Cemu is kept offline for this run whatever online files or account it has: no Nintendo or Pretendo server is contacted, and every
rem network call the game tries is refused on your PC and logged; only the two Cemus talk, over the invite code's link. Put this file
rem next to the new Cemu.exe (the build with patches 0101 to 0189). When Cemu closes the logs are renamed F6J_... and zipped
rem (F6J_logs.zip) for you to send.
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
if exist "%LOGDIR%\smash4_net_f4.lock" (
  echo F4.bat is running with this Cemu's settings folder: %LOGDIR%
  echo Close that Cemu first ^(F6 runs without the F4 netplay^).
  echo If no F4.bat is running, delete smash4_net_f4.lock in that folder and try again.
  pause
  exit /b 1
)
set "PFX=F6J"
echo.
echo ================================================================================
echo  Smash 4: the With Friends room on two PCs ^(F6^): YOU JOIN
echo ================================================================================
echo.
rem 0183: your name in the room (the panel, and the friend list on the other PC): one setting, smash4_net_name.txt next to Cemu's
rem settings (at most 10 letters; none set: PLAYER). Typed here it is written there (UTF-8); Enter keeps what is there
set "NAMENOW=PLAYER (none set)"
if exist "%LOGDIR%\smash4_net_name.txt" set /p NAMENOW=<"%LOGDIR%\smash4_net_name.txt"
echo Your name in the room now: %NAMENOW%
set "S4NAME="
set /p "S4NAME=Type a new name (up to 10 letters, A-Z / 0-9 best) or press Enter to keep it: "
if defined S4NAME powershell -NoProfile -Command "try { [IO.File]::WriteAllText('%LOGDIR%\smash4_net_name.txt', $env:S4NAME.Trim() + [char]10) } catch { exit 1 }" >nul 2>nul
if defined S4NAME echo Saved: your name in the room is "%S4NAME%" ^(cut to 10 letters if longer^).
rem ---- the probe's settings: only these lines (no settings file next to Cemu.exe is read) ----
set "CEMU_SMASH4_INI=%~dp0F6_no_settings_file.ini"
set CEMU_SMASH4_PROBE2_OFF=1
set CEMU_SMASH4_HASH_EVERY=0
rem 0183: the With Friends probe's pass 7 (rooms): pass 6's room (Create Room's matchmaking answered, the game's own room) on two PCs:
rem your made-up id (smash4_net_fake_id.txt next to Cemu's settings, a random number, not your account's) is your station; the other
rem PC's player is your friend in the With Friends list (Join offered while it hosts a room), the room's messages go between the two
rem Cemus over the link, Join puts the guest in the host's room. Cemu stays offline: nothing goes to Nintendo or Pretendo
set CEMU_SMASH4_NET_FRIENDS_PROBE=7
set CEMU_SMASH4_NET_FRIENDS_ROLE=join
set CEMU_SMASH4_NET_FRIENDS_PROBE_TIMEOUT=45
set CEMU_SMASH4_NET_FRIENDS_PROBE_TASKS=stop
set CEMU_SMASH4_NET_FRIENDS_PROBE_IDLE=30
set CEMU_SMASH4_NET_NAME=
rem the link: iroh, as the F4 bats (an invite code, no VPN, no IP address typed or shown; direct when the routers allow it, else n0's
rem public relay); made at the game's start, kept for the whole Cemu run
set CEMU_SMASH4_NET_CODE=
set CEMU_SMASH4_NET_RELAY=
set CEMU_SMASH4_NET_IROH_PATH=auto
set CEMU_SMASH4_NET_IROH_DISCOVERY=on
set CEMU_SMASH4_NET_IROH_PORTMAP=on
rem 0189: the room's matches (the waiting stage, then the battle) on our rollback netplay instead of the game's Pia lockstep:
rem GekkoNet's session on the room link's own iroh connection (no new connect), the room's host port 1, the guest port 2; the
rem round trip pinged in the room (every 100 ms), the input delay decided from it before the first frame (auto: 2 to 6 frames,
rem 0145's rule) and no 0145 hold when it is steady; the seed, the ports, the rules and the delay agreed in one message before the
rem battle. pia: the base game's lockstep (as before 0189). CEMU_SMASH4_NET and _TRANSPORT stay empty: the room's role sets them
set CEMU_SMASH4_ROOM_MATCH=rollback
rem the gameplay checksum every frame (what GekkoNet compares to find a desync), the memory checksum over the RNG only (as F4)
set CEMU_SMASH4_CHECKSUM=1
set CEMU_SMASH4_REGIONS=rng:0x105759C0:0x40
set CEMU_SMASH4_CHECKSUM_BLOCKS=0
set CEMU_SMASH4_DUMP_GAMEPLAY=1
set CEMU_SMASH4_GAMEPLAY_VALUES=60
set CEMU_SMASH4_RB_ATTRIB_AT=120
set CEMU_SMASH4_RB_EFFECTS=rewind
rem the seeds come from the room (the host's, in 0189's start message): none fixed here
set CEMU_SMASH4_SEED=
set CEMU_SMASH4_CLOCKSEED=
rem each PC's own controller (Cemu's Controller 1) plays its own player; the other PC's player plays here on a stand-in (as F4)
set CEMU_SMASH4_NET_PADS=remap
set CEMU_SMASH4_NET_LOCAL_PAD=auto
set CEMU_SMASH4_NET_OTHER_PAD=auto
set CEMU_SMASH4_NET_VIRTUAL_PAD=auto
set CEMU_SMASH4_NET_RESULTS=auto
set CEMU_SMASH4_NET_SUDDEN_DEATH=session
set CEMU_SMASH4_NET_SD_FROM=60
rem F4's netplay settings (run 90's): the records untagged, the free countdown, 0145's hold (750 ms: skipped when the room's round
rem trip is steady), the delay auto, the prediction window 6, the late input
set CEMU_SMASH4_NET_TAG=input
set CEMU_SMASH4_NET_COUNTDOWN=free
set CEMU_SMASH4_NET_HOLD_MS=750
set CEMU_SMASH4_NET_DELAY=auto
set CEMU_SMASH4_NET_WINDOW=6
set CEMU_SMASH4_NET_LATE=on
set CEMU_SMASH4_NET_RECORD=
rem F4's guards and fixes (runs 84 - 90)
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
rem no F2 - F4 netplay menus: nothing from those bats (0189 turns the match copy, the Online entry and the select's places off)
set CEMU_SMASH4_NET=
set CEMU_SMASH4_NET_TRANSPORT=
set CEMU_SMASH4_NET_MATCH=
set CEMU_SMASH4_NET_STAGE=
set CEMU_SMASH4_NET_OTHER_PANEL=
set CEMU_SMASH4_NET_CSS=
set CEMU_SMASH4_NET_ENTRY=
set CEMU_SMASH4_NET_ROOM=
set CEMU_SMASH4_NET_SIM=
set CEMU_SMASH4_NET_REPLAY=
set CEMU_SMASH4_TAPE=
set CEMU_SMASH4_TAPE_FILE=
set CEMU_SMASH4_CHECKSUM_REF=
echo.
echo In the Cemu window that opens now:
echo 1. A "Netplay room (join)" window opens when the game starts. Paste the host's invite code into it ^(Ctrl+V^) and
echo    wait until it says "Connected": the bottom of the Cemu window says "Friends probe: the other PC is connected".
echo    If Windows asks whether Cemu may use the network, allow it ^(private networks is enough^).
echo 2. Start Super Smash Bros. for Wii U if it isn't started. On the main menu press ONLINE. If the game asks to connect
echo    to Nintendo Network, press OK ^(yes^). Cemu stays offline: only the two Cemus talk.
echo 3. Wait until the host says their room is open. Then press With Friends: the host should be in your friend list
echo    ^(with their name^). Note what the list shows for them. Pick them and Join. Note every message on the way.
echo    If they aren't in the list or there is no Join, go back to the Online menu and press With Friends again.
echo 4. 0189: play a match. Both pick a fighter and Ready; the host picks the stage. In the waiting stage wait for the battle
echo    to start; play it to the end ^(a 1-stock or 1-minute match is enough^). The battle runs on our rollback netplay: the
echo    bottom of the Cemu window says so. After the results you should both be back in the room's character select.
echo    0197 / 0198: the battle must not say "This match isn't synced" any more. The host is P1 ^(red, the left panel^) and the
echo    guest P2 ^(blue^) on BOTH screens ^(the guest sees itself as P2 now: both games must number the players alike^).
echo    Play one match with a name tag picked ^(on your panel, before Ready^) on each PC: its controls must work in the
echo    battle and its name show over your fighter on both screens.
echo    0198: in the waiting stage too the guest is P2 ^(blue^). On the results screen both screens show the host as P1.
echo    Back in the room's character select the guest's controller must still move the guest's own panel.
echo    0201: after the waiting stage the battle starts a little later than before ^(under a second^), at the same moment on both
echo    screens ^(the start no longer waits on the room's network message^). Tell us if the two screens drift apart.
echo    0199: the first room battle must start ^(kit 0198's was refused at its first frame^). In the room's character
echo    select no heart shows on the other player's name plate, and the host sees the guest's picture, not a white square.
echo 5. 0194: going back alone. Pick again and go to the waiting stage. One of you pauses and picks Quit: only that player
echo    goes back to the character select ^(a new fighter and stage; the host can also change the rules^). The other one
echo    stays in the waiting stage and waits. When the first one is back, the battle starts for both ^(with the new rules^).
echo    Try it once each way ^(the host quits, then the guest^).
echo 6. 0195: the stage choice. The host sets it in Rules ^(Choose, Loser's Pick, Host's Pick^); if you open Rules, the
echo    "Stage Choice" row shows the host's choice and can't be changed. With Loser's Pick: in the first match both pick;
echo    after each match only the player who lost sees the stage select, the other waits in the waiting stage ^(the bottom
echo    of the window says who is choosing^). With Host's Pick only the host picks; with Choose both pick. Check the stage
echo    is the one the chooser picked, on both screens. Once, when you are NOT the chooser, pause in the waiting stage and
echo    Quit: back on the character select, Ready again takes you straight back to the waiting stage.
echo 7. 0196: your profile picture. Back on the main menu ^(B until you get there^) press ONLINE, Internet Options, Profile.
echo    From your name move the cursor left onto the white Mii box ^(a red frame goes round it^) and press A, or tap / click
echo    the box: a window asks you to choose a picture. Pick any photo or image ^(PNG, JPEG ...^): the box shows it at once.
echo    Then join the host's room again: on the host's screen your picture should be where your Mii would be ^(the room's
echo    character select, the friend list^); the host's on yours if they chose one. Write down where it shows and where the
echo    white square or an empty plate stays.
echo    Then close Cemu ^(both of you^). Write down anything odd: a freeze, a desync message, an error code, a wrong screen, a wrong stage.
echo 4. Each of you: write down what your screen shows: your own panel and name, the other player's panel and name, any
echo    message or error code. Wait about 30 seconds in the room. Then close Cemu ^(both of you^).
echo    The bottom of the Cemu window shows "Friends probe: ..." lines on the way.
echo This window renames and zips the logs when Cemu closes: leave it open.
echo.
rem 0201: files left from an earlier session would be taken for this one's (the checksums, the dumps, the replay): set them aside
for %%D in ("%LOGDIR%\smash4_friends_probe.txt" "%LOGDIR%\smash4_checksums.log" "%LOGDIR%\smash4_dump_*.bin" "%LOGDIR%\smash4_rbdiff_*.bin" "%LOGDIR%\smash4_crash_*.dmp" "%LOGDIR%\smash4_gpuseq_*.txt" "%LOGDIR%\smash4_net_result.txt" "%LOGDIR%\smash4_net_replay.bin" "%LOGDIR%\%PFX%_*") do move /Y "%%~fD" "%LOGDIR%\earlier_%%~nxD" >nul 2>nul
start "" /wait "%~dp0Cemu.exe"
echo Cemu closed. Renaming the logs in %LOGDIR% ^(%PFX%_^) ...
for %%F in (smash4_probe.log log.txt smash4_friends_probe.txt smash4_checksums.log smash4_net_result.txt smash4_net_replay.bin) do (
  if exist "%LOGDIR%\%%F" (
    move /Y "%LOGDIR%\%%F" "%LOGDIR%\%PFX%_%%F" >nul
    echo   %PFX%_%%F
  ) else (
    echo   %%F not found
  )
)
rem 0201: the battles' dumps and rollback diffs too (as F4's; a crash's .dmp renamed but left out of the zip: it can be large)
for %%D in ("%LOGDIR%\smash4_dump_*.bin" "%LOGDIR%\smash4_rbdiff_*.bin" "%LOGDIR%\smash4_crash_*.dmp" "%LOGDIR%\smash4_gpuseq_*.txt") do (
  move /Y "%%~fD" "%LOGDIR%\%PFX%_%%~nxD" >nul
  echo   %PFX%_%%~nxD
)
echo.
if exist "%LOGDIR%\%PFX%_smash4_friends_probe.txt" (
  echo What the probe found ^(%PFX%_smash4_friends_probe.txt^):
  type "%LOGDIR%\%PFX%_smash4_friends_probe.txt"
  echo.
)
rem 0181: zipped under a temporary name (.partial.zip) and renamed when done: a window closed mid-zip leaves no finished-looking zip
del "%LOGDIR%\%PFX%_logs.zip" >nul 2>nul
del "%LOGDIR%\%PFX%_logs.partial.zip" >nul 2>nul
powershell -NoProfile -Command "try { Get-ChildItem -LiteralPath '%LOGDIR%' -Filter '%PFX%_*' | Where-Object { $_.Extension -ne '.dmp' -and $_.Extension -ne '.zip' } | Compress-Archive -DestinationPath '%LOGDIR%\%PFX%_logs.partial.zip' -Force -ErrorAction Stop; Move-Item -LiteralPath '%LOGDIR%\%PFX%_logs.partial.zip' -Destination '%LOGDIR%\%PFX%_logs.zip' -Force -ErrorAction Stop } catch { exit 1 }" >nul 2>nul
if exist "%LOGDIR%\%PFX%_logs.zip" (
  echo Send this file: %LOGDIR%\%PFX%_logs.zip
  explorer /select,"%LOGDIR%\%PFX%_logs.zip"
) else (
  echo Couldn't zip the logs. Send the %PFX%_ files in %LOGDIR%.
)
echo Done.
pause
