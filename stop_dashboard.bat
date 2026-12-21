@echo off
setlocal

:: ==============================================================================
:: AquaSense Main Dashboard & ML Gateway - Windows Stop Batch
:: ==============================================================================

set PORT=5050

echo ========================================================
echo  Stopping AquaSense Main Dashboard & ML Server...
echo ========================================================

set FOUND=0
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :%PORT% ^| findstr LISTENING') do (
    set PID=%%a
    set FOUND=1
    echo Terminating server on port %PORT% with PID %%a...
    taskkill /F /PID %%a >nul 2>&1
)

:: Terminate any remaining python server.py processes in simple_mockup
wmic process where "commandline like '%%server.py%%'" call terminate >nul 2>&1

if %FOUND% equ 1 (
    echo [SUCCESS] AquaSense Dashboard stopped successfully.
) else (
    echo [INFO] AquaSense Dashboard was not running on port %PORT%.
)
timeout /t 2 >nul
