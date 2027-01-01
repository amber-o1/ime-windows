# ime-windows M5 end-to-end installer test (run elevated).
# Phases:
#   0 backup live user data + simulate M3-era user (no M4 aliases, no grammar model)
#   A silent install base m5      -> m4 aliases appended, no grammar in build, probe 28/28
#   B silent install grammar      -> wanxiang.gram + grammar config, probe 28/28
#   C silent uninstall/reinstall base -> user data kept, idempotent, probe 28/28
#   D grammar uninstall/reinstall     -> config restore + model removal/restore, probe 28/28
# Writes ime-m5/logs/install-test-m5.json (+ .log) and exit code to ime-m5/logs/install-test-m5-exit.log

$ErrorActionPreference = 'Stop'
$WS = 'E:\WorkBuddyData\2026-12-31-10-48-41'
$M5 = "$WS\ime-m5"
$M4 = "$WS\ime-m4"
$M3 = "$WS\ime-m3"
$M2 = "$WS\ime-m2"
$Dist = "$M5\dist"
$LogDir = "$M5\logs"
$Rime = "$env:APPDATA\Rime"
$InstDir = 'E:\IME\WeaselM1'
$GramName = 'wanxiang-lts-zh-hans.gram'
$GramSha = 'f524299e34277883f36068ec2cd036bac91d16656c39f66279c91408aa0a742b'
$GramSize = 383997996
$Probe = "$M4\scripts\live_rule_probe_m4.ps1"
$ProbeOut = "$LogDir\probe-after-step.json"
$M3PresetPhrase = "$M3\packaging\stage\preset\rime-ice\custom_phrase.txt"
$M3Yaml = "$M3\fix\rime_ice.custom.yaml"
$M3Dict = "$M3\fix\rime_ice.dict.yaml"
$M3EnMixed = "$M3\fix\en_mixed.dict.yaml"

$id = [Security.Principal.WindowsIdentity]::GetCurrent()
$pr = New-Object Security.Principal.WindowsPrincipal($id)
if (-not $pr.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
  Write-Host '[FAIL] must run elevated'; exit 3
}

$script:logLines = New-Object System.Collections.Generic.List[string]
function Write-Log([string]$m) {
  $line = ('[{0}] {1}' -f (Get-Date -Format 'HH:mm:ss'), $m)
  $script:logLines.Add($line) | Out-Null
  Write-Host $line
}
$script:checks = [ordered]@{}
function Add-Check([string]$name, [bool]$ok, [string]$detail = '') {
  $script:checks[$name] = $ok
  Write-Log ('CHECK {0} = {1}{2}' -f $name, ($(if ($ok) {'PASS'} else {'FAIL'})), ($(if ($detail) {" ($detail)"} else {""})))
}

function Get-UninstVersion32 {
  $k = [Microsoft.Win32.RegistryKey]::OpenBaseKey('LocalMachine', 'Registry32').OpenSubKey('Software\Microsoft\Windows\CurrentVersion\Uninstall\Weasel')
  if ($k) { return [string]$k.GetValue('DisplayVersion') }
  return ''
}
function Test-HklmUninstKey32 {
  $k = [Microsoft.Win32.RegistryKey]::OpenBaseKey('LocalMachine', 'Registry32').OpenSubKey('Software\Microsoft\Windows\CurrentVersion\Uninstall\Weasel')
  return ($null -ne $k)
}
function Wait-Until([scriptblock]$cond, [int]$timeoutSec, [string]$what) {
  $deadline = (Get-Date).AddSeconds($timeoutSec)
  $n = 0
  while ((Get-Date) -lt $deadline) {
    if (& $cond) { Write-Log ("WAIT {0} done after {1} polls" -f $what, $n); return $true }
    Start-Sleep -Milliseconds 700
    $n++
  }
  Write-Log "WAIT $what TIMEOUT after $timeoutSec s"
  return $false
}

