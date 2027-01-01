#requires -Version 5.1
<#
  M3 installer end-to-end test (MUST run elevated).

  Flow:
    0. preflight    : backup current user Rime fix files, then simulate an
                      M2-era user (M2 yaml + 1800-byte custom_phrase.txt,
                      pristine rime_ice.dict.yaml without en_mixed, no
                      en_mixed.dict.yaml) so the installer's M3 upgrade branch
                      (dict installed / en_mixed installed / aliases appended)
                      is exercised
    A. silent install   : setup.exe /S /D=<InstallDir>  (in-place upgrade)
    B. silent uninstall : <InstallDir>\uninstall.exe /S
    C. reinstall final  : setup.exe /S /D=<InstallDir>  (leaves M3 installed)
    D. live probe       : live_rule_probe_m3.ps1 -> 26/26 expected
  Results are written to -ResultFile (JSON) and -LogFile (text).
#>
param(
  [string]$Installer = 'E:\WorkBuddyData\2026-12-31-10-48-41\ime-m3\dist\ime-windows-0.18.0.0-m3-setup.exe',
  [string]$InstallDir = 'E:\IME\WeaselM1',
  [string]$LogFile = 'E:\WorkBuddyData\2026-12-31-10-48-41\ime-m3\logs\install-test-m3.log',
  [string]$ResultFile = 'E:\WorkBuddyData\2026-12-31-10-48-41\ime-m3\logs\install-test-m3.json',
  [string]$ProbeScript = 'E:\WorkBuddyData\2026-12-31-10-48-41\ime-m3\scripts\live_rule_probe_m3.ps1',
  [string]$ProbeOut = 'E:\WorkBuddyData\2026-12-31-10-48-41\ime-m3\logs\live-rule-fix-probe-after-m3-install.json',
  [string]$PristinePhrase = 'E:\WorkBuddyData\2026-12-31-10-48-41\ime-m2\logs\m2-install-test-backup\custom_phrase.txt',
  [string]$PristineDict = 'E:\WorkBuddyData\2026-12-31-10-48-41\ime-m3\logs\live-backup-before-m3\rime_ice.dict.yaml',
  [string]$FixYaml = 'E:\WorkBuddyData\2026-12-31-10-48-41\ime-m3\fix\rime_ice.custom.yaml',
  [string]$FixDict = 'E:\WorkBuddyData\2026-12-31-10-48-41\ime-m3\fix\rime_ice.dict.yaml',
  [string]$FixEnMixed = 'E:\WorkBuddyData\2026-12-31-10-48-41\ime-m3\fix\en_mixed.dict.yaml',
  [string]$FixPhraseAdd = 'E:\WorkBuddyData\2026-12-31-10-48-41\ime-m3\fix\custom_phrase_m3_add.txt',
  [string]$BackupDir = 'E:\WorkBuddyData\2026-12-31-10-48-41\ime-m3\logs\m3-install-test-backup'
)

$ErrorActionPreference = 'Continue'
$EXPECT_VERSION = '0.18.0.0-m3'
$ALIAS_LINES = @("中国`tzhonggu", "北京`tbeijin", "你好`tniho", "你好`tnihap", "今天天气很好`tjintiantianqihenha")

function Write-Log([string]$msg) {
  $line = '[{0}] {1}' -f (Get-Date -Format 'HH:mm:ss.fff'), $msg
  Write-Host $line
  try { Add-Content -Path $LogFile -Value $line -Encoding UTF8 } catch {}
}

function Get-Sha256([string]$path) {
  if (-not (Test-Path $path)) { return $null }
  try { return (Get-FileHash -Path $path -Algorithm SHA256 -ErrorAction Stop).Hash } catch { return $null }
}

function Read-TextUtf8([string]$path) {
  if (-not (Test-Path $path)) { return $null }
  try { return [System.IO.File]::ReadAllText($path, [System.Text.Encoding]::UTF8) } catch { return $null }
}

function Get-Count([string]$text, [string]$sub) {
  if ($null -eq $text) { return 0 }
  $n = 0; $i = 0
  while (($i = $text.IndexOf($sub, $i)) -ge 0) { $n++; $i += $sub.Length }
  return $n
}

