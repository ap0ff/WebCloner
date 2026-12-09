@echo off
cd /d "%~dp0"

set "PYTHON=py -3"
py -3 --version >nul 2>&1
if errorlevel 1 (
    set "PYTHON=python"
    python --version >nul 2>&1
)
if errorlevel 1 (
    echo Python was not found. Install Python from https://www.python.org/downloads/
    echo During setup, check "Add python.exe to PATH", then try again.
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo Setting up WebCloner for the first time...
    %PYTHON% -m venv .venv
    if errorlevel 1 goto failed
)

if not exist ".venv\packages.ready" (
    echo Installing WebCloner's required packages...
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
    if errorlevel 1 goto failed
    echo ready>.venv\packages.ready
)

echo Starting WebCloner...
".venv\Scripts\python.exe" ap0fCloner.py
if errorlevel 1 goto failed
exit /b 0

:failed
echo.
echo WebCloner could not start. Check that Python is installed and the internet is working.
pause
exit /b 1
