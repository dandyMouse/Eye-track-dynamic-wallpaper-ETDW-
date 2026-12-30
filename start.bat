@echo off
cd /d "%~dp0"
where node >nul 2>nul
if errorlevel 1 goto nonode
if not exist node_modules call npm install
if errorlevel 1 goto failed
call npm run dev -- --open
if errorlevel 1 goto failed
goto end
:nonode
echo Node.js was not found. Install the LTS version from https://nodejs.org and run this again.
pause
goto end
:failed
echo Something went wrong. The message above says what.
pause
:end