function Get-LineCount([string]$text, [string]$line) {
  # exact whole-line match (CRLF tolerant); avoids substring false positives such as 你好\tniho vs 你好\tnihoa
  if ($null -eq $text) { return 0 }
  return [regex]::Matches($text, '(?m)^' + [regex]::Escape($line) + '\r?$').Count
}

function Get-UserFixState {
  $userRime = Join-Path $env:APPDATA 'Rime'
  $u = [ordered]@{}
  $yaml = Join-Path $userRime 'rime_ice.custom.yaml'
  $cp = Join-Path $userRime 'custom_phrase.txt'
  $u.yaml_exists = (Test-Path $yaml)
  $u.yaml_sha256 = Get-Sha256 $yaml
  $yt = Read-TextUtf8 $yaml
  $u.yaml_has_reset0 = ($yt -ne $null -and $yt -match 'switches/@3/reset')
  $u.yaml_has_max_sentences = ($yt -ne $null -and $yt -match 'max_sentences')
  $u.cp_exists = (Test-Path $cp)
  if ($u.cp_exists) {
    $fi = Get-Item $cp
    $u.cp_bytes = $fi.Length
    $u.cp_sha256 = Get-Sha256 $cp
    $bytes = [System.IO.File]::ReadAllBytes($cp)
    $u.cp_has_bom = ($bytes.Length -ge 3 -and $bytes[0] -eq 0xEF -and $bytes[1] -eq 0xBB -and $bytes[2] -eq 0xBF)
    $ct = Read-TextUtf8 $cp
    $u.cp_marker_count = Get-LineCount $ct "今天天气很好`tjintiantianqihenha"
    $u.cp_alias_counts = @($ALIAS_LINES | ForEach-Object { Get-LineCount $ct $_ })
    $u.cp_m3_marker_count = Get-LineCount $ct "组织`tzzuhi"
  } else {
    $u.cp_bytes = 0; $u.cp_sha256 = $null; $u.cp_has_bom = $false; $u.cp_marker_count = 0; $u.cp_alias_counts = @(); $u.cp_m3_marker_count = 0
  }
  $dict = Join-Path $userRime 'rime_ice.dict.yaml'
  $u.dict_exists = (Test-Path $dict)
  $u.dict_sha256 = Get-Sha256 $dict
  $dt = Read-TextUtf8 $dict
  $u.dict_has_en_mixed = ($dt -ne $null -and $dt -match 'en_mixed')
  $em = Join-Path $userRime 'en_mixed.dict.yaml'
  $u.enmixed_exists = (Test-Path $em)
  $u.enmixed_sha256 = Get-Sha256 $em
  return $u
}

