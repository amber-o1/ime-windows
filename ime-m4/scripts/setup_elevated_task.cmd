@echo off
rem ime-windows: create the highest-privilege interactive task "ime-elevated-runner".
rem Right-click this file -> Run as administrator (one time only).
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "E:\WorkBuddyData\2026-12-31-10-48-41\ime-m4\scripts\setup_elevated_task.ps1"
set "RC=%ERRORLEVEL%"
echo.
echo setup_elevated_task exit=%RC%
pause
exit /b %RC%
