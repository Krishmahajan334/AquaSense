@echo off
setlocal

:: AquaSense ML Model Studio - Windows Restart Script
set SCRIPT_DIR=%~dp0

echo ========================================================
echo  Restarting AquaSense ML Model Demo Studio...
echo ========================================================

call "%SCRIPT_DIR%stop_model.bat"
timeout /t 2 >nul
call "%SCRIPT_DIR%start_model.bat"
