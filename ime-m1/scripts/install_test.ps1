#requires -Version 5.1
<#
  M1 installer end-to-end test (MUST run elevated).

  Flow:
    A. silent install   : setup.exe /S /D=E:\IME\WeaselM1
    B. verify installed : files, registry, TSF dlls, shortcuts, fresh user data + deploy
    C. silent uninstall : E:\IME\WeaselM1\uninstall.exe /S
    D. verify removed   : dir, registry, TSF dlls, shortcuts, Run value, no server
    E. reinstall final  : setup.exe /S /D=E:\IME\WeaselM1 (leaves M1 installed)

  Results are written to -ResultFile (JSON) and -LogFile (text).
#>
param(
  [string]$Installer = 'E:\WorkBuddyData\2026-12-31-10-48-41\ime-m1\dist\ime-windows-0.18.0.0-m1-setup.exe',
  [string]$InstallDir = 'E:\IME\WeaselM1',
  [string]$LogFile = 'E:\WorkBuddyData\2026-12-31-10-48-41\ime-m1\logs\install-test.log',
  [string]$ResultFile = 'E:\WorkBuddyData\2026-12-31-10-48-41\ime-m1\logs\install-test.json'
)

$ErrorActionPreference = 'Continue'

function Write-Log([string]$msg) {
  $line = '[{0}] {1}' -f (Get-Date -Format 'HH:mm:ss.fff'), $msg
  Write-Host $line
  try { Add-Content -Path $LogFile -Value $line -Encoding UTF8 } catch {}
}

function Get-Sha256([string]$path) {
  if (-not (Test-Path $path)) { return $null }
  try { return (Get-FileHash -Path $path -Algorithm SHA256 -ErrorAction Stop).Hash } catch { return $null }
}

function Get-State {
  $s = [ordered]@{}
  $s.install_dir_exists = (Test-Path $InstallDir)

  $required = @(
    'WeaselServer.exe','WeaselDeployer.exe','WeaselSetup.exe','rime.dll','WinSparkle.dll',
    'weasel.dll','weaselx64.dll','uninstall.exe','README.txt','LICENSE.txt','THIRD-PARTY-NOTICES.md',
    'data\weasel.yaml','data\essay.txt','data\opencc\TSCharacters.ocd2',
    'preset\rime-ice\rime_ice.schema.yaml','preset\rime-ice\default.yaml',
    'licenses\rime-ice-GPL-3.0.txt','licenses\librime-BSD-3-Clause.txt','licenses\OpenCC-Apache-2.0.txt',
    'Win32\WeaselServer.exe','Win32\rime.dll'
  )
  $missing = @()
  foreach ($f in $required) {
    $p = Join-Path $InstallDir $f
    if (-not (Test-Path $p) -or ((Get-Item $p).Length -le 0)) { $missing += $f }
  }
  $s.missing_files = $missing

  $s.system32_dll = Test-Path 'C:\Windows\System32\weasel.dll'
  $s.syswow64_dll = Test-Path 'C:\Windows\SysWOW64\weasel.dll'
  $s.system32_sha256 = Get-Sha256 'C:\Windows\System32\weasel.dll'
  $s.syswow64_sha256 = Get-Sha256 'C:\Windows\SysWOW64\weasel.dll'
  $s.installed_dll_sha256 = Get-Sha256 (Join-Path $InstallDir 'weaselx64.dll')
  $s.installed_x86_dll_sha256 = Get-Sha256 (Join-Path $InstallDir 'weasel.dll')

  $rk = 'HKLM:\SOFTWARE\WOW6432Node\Rime\Weasel'
  if (Test-Path $rk) {
    $props = Get-ItemProperty $rk
    $s.reg_weasel_root = [string]$props.WeaselRoot
    $s.reg_install_dir = [string]$props.InstallDir
  } else { $s.reg_weasel_root = $null; $s.reg_install_dir = $null }

  $uk = 'HKLM:\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\Weasel'
  if (Test-Path $uk) {
    $u = Get-ItemProperty $uk
    $s.uninstall_key = [ordered]@{
      DisplayName = [string]$u.DisplayName
      DisplayVersion = [string]$u.DisplayVersion
      UninstallString = [string]$u.UninstallString
      InstallLocation = [string]$u.InstallLocation
    }
  } else { $s.uninstall_key = $null }

  $run = Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Run' -Name 'WeaselServer' -ErrorAction SilentlyContinue
  $s.run_value = if ($run) { [string]$run.WeaselServer } else { $null }

  $startMenu = Join-Path $env:ProgramData 'Microsoft\Windows\Start Menu\Programs\小狼毫'
  $s.startmenu_exists = (Test-Path $startMenu)
  $s.startmenu_files = if ($s.startmenu_exists) { @(Get-ChildItem $startMenu -Filter '*.lnk' | ForEach-Object { $_.Name }) } else { @() }

  $userRime = Join-Path $env:APPDATA 'Rime'
  $s.user_rime_exists = (Test-Path $userRime)
  $s.user_rime_schema = (Test-Path (Join-Path $userRime 'rime_ice.schema.yaml'))
  $deployBuild = Join-Path $userRime 'build'
  if (Test-Path $deployBuild) {
    $s.deploy_build_files = (Get-ChildItem $deployBuild -File | Measure-Object).Count
  } else { $s.deploy_build_files = 0 }
  $s.deploy_rime_ice_files = @('rime_ice.prism.bin', 'rime_ice.table.bin', 'rime_ice.reverse.bin', 'rime_ice.schema.yaml' | Where-Object { Test-Path (Join-Path $deployBuild $_) })
  $s.user_rime_dirs = if (Test-Path $userRime) { @(Get-ChildItem $userRime -Directory | ForEach-Object { $_.Name }) } else { @() }

  $ilog = Join-Path $InstallDir 'install-log.txt'
  $s.install_log = $null
  if (Test-Path $ilog) {
    $h = @{}
    foreach ($line in (Get-Content $ilog -ErrorAction SilentlyContinue)) {
      $i = $line.IndexOf('=')
      if ($i -gt 0) { $h[$line.Substring(0, $i)] = $line.Substring($i + 1) }
    }
    $s.install_log = $h
  }

  $ws = Get-Process -Name WeaselServer -ErrorAction SilentlyContinue | Select-Object -First 1
  $s.weasel_server_path = if ($ws) { [string]$ws.Path } else { $null }

  try {
    $tips = @()
    foreach ($l in (Get-WinUserLanguageList)) { $tips += $l.InputMethodTips }
    $s.tsf_profile_listed = [bool]($tips | Where-Object { $_ -match 'A3F4CDED' })
  } catch { $s.tsf_profile_listed = $null }

  return $s
}

