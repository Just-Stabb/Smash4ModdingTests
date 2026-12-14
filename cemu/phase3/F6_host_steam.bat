@echo off
rem The With Friends room on two PCs (F6) with Cemu started from Steam, so a controller that only works through Steam Input works
rem (patch 0207). This PC HOSTS. It runs F6_host.bat with "steam": the same name question, the same settings and the same logs
rem (renamed F6H_... and zipped when Cemu closes), but this window doesn't start Cemu itself. It writes the settings to
rem smash4_rollback.ini next to Cemu.exe, tells you when to start Cemu from Steam, waits for it, and deletes that file when Cemu
rem closes (so a Cemu started on its own later isn't in the room mode). Add this folder's Cemu.exe to Steam once first
rem (friend-beta-guide.txt, "Using Steam Input"). The other PC can use F6_host.bat / F6_join.bat or its own _steam bat: the same room.
rem It needs the Cemu.exe of the same kit (patch 0207 or newer: older ones don't take the room's level from that file).
if not exist "%~dp0F6_host.bat" (
  echo F6_host_steam.bat needs F6_host.bat next to it ^(both are in the kit^). Put both in the folder with Cemu.exe.
  pause
  exit /b 1
)
call "%~dp0F6_host.bat" steam
