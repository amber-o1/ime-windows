@echo off
rem ime-windows M5 end-to-end installer test (base + optional grammar component).
rem Right-click this file -> Run as administrator (or run from an already elevated shell).
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "E:\WorkBuddyData\2026-12-31-10-48-41\ime-m5\scripts\install_test_m5.ps1"
set "RC=%ERRORLEVEL%"
echo install_test_m5_exit=%RC% > "E:\WorkBuddyData\2026-12-31-10-48-41\ime-m5\logs\install-test-m5-exit.log"
echo.
echo M5 install test finished with exit code %RC%
echo Result: E:\WorkBuddyData\2026-12-31-10-48-41\ime-m5\logs\install-test-m5.json
pause
exit /b %RC%
