@echo off
rem Sm4shEasyStageEditor: the window
cd /d "%~dp0"
where pyw >nul 2>nul && (start "" pyw -3 editor.py %*) || (start "" pythonw editor.py %*)
