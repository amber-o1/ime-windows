@echo off
rem M4 elevated-window compatibility probe: run in an elevated process (via ime-elevated-runner job)
rem Launches an elevated notepad, switches to Weasel, types "zhongguo " and checks the candidate panel.
powershell.exe -NoProfile -STA -ExecutionPolicy Bypass -File "E:\WorkBuddyData\2026-12-31-10-48-41\ime-m0\scripts\ime_app_probe.ps1" -Mode notepad -InputText "zhongguo " -OutFile "E:\WorkBuddyData\2026-12-31-10-48-41\ime-m4\logs\matrix-notepad-elevated-m4.json"
set "RC=%ERRORLEVEL%"
echo probe_exit=%RC%
exit /b %RC%
