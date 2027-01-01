@echo off
rem ime-windows M3 installer end-to-end test. Run this file as Administrator.
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "E:\WorkBuddyData\2026-12-31-10-48-41\ime-m3\scripts\install_test_m3.ps1"
set "RC=%ERRORLEVEL%"
echo install_test_m3_exit=%RC% > "E:\WorkBuddyData\2026-12-31-10-48-41\ime-m3\logs\install-test-m3-exit.log"
echo.
echo M3 install test finished with exit code %RC%
echo Result: E:\WorkBuddyData\2026-12-31-10-48-41\ime-m3\logs\install-test-m3.json
timeout /t 5 >nul
exit /b %RC%
