@echo off
REM WSI Viewer Application - Windows Batch Script
REM Quick start script for Windows

echo ========================================
echo WSI Nuclear Segmentation Viewer
echo ========================================
echo.

REM Check if virtual environment exists
if exist "venv\Scripts\activate.bat" (
    echo [*] Activating virtual environment...
    call venv\Scripts\activate.bat
) else (
    echo [!] Virtual environment not found.
    echo [*] Creating virtual environment...
    python -m venv venv
    call venv\Scripts\activate.bat
    
    echo [*] Installing dependencies...
    pip install -r requirements.txt
)

echo.
echo [*] Starting Flask application...
echo [*] Open browser at: http://localhost:5000
echo.
echo Press Ctrl+C to stop the server
echo ========================================
echo.

python app.py

pause

