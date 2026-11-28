@echo off
title PharmaStock AI - set online password
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo Please double-click START_PharmaStock.bat once first, then run this again.
    pause
    exit /b 1
)
".venv\Scripts\python.exe" set_password.py
pause
