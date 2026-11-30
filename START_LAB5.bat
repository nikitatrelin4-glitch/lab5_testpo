@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ================================================
echo   LAB 5 - setup and run automated UI tests
echo ================================================
where py >nul 2>nul
if %errorlevel%==0 (
    py -3 run_lab5.py
) else (
    python run_lab5.py
)
echo.
echo Script finished. Check the artifacts folder.
pause
