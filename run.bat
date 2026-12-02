@echo off
setlocal
cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
    echo Python was not found. Install Python 3.10 or newer and enable "Add Python to PATH".
    pause
    exit /b 1
)

python -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)"
if errorlevel 1 (
    echo Python 3.10 or newer is required.
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo Creating the project virtual environment...
    python -m venv --system-site-packages .venv
    if errorlevel 1 goto setup_failed
)

echo Installing or checking backend dependencies...
".venv\Scripts\python.exe" -m pip install -r backend\requirements.txt
if errorlevel 1 goto setup_failed

echo Starting the Student Management System...
start "Student Management API" cmd /k ""%CD%\.venv\Scripts\python.exe" -m uvicorn app.main:app --app-dir "%CD%\backend" --reload"
timeout /t 2 /nobreak >nul
start "Student Management Frontend" cmd /k ""%CD%\.venv\Scripts\python.exe" -m http.server 5501 --directory "%CD%\frontend""
timeout /t 2 /nobreak >nul
start "" "http://127.0.0.1:5501"
exit /b 0

:setup_failed
echo.
echo Setup failed. Check the error above, confirm your internet connection, and try again.
pause
exit /b 1
