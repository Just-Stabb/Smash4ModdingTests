@echo off
rem The With Friends room on two PCs (F6, patch 0183; docs/with-friends-piggyback.md 18): the game's own Online menu -> With Friends,
rem over our iroh link. This PC JOINS: it pastes the host's invite code and Joins the host in the With Friends list. Both PCs start their F6 bat (one F6_host.bat, one F6_join.bat). When the game starts, Cemu's
rem "Netplay room" window opens: the host's shows an invite code (already on the clipboard), which the other player pastes into theirs.
rem Then the host presses ONLINE, With Friends, Create Room; the guest presses ONLINE, With Friends and Joins the host in the list.
rem Cemu is kept offline for this run whatever online files or account it has: no Nintendo or Pretendo server is contacted, and every
rem network call the game tries is refused on your PC and logged; only the two Cemus talk, over the invite code's link. Put this file
rem next to the new Cemu.exe (the build with patches 0101 to 0183). When Cemu closes the logs are renamed F6J_... and zipped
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
rem no F2 - F4 netplay: nothing from those bats
set CEMU_SMASH4_NET=
set CEMU_SMASH4_NET_TRANSPORT=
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
echo 4. Each of you: write down what your screen shows: your own panel and name, the other player's panel and name, any
echo    message or error code. Wait about 30 seconds in the room. Then close Cemu ^(both of you^).
echo    The bottom of the Cemu window shows "Friends probe: ..." lines on the way.
echo This window renames and zips the logs when Cemu closes: leave it open.
echo.
for %%D in ("%LOGDIR%\smash4_friends_probe.txt" "%LOGDIR%\%PFX%_*") do move /Y "%%~fD" "%LOGDIR%\earlier_%%~nxD" >nul 2>nul
start "" /wait "%~dp0Cemu.exe"
echo Cemu closed. Renaming the logs in %LOGDIR% ^(%PFX%_^) ...
for %%F in (smash4_probe.log log.txt smash4_friends_probe.txt) do (
  if exist "%LOGDIR%\%%F" (
    move /Y "%LOGDIR%\%%F" "%LOGDIR%\%PFX%_%%F" >nul
    echo   %PFX%_%%F
  ) else (
    echo   %%F not found
  )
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
