# ime-windows elevated runner setup (run ONCE as Administrator).
# Creates a highest-privilege interactive scheduled task "ime-elevated-runner" that executes
# E:\IME\elevated-runner\job.cmd on demand. After this setup, later elevated tests can be
# triggered by the agent with: schtasks /run /tn ime-elevated-runner (no right-click / UAC).
#
# Security note: any process running as this user can write job.cmd and obtain elevation through
# the task. It is equivalent in practice to a passwordless admin shortcut, so remove the task
# (schtasks /delete /tn ime-elevated-runner /f) when it is no longer needed.

$ErrorActionPreference = 'Stop'
$taskName = 'ime-elevated-runner'
$dir = 'E:\IME\elevated-runner'

$id = [Security.Principal.WindowsIdentity]::GetCurrent()
$pr = New-Object Security.Principal.WindowsPrincipal($id)
if (-not $pr.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
  Write-Host '[FAIL] This script must be run as Administrator (right-click -> Run as administrator).'
  exit 1
}

New-Item -ItemType Directory -Force -Path $dir | Out-Null

$runner = @'
@echo off
rem ime elevated job runner: executed by scheduled task ime-elevated-runner (highest privileges)
setlocal EnableExtensions
set "JOBDIR=%~dp0"
cd /d "%JOBDIR%"
if exist "%JOBDIR%job.done" del /q "%JOBDIR%job.done" >nul 2>&1
if not exist "%JOBDIR%job.cmd" (
  echo 2> "%JOBDIR%job.done"
  exit /b 0
)
echo [runner] started %DATE% %TIME% > "%JOBDIR%job.log"
call "%JOBDIR%job.cmd" >> "%JOBDIR%job.log" 2>&1
set "RC=%ERRORLEVEL%"
echo [runner] exit=%RC% %DATE% %TIME% >> "%JOBDIR%job.log"
echo %RC%> "%JOBDIR%job.done"
exit /b 0
'@
# write runner as ASCII CRLF
$runner = $runner -replace "`r`n", "`n" -replace "`n", "`r`n"
[IO.File]::WriteAllText((Join-Path $dir 'run_job.cmd'), $runner, [Text.Encoding]::ASCII)

$action = New-ScheduledTaskAction -Execute 'C:\Windows\System32\cmd.exe' -Argument ('/c "' + (Join-Path $dir 'run_job.cmd') + '"')
$userId = if ($id.Name -match '\\') { $id.Name } else { "$env:USERDOMAIN\$env:USERNAME" }
$principal = New-ScheduledTaskPrincipal -UserId $userId -LogonType Interactive -RunLevel Highest
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Hours 2) -MultipleInstances IgnoreNew -StartWhenAvailable
Register-ScheduledTask -TaskName $taskName -Action $action -Principal $principal -Settings $settings -Description 'ime-windows elevated test runner (runs E:\IME\elevated-runner\job.cmd as admin on demand)' -Force | Out-Null

# smoke test: job that prints identity/privilege level
$job = "@echo off`r`necho whoami: %USERNAME%`r`nnet session >nul 2>&1`r`nif %ERRORLEVEL%==0 (echo elevated: yes) else (echo elevated: no)`r`nwhoami /groups | findstr /C:`"S-1-16-12288`" >nul && echo integrity: high || echo integrity: not-high`r`n"
[IO.File]::WriteAllText((Join-Path $dir 'job.cmd'), $job, [Text.Encoding]::ASCII)
if (Test-Path (Join-Path $dir 'job.done')) { Remove-Item (Join-Path $dir 'job.done') -Force }
Start-ScheduledTask -TaskName $taskName
$deadline = (Get-Date).AddSeconds(30)
while (-not (Test-Path (Join-Path $dir 'job.done')) -and (Get-Date) -lt $deadline) { Start-Sleep -Milliseconds 300 }
if (Test-Path (Join-Path $dir 'job.done')) {
  Write-Host '[OK] task registered and smoke test ran:'
  Get-Content (Join-Path $dir 'job.log') -Encoding ASCII | ForEach-Object { Write-Host "  $_" }
  $rc = (Get-Content (Join-Path $dir 'job.done') -Raw).Trim()
  Write-Host "  exit=$rc"
  if ($rc -ne '0') { exit 2 }
} else {
  Write-Host '[WARN] task registered, but smoke test did not complete within 30s (check Task Scheduler / task history).'
  exit 3
}
Write-Host "[OK] elevated runner ready: $dir"
