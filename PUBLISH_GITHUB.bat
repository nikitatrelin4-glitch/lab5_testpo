@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ================================================
echo   Publish project to your GitHub repository
echo ================================================
where git >nul 2>nul
if errorlevel 1 goto git_missing

git config user.name >nul 2>nul
if errorlevel 1 goto ask_name
goto check_email

:ask_name
set /p AUTHOR_NAME=Enter your name for Git commits: 
git config --global user.name "%AUTHOR_NAME%"

:check_email
git config user.email >nul 2>nul
if errorlevel 1 goto ask_email
goto initialize

:ask_email
set /p AUTHOR_EMAIL=Enter the email used in GitHub: 
git config --global user.email "%AUTHOR_EMAIL%"

:initialize
if not exist ".git" git init
if errorlevel 1 goto failed

git add .
git commit -m "Add automated UI tests and GitHub Actions"
if errorlevel 1 goto commit_failed

git branch -M main
git remote get-url origin >nul 2>nul
if errorlevel 1 goto add_remote
goto update_remote

:add_remote
set /p REPO_URL=Paste the HTTPS URL of your empty GitHub repository: 
git remote add origin "%REPO_URL%"
if errorlevel 1 goto failed
goto push_remote

:update_remote
set /p REPO_URL=Paste the HTTPS URL of your GitHub repository: 
git remote set-url origin "%REPO_URL%"
if errorlevel 1 goto failed

:push_remote
git push -u origin main
if errorlevel 1 goto failed

echo.
echo Project published. Open the repository on GitHub and select Actions.
pause
exit /b 0

:git_missing
echo Git is not installed or is not in PATH. Install Git for Windows first.
pause
exit /b 1

:commit_failed
echo Commit was not created. Check Git output above; there may be no new changes.
pause
exit /b 1

:failed
echo.
echo Git operation failed. Read the error above. Do not send passwords in chat.
pause
exit /b 1
