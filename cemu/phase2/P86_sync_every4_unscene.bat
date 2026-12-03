@echo off
rem Rollback phase 2, run 42, session P86: the sync test at full speed, forgotten instances taken out of the scenes: every 4th frame, go back 2 frames, Kongo Jungle 64 tape
rem Put this file in the same folder as the new Cemu.exe (the build with patches 0001 to 0048)
rem and double-click it. It starts Cemu with the test settings, waits for you to close Cemu, then renames
rem the logs to P86_... for you. Full steps: rollback-phase2.md, "Run 42".
setlocal
cd /d "%~dp0"
if not exist "Cemu.exe" (
  echo This file has to be in the same folder as Cemu.exe. Move it there and double-click it again.
  pause
  exit /b 1
)
set "LOGDIR=%APPDATA%\Cemu"
if exist "%~dp0portable\" set "LOGDIR=%~dp0portable"
if not exist "%LOGDIR%\tape_C8.bin" (
  echo tape_C8.bin isn't in Cemu's log folder. It's the tape C8_record.bat made in phase 1: put it back there.
  pause
  exit /b 1
)
if not exist "%LOGDIR%\P1_smash4_checksums.log" (
  echo P1_smash4_checksums.log isn't in Cemu's log folder. Run P1_truth.bat first: this session compares itself with it.
  pause
  exit /b 1
)
set CEMU_SMASH4_SEED=0x12345678
set CEMU_SMASH4_CLOCKSEED=0x9ABCDEF0
set CEMU_SMASH4_PROBE2_OFF=1
set CEMU_SMASH4_HASH_EVERY=0
set CEMU_SMASH4_TAPE=replay
set CEMU_SMASH4_TAPE_FILE=tape_C8.bin
set CEMU_SMASH4_CHECKSUM=1
rem the memory checksum (F lines) over the RNG only: the G lines decide, and the snapshot has its own checks
set CEMU_SMASH4_REGIONS=rng:0x105759C0:0x40
set CEMU_SMASH4_CHECKSUM_BLOCKS=0
set CEMU_SMASH4_DUMP_GAMEPLAY=1
set CEMU_SMASH4_GAMEPLAY_VALUES=60
if not exist "%LOGDIR%\P69_smash4_fxpages_s1_f1202.bin" (
  echo P69_smash4_fxpages_s1_f1202.bin isn't in Cemu's log folder. Keep P69's files there, or run P69's file again first: this session compares its memory with them.
  pause
  exit /b 1
)
if not exist "%LOGDIR%\P72_smash4_fxpages_s1_f1202.bin" (
  echo P72_smash4_fxpages_s1_f1202.bin isn't in Cemu's log folder. Keep P72's files there, or run P72's file again first: this session compares its memory with them.
  pause
  exit /b 1
)
set CEMU_SMASH4_RB=sync
set CEMU_SMASH4_RB_DEPTH=2
set CEMU_SMASH4_RB_EFFECTS=rewind
rem the fight's values on every frame, so a difference can be read field by field
set CEMU_SMASH4_GAMEPLAY_VALUES=1
set CEMU_SMASH4_CHECKSUM_REF=P1_smash4_checksums.log
rem the memory at the end of these frames hashed per 4 KB page and written to smash4_fxpages_s1_f....bin
set CEMU_SMASH4_FXDUMP=302,1202,2402,3602
rem pages that differ between P69 and P72 (two runs without rollbacks) are noise: not written
set CEMU_SMASH4_FXDUMP_MASK=P69_,P72_
rem the effect library's, the effect heap's and the camera's words at every frame, in smash4_checksums.log (FW lines)
set CEMU_SMASH4_FXWORDS=default
rem the pages that differ from P69's at the same frame, besides the noise: counted, named and written whole
set CEMU_SMASH4_FXDUMP_REF=P69_
rem a rollback every 4th frame: the game keeps its speed, so effects and the picture can be judged
set CEMU_SMASH4_RB_EVERY=4
rem the draws' vertex buffers in the effect heap and the rendering area followed: bytes unchanged frame after frame are counted
set CEMU_SMASH4_DRAWTRACK=all
rem every draw of one frame after these frames written to smash4_draws_s1_f....txt, to compare with the run without rollbacks
set CEMU_SMASH4_DRAWREC=1202,2402,3602
rem 0046 and 0048 are on by default: forgotten render data torn down before a restore, its instances taken out of the scenes first
rem 0047: after each draw record, the words in memory pointing at its uniform blocks and objects, written to smash4_refs_s1_f....txt
set CEMU_SMASH4_DRAWREFS=1
echo.
echo Session P86: the sync test at full speed, forgotten instances taken out of the scenes: every 4th frame, go back 2 frames, Kongo Jungle 64 tape
echo Set up the same match as in C8: Smash, 1 minute timed, items off, Kongo Jungle 64, you as DK vs a level 9 CPU Mario.
echo Once the match starts, don't touch the controller. Let it play through the victory screen and the results
echo (if it stays on a results screen, press A to go on) back to the main menu, wait about a minute there, then close Cemu.
echo This window renames the logs when Cemu closes: leave it open.
echo.
rem dumps left from an earlier session would be taken for this one's: set them aside
for %%D in ("%LOGDIR%\smash4_dump_*.bin" "%LOGDIR%\smash4_rbdiff_*.bin" "%LOGDIR%\smash4_crash_*.dmp" "%LOGDIR%\smash4_fxpages_*.bin" "%LOGDIR%\smash4_draws_*.txt" "%LOGDIR%\smash4_refs_*.txt") do move /Y "%%~fD" "%LOGDIR%\earlier_%%~nxD" >nul
start "" /wait "%~dp0Cemu.exe"
echo Cemu closed. Renaming the logs in %LOGDIR% ...
for %%F in (smash4_probe.log smash4_checksums.log log.txt) do (
  if exist "%LOGDIR%\%%F" (
    move /Y "%LOGDIR%\%%F" "%LOGDIR%\P86_%%F" >nul
    echo   P86_%%F
  ) else (
    echo   %%F not found
  )
)
for %%D in ("%LOGDIR%\smash4_dump_*.bin" "%LOGDIR%\smash4_rbdiff_*.bin" "%LOGDIR%\smash4_crash_*.dmp" "%LOGDIR%\smash4_fxpages_*.bin" "%LOGDIR%\smash4_draws_*.txt" "%LOGDIR%\smash4_refs_*.txt") do (
  move /Y "%%~fD" "%LOGDIR%\P86_%%~nxD" >nul
  echo   P86_%%~nxD
)
echo.
echo Done. Next: P87_baseline_scenes.bat, the match without rollbacks, its draws and the scenes counted the same way.
echo The files are in %LOGDIR%
pause