function Wait-Condition {
  param([scriptblock]$Cond, [int]$TimeoutSec = 30, [int]$PollMs = 500)
  $deadline = (Get-Date).AddSeconds($TimeoutSec)
  while ((Get-Date) -lt $deadline) {
    if (& $Cond) { return $true }
    Start-Sleep -Milliseconds $PollMs
  }
  return [bool](& $Cond)
}

function Invoke-WaitProcess {
  # Wait for the started process only (not its children): the installer starts
  # WeaselServer.exe which stays alive, so Start-Process -Wait would never return.
  param([string]$FilePath, [string[]]$ArgumentList = @(), [int]$TimeoutSec = 300)
  $p = Start-Process -FilePath $FilePath -ArgumentList $ArgumentList -PassThru
  if (-not $p.WaitForExit($TimeoutSec * 1000)) {
    return @{ exit = $null; timed_out = $true; pid = $p.Id }
  }
  return @{ exit = $p.ExitCode; timed_out = $false; pid = $p.Id }
}

$result = [ordered]@{
  started_at = (Get-Date).ToString('o')
  is_admin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
  installer = $Installer
  install_dir = $InstallDir
  user_rime = (Join-Path $env:APPDATA 'Rime')
  steps = [ordered]@{}
  checks = [ordered]@{}
  errors = @()
}

if (-not $result.is_admin) {
  $result.errors += 'not elevated'
  ($result | ConvertTo-Json -Depth 8) | Set-Content -Path $ResultFile -Encoding UTF8
  Write-Host 'ERROR: must run as Administrator'
  exit 1
}
if (-not (Test-Path $Installer)) {
  $result.errors += "installer not found: $Installer"
  ($result | ConvertTo-Json -Depth 8) | Set-Content -Path $ResultFile -Encoding UTF8
  exit 1
}

