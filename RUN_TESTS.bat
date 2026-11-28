@echo off
title PharmaStock AI - self check
cd /d "%~dp0"
".venv\Scripts\python.exe" -m pip install pytest==8.4.2 --quiet
".venv\Scripts\python.exe" -m pytest -q
pause
