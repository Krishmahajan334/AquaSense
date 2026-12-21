@echo off
setlocal

:: AquaSense ML Model Studio - Windows Stop Script
set PORT=8501

echo ========================================================
echo  Stopping AquaSense ML Model Demo Studio...
echo ========================================================

set FOUND=0
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :%PORT% ^| findstr LISTENING') do (
    set PID=%%a
    set FOUND=1
    echo Terminating process on port %PORT% with PID %%a...
    taskkill /F /PID %%a >nul 2>&1
)

:: Terminate any remaining python/streamlit processes running app_demo
wmic process where "commandline like '%%streamlit%%app_demo.py%%'" call terminate >nul 2>&1

if %FOUND% equ 1 (
    echo [SUCCESS] AquaSense ML Studio stopped successfully.
) else (
    echo [INFO] AquaSense ML Studio was not running on port %PORT%.
)
timeout /t 2 >nul
