@echo off
setlocal

:: ==============================================================================
:: AquaSense Main Dashboard & ML Gateway - Windows Start Batch
:: ==============================================================================

set ROOT_DIR=%~dp0
set PORT=5050

echo ========================================================
echo  Starting AquaSense Main Dashboard with ML Suite...
echo ========================================================

netstat -ano | findstr :%PORT% >nul
if %errorlevel% equ 0 (
    echo [WARNING] Port %PORT% appears in use.
    echo If it's already running, opening http://localhost:%PORT%
    start http://localhost:%PORT%
    exit /b 0
)

echo Launching AquaSense Server...
start "AquaSense Backend & ML" cmd /c "cd /d "%ROOT_DIR%simple_mockup\backend" && python server.py"

timeout /t 3 >nul
start http://localhost:%PORT%
