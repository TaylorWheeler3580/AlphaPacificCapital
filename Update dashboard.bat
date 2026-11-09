@echo off
REM Double-click this file to rebuild the dashboard.
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (
  py update.py
) else (
  python update.py
)
if errorlevel 1 (
  echo.
  echo If it said Python was not found, install it from python.org and try again.
)
echo.
pause
