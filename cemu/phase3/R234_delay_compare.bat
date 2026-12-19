@echo off
rem R234: the input delay compared on your own link. The user: "our rollback runs much smoother and with much less jitter when played
rem at 2 frames"; with Cemu-Poyo's optimizations (0228: more of a re-run pass's drawing skipped; 0229: the main loop's loop-top order)
rem rollbacks cost less, so: does capping Auto at 2 still matter, and is 1 now as smooth? Three runs, played the way you normally
rem play with a friend (the friend lobby, With Friends, over the normal iroh link, every setting as in normal play: Cemu's preset
rem and your own smash4_rollback.ini): 1 = Auto (today's default, 0145's rule: 2 up to a 146.7 ms round trip, 3 to 180 ms, ...),
rem 2 = a fixed 2, 3 = a fixed 1 (with 0143's late input, the number is the press-to-use). This bat adds nothing to normal play's
rem settings: the logs normal play writes already have every number the comparison reads (tools/rollback/delay_compare.py).
rem How: one Cemu session (recommended): the friend lobby's Delay box (0227, ZR / ZL, saved in smash4_net_delay.txt) sets each
rem match's delay from the next match, so the bat starts the session at Auto and tells you which box value to pick before each
rem match; the log records each match's delay on each PC. Each PC has its own delay (0220): BOTH players set the box, and each
rem match's log line says the other PC's delay too, so a mismatch shows. Or one Cemu start per run (if the box doesn't work for
rem you): this bat fixes the delay for that start (CEMU_SMASH4_NET_DELAY, and the same value in smash4_net_delay.txt for a Cemu
rem started from Steam). Your own Delay box setting is put back when Cemu closes. Put this file in the same folder as Cemu.exe (the
rem build with patches 0101 to 0233 or later) on both PCs and double-click it. The logs are copied as R234H_... (the room's host)
rem or R234J_... (the player who joins) and zipped for you to send; the originals stay where normal play keeps them.
rem 0226: played as normal: this bat doesn't set CEMU_SMASH4_PROBE2_OFF, so the on-screen debug text stays off as in normal play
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
rem Cemu must not be running: this bat sets the Delay box's file before Cemu starts and puts yours back after it closes
set "RUNNING="
tasklist /FI "IMAGENAME eq Cemu.exe" /NH 2>nul | find /I "Cemu.exe" >nul && set "RUNNING=1"
if defined RUNNING (
  echo Cemu is running. Close it first, then double-click this file again.
  pause
  exit /b 1
)
echo.
echo ================================================================================
echo  Smash 4 netplay, R234: the input delay compared ^(Auto, 2, 1^) on your own link
echo ================================================================================
echo.
echo Both players run this file on their own PC ^(send it to your friend: it goes next to their Cemu.exe^), with the same
echo choices but H / J. It changes nothing in how you play: the friend lobby, With Friends, every setting as in normal
echo play. It only sets the input delay for the test, and keeps the logs.
echo.
rem the zip's name only (H / J): the logs themselves say which PC hosted
choice /c HJ /n /m "Will you create the room (press H) or join your friend's room (press J)? "
if errorlevel 2 (set "ROLE=J") else (set "ROLE=H")
echo.
echo How to run the three delays:
echo   1 = all three in one Cemu session: one match at each, the lobby's Delay box changed between them ^(recommended^)
echo   2 = one Cemu start per delay ^(if the Delay box doesn't work for you^): you run this file three times
choice /c 12 /n /m "Press 1 or 2 (the same on both PCs): "
if errorlevel 2 goto :one_run
set "RUN=DELAYS"
set "FIXED="
goto :run_chosen
:one_run
choice /c 123 /n /m "Which run this time: Auto (press 1), a fixed 2 (press 2) or a fixed 1 (press 3)? The same on both PCs: "
if errorlevel 3 (set "RUN=D1" & set "FIXED=1") else if errorlevel 2 (set "RUN=D2" & set "FIXED=2") else (set "RUN=AUTO" & set "FIXED=")
:run_chosen
set "PFX=R234%ROLE%_%RUN%"
echo.
choice /c CS /n /m "Start Cemu.exe from here (press C), or start it from Steam yourself, for Steam Input (press S)? "
if errorlevel 2 (set "STEAM=1") else (set "STEAM=")
rem ---- the delay: nothing else of normal play's settings is set here ----
rem CEMU_SMASH4_NET_DELAY in Windows' own environment would fix the delay for every match (the box dimmed): cleared for a Cemu
rem started here; a Cemu started from Steam still gets it
if defined CEMU_SMASH4_NET_DELAY if defined STEAM (
  echo.
  echo WARNING: CEMU_SMASH4_NET_DELAY is set in Windows' own environment variables. A Cemu started from Steam takes it, and
  echo it fixes the delay for every match. Remove it there ^(Windows: "Edit the system environment variables"^), or close this
  echo window and run this file again with C.
)
set CEMU_SMASH4_NET_DELAY=
set CEMU_SMASH4_LOBBY_DELAY=
if defined FIXED set "CEMU_SMASH4_NET_DELAY=%FIXED%"
rem a CEMU_SMASH4_NET_DELAY line with a value in smash4_rollback.ini wins over the box and over this bat: every run would be the same
set "INIFIX="
if exist "%~dp0smash4_rollback.ini" findstr /R /I /C:"^ *CEMU_SMASH4_NET_DELAY *= *[0-9a-z]" "%~dp0smash4_rollback.ini" >nul 2>nul && set "INIFIX=1"
if defined INIFIX (
  echo.
  echo Your smash4_rollback.ini next to Cemu.exe has a CEMU_SMASH4_NET_DELAY line: it fixes the delay for every match, so
  echo the three runs would all be the same. For this test, delete that line ^(you can put it back afterwards^), then
  echo double-click this file again.
  pause
  exit /b 1
)
rem the Delay box turned off in smash4_rollback.ini (CEMU_SMASH4_LOBBY_DELAY=off / 0): the one-session way can't change the delay
set "BOXOFF="
if exist "%~dp0smash4_rollback.ini" findstr /R /I /C:"^ *CEMU_SMASH4_LOBBY_DELAY *= *0" /C:"^ *CEMU_SMASH4_LOBBY_DELAY *= *off" "%~dp0smash4_rollback.ini" >nul 2>nul && set "BOXOFF=1"
if defined BOXOFF if "%RUN%"=="DELAYS" (
  echo.
  echo Your smash4_rollback.ini next to Cemu.exe turns the lobby's Delay box off ^(CEMU_SMASH4_LOBBY_DELAY^). Delete that line
  echo for this test, or run this file again and press 2 ^(one Cemu start per delay^).
  pause
  exit /b 1
)
rem the Delay box's file (smash4_net_delay.txt, read when the game starts): yours kept as smash4_net_delay.txt.before_R234 (a copy
rem already there is from a run whose window was closed early: it is the one kept), "none" when you had none; this run's start value
set "DFILE=%LOGDIR%\smash4_net_delay.txt"
set "DKEEP=%LOGDIR%\smash4_net_delay.txt.before_R234"
if exist "%DKEEP%" goto :kept
if exist "%DFILE%" copy /Y "%DFILE%" "%DKEEP%" >nul
if exist "%DKEEP%" goto :kept
>"%DKEEP%" echo none
:kept
set "DSTART=auto"
if defined FIXED set "DSTART=%FIXED%"
>"%DFILE%" echo %DSTART%
rem the time the run starts: only the logs written after it are taken (Cemu moves the last session's logs to smash4_logs\sessions
rem at the game's start by itself, normal play's way; nothing of Cemu's own is set aside or renamed)
set "T0="
for /f %%T in ('powershell -NoProfile -Command "[DateTime]::UtcNow.Ticks" 2^>nul') do set "T0=%%T"
rem this bat's files from an earlier run of the same kind would be zipped with this one's: set aside
for %%D in ("%LOGDIR%\%PFX%_*") do move /Y "%%~fD" "%LOGDIR%\earlier_%%~nxD" >nul 2>nul
echo.
if "%RUN%"=="DELAYS" goto :say_session
if "%RUN%"=="AUTO" echo This run: Auto ^(today's default^) for every match of this Cemu start.
if defined FIXED echo This run: a fixed %FIXED% for every match of this Cemu start ^(the Delay box shows it; don't change it^).
echo Both of you: the same opponent, the same link ^(nothing else using the network, no VPN switched on or off^), the
echo same fighters, colours, stage and rules as in the other runs.
echo 1. Start Super Smash Bros. for Wii U. Online, With Friends: the host presses Create Room, the other player Joins it.
echo 2. The host sets the rules ^(for example Time, 3 minutes, items off^) and the stage ^(not Random^). Play one match, or
echo    more, each to its results.
echo 3. After each match both of you write down how smooth it looked ^(stutter, jitter, fighters jumping back, how often^)
echo    and how the controls felt ^(snappy or slow^). A mark out of 5 for each helps.
echo 4. Close Cemu ^(both of you^). Then run this file again for the next run, both of you choosing the same one, until
echo    Auto, 2 and 1 are done.
goto :said
:say_session
echo This run: Auto, then 2, then 1, one match each, in this one Cemu session.
echo Both of you: the same opponent, the same link ^(nothing else using the network, no VPN switched on or off^), the
echo same fighters, colours, stage and rules for all three matches.
echo 1. Start Super Smash Bros. for Wii U. Online, With Friends: the host presses Create Room, the other player Joins it.
echo 2. Match 1, Auto: in the room's character select the Delay box ^(at the top, between the back arrow and the rules^)
echo    shows Auto on both PCs: this file set it. The host sets the rules ^(for example Time, 3 minutes, items off^) and the
echo    stage ^(not Random^). Play the match to its results.
echo 3. Match 2, a fixed 2: back in the room's character select, BOTH of you press ZR twice: the box shows 2. Tell each
echo    other it does before the match starts. Play it.
echo 4. Match 3, a fixed 1: BOTH of you press ZL once: the box shows 1. Check with each other, then play it.
echo 5. After each match, before the next, both of you write down how smooth it looked ^(stutter, jitter, fighters jumping
echo    back, how often^) and how the controls felt ^(snappy or slow, against the match before^). A mark out of 5 for each helps.
echo 6. Close Cemu ^(both of you^).
echo The box counts from the next match: a press during a match waits for the next one. A Sudden Death is fine. More matches
echo are welcome, for example a second round the other way ^(1; then 2 with ZR once; then Auto with ZL twice^), as long as
echo both of you change the box together and write down which match was which.
:said
echo When Cemu closes, this window puts your own Delay box setting back and copies and zips the logs: leave it open.
echo.
if defined STEAM goto :steam
start "" /wait "%~dp0Cemu.exe"
goto :closed
:steam
echo Start Cemu from Steam now ^(the Cemu.exe in this folder^). This window waits for it.
:steam_wait_start
set "RUNNING="
tasklist /FI "IMAGENAME eq Cemu.exe" /NH 2>nul | find /I "Cemu.exe" >nul && set "RUNNING=1"
if not defined RUNNING (
  timeout /t 2 /nobreak >nul
  goto :steam_wait_start
)
echo Cemu is running. This window waits until it closes.
:steam_wait_end
timeout /t 3 /nobreak >nul
set "RUNNING="
tasklist /FI "IMAGENAME eq Cemu.exe" /NH 2>nul | find /I "Cemu.exe" >nul && set "RUNNING=1"
if defined RUNNING goto :steam_wait_end
:closed
rem your Delay box setting back (Cemu is closed: nothing writes the file now)
set "DK="
if exist "%DKEEP%" set /p DK=<"%DKEEP%"
if /I "%DK%"=="none" del "%DFILE%" >nul 2>nul
if /I not "%DK%"=="none" if exist "%DKEEP%" copy /Y "%DKEEP%" "%DFILE%" >nul
del "%DKEEP%" >nul 2>nul
echo Cemu closed. Your Delay box setting is back. Copying the logs in "%LOGDIR%" ^(%PFX%_^) ...
rem the logs written since this run started, copied (not moved: normal play's own session folders and Save logs keep them)
powershell -NoProfile -Command "$t = [long]$env:T0; Get-ChildItem -LiteralPath $env:LOGDIR -File | Where-Object { $_.Name -match '^(smash4_(probe(\.1)?\.log|checksums(\.1)?\.log|net_result\.txt|dump_.*\.bin|rbdiff_.*\.bin|gpuseq_.*\.txt)|log\.txt)$' -and $_.LastWriteTimeUtc.Ticks -ge $t } | ForEach-Object { $n = $env:PFX + '_' + $_.Name; Copy-Item -LiteralPath $_.FullName -Destination (Join-Path $env:LOGDIR $n) -Force; '  ' + $n }"
if not exist "%LOGDIR%\%PFX%_smash4_probe.log" echo   smash4_probe.log not found ^(was the game started?^)
echo.
if exist "%LOGDIR%\%PFX%_smash4_net_result.txt" (
  echo How the last netplay session went ^(%PFX%_smash4_net_result.txt^):
  type "%LOGDIR%\%PFX%_smash4_net_result.txt"
  echo.
)
rem the copies zipped under a temporary name (.partial.zip) renamed when done (0181), then deleted (the zip has them)
del "%LOGDIR%\%PFX%_logs.zip" >nul 2>nul
del "%LOGDIR%\%PFX%_logs.partial.zip" >nul 2>nul
powershell -NoProfile -Command "try { $z = Join-Path $env:LOGDIR ($env:PFX + '_logs.partial.zip'); Get-ChildItem -LiteralPath $env:LOGDIR -Filter ($env:PFX + '_*') | Where-Object { $_.Extension -ne '.zip' } | Compress-Archive -DestinationPath $z -Force -ErrorAction Stop; Move-Item -LiteralPath $z -Destination (Join-Path $env:LOGDIR ($env:PFX + '_logs.zip')) -Force -ErrorAction Stop; Get-ChildItem -LiteralPath $env:LOGDIR -Filter ($env:PFX + '_*') | Where-Object { $_.Extension -ne '.zip' } | Remove-Item -Force } catch { exit 1 }" >nul 2>nul
rem (the paths echoed outside a block and in quotes: a folder name with a bracket or an ampersand can't break the bat)
if exist "%LOGDIR%\%PFX%_logs.zip" goto :zipped
echo Couldn't zip the logs. Send the %PFX%_ files in "%LOGDIR%" and your notes.
goto :after_zip
:zipped
echo Send this file and your notes: "%LOGDIR%\%PFX%_logs.zip"
explorer /select,"%LOGDIR%\%PFX%_logs.zip"
:after_zip
if not "%RUN%"=="DELAYS" echo Next: run this file again for the next run ^(Auto, 2 and 1 each once^), both of you choosing the same.
echo Done.
pause
