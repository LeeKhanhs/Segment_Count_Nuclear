@echo off
echo ========================================
echo WSI Viewer - Starting Server
echo ========================================
echo.

REM Change to script directory
cd /d "%~dp0"

REM Check if venv exists
if not exist "venv\Scripts\python.exe" (
    echo [ERROR] Virtual environment not found!
    echo Please run: python -m venv venv
    pause
    exit /b 1
)

echo [*] Using venv Python...
echo.

REM Run Flask app
venv\Scripts\python.exe app.py

echo.
echo [*] Server stopped
pause