function Read-TextUtf8([string]$p) {
  if (-not (Test-Path $p)) { return $null }
  return [IO.File]::ReadAllText($p, [Text.Encoding]::UTF8)
}
function Get-LineCount([string]$text, [string]$line) {
  if ($null -eq $text) { return 0 }
  return [regex]::Matches($text, '(?m)^' + [regex]::Escape($line) + '\r?$').Count
}
function Get-Sha256([string]$p) {
  $h = [Security.Cryptography.SHA256]::Create()
  try {
    $fs = [IO.File]::OpenRead($p)
    try { return ([BitConverter]::ToString($h.ComputeHash($fs)) -replace '-', '').ToLower() } finally { $fs.Dispose() }
  } finally { $h.Dispose() }
}

function Stop-Weasel {
  Get-Process WeaselServer -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
  Start-Sleep -Seconds 2
}
function Run-Installer([string]$exe, [int]$timeoutSec, [string[]]$extraArgs = @()) {
  Write-Log "INSTALL $exe /S $($extraArgs -join ' ')"
  $sw = [Diagnostics.Stopwatch]::StartNew()
  $p = Start-Process -FilePath $exe -ArgumentList (@('/S') + $extraArgs) -PassThru -WindowStyle Hidden
  if (-not $p.WaitForExit($timeoutSec * 1000)) { $p.Kill(); Write-Log 'INSTALL TIMEOUT'; return -1 }
  Write-Log ("INSTALL exit={0} elapsed={1:n1}s" -f $p.ExitCode, $sw.Elapsed.TotalSeconds)
  return $p.ExitCode
}
function Get-BaseUninstallString {
  $k = [Microsoft.Win32.RegistryKey]::OpenBaseKey('LocalMachine', 'Registry32').OpenSubKey('Software\Microsoft\Windows\CurrentVersion\Uninstall\Weasel')
  if ($k) { return [string]$k.GetValue('UninstallString') }
  return ''
}
function Run-Uninstaller([string]$exe, [int]$timeoutSec) {
  Write-Log "UNINSTALL $exe /S"
  $sw = [Diagnostics.Stopwatch]::StartNew()
  $p = Start-Process -FilePath $exe -ArgumentList '/S' -PassThru -WindowStyle Hidden
  if (-not $p.WaitForExit($timeoutSec * 1000)) { $p.Kill(); Write-Log 'UNINSTALL TIMEOUT'; return -1 }
  Write-Log ("UNINSTALL exit={0} elapsed={1:n1}s" -f $p.ExitCode, $sw.Elapsed.TotalSeconds)
  return $p.ExitCode
}
function Run-Probe([string]$tag) {
  Write-Log "PROBE $tag (28 cases, please do not touch keyboard/mouse)"
  Stop-Weasel
  Start-Sleep -Seconds 1
  if (Test-Path $ProbeOut) { Remove-Item $ProbeOut -Force }
  $sh = Join-Path $env:SystemRoot 'System32\WindowsPowerShell\v1.0\powershell.exe'
  $p = Start-Process -FilePath $sh -ArgumentList @('-NoProfile','-STA','-ExecutionPolicy','Bypass','-File',$Probe,'-OutFile',$ProbeOut) -PassThru -WindowStyle Hidden
  if (-not $p.WaitForExit(240000)) { Write-Log 'PROBE TIMEOUT'; return -1 }
  Start-Sleep -Milliseconds 400
  $j = Get-Content $ProbeOut -Raw -Encoding UTF8 | ConvertFrom-Json
  Write-Log ("PROBE {0}: passed={1}/{2}" -f $tag, $j.passed, $j.total)
  return [int]$j.passed
}