function Get-State {
  $s = [ordered]@{}
  $s.install_dir_exists = (Test-Path $InstallDir)

  $required = @(
    'WeaselServer.exe','WeaselDeployer.exe','WeaselSetup.exe','rime.dll','WinSparkle.dll',
    'weasel.dll','weaselx64.dll','uninstall.exe','README.txt','LICENSE.txt','THIRD-PARTY-NOTICES.md',
    'data\weasel.yaml','data\essay.txt','data\opencc\TSCharacters.ocd2',
    'preset\rime-ice\rime_ice.schema.yaml','preset\rime-ice\default.yaml',
    'preset\rime-ice\rime_ice.custom.yaml','preset\rime-ice\custom_phrase.txt',
    'preset\rime-ice\rime_ice.dict.yaml','preset\rime-ice\en_mixed.dict.yaml',
    'preset\m2-fix\rime_ice.custom.yaml','preset\m2-fix\custom_phrase_m2.txt',
    'preset\m3-fix\rime_ice.custom.yaml','preset\m3-fix\rime_ice.dict.yaml',
    'preset\m3-fix\en_mixed.dict.yaml','preset\m3-fix\custom_phrase_m3_add.txt',
    'licenses\rime-ice-GPL-3.0.txt','licenses\librime-BSD-3-Clause.txt','licenses\OpenCC-Apache-2.0.txt',
    'Win32\WeaselServer.exe','Win32\rime.dll'
  )
  $missing = @()
  foreach ($f in $required) {
    $p = Join-Path $InstallDir $f
    if (-not (Test-Path $p) -or ((Get-Item $p).Length -le 0)) { $missing += $f }
  }
  $s.missing_files = $missing

  # M2 preset payload checks
  $s.preset_yaml_sha256 = Get-Sha256 (Join-Path $InstallDir 'preset\m2-fix\rime_ice.custom.yaml')
  $s.preset_yaml_sha256_preset_copy = Get-Sha256 (Join-Path $InstallDir 'preset\rime-ice\rime_ice.custom.yaml')
  $s.preset_phrase_bytes = 0
  $pt = Read-TextUtf8 (Join-Path $InstallDir 'preset\rime-ice\custom_phrase.txt')
  if ($pt -ne $null) {
    $s.preset_phrase_bytes = $pt.Length
    $s.preset_phrase_marker_count = Get-LineCount $pt "今天天气很好`tjintiantianqihenha"
    $s.preset_phrase_alias_counts = @($ALIAS_LINES | ForEach-Object { Get-LineCount $pt $_ })
  } else {
    $s.preset_phrase_marker_count = 0; $s.preset_phrase_alias_counts = @()
  }
  $s.preset_m2fix_phrase_sha256 = Get-Sha256 (Join-Path $InstallDir 'preset\m2-fix\custom_phrase_m2.txt')
  $s.preset_dict_sha256 = Get-Sha256 (Join-Path $InstallDir 'preset\rime-ice\rime_ice.dict.yaml')
  $s.preset_dict_has_en_mixed = ((Read-TextUtf8 (Join-Path $InstallDir 'preset\rime-ice\rime_ice.dict.yaml')) -match 'en_mixed')
  $s.preset_enmixed_sha256 = Get-Sha256 (Join-Path $InstallDir 'preset\rime-ice\en_mixed.dict.yaml')
  $s.preset_m3fix_dict_sha256 = Get-Sha256 (Join-Path $InstallDir 'preset\m3-fix\rime_ice.dict.yaml')
  $s.preset_m3fix_enmixed_sha256 = Get-Sha256 (Join-Path $InstallDir 'preset\m3-fix\en_mixed.dict.yaml')
  $s.preset_m3fix_phrase_sha256 = Get-Sha256 (Join-Path $InstallDir 'preset\m3-fix\custom_phrase_m3_add.txt')
  $ptText = Read-TextUtf8 (Join-Path $InstallDir 'preset\rime-ice\custom_phrase.txt')
  $s.preset_phrase_m3_marker_count = Get-LineCount $ptText "组织`tzzuhi"
  $s.preset_phrase_m2_marker_count = Get-LineCount $ptText "今天天气很好`tjintiantianqihenha"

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
  $s.user_fix = Get-UserFixState
  $deployBuild = Join-Path $userRime 'build'
  if (Test-Path $deployBuild) {
    $s.deploy_build_files = (Get-ChildItem $deployBuild -File | Measure-Object).Count
  } else { $s.deploy_build_files = 0 }
  $s.deploy_rime_ice_files = @('rime_ice.prism.bin', 'rime_ice.table.bin', 'rime_ice.reverse.bin', 'rime_ice.schema.yaml' | Where-Object { Test-Path (Join-Path $deployBuild $_) })
  $s.user_rime_dirs = if (Test-Path $userRime) { @(Get-ChildItem $userRime -Directory | ForEach-Object { $_.Name }) } else { @() }
  $compiled = Join-Path $deployBuild 'rime_ice.schema.yaml'
  $ct = Read-TextUtf8 $compiled
  $s.compiled_schema_has_max_sentences_3 = ($ct -ne $null -and $ct -match 'max_sentences:\s*3')
  $s.compiled_schema_emoji_reset0 = ($ct -ne $null -and $ct -match '(?s)- name: emoji\s+reset: 0')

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
  param([string]$FilePath, [string[]]$ArgumentList = @(), [int]$TimeoutSec = 600)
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
  ($result | ConvertTo-Json -Depth 10) | Set-Content -Path $ResultFile -Encoding UTF8
  Write-Host 'ERROR: must run as Administrator'
  exit 1
}
if (-not (Test-Path $Installer)) {
  $result.errors += "installer not found: $Installer"
  ($result | ConvertTo-Json -Depth 10) | Set-Content -Path $ResultFile -Encoding UTF8
  exit 1
}

