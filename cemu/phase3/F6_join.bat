@echo off
rem The With Friends room on two PCs (F6, patch 0183; docs/with-friends-piggyback.md 18): the game's own Online menu -> With Friends,
rem over our iroh link. This PC JOINS: it pastes the host's invite code and Joins the host in the With Friends list. Both PCs start their F6 bat (one F6_host.bat, one F6_join.bat). When the game starts, Cemu's
rem "Netplay room" window opens: the host's shows an invite code (already on the clipboard), which the other player pastes into theirs.
rem Then the host presses ONLINE, With Friends, Create Room; the guest presses ONLINE, With Friends and Joins the host in the list.
rem Cemu is kept offline for this run whatever online files or account it has: no Nintendo or Pretendo server is contacted, and every
rem network call the game tries is refused on your PC and logged; only the two Cemus talk, over the invite code's link. Put this file
rem next to the new Cemu.exe (the build with patches 0101 to 0189). When Cemu closes the logs are renamed F6J_... and zipped
rem (F6J_logs.zip) for you to send.
rem 0207: F6_join_steam.bat runs this file with "steam": the same, but Cemu.exe is started from Steam (Steam Input), not by this window
rem (friend-beta-guide.txt, "Using Steam Input").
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
rem 0207: "F6_join.bat steam" (what F6_join_steam.bat runs): Cemu.exe started from Steam instead of by this window, so Steam Input
rem reaches it. All else is the same; the settings below go to smash4_rollback.ini next to Cemu.exe (a Cemu that Steam starts gets
rem nothing from this window's environment; Cemu 0207 reads every one of them from that file), removed when Cemu closes
set "S4STEAM="
if /i "%~1"=="steam" set "S4STEAM=1"
set "S4INI=%~dp0smash4_rollback.ini"
set "S4INIBAK=%~dp0smash4_rollback.ini.before_steam"
rem a settings file an earlier Steam run left (its window closed before Cemu did) is removed now, while no Cemu runs (a file of yours
rem it set aside put back); the normal run doesn't read that file (CEMU_SMASH4_INI below), but a Cemu started on its own would
tasklist /fi "imagename eq Cemu.exe" /nh 2>nul | findstr /i /c:"Cemu.exe" >nul
if errorlevel 1 call :steam_restore
echo.
echo ================================================================================
echo  Smash 4: the With Friends room on two PCs ^(F6^): YOU JOIN
if defined S4STEAM echo  Cemu from Steam ^(Steam Input^): this window writes the settings, then asks you to start Cemu from Steam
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
rem 0207: a Cemu setting Windows itself has (System > Environment Variables) also reaches a Cemu that Steam starts, over the file's
set "S4GLOBAL="
if defined S4STEAM for /f "delims==" %%V in ('2^>nul set CEMU_SMASH4_') do set "S4GLOBAL=%%V"
rem ---- the probe's settings: only these lines (no settings file next to Cemu.exe is read; 0207's Steam run: these written to it) ----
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
if defined S4STEAM echo ^(Steam: Cemu opens when you start it from Steam; this window says when, after these steps^)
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
if defined S4STEAM goto steam_start
start "" /wait "%~dp0Cemu.exe"
:cemu_closed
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

exit /b 0