$script:steps = [ordered]@{}
$script:failed = New-Object System.Collections.Generic.List[string]
function Finish([string]$outcome) {
  $rec = [ordered]@{
    started_at = $script:t0; finished_at = (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'); outcome = $outcome
    steps = $script:steps; checks = $script:checks
    failed_checks = $script:failed
  }
  $json = ($rec | ConvertTo-Json -Depth 6)
  [IO.File]::WriteAllText("$LogDir\install-test-m5.json", $json, (New-Object Text.UTF8Encoding($true)))
  [IO.File]::WriteAllLines("$LogDir\install-test-m5.log", $script:logLines)
  Write-Log "RESULT $outcome checks=$(@($script:checks.Values | Where-Object {$_}).Count)/$($script:checks.Count)"
}

$script:t0 = (Get-Date -Format 'yyyy-MM-dd HH:mm:ss')
New-Item -ItemType Directory -Force -Path $LogDir | Out-Null
Write-Log '=== M5 install test start ==='

# ---------------- phase 0-pre: remove any existing base installation (any dir) ----------------
Stop-Weasel
$ustr = Get-BaseUninstallString
if ($ustr) {
  Write-Log "PRE-CLEAN uninstalling existing base: $ustr"
  $exe = $ustr.Trim('"')
  $preDir = Split-Path $exe -Parent
  $p = Start-Process -FilePath $exe -ArgumentList '/S' -PassThru -WindowStyle Hidden
  [void]$p.WaitForExit(300000)
  [void](Wait-Until { (-not (Test-HklmUninstKey32)) -and (-not (Test-Path "$env:SystemRoot\System32\weasel.dll")) -and (-not (Test-Path (Join-Path $preDir 'uninstall.exe'))) } 180 'pre-clean-uninstall')
} else {
  Write-Log 'PRE-CLEAN no existing base installation'
}
if (Test-Path 'E:\IME\WeaselM1') { Write-Log 'NOTE leftover E:\IME\WeaselM1 present (no registry); installer /D= will overwrite it' }

# ---------------- phase 0: backup + simulate M3-era user ----------------
$bak = "$LogDir\m5-install-test-backup"
New-Item -ItemType Directory -Force -Path $bak | Out-Null
Stop-Weasel
foreach ($f in 'custom_phrase.txt','rime_ice.custom.yaml','rime_ice.dict.yaml','en_mixed.dict.yaml','user.yaml') {
  if (Test-Path "$Rime\$f") { Copy-Item "$Rime\$f" "$bak\$f" -Force }
}
if (Test-Path "$Rime\build\rime_ice.schema.yaml") { Copy-Item "$Rime\build\rime_ice.schema.yaml" "$bak\rime_ice.schema.yaml" -Force }
if (Test-Path "$Rime\$GramName") { Move-Item "$Rime\$GramName" "$bak\$GramName" -Force }
foreach ($f in 'grammar-install-log.txt','rime_ice.custom.yaml.pre-grammar','uninstall-grammar.exe') {
  if (Test-Path "$Rime\$f") { Move-Item "$Rime\$f" "$bak\$f" -Force }
}
# simulate M3-era (no M4 aliases, no grammar)
Copy-Item $M3PresetPhrase "$Rime\custom_phrase.txt" -Force
Copy-Item $M3Yaml "$Rime\rime_ice.custom.yaml" -Force
Copy-Item $M3Dict "$Rime\rime_ice.dict.yaml" -Force
Copy-Item $M3EnMixed "$Rime\en_mixed.dict.yaml" -Force
Remove-Item 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\ime-grammar-wanxiang' -ErrorAction SilentlyContinue
$simSize = (Get-Item "$Rime\custom_phrase.txt").Length
Add-Check 'phase0_simulated_m3_user' ((Get-Item "$Rime\rime_ice.custom.yaml").Length -gt 0 -and -not (Test-Path "$Rime\$GramName")) "phrase=$simSize B"
$script:steps['phase0'] = 'done'

# ---------------- phase A: base install ----------------
$rc = Run-Installer "$Dist\ime-windows-0.18.0.0-m5-setup.exe" 600 @('/D=E:\IME\WeaselM1')
$script:steps['A_base_install'] = "exit=$rc"
$ilog = Read-TextUtf8 "$InstDir\install-log.txt"
Add-Check 'base_install_exit0' ($rc -eq 0)
Add-Check 'base_version_m5' ($ilog -match 'product_version=0\.18\.0\.0-m5')
Add-Check 'base_m4_appended' ($ilog -match 'm4_custom_phrase=appended')
Add-Check 'base_m3_idempotent' ($ilog -match 'm3_dict=present' -and $ilog -match 'm3_en_mixed=present' -and $ilog -match 'm3_custom_phrase=present')
Add-Check 'base_deploy_exit0' ($ilog -match 'deploy_exit=0')
$cp = Read-TextUtf8 "$Rime\custom_phrase.txt"
$c1 = Get-LineCount $cp "中国`tznogguo"
$c2 = Get-LineCount $cp "明天见`tmingtianjia"
Add-Check 'base_phrase_m4_lines' ($c1 -eq 1 -and $c2 -eq 1) "counts=$c1/$c2 size=$((Get-Item "$Rime\custom_phrase.txt").Length)"
Add-Check 'base_phrase_no_bom' ((Get-Content "$Rime\custom_phrase.txt" -Encoding Byte -TotalCount 3)[0] -ne 0xEF)
$bschema = Read-TextUtf8 "$Rime\build\rime_ice.schema.yaml"
Add-Check 'base_build_no_grammar' ($null -eq (Select-String -InputObject $bschema -Pattern '(?m)^grammar:'))
Add-Check 'base_build_m3_keys' ($bschema -match 'max_sentences: 3' -and $bschema -match 'reset: 0')
$pv = Get-UninstVersion32
Add-Check 'base_uninst_key_version' ($pv -eq '0.18.0.0-m5') "reg32=$pv"
$pp = Run-Probe 'A-base'
Add-Check 'base_probe_28' ($pp -eq 28) "passed=$pp"

# ---------------- phase B: grammar component install ----------------
$rc = Run-Installer "$Dist\ime-windows-0.18.0.0-m5-grammar-wanxiang-setup.exe" 900
$script:steps['B_grammar_install'] = "exit=$rc"
Add-Check 'grammar_install_exit0' ($rc -eq 0)
$glog = Read-TextUtf8 "$Rime\grammar-install-log.txt"
Add-Check 'grammar_log_config' ($glog -match 'config=(updated|already_grammar)') ($glog -replace "`r`n", ' | ')
Add-Check 'grammar_log_deploy0' ($glog -match 'deploy_exit=0')
$gsha = Get-Sha256 "$Rime\$GramName"
Add-Check 'grammar_file' ((Test-Path "$Rime\$GramName") -and (Get-Item "$Rime\$GramName").Length -eq $GramSize -and $gsha -eq $GramSha) "sha=$($gsha.Substring(0,16))"
$yml = Read-TextUtf8 "$Rime\rime_ice.custom.yaml"
Add-Check 'grammar_yaml_keys' ($yml -match 'grammar/language' -and $yml -match 'wanxiang-lts-zh-hans' -and $yml -match 'max_homophones')
Add-Check 'grammar_backup_kept' (Test-Path "$Rime\rime_ice.custom.yaml.pre-grammar")
$bschema = Read-TextUtf8 "$Rime\build\rime_ice.schema.yaml"
Add-Check 'grammar_build_block' ($bschema -match '(?m)^grammar:' -and $bschema -match 'wanxiang-lts-zh-hans' -and $bschema -match 'max_homophones: 8')
$pp = Run-Probe 'B-grammar'
Add-Check 'grammar_probe_28' ($pp -eq 28) "passed=$pp"

# ---------------- phase C: base uninstall -> reinstall (grammar stays) ----------------
Stop-Weasel
$rc = Run-Uninstaller "$InstDir\uninstall.exe" 600
$script:steps['C_base_uninstall'] = "exit=$rc"
Add-Check 'base_uninstall_exit0' ($rc -eq 0)
# NSIS uninstaller self-copies and returns immediately; wait until the WHOLE
# install dir (preset tree is ~86 MB) and registry are really gone
[void](Wait-Until { (-not (Test-Path "$InstDir\uninstall.exe")) -and (-not (Test-Path "$InstDir\preset")) -and (-not (Test-HklmUninstKey32)) } 180 'base-uninstall-cleanup')
Add-Check 'base_uninstall_clean' ((-not (Test-Path "$InstDir\WeaselServer.exe")) -and (-not (Test-HklmUninstKey32)))
Add-Check 'base_uninstall_keeps_user' ((Test-Path "$Rime\custom_phrase.txt") -and (Test-Path "$Rime\$GramName") -and (Test-Path "$Rime\rime_ice.custom.yaml"))
$rc = Run-Installer "$Dist\ime-windows-0.18.0.0-m5-setup.exe" 600 @('/D=E:\IME\WeaselM1')
$script:steps['C_base_reinstall'] = "exit=$rc"
Add-Check 'base_reinstall_exit0' ($rc -eq 0)
$ilog = Read-TextUtf8 "$InstDir\install-log.txt"
Add-Check 'base_reinstall_idempotent' ($ilog -match 'm4_custom_phrase=present' -and $ilog -match 'm3_dict=present' -and $ilog -match 'deploy_exit=0')
$yml2 = Read-TextUtf8 "$Rime\rime_ice.custom.yaml"
Add-Check 'base_reinstall_untouched_grammar' ($null -ne $yml2 -and $yml2 -match 'grammar/language')
$pp = Run-Probe 'C-reinstall'
Add-Check 'base_reinstall_probe_28' ($pp -eq 28) "passed=$pp"

# ---------------- phase D: grammar uninstall -> reinstall ----------------
$rc = Run-Uninstaller "$Rime\uninstall-grammar.exe" 600
$script:steps['D_grammar_uninstall'] = "exit=$rc"
Add-Check 'grammar_uninstall_exit0' ($rc -eq 0)
[void](Wait-Until { -not (Test-Path "$Rime\$GramName") } 120 'grammar-uninstall-cleanup')
Add-Check 'grammar_uninstall_removed' (-not (Test-Path "$Rime\$GramName"))
$yml3 = Read-TextUtf8 "$Rime\rime_ice.custom.yaml"
Add-Check 'grammar_uninstall_restore' ($null -ne $yml3 -and $yml3 -notmatch 'grammar/language')
$pp = Run-Probe 'D-nogrammar'
Add-Check 'grammar_uninstall_probe_28' ($pp -eq 28) "passed=$pp"
$rc = Run-Installer "$Dist\ime-windows-0.18.0.0-m5-grammar-wanxiang-setup.exe" 900
$script:steps['D_grammar_reinstall'] = "exit=$rc"
Add-Check 'grammar_reinstall_exit0' ($rc -eq 0)
$gsha2 = Get-Sha256 "$Rime\$GramName"
Add-Check 'grammar_reinstall_file' ((Get-Item "$Rime\$GramName").Length -eq $GramSize -and $gsha2 -eq $GramSha)
$glog2 = Read-TextUtf8 "$Rime\grammar-install-log.txt"
Add-Check 'grammar_reinstall_config' ($glog2 -match 'config=(updated|already_grammar)')
$pp = Run-Probe 'D-grammar-final'
Add-Check 'grammar_reinstall_probe_28' ($pp -eq 28) "passed=$pp"

# ---------------- summary ----------------
foreach ($k in $script:checks.Keys) { if (-not $script:checks[$k]) { $script:failed.Add($k) } }
$allPass = ($script:failed.Count -eq 0)
Finish $(if ($allPass) {'PASS'} else {'FAIL'})
Stop-Weasel
if ($allPass) { exit 0 } else { exit 1 }