Write-Log "=== M1 install test start (admin=$($result.is_admin)) ==="
Write-Log "installer: $Installer"
Write-Log "install dir: $InstallDir"
$result.before = Get-State
Write-Log ("before: root={0} dll32={1} dll64={2} server={3} userRime={4}" -f $result.before.reg_weasel_root, $result.before.system32_dll, $result.before.syswow64_dll, $result.before.weasel_server_path, $result.before.user_rime_exists)

# ---------------- A. silent install ----------------
Write-Log '--- A. silent install ---'
$sw = [System.Diagnostics.Stopwatch]::StartNew()
try {
  $r = Invoke-WaitProcess -FilePath $Installer -ArgumentList @('/S', "/D=$InstallDir") -TimeoutSec 300
  $result.steps.install_exit = $r.exit
  $result.steps.install_timed_out = $r.timed_out
} catch {
  $result.steps.install_exit = -1
  $result.errors += "install exception: $($_.Exception.Message)"
}
$sw.Stop()
$result.steps.install_seconds = [math]::Round($sw.Elapsed.TotalSeconds, 1)
Write-Log "install exit=$($result.steps.install_exit) elapsed=$($result.steps.install_seconds)s"
Start-Sleep -Seconds 2
$result.after_install = Get-State
Write-Log ("after install: dir={0} missing={1} root={2} uninstall={3} run={4} server={5} shortcuts={6} schema={7} buildFiles={8}" -f `
  $result.after_install.install_dir_exists, ($result.after_install.missing_files -join ','), $result.after_install.reg_weasel_root, `
  [bool]$result.after_install.uninstall_key, $result.after_install.run_value, $result.after_install.weasel_server_path, `
  ($result.after_install.startmenu_files -join ','), $result.after_install.user_rime_schema, $result.after_install.deploy_build_files)

# ---------------- B. uninstall ----------------
Write-Log '--- B. silent uninstall ---'
$uninst = Join-Path $InstallDir 'uninstall.exe'
$result.steps.uninstall_exit = $null
if (Test-Path $uninst) {
  try {
    $r2 = Invoke-WaitProcess -FilePath $uninst -ArgumentList @('/S') -TimeoutSec 120
    $result.steps.uninstall_exit = $r2.exit
    $result.steps.uninstall_timed_out = $r2.timed_out
  } catch {
    $result.errors += "uninstall exception: $($_.Exception.Message)"
  }
  # wait for the NSIS temp copy + file removal + process exit to finish
  $ok = Wait-Condition -TimeoutSec 40 -Cond {
    (-not (Test-Path $InstallDir)) -and
    (-not (Get-Process -Name WeaselServer -ErrorAction SilentlyContinue)) -and
    (-not (Test-Path 'C:\Windows\System32\weasel.dll'))
  }
  $result.steps.uninstall_settled = $ok
}
Write-Log "uninstall exit=$($result.steps.uninstall_exit) settled=$($result.steps.uninstall_settled)"
Start-Sleep -Seconds 1
$result.after_uninstall = Get-State
Write-Log ("after uninstall: dir={0} dll32={1} dll64={2} root={3} uninstallKey={4} run={5} server={6} shortcuts={7} userRimeExists={8}" -f `
  $result.after_uninstall.install_dir_exists, $result.after_uninstall.system32_dll, $result.after_uninstall.syswow64_dll, `
  $result.after_uninstall.reg_weasel_root, [bool]$result.after_uninstall.uninstall_key, $result.after_uninstall.run_value, `
  $result.after_uninstall.weasel_server_path, $result.after_uninstall.startmenu_exists, $result.after_uninstall.user_rime_exists)

# ---------------- C. reinstall (final state) ----------------
Write-Log '--- C. reinstall final state ---'
$sw2 = [System.Diagnostics.Stopwatch]::StartNew()
try {
  $r3 = Invoke-WaitProcess -FilePath $Installer -ArgumentList @('/S', "/D=$InstallDir") -TimeoutSec 300
  $result.steps.reinstall_exit = $r3.exit
  $result.steps.reinstall_timed_out = $r3.timed_out
} catch {
  $result.steps.reinstall_exit = -1
  $result.errors += "reinstall exception: $($_.Exception.Message)"
}
$sw2.Stop()
$result.steps.reinstall_seconds = [math]::Round($sw2.Elapsed.TotalSeconds, 1)
Start-Sleep -Seconds 2
$result.final = Get-State
Write-Log "reinstall exit=$($result.steps.reinstall_exit) elapsed=$($result.steps.reinstall_seconds)s"
Write-Log ("final: dir={0} missing={1} root={2} server={3} shortcuts={4} schema={5} buildFiles={6}" -f `
  $result.final.install_dir_exists, ($result.final.missing_files -join ','), $result.final.reg_weasel_root, $result.final.weasel_server_path, `
  ($result.final.startmenu_files -join ','), $result.final.user_rime_schema, $result.final.deploy_build_files)

