@echo off
setlocal
cd /d "%~dp0"
where node >nul 2>nul
if errorlevel 1 (
  echo Node.js was not found. Install Node.js 22 or newer from https://nodejs.org/
  echo Then reopen this file.
  pause
  exit /b 1
)
echo ATMOS Pixel Studio
echo Open http://127.0.0.1:8787/ in Chrome or Edge.
echo Keep this window open. Press Ctrl+C to stop.
node server.mjs
pause