$fixYamlSha = Get-Sha256 $FixYaml
$pristineBytes = (Get-Item $PristinePhrase).Length
$fixPhraseBytes = (Get-Item (Join-Path (Split-Path $FixYaml -Parent) 'custom_phrase_m2.txt')).Length
$fixAddBytes = (Get-Item $FixPhraseAdd).Length
$expectedCpBytes = $pristineBytes + $fixAddBytes
$fixDictSha = Get-Sha256 $FixDict
$fixEnMixedSha = Get-Sha256 $FixEnMixed
$fixPhraseAddSha = Get-Sha256 $FixPhraseAdd
$pristineDictSha = Get-Sha256 $PristineDict
Write-Log "=== M3 install test start (admin=$($result.is_admin)) ==="
Write-Log "installer: $Installer"
Write-Log "install dir: $InstallDir"
Write-Log "expected: fix_yaml_sha=$fixYamlSha pristine_cp=$pristineBytes fix_add=$fixAddBytes expected_cp=$expectedCpBytes dict_sha=$fixDictSha en_mixed_sha=$fixEnMixedSha"
$result.before = Get-State
Write-Log ("before: root={0} version={1} missing={2} userRime={3}" -f $result.before.reg_weasel_root, $(if ($result.before.uninstall_key) { $result.before.uninstall_key.DisplayVersion } else { '' }), ($result.before.missing_files -join ','), $result.before.user_rime_exists)

# ---------------- 0. preflight: simulate M1-era user data ----------------
Write-Log '--- 0. preflight (simulate M2-era user data) ---'
if (-not (Test-Path $BackupDir)) { New-Item -ItemType Directory -Path $BackupDir -Force | Out-Null }
$userRime = Join-Path $env:APPDATA 'Rime'
$uYaml = Join-Path $userRime 'rime_ice.custom.yaml'
$uCp = Join-Path $userRime 'custom_phrase.txt'
$uDict = Join-Path $userRime 'rime_ice.dict.yaml'
$uEnmix = Join-Path $userRime 'en_mixed.dict.yaml'
foreach ($pair in @(@($uYaml, 'rime_ice.custom.yaml'), @($uCp, 'custom_phrase.txt'), @($uDict, 'rime_ice.dict.yaml'), @($uEnmix, 'en_mixed.dict.yaml'))) {
  if (Test-Path $pair[0]) { Copy-Item -Path $pair[0] -Destination (Join-Path $BackupDir $pair[1]) -Force }
}
if (Test-Path $uEnmix) { Remove-Item -Path $uEnmix -Force }
Copy-Item -Path $PristinePhrase -Destination $uCp -Force
Copy-Item -Path $PristineDict -Destination $uDict -Force
$result.simulated_m2_user = Get-UserFixState
Write-Log ("simulated M2-era user: yaml_exists={0} cp_bytes={1} cp_marker={2} dict_has_en_mixed={3} enmixed_exists={4}" -f $result.simulated_m2_user.yaml_exists, $result.simulated_m2_user.cp_bytes, $result.simulated_m2_user.cp_marker_count, $result.simulated_m2_user.dict_has_en_mixed, $result.simulated_m2_user.enmixed_exists)

# ---------------- A. silent install ----------------
Write-Log '--- A. silent install (upgrade from M2-era user data) ---'
$sw = [System.Diagnostics.Stopwatch]::StartNew()
try {
  $r = Invoke-WaitProcess -FilePath $Installer -ArgumentList @('/S', "/D=$InstallDir") -TimeoutSec 600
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
Write-Log ("after install: dir={0} missing={1} version={2} root={3} run={4} server={5} shortcuts={6} buildFiles={7}" -f `
  $result.after_install.install_dir_exists, ($result.after_install.missing_files -join ','), $(if ($result.after_install.uninstall_key) { $result.after_install.uninstall_key.DisplayVersion } else { '' }), $result.after_install.reg_weasel_root, $result.after_install.run_value, $result.after_install.weasel_server_path, `
  ($result.after_install.startmenu_files -join ','), $result.after_install.deploy_build_files)
Write-Log ("after install user fix: yaml_exists={0} cp_bytes={1} marker={2} m3_marker={3} dict_has_en_mixed={4} enmixed_exists={5} enmixed_sha={6}" -f `
  $result.after_install.user_fix.yaml_exists, $result.after_install.user_fix.cp_bytes, `
  $result.after_install.user_fix.cp_marker_count, $result.after_install.user_fix.cp_m3_marker_count, `
  $result.after_install.user_fix.dict_has_en_mixed, $result.after_install.user_fix.enmixed_exists, $result.after_install.user_fix.enmixed_sha256)
if ($result.after_install.install_log) {
  Write-Log ("install-log: product={0} m2_yaml={1} m2_phrase={2} m3_dict={3} m3_en_mixed={4} m3_phrase={5} preset_mode={6} deploy={7}" -f `
    $result.after_install.install_log['product_version'], $result.after_install.install_log['m2_custom_yaml'], $result.after_install.install_log['m2_custom_phrase'], $result.after_install.install_log['m3_dict'], $result.after_install.install_log['m3_en_mixed'], $result.after_install.install_log['m3_custom_phrase'], $result.after_install.install_log['preset_mode'], $result.after_install.install_log['deploy_exit'])
}

