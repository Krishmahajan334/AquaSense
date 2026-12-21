@echo off
setlocal

:: ==============================================================================
:: AquaSense Main Dashboard & ML Gateway - Windows Restart Batch
:: ==============================================================================

set ROOT_DIR=%~dp0

echo ========================================================
echo  Restarting AquaSense Main Dashboard & ML Server...
echo ========================================================

call "%ROOT_DIR%stop_dashboard.bat"
timeout /t 2 >nul
call "%ROOT_DIR%start_dashboard.bat"
