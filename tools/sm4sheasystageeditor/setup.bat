@echo off
rem Sm4shEasyStageEditor: installs what the editor needs (PySide6 for the window, moderngl for the 3D view, numpy, Pillow,
rem unicorn: (1.14) the stages' own code run for their preview).
rem Needs Python 3.9 or later from python.org (tick "Add python.exe to PATH").
cd /d "%~dp0"
py -3 -m pip install --upgrade -r requirements.txt || python -m pip install --upgrade -r requirements.txt
if errorlevel 1 (echo. & echo Setup failed: is Python 3 installed and on PATH? & pause & exit /b 1)
echo.
echo Sm4shEasyStageEditor is ready: double-click run.bat
pause