rem ---- 0207: the Steam run (F6_join_steam.bat): Cemu.exe started from Steam, the settings in smash4_rollback.ini next to it ----
:steam_start
rem Cemu has to start after the file is written: it reads it at its start (the room's offline mode is decided then) and at the game's
tasklist /fi "imagename eq Cemu.exe" /nh 2>nul | findstr /i /c:"Cemu.exe" >nul
if errorlevel 1 goto steam_write
echo.
echo Cemu is running already. Close it ^(every Cemu window^): it has to start after this window writes the settings.
choice /c RQ /n /m "Press R when Cemu is closed, or Q to stop: "
if errorlevel 2 goto steam_quit
goto steam_start
:steam_write
rem a smash4_rollback.ini of yours (not written by an F6 window) is set aside as smash4_rollback.ini.before_steam, put back when Cemu closes
if not exist "%S4INI%" goto steam_write_file
findstr /b /c:"# F6 Steam" "%S4INI%" >nul 2>nul
if not errorlevel 1 goto steam_write_file
if exist "%S4INIBAK%" goto steam_two_files
move /Y "%S4INI%" "%S4INIBAK%" >nul
echo Your own smash4_rollback.ini is set aside as smash4_rollback.ini.before_steam: it is put back when Cemu closes.
:steam_write_file
rem the file: this window's CEMU_SMASH4_ settings as cmd lists them (NAME=value, the empty ones left out: as unset), but CEMU_SMASH4_INI
rem (the normal run's "no settings file"); a comment line first with this run's token (which Cemu read it: checked below). The
rem redirections first: no space after the prefix reaches set
set "S4TOKEN=%RANDOM%%RANDOM%%RANDOM%"
> "%S4INI%" echo # F6 Steam run %S4TOKEN%: written by %~nx0 for a Cemu started from Steam. This window deletes it when Cemu closes.
>> "%S4INI%" echo # Left here with no F6 window open? Delete it: else a Cemu started on its own opens in the F6 room mode.
>"%S4INI%.part" set CEMU_SMASH4_
findstr /v /b /i /c:"CEMU_SMASH4_INI=" "%S4INI%.part" >> "%S4INI%"
del "%S4INI%.part" >nul 2>nul
findstr /b /c:"CEMU_SMASH4_NET_FRIENDS_PROBE=7" "%S4INI%" >nul 2>nul
if errorlevel 1 goto steam_cant_write
echo.
echo ================================================================================
echo  NOW START CEMU FROM STEAM
echo ================================================================================
echo This window wrote the settings for this run to smash4_rollback.ini next to Cemu.exe. Start Cemu from Steam now
echo ^(your Steam shortcut to it^). Steam has to start THIS Cemu.exe:
echo   "%~dp0Cemu.exe"
if defined S4GLOBAL echo Note: Windows itself has a Cemu setting ^(%S4GLOBAL%, System ^> Environment Variables^). A Cemu started from Steam takes it instead of this window's: remove it there if the room acts oddly.
echo Waiting for Cemu to start ... ^(press Q to stop waiting: the settings file is removed^)
:steam_wait
tasklist /fi "imagename eq Cemu.exe" /nh 2>nul | findstr /i /c:"Cemu.exe" >nul
if not errorlevel 1 goto steam_started
choice /c QW /n /t 2 /d W >nul
if errorlevel 2 goto steam_wait
tasklist /fi "imagename eq Cemu.exe" /nh 2>nul | findstr /i /c:"Cemu.exe" >nul
if not errorlevel 1 goto steam_started
goto steam_quit
:steam_started
rem which Cemu.exe started: the right one has this run's file next to it (its path read with PowerShell, as the zip below; none read:
rem not checked)
set "S4RUN="
for /f "usebackq delims=" %%P in (`powershell -NoProfile -Command "Get-Process -Name Cemu -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty Path" 2^>nul`) do set "S4RUN=%%P"
if not defined S4RUN goto steam_unchecked
set "S4RUNDIR="
for %%D in ("%S4RUN%") do set "S4RUNDIR=%%~dpD"
findstr /b /c:"# F6 Steam run %S4TOKEN%" "%S4RUNDIR%smash4_rollback.ini" >nul 2>nul
if not errorlevel 1 goto steam_playing
echo.
echo The Cemu that started is NOT the one next to this window:
echo   started:  "%S4RUN%"
echo   expected: "%~dp0Cemu.exe"
echo That Cemu doesn't read this window's settings ^(no netplay room^). Close it. Then in Steam right-click your Cemu shortcut,
echo Properties: set TARGET to the expected Cemu.exe above and START IN to its folder, and start it from Steam again.
echo Waiting for that Cemu to close ... ^(press Q to stop: the settings file is removed^)
:steam_wrong
choice /c QW /n /t 2 /d W >nul
if not errorlevel 2 goto steam_quit
tasklist /fi "imagename eq Cemu.exe" /nh 2>nul | findstr /i /c:"Cemu.exe" >nul
if not errorlevel 1 goto steam_wrong
echo It closed. Start the right Cemu from Steam now ^(press Q to stop waiting^).
goto steam_wait
:steam_unchecked
echo Cemu started ^(this window couldn't check which Cemu.exe it is: Steam's shortcut must be the Cemu.exe above^).
:steam_playing
echo.
echo Cemu started. Play now ^(the steps above^). When you close Cemu this window removes smash4_rollback.ini, then renames
echo and zips the logs: leave it open.
:steam_play
ping -n 3 127.0.0.1 >nul
tasklist /fi "imagename eq Cemu.exe" /nh 2>nul | findstr /i /c:"Cemu.exe" >nul
if not errorlevel 1 goto steam_play
call :steam_restore
goto cemu_closed
:steam_two_files
echo.
echo Next to Cemu.exe there are both smash4_rollback.ini and smash4_rollback.ini.before_steam ^(a file of yours an earlier
echo Steam run set aside^). Keep the one you want as smash4_rollback.ini, delete the other, then run this again.
pause
exit /b 1
:steam_cant_write
echo.
echo Couldn't write smash4_rollback.ini next to Cemu.exe ^(a folder Windows doesn't let you write to?^). Put the kit in a
echo folder of yours ^(Documents, Desktop^) and try again.
call :steam_restore
pause
exit /b 1
:steam_quit
call :steam_restore
echo.
echo Stopped. No settings file of this window's is left next to Cemu.exe.
pause
exit /b 1

rem 0207: an F6 Steam run's smash4_rollback.ini (its first line "# F6 Steam") removed and a file of yours it set aside put back
:steam_restore
if not exist "%S4INI%" goto steam_restore_bak
findstr /b /c:"# F6 Steam" "%S4INI%" >nul 2>nul
if errorlevel 1 goto :eof
del "%S4INI%" >nul 2>nul
if exist "%S4INI%" echo Couldn't delete smash4_rollback.ini next to Cemu.exe: delete it yourself ^(else Cemu always starts in the F6 room mode^).
:steam_restore_bak
if exist "%S4INI%" goto :eof
if not exist "%S4INIBAK%" goto :eof
move /Y "%S4INIBAK%" "%S4INI%" >nul
echo Your own smash4_rollback.ini is back next to Cemu.exe.
goto :eof
