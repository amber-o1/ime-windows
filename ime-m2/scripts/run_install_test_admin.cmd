@echo off
rem ime-windows M2 installer end-to-end test. Run this file as Administrator.
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "E:\WorkBuddyData\2026-12-31-10-48-41\ime-m2\scripts\install_test_m2.ps1"
set "RC=%ERRORLEVEL%"
echo install_test_m2_exit=%RC% > "E:\WorkBuddyData\2026-12-31-10-48-41\ime-m2\logs\install-test-m2-exit.log"
echo.
echo M2 install test finished with exit code %RC%
echo Result: E:\WorkBuddyData\2026-12-31-10-48-41\ime-m2\logs\install-test-m2.json
timeout /t 5 >nul
exit /b %RC%
