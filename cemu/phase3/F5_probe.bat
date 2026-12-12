@echo off
rem The With Friends probe (F5, patch 0168; docs/with-friends-piggyback.md 10): one PC, no second player, no netplay. It shows how far
rem the game's OWN Online menu -> With Friends screens get in an offline Cemu, so we can choose between making those real screens work
rem over our netplay link and building our own room on the Online select. Nothing is made to work: you will see the game's own errors.
rem Cemu is kept offline for this run whatever online files or account it has: no Nintendo or Pretendo server is contacted, and every
rem network call the game tries is refused on your PC and logged. Put this file next to the new Cemu.exe (the build with patches 0101 to
rem 0180). It asks which pass: 1 (the first: logging only), 2 (the second: the login trick), 3 (the third, patch 0172: the game's
rem network tasks given the results an offline console gets, a made-up profile for you and a made-up friend to join), 4 (the fourth,
rem patch 0176: pass 3 with the friend list's network start given success, every call into the game's Pia code logged), 5 (the
rem fifth, patch 0179: pass 4 with Create Room's and Join's first network step, Referee, answered where the game reads it, and every
rem step after it logged) or 6 (the sixth, patch 0180: pass 5 with Create Room opening the game's own room with only you in it, every
rem message the room tries to send logged and kept on this PC). When Cemu closes the logs are renamed (F5_ for pass 1, F5L2_ for pass
rem 2, F5L3_ for pass 3, F5L4_ for pass 4, F5L5_ for pass 5, F5L6_ for pass 6) and zipped (F5_logs.zip / F5L2_logs.zip / F5L3_logs.zip /
rem F5L4_logs.zip / F5L5_logs.zip / F5L6_logs.zip) for you to send.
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
  echo Close that Cemu first ^(the probe runs on its own, without netplay^).
  echo If no F4.bat is running, delete smash4_net_f4.lock in that folder and try again.
  pause
  exit /b 1
)
echo.
echo ================================================================================
echo  Smash 4: the With Friends probe ^(F5^), one PC, no netplay
echo ================================================================================
echo.
echo Which pass?
echo   1 = the first pass: the game's own Online menu, everything logged ^(start with this one^)
echo   2 = the second pass: the same with the login trick ^(how far the friend list, Create Room and Join get^)
echo   3 = the third pass: past where pass 2 stopped, with a made-up friend to join ^(send this one after pass 2^)
echo   4 = the fourth pass: past where pass 3 stopped, the friend list kept open ^(send this one after pass 3^)
echo   5 = the fifth pass: past where pass 4 stopped, Create Room and Join one step further ^(send this one after pass 4^)
echo   6 = the sixth pass: Create Room opens the game's own room with only you in it ^(send this one after pass 5^)
choice /c 123456 /n /m "Press 1, 2, 3, 4, 5 or 6: "
set "LEVEL=1"
if errorlevel 2 set "LEVEL=2"
if errorlevel 3 set "LEVEL=3"
if errorlevel 4 set "LEVEL=4"
if errorlevel 5 set "LEVEL=5"
if errorlevel 6 set "LEVEL=6"
set "PFX=F5"
if "%LEVEL%"=="2" set "PFX=F5L2"
if "%LEVEL%"=="3" set "PFX=F5L3"
if "%LEVEL%"=="4" set "PFX=F5L4"
if "%LEVEL%"=="5" set "PFX=F5L5"
if "%LEVEL%"=="6" set "PFX=F5L6"
rem ---- the probe's settings: only these lines (no settings file next to Cemu.exe is read) ----
set "CEMU_SMASH4_INI=%~dp0F5_no_settings_file.ini"
set CEMU_SMASH4_PROBE2_OFF=1
set CEMU_SMASH4_HASH_EVERY=0
rem 0168: the probe. Cemu offline from its start (no online account, no token), the game's network calls refused and logged; the main
rem menu's Online button is the game's own (Nintendo Network prompt, the Online menu, With Friends); the screens, the game's network
rem tasks and their results, its popups, the With Friends room's state and the account / friend / network calls written to the log
set CEMU_SMASH4_NET_FRIENDS_PROBE=%LEVEL%
rem a network task still running after this many seconds ends with an error (the game's own error path: the probe never hangs)
set CEMU_SMASH4_NET_FRIENDS_PROBE_TIMEOUT=45
rem pass 2: tasks that need Nintendo Network's game server stop with an error instead of running (stop); run lets them run
set CEMU_SMASH4_NET_FRIENDS_PROBE_TASKS=stop
rem pass 3 (0172): nothing happening for this many seconds while the game waits on something: the probe takes the game's own error
rem way back to the main menu (it never hangs). Your made-up profile's id is kept in smash4_net_fake_id.txt next to Cemu's settings
rem (a random number, not your account's); CEMU_SMASH4_NET_NAME, if you set it before running this file, is your made-up name (else
rem your Mii's name stays)
set CEMU_SMASH4_NET_FRIENDS_PROBE_IDLE=30
rem pass 4 (0176): the friend list's network start (InetStart) given success without starting anything (Cemu stays offline); every
rem call into the game's Pia code is logged, and one that would read an object that was never made gets that function's own failure
rem answer instead
rem pass 5 (0179): pass 4, and Referee (the first network step Create Room and Join take after the friend list) answered where the
rem game reads its result, so the game goes on to its matchmaking step; every network step after it is logged (who asked for it,
rem where the game reads its result) and stopped as before. Cemu still stays offline
rem pass 6 (0180): pass 5, and Create Room's matchmaking step answered with success, with what a room's host alone in it needs written
rem where the game reads it (you as the host, your made-up id as your station), so the game should open its own room (the With
rem Friends character select) with only you in it. Every message the room tries to send is logged and kept on this PC (no other PC,
rem nothing connected). Join still stops with the game's error (there is no host on one PC). Cemu still stays offline
rem no netplay: nothing from the F2 - F4 bats
set CEMU_SMASH4_NET=
set CEMU_SMASH4_NET_TRANSPORT=
set CEMU_SMASH4_NET_ENTRY=
set CEMU_SMASH4_NET_ROOM=
set CEMU_SMASH4_NET_CODE=
set CEMU_SMASH4_NET_SIM=
set CEMU_SMASH4_NET_REPLAY=
set CEMU_SMASH4_TAPE=
set CEMU_SMASH4_TAPE_FILE=
set CEMU_SMASH4_CHECKSUM_REF=
echo.
echo Pass %LEVEL%. In the Cemu window that opens now:
echo 1. Start Super Smash Bros. for Wii U. On the main menu press ONLINE.
echo    Cemu stays offline: nothing leaves this PC. The bottom of the Cemu window shows "Friends probe: ..." lines
echo    ^(the screen reached, where it stopped^).
echo 2. If the game asks to connect to Nintendo Network, press OK ^(yes^). Note any error code it shows ^(like 102-1021^).
if "%LEVEL%"=="3" goto steps3
if "%LEVEL%"=="4" goto steps4
if "%LEVEL%"=="5" goto steps5
if "%LEVEL%"=="6" goto steps6
echo 3. If you reach the Online menu: press With Friends. If a friend list shows: try Create Room, then go back and try
echo    Join ^(any entry^). Press OK on every error, wait up to a minute on any "please wait".
goto stepsend
:steps3
echo 3. If you reach the Online menu: press With Friends. Look at the friend list: a made-up friend called "Net friend"
echo    should be there. Try Create Room. Then go back and Join "Net friend". Press OK on every error, wait up to a
echo    minute on any "please wait": if nothing happens for 30 seconds the probe takes the game back by itself.
goto stepsend
:steps4
echo 3. If you reach the Online menu: press With Friends. The friend list with "Net friend" should now stay open ^(no
echo    error straight away^). Join "Net friend". Then go back and try Create Room. Press OK on every error, wait up to
echo    a minute on any "please wait": if nothing happens for 30 seconds the probe takes the game back by itself.
echo    Coming back to the Online menu is fine: the probe keeps going until the MAIN menu.
goto stepsend
:steps5
echo 3. If you reach the Online menu: press With Friends. Join "Net friend" and note what the game shows next ^(a message,
echo    an error code, a new screen^). Then go back and try Create Room the same way. Press OK on every error, wait up to
echo    a minute on any "please wait": if nothing happens for 30 seconds the probe takes the game back by itself.
echo    Coming back to the Online menu is fine: the probe keeps going until the MAIN menu.
goto stepsend
:steps6
echo 3. If you reach the Online menu: press With Friends, then Create Room. The room ^(the With Friends character
echo    select^) should open with only you in it. Note what it shows: your panel and name, the other places, any
echo    message or error code, and whether you can pick a fighter. Wait about 20 seconds in it.
echo    Then back out of the room ^(B / Back^) and note what the game shows on the way out ^(a message, an error
echo    code, the screen it goes back to^). Then try Join "Net friend" once: it should give the game's error; note
echo    the error code. Press OK on every error. Coming back to the Online menu is fine: the probe keeps going until
echo    the MAIN menu.
:stepsend
echo 4. Whenever it stops, it comes back to the main menu by itself ^(or after the game's error^) and Cemu shows
echo    "Friends probe: back at the main menu: got as far as ...". Then close Cemu.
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
