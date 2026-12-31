@echo off
rem ime-windows M1 installer end-to-end test. Run this file as Administrator.
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "E:\WorkBuddyData\2026-12-31-10-48-41\ime-m1\scripts\install_test.ps1"
set "RC=%ERRORLEVEL%"
echo install_test_exit=%RC% > "E:\WorkBuddyData\2026-12-31-10-48-41\ime-m1\logs\install-test-exit.log"
echo.
echo M1 install test finished with exit code %RC%
echo Result: E:\WorkBuddyData\2026-12-31-10-48-41\ime-m1\logs\install-test.json
timeout /t 5 >nul
exit /b %RC%