# ---------------- B. silent uninstall ----------------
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
Write-Log ("after uninstall: dir={0} dll32={1} dll64={2} root={3} uninstallKey={4} run={5} server={6} shortcuts={7} userRimeExists={8} userFixYaml={9} userCpBytes={10}" -f `
  $result.after_uninstall.install_dir_exists, $result.after_uninstall.system32_dll, $result.after_uninstall.syswow64_dll, `
  $result.after_uninstall.reg_weasel_root, [bool]$result.after_uninstall.uninstall_key, $result.after_uninstall.run_value, `
  $result.after_uninstall.weasel_server_path, $result.after_uninstall.startmenu_exists, $result.after_uninstall.user_rime_exists, `
  $result.after_uninstall.user_fix.yaml_exists, $result.after_uninstall.user_fix.cp_bytes)

# ---------------- C. reinstall (final state) ----------------
Write-Log '--- C. reinstall final state (idempotent step) ---'
$sw2 = [System.Diagnostics.Stopwatch]::StartNew()
try {
  $r3 = Invoke-WaitProcess -FilePath $Installer -ArgumentList @('/S', "/D=$InstallDir") -TimeoutSec 600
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
Write-Log ("final: dir={0} missing={1} version={2} server={3} buildFiles={4} userFixYaml={5} userCpBytes={6} marker={7} alias_counts=[{8}]" -f `
  $result.final.install_dir_exists, ($result.final.missing_files -join ','), $(if ($result.final.uninstall_key) { $result.final.uninstall_key.DisplayVersion } else { '' }), `
  $result.final.weasel_server_path, $result.final.deploy_build_files, $result.final.user_fix.yaml_exists, $result.final.user_fix.cp_bytes, `
  $result.final.user_fix.cp_marker_count, ($result.final.user_fix.cp_alias_counts -join ','))
if ($result.final.install_log) {
  Write-Log ("reinstall install-log: product={0} m2_yaml={1} m2_phrase={2} m3_dict={3} m3_en_mixed={4} m3_phrase={5} deploy={6}" -f `
    $result.final.install_log['product_version'], $result.final.install_log['m2_custom_yaml'], $result.final.install_log['m2_custom_phrase'], $result.final.install_log['m3_dict'], $result.final.install_log['m3_en_mixed'], $result.final.install_log['m3_custom_phrase'], $result.final.install_log['deploy_exit'])
}

