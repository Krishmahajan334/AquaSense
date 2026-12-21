@echo off
setlocal

:: AquaSense ML Model Studio - Windows Start Script
set SCRIPT_DIR=%~dp0
set PORT=8501

echo ========================================================
echo  Starting AquaSense ML Model Demo Studio...
echo ========================================================

:: Check if port is in use
netstat -ano | findstr :%PORT% >nul
if %errorlevel% equ 0 (
    echo [WARNING] Port %PORT% appears to be in use.
    echo If it's already running, you can open http://localhost:%PORT%
    echo Or run restart_model.bat to reset it.
    pause
    exit /b 0
)

echo Launching Streamlit on http://localhost:%PORT% ...
start "AquaSense ML Studio" cmd /c "streamlit run "%SCRIPT_DIR%app_demo.py" --server.headless=false --server.port=%PORT%"

echo [SUCCESS] AquaSense ML Studio launched!
timeout /t 3 >nul
start http://localhost:%PORT%
