@echo off
rem Rollback phase 2, run 58: every session of the run, one after another, by itself; then one zip to send.
rem Put every file of the run next to the new Cemu.exe - the build with patches 0001 to 0064 - and double-click this one.
rem The first time it needs you for about 3 minutes, to set up the match once while the menus are recorded; after
rem that nothing needs you. Full steps: rollback-phase2.md, "Run 58".
setlocal
cd /d "%~dp0"
if not exist "Cemu.exe" (
  echo This file has to be in the same folder as Cemu.exe. Move every file of the run there and double-click it again.
  pause
  exit /b 1
)
set "LOGDIR=%APPDATA%\Cemu"
if exist "%~dp0portable\" set "LOGDIR=%~dp0portable"
for %%B in (smash4_auto.ps1 P149_reference_and_menus.bat P150_sync_every4_depth4_speed.bat P151_sync_every4_depth4_speed_old.bat P152_mispredict4_speed.bat P153_sync_every4_depth4_effects.bat P154_sync_every4_depth4_dust_check.bat) do (
  if not exist "%~dp0%%B" (
    echo %%B isn't next to Cemu.exe. Unzip every file of the run there, then double-click RUN58.bat again.
    pause
    exit /b 1
  )
)
if not exist "%LOGDIR%\tape_C8.bin" (
  echo tape_C8.bin isn't in Cemu's log folder. It's the tape C8_record.bat made in phase 1: put it back there.
  pause
  exit /b 1
)
if not exist "%LOGDIR%\P1_smash4_checksums.log" (
  echo P1_smash4_checksums.log isn't in Cemu's log folder. Run P1_truth.bat first: every session compares itself with it.
  pause
  exit /b 1
)
rem the game: found once, remembered in the log folder
set "S4GAME="
if exist "%LOGDIR%\smash4_game.txt" set /p S4GAME=<"%LOGDIR%\smash4_game.txt"
if defined S4GAME if not exist "%S4GAME%" set "S4GAME="
if not defined S4GAME for /f "usebackq delims=" %%G in (`powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0smash4_auto.ps1" -Mode FindGame -LogDir "%LOGDIR%" -CemuDir "%~dp0."`) do set "S4GAME=%%G"
if defined S4GAME goto havegame
echo Smash 4 wasn't found in Cemu's folders. Drag its cross_f.rpx file - in the game's code folder - onto this window,
echo then press Enter.
set /p "S4GAME=cross_f.rpx: "
set "S4GAME=%S4GAME:"=%"
if not exist "%S4GAME%" (
  echo That file isn't there. Double-click RUN58.bat again.
  pause
  exit /b 1
)
:havegame
> "%LOGDIR%\smash4_game.txt" echo %S4GAME%
echo The game: %S4GAME%
set "S4AUTO=1"
set "S4SUM=%LOGDIR%\run58_summary.txt"
> "%S4SUM%" echo Run 58, %DATE% %TIME%
set "S4REC="
if not exist "%LOGDIR%\menutape_C8.bin" set "S4REC=1"
if defined S4REC goto record
call :session P149 P149_reference_and_menus.bat
goto rest
:record
echo.
echo ============================================================================================================
echo FIRST, ONCE - about 3 minutes with you at the PC: the menus are recorded, so every later session starts by itself.
echo Cemu starts the game by itself. Set up the C8 match by hand: Smash, 1 minute timed, items off, Kongo Jungle 64,
echo you as DK vs a level 9 CPU Mario. If the rules already say 1 minute timed and items off, don't open the rules.
echo Go calmly: after each new screen appears, wait 2 seconds before pressing anything, and press each button once.
echo Once the match starts, don't touch the controller. After it, if a results screen stays up, press A once to go on.
echo Then leave it: Cemu closes by itself about 2 minutes after the match. Everything after that runs without you.
echo ============================================================================================================
pause
call P149_reference_and_menus.bat record
set "S4RC=%errorlevel%"
if not exist "%LOGDIR%\menutape_C8.bin" set "S4RC=1"
if exist "%LOGDIR%\menutape_C8.bin" for %%F in ("%LOGDIR%\menutape_C8.bin") do if %%~zF LSS 100 set "S4RC=1"
if "%S4RC%"=="0" (
  >> "%S4SUM%" echo P149: by hand, the menus recorded: OK
  copy /Y "%LOGDIR%\menutape_C8.bin" "%LOGDIR%\P149_menutape_C8.bin" >nul
  goto rest
)
>> "%S4SUM%" echo P149: by hand, the menus recorded: FAILED - see P149_smash4_done.txt
if exist "%LOGDIR%\menutape_C8.bin" move /Y "%LOGDIR%\menutape_C8.bin" "%LOGDIR%\P149failed_menutape_C8.bin" >nul
set "S4AUTO=0"
echo The recording didn't finish as it should: the rest of the run needs you, one session at a time.
:rest
call :session P150 P150_sync_every4_depth4_speed.bat
call :session P151 P151_sync_every4_depth4_speed_old.bat
call :session P152 P152_mispredict4_speed.bat
call :session P153 P153_sync_every4_depth4_effects.bat
call :session P154 P154_sync_every4_depth4_dust_check.bat
echo.
echo Zipping the run's files ...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0smash4_auto.ps1" -Mode Zip -LogDir "%LOGDIR%" -Dest "%~dp0Run58_results.zip" -Prefixes "P149,P150,P151,P152,P153,P154" -Extra "run58_summary.txt"
echo.
type "%S4SUM%"
echo.
if not exist "%~dp0Run58_results.zip" goto nozip
echo Done. Send this one file: %~dp0Run58_results.zip
pause
exit /b 0
:nozip
echo Done, but the zip wasn't made. Zip every P149_ to P154_ file in %LOGDIR% and send them.
pause
exit /b 0

:session
rem %1 the session, %2 its file: unattended while that works, else by hand
if not "%S4AUTO%"=="1" goto byhand
call "%~2" auto
if not errorlevel 1 (
  >> "%S4SUM%" echo %~1: automatic: OK
  goto :eof
)
>> "%S4SUM%" echo %~1: automatic: FAILED - see %~1failed_smash4_done.txt; run again by hand
for %%F in ("%LOGDIR%\%~1_*") do move /Y "%%~fF" "%LOGDIR%\%~1failed_%%~nxF" >nul
set "S4AUTO=0"
echo.
echo ============================================================================================================
echo The automatic start didn't work for %~1. From here each session needs you: when Cemu opens, start the game,
echo set up the match as written, and close Cemu when the session says so. The window says the steps.
echo ============================================================================================================
:byhand
call "%~2"
>> "%S4SUM%" echo %~1: by hand
goto :eof