# ---------------- D. live typing probe ----------------
Write-Log '--- D. live typing probe ---'
$probe = [ordered]@{ ran = $false; exit = $null; passed = 0; total = 0; path = $ProbeOut }
try {
  if (Test-Path $ProbeOut) { Remove-Item $ProbeOut -Force }
  $rp = Invoke-WaitProcess -FilePath 'powershell.exe' -ArgumentList @('-NoProfile', '-STA', '-ExecutionPolicy', 'Bypass', '-File', $ProbeScript, '-OutFile', $ProbeOut) -TimeoutSec 180
  $probe.exit = $rp.exit
  $probe.ran = $true
  if (Test-Path $ProbeOut) {
    $pj = Get-Content $ProbeOut -Raw -Encoding UTF8 | ConvertFrom-Json
    $probe.passed = [int]$pj.passed
    $probe.total = [int]$pj.total
    if ($pj.error) { $probe.error = [string]$pj.error }
  }
} catch {
  $result.errors += "probe exception: $($_.Exception.Message)"
}
$result.probe = $probe
Write-Log ("probe: ran={0} exit={1} passed={2}/{3}" -f $probe.ran, $probe.exit, $probe.passed, $probe.total)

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
  uninstall_display_version_m2 = ($ai.uninstall_key -ne $null -and $ai.uninstall_key.DisplayVersion -eq $EXPECT_VERSION)
  run_value_written = (($ai.run_value -eq ('"' + $InstallDir + '\WeaselServer.exe"')) -or ($ai.install_log -ne $null -and [string]$ai.install_log['run_value_written'] -eq ('"' + $InstallDir + '\WeaselServer.exe"')))
  installer_logged_run_value = ($ai.install_log -ne $null -and [string]$ai.install_log['run_value_written'] -eq ('"' + $InstallDir + '\WeaselServer.exe"'))
  installer_logged_product_version_m2 = ($ai.install_log -ne $null -and [string]$ai.install_log['product_version'] -eq $EXPECT_VERSION)
  installer_setup_exit_zero = ($ai.install_log -ne $null -and [string]$ai.install_log['weasel_setup_exit'] -eq '0')
  installer_deploy_exit_zero = ($ai.install_log -ne $null -and [string]$ai.install_log['deploy_exit'] -eq '0')
  system32_dll_installed = ($ai.system32_dll -and $ai.system32_sha256 -eq $ai.installed_dll_sha256)
  syswow64_dll_installed = ($ai.syswow64_dll -and $ai.syswow64_sha256 -eq $ai.installed_x86_dll_sha256)
  startmenu_created = ($ai.startmenu_exists -and $ai.startmenu_files.Count -ge 3)
  preset_copied_to_user_dir = ($ai.user_rime_schema -eq $true)
  deploy_build_generated = ($ai.deploy_build_files -ge 2 -and $ai.deploy_rime_ice_files.Count -ge 3)
  tsf_profile_listed = ($ai.tsf_profile_listed -eq $true)
  server_running_from_install_dir = ($ai.weasel_server_path -eq (Join-Path $InstallDir 'WeaselServer.exe'))

  # M2 specific: preset payload + upgrade branch + idempotency
  preset_m2_yaml_present = ($ai.preset_yaml_sha256 -eq $fixYamlSha -and $ai.preset_yaml_sha256_preset_copy -eq $fixYamlSha)
  preset_m2_phrase_has_aliases = ($ai.preset_phrase_marker_count -eq 1 -and (@($ai.preset_phrase_alias_counts | Where-Object { $_ -eq 1 }).Count -eq $ALIAS_LINES.Count))
  upgrade_yaml_installed = ($ai.install_log -ne $null -and [string]$ai.install_log['m2_custom_yaml'] -eq 'skipped_existing')
  upgrade_phrase_appended = ($ai.install_log -ne $null -and [string]$ai.install_log['m2_custom_phrase'] -eq 'present')
  upgrade_m3_dict_installed = ($ai.install_log -ne $null -and [string]$ai.install_log['m3_dict'] -eq 'installed')
  upgrade_m3_enmixed_installed = ($ai.install_log -ne $null -and [string]$ai.install_log['m3_en_mixed'] -eq 'installed')
  upgrade_m3_phrase_appended = ($ai.install_log -ne $null -and [string]$ai.install_log['m3_custom_phrase'] -eq 'appended')
  preset_m3_files_valid = ($ai.preset_dict_has_en_mixed -and $ai.preset_dict_sha256 -eq $fixDictSha -and $ai.preset_enmixed_sha256 -eq $fixEnMixedSha -and $ai.preset_m3fix_dict_sha256 -eq $fixDictSha -and $ai.preset_m3fix_enmixed_sha256 -eq $fixEnMixedSha -and $ai.preset_m3fix_phrase_sha256 -eq $fixPhraseAddSha)
  preset_m3_phrase_has_markers = ($ai.preset_phrase_m2_marker_count -eq 1 -and $ai.preset_phrase_m3_marker_count -eq 1)
  user_yaml_valid = ($ai.user_fix.yaml_exists -and $ai.user_fix.yaml_sha256 -eq $fixYamlSha -and $ai.user_fix.yaml_has_reset0 -and $ai.user_fix.yaml_has_max_sentences)
  user_dict_valid = ($ai.user_fix.dict_exists -and $ai.user_fix.dict_has_en_mixed -and $ai.user_fix.dict_sha256 -eq $fixDictSha)
  user_enmixed_valid = ($ai.user_fix.enmixed_exists -and $ai.user_fix.enmixed_sha256 -eq $fixEnMixedSha)
  user_phrase_appended_clean = ($ai.user_fix.cp_bytes -eq $expectedCpBytes -and (-not $ai.user_fix.cp_has_bom) -and $ai.user_fix.cp_marker_count -eq 1 -and $ai.user_fix.cp_m3_marker_count -eq 1 -and (@($ai.user_fix.cp_alias_counts | Where-Object { $_ -eq 1 }).Count -eq $ALIAS_LINES.Count))
  compiled_schema_patched = ($ai.compiled_schema_has_max_sentences_3 -and $ai.compiled_schema_emoji_reset0)
  reinstall_yaml_skipped = ($fn.install_log -ne $null -and [string]$fn.install_log['m2_custom_yaml'] -eq 'skipped_existing')
  reinstall_phrase_present = ($fn.install_log -ne $null -and [string]$fn.install_log['m2_custom_phrase'] -eq 'present')
  reinstall_m3_idempotent = ($fn.install_log -ne $null -and [string]$fn.install_log['m3_dict'] -eq 'present' -and [string]$fn.install_log['m3_en_mixed'] -eq 'present' -and [string]$fn.install_log['m3_custom_phrase'] -eq 'present')
  reinstall_idempotent = ($fn.user_fix.cp_bytes -eq $expectedCpBytes -and $fn.user_fix.cp_marker_count -eq 1 -and $fn.user_fix.cp_m3_marker_count -eq 1 -and $fn.user_fix.yaml_sha256 -eq $fixYamlSha -and $fn.user_fix.dict_has_en_mixed -and $fn.user_fix.enmixed_sha256 -eq $fixEnMixedSha)

  uninstall_exit_zero = ($result.steps.uninstall_exit -eq 0)
  uninstall_dir_removed = (-not $au.install_dir_exists)
  uninstall_system_dlls_removed = ((-not $au.system32_dll) -and (-not $au.syswow64_dll))
  uninstall_registry_removed = (($au.reg_weasel_root -eq $null) -and ($au.uninstall_key -eq $null))
  uninstall_run_removed = ($au.run_value -eq $null)
  uninstall_shortcuts_removed = (-not $au.startmenu_exists)
  uninstall_server_stopped = ($au.weasel_server_path -eq $null)
  uninstall_keeps_user_data = ($au.user_rime_exists -eq $true)
  uninstall_keeps_m2_fix = ($au.user_fix.yaml_exists -and $au.user_fix.cp_bytes -eq $expectedCpBytes)
  uninstall_keeps_m3_fix = ($au.user_fix.dict_has_en_mixed -and $au.user_fix.enmixed_exists -and $au.user_fix.cp_m3_marker_count -eq 1)
  reinstall_exit_zero = ($result.steps.reinstall_exit -eq 0)
  reinstall_files_present = ($fn.missing_files.Count -eq 0)
  reinstall_server_running = ($fn.weasel_server_path -eq (Join-Path $InstallDir 'WeaselServer.exe'))
  live_probe_26_of_26 = ($probe.ran -and $probe.passed -eq 26 -and $probe.total -eq 26)
}
$failed = @()
foreach ($k in $checks.Keys) { if (-not $checks[$k]) { $failed += $k } }
$result.checks = $checks
$result.failed_checks = $failed
$result.install_log_after_install = $ai.install_log
$result.install_log_final = $fn.install_log
$result.run_value_live_after_install = $ai.run_value
$result.run_value_live_final = $fn.run_value
$result.finished_at = (Get-Date).ToString('o')
Write-Log ("CHECKS: {0}/{1} passed; failed=[{2}]" -f ($checks.Keys.Count - $failed.Count), $checks.Keys.Count, ($failed -join ','))
Write-Log "=== M3 install test end ==="

$result | ConvertTo-Json -Depth 12 | Set-Content -Path $ResultFile -Encoding UTF8
if ($failed.Count -eq 0) { exit 0 } else { exit 2 }
