@echo off
color 0A
cls
echo.
echo  ================================================
echo       FaceAttend - MySQL Version
echo       Auto Setup and Launcher
echo  ================================================
echo.

REM ── Check Python ──────────────────────────────────
echo  [1/4] Checking Python...
python --version >nul 2>&1
IF %ERRORLEVEL% NEQ 0 (
    color 0C
    echo  ERROR: Python not found!
    echo  Download from: https://www.python.org/downloads
    echo  Check "Add Python to PATH" during install!
    pause
    start https://www.python.org/downloads
    exit
)
echo  Python found!

REM ── Install Packages ──────────────────────────────
echo.
echo  [2/4] Installing required packages...
pip install flask flask-cors opencv-python opencv-contrib-python numpy pandas mysql-connector-python --quiet
IF %ERRORLEVEL% NEQ 0 (
    color 0C
    echo  ERROR: Package installation failed!
    pause
    exit
)
echo  Packages installed!

REM ── Check Files ───────────────────────────────────
echo.
echo  [3/4] Checking project files...
IF NOT EXIST "app.py" (
    color 0C
    echo  ERROR: app.py not found!
    pause
    exit
)
IF NOT EXIST "static\index.html" (
    color 0C
    echo  ERROR: static\index.html not found!
    echo  Make sure index.html is inside a folder called "static"
    pause
    exit
)
echo  Files found!

REM ── Reminder about MySQL ──────────────────────────
echo.
echo  [4/4] Starting FaceAttend...
echo.
echo  ================================================
echo   REMINDER: Make sure MySQL is running!
echo.
echo   If first time setup:
echo   1. Open MySQL Workbench
echo   2. Run database_setup.sql file
echo   3. Update password in app.py
echo  ================================================
echo.
echo   App will open at: http://localhost:5000
echo   Login: admin / admin123
echo.
echo   Press Ctrl+C to stop the server
echo  ================================================
echo.

timeout /t 4 /nobreak >nul
start http://localhost:5000
python app.py

echo.
echo  Server stopped.
pause
