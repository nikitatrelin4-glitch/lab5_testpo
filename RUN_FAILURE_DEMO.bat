@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo First run START_LAB5.bat to install Python packages and Chromium.
  pause
  exit /b 1
)
.venv\Scripts\python.exe -m pytest -v failure_demo.py
set RESULT=%errorlevel%
echo.
if %RESULT%==0 (
  echo Unexpected result: the deliberately incorrect check passed.
) else (
  echo Expected result: pytest reported FAIL because the expected URL is incorrect.
)
pause
exit /b 0
