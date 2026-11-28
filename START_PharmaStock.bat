@echo off
title PharmaStock AI
cd /d "%~dp0"
echo ============================================
echo   PharmaStock AI - starting on this laptop
echo ============================================

if not exist ".venv\Scripts\python.exe" (
    echo First run: setting up (needs internet and about 500 MB free space, 2-5 minutes^)...
    py -3.12 -m venv .venv
    if errorlevel 1 (
        echo.
        echo Python 3.12 was not found. Install it from python.org, tick "Add to PATH", then try again.
        pause
        exit /b 1
    )
    ".venv\Scripts\python.exe" -m pip install --upgrade pip --quiet
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt --quiet
    if errorlevel 1 (
        echo Install failed - check internet and free disk space, then try again.
        pause
        exit /b 1
    )
)

rem Local mode: no password needed on your own laptop. Only this laptop can open it.
set PHARMASTOCK_LOCAL=1
echo Opening in your browser... keep this window open while you use the app.
".venv\Scripts\python.exe" -m streamlit run app.py --server.address 127.0.0.1 --server.headless false
pause