# ---------------- checks ----------------
$ai = $result.after_install
$au = $result.after_uninstall
$fn = $result.final
$checks = [ordered]@{
  install_exit_zero = ($result.steps.install_exit -eq 0)
  install_files_present = ($ai.missing_files.Count -eq 0)
  install_dir_registered = ($ai.reg_weasel_root -eq $InstallDir)
  install_dir_value = ($ai.reg_install_dir -eq $InstallDir)
  uninstall_entry_written = ($ai.uninstall_key -ne $null -and $ai.uninstall_key.UninstallString -eq ('"' + $InstallDir + '\uninstall.exe"'))
  run_value_written = (($ai.run_value -eq ('"' + $InstallDir + '\WeaselServer.exe"')) -or ($ai.install_log -ne $null -and [string]$ai.install_log['run_value_written'] -eq ('"' + $InstallDir + '\WeaselServer.exe"')))
  installer_logged_run_value = ($ai.install_log -ne $null -and [string]$ai.install_log['run_value_written'] -eq ('"' + $InstallDir + '\WeaselServer.exe"'))
  installer_setup_exit_zero = ($ai.install_log -ne $null -and [string]$ai.install_log['weasel_setup_exit'] -eq '0')
  installer_deploy_exit_zero = ($ai.install_log -ne $null -and [string]$ai.install_log['deploy_exit'] -eq '0')
  system32_dll_installed = ($ai.system32_dll -and $ai.system32_sha256 -eq $ai.installed_dll_sha256)
  syswow64_dll_installed = ($ai.syswow64_dll -and $ai.syswow64_sha256 -eq $ai.installed_x86_dll_sha256)
  startmenu_created = ($ai.startmenu_exists -and $ai.startmenu_files.Count -ge 3)
  preset_copied_to_user_dir = ($ai.user_rime_schema -eq $true)
  deploy_build_generated = ($ai.deploy_build_files -ge 2 -and $ai.deploy_rime_ice_files.Count -ge 3)
  tsf_profile_listed = ($ai.tsf_profile_listed -eq $true)
  server_running_from_install_dir = ($ai.weasel_server_path -eq (Join-Path $InstallDir 'WeaselServer.exe'))
  uninstall_exit_zero = ($result.steps.uninstall_exit -eq 0)
  uninstall_dir_removed = (-not $au.install_dir_exists)
  uninstall_system_dlls_removed = ((-not $au.system32_dll) -and (-not $au.syswow64_dll))
  uninstall_registry_removed = (($au.reg_weasel_root -eq $null) -and ($au.uninstall_key -eq $null))
  uninstall_run_removed = ($au.run_value -eq $null)
  uninstall_shortcuts_removed = (-not $au.startmenu_exists)
  uninstall_server_stopped = ($au.weasel_server_path -eq $null)
  uninstall_keeps_user_data = ($au.user_rime_exists -eq $true)
  reinstall_exit_zero = ($result.steps.reinstall_exit -eq 0)
  reinstall_files_present = ($fn.missing_files.Count -eq 0)
  reinstall_server_running = ($fn.weasel_server_path -eq (Join-Path $InstallDir 'WeaselServer.exe'))
}
$failed = @()
foreach ($k in $checks.Keys) { if (-not $checks[$k]) { $failed += $k } }
$result.checks = $checks
$result.failed_checks = $failed
$result.install_log_after_install = $ai.install_log
$result.run_value_live_after_install = $ai.run_value
$result.run_value_live_final = $fn.run_value
$result.finished_at = (Get-Date).ToString('o')
Write-Log ("CHECKS: {0}/{1} passed; failed=[{2}]" -f ($checks.Keys.Count - $failed.Count), $checks.Keys.Count, ($failed -join ','))
Write-Log "=== M1 install test end ==="

$result | ConvertTo-Json -Depth 10 | Set-Content -Path $ResultFile -Encoding UTF8
if ($failed.Count -eq 0) { exit 0 } else { exit 2 }
