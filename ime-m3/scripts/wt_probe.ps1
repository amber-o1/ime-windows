#requires -Version 5.1
<#
  App compatibility probe: drives a real application window with SendInput keys
  routed through the active (Weasel) TSF profile and reads the result back.

  Modes:
    notepad  : launch notepad on a temp file, type, Ctrl+S, read the file back
    terminal : Windows Terminal running pwsh Read-Host, read back via file
    browser  : Chrome/Edge on a local HTML page with textarea, Ctrl+A/C readback
               (optional password field when -Field password)

  Writes a JSON record to -OutFile.
#>
param(
  [Parameter(Mandatory = $true)][ValidateSet('notepad', 'terminal', 'browser', 'password')][string]$Mode,
  [string]$InputText = 'nihao ',
  [string]$Field = 'textarea',
  [string]$Exe = '',
  [string]$OutFile = '',
  [int]$SettleMs = 900
)

Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
. (Join-Path $PSScriptRoot 'ImeControl.ps1')

Add-Type @"
using System;
using System.Text;
using System.Collections.Generic;
using System.Runtime.InteropServices;
public static class AppProbe {
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left, Top, Right, Bottom; }
  public delegate bool EnumProc(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc p, IntPtr l);
  [DllImport("user32.dll", CharSet = CharSet.Unicode)] public static extern int GetClassName(IntPtr h, StringBuilder sb, int n);
  [DllImport("user32.dll", CharSet = CharSet.Unicode)] public static extern int GetWindowText(IntPtr h, StringBuilder sb, int n);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr hWnd);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr hWnd, out RECT r);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int cmd);
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);

  [StructLayout(LayoutKind.Sequential)]
  struct KEYBDINPUT { public ushort wVk; public ushort wScan; public uint dwFlags; public uint time; public IntPtr dwExtraInfo; }
  [StructLayout(LayoutKind.Explicit, Size = 40)]
  struct INPUT { [FieldOffset(0)] public uint type; [FieldOffset(8)] public KEYBDINPUT ki; }
  [DllImport("user32.dll", SetLastError = true)] static extern uint SendInput(uint n, INPUT[] inputs, int cbSize);

  static INPUT Key(ushort vk, uint flags) {
    INPUT i = new INPUT(); i.type = 1; i.ki.wVk = vk; i.ki.dwFlags = flags; return i;
  }
  public static int SendChar(char c) {
    bool shift = char.IsUpper(c);
    char u = char.ToUpperInvariant(c);
    ushort vk = u == ' ' ? (ushort)0x20 : (u == ',' ? (ushort)0xBC : (ushort)u);
    var l = new List<INPUT>();
    if (shift) l.Add(Key(0x10, 0));
    l.Add(Key(vk, 0)); l.Add(Key(vk, 2));
    if (shift) l.Add(Key(0x10, 2));
    var a = l.ToArray();
    return (int)SendInput((uint)a.Length, a, Marshal.SizeOf(typeof(INPUT)));
  }
  public static int SendVk(ushort vk) {
    var a = new INPUT[] { Key(vk, 0), Key(vk, 2) };
    return (int)SendInput((uint)a.Length, a, Marshal.SizeOf(typeof(INPUT)));
  }
  public static int SendCtrl(ushort vk) {
    var a = new INPUT[] { Key(0x11, 0), Key(vk, 0), Key(vk, 2), Key(0x11, 2) };
    return (int)SendInput((uint)a.Length, a, Marshal.SizeOf(typeof(INPUT)));
  }
  public static int WinSpace() {
    var a = new INPUT[] { Key(0x5B, 0), Key(0x20, 0), Key(0x20, 2), Key(0x5B, 2) };
    return (int)SendInput((uint)a.Length, a, Marshal.SizeOf(typeof(INPUT)));
  }

  public static string ClassInfo(string cls) {
    string result = "";
    EnumWindows((h, l) => {
      var sb = new StringBuilder(256);
      GetClassName(h, sb, sb.Capacity);
      if (sb.ToString() == cls) {
        RECT r; GetWindowRect(h, out r);
        result = string.Format("{0},{1},{2},{3},{4}", IsWindowVisible(h) ? 1 : 0, r.Left, r.Top, r.Right, r.Bottom);
        return false;
      }
      return true;
    }, IntPtr.Zero);
    return result;
  }

  public static IntPtr FindWindowByTitle(string titlePart, uint pid) {
    IntPtr found = IntPtr.Zero;
    EnumWindows((h, l) => {
      if (!IsWindowVisible(h)) return true;
      uint wpid; GetWindowThreadProcessId(h, out wpid);
      if (pid != 0 && wpid != pid) return true;
      var sb = new StringBuilder(512);
      GetWindowText(h, sb, sb.Capacity);
      if (sb.ToString().IndexOf(titlePart, StringComparison.OrdinalIgnoreCase) >= 0) {
        found = h; return false;
      }
      return true;
    }, IntPtr.Zero);
    return found;
  }

  [DllImport("user32.dll")] static extern bool PostMessage(IntPtr h, uint msg, IntPtr w, IntPtr l);
  public static void CloseWindow(IntPtr h) { if (h != IntPtr.Zero) PostMessage(h, 0x0010, IntPtr.Zero, IntPtr.Zero); }

  public static void Focus(IntPtr h) {
    if (h == IntPtr.Zero) return;
    ShowWindow(h, 9);
    SetForegroundWindow(h);
  }
  public static string WindowTitle(IntPtr h) {
    var sb = new StringBuilder(512);
    GetWindowText(h, sb, sb.Capacity);
    return sb.ToString();
  }
}
"@

$result = [ordered]@{
  mode = $Mode; field = $Field; input = $InputText
  is_admin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
  exe = $Exe; started_ok = $false; window_found = $false; window_title = ''
  activate_hr = $null; keys_sent = 0; send_fails = 0
  cand_seen = $false; cand_rect = ''; readback = ''; readback_raw = ''
  cand_samples = @(); error = $null; notes = ''
}

function Send-AllKeys {
  param([string]$Text, [IntPtr]$Hwnd)
  $script:result.cand_seen = $false
  for ($i = 0; $i -lt $Text.Length; $i++) {
    $ch = [string]$Text[$i]
    $r = [AppProbe]::SendChar([char]$ch)
    if ($r -eq 0) { $script:result.send_fails++ }
    $script:result.keys_sent++
    Start-Sleep -Milliseconds 70
  }
}

function Ensure-WeaselActive {
  # Cycle the foreground thread's input method with Win+Space until composing
  # 'a' brings up the Weasel candidate panel. Returns the number of tries.
  for ($t = 1; $t -le 6; $t++) {
    [void][AppProbe]::SendChar('a')
    Start-Sleep -Milliseconds 350
    $ci = [AppProbe]::ClassInfo('WeaselPanel')
    $weasel = $false
    if ($ci) {
      $parts = $ci.Split(',')
      if ($parts[0] -eq '1') { $weasel = $true }
    }
    if ($weasel) {
      [void][AppProbe]::SendVk(0x1B)
      Start-Sleep -Milliseconds 250
      $script:result.notes += "weasel_active_after_try=$t; "
      return $t
    }
    [void][AppProbe]::SendVk(0x1B)
    Start-Sleep -Milliseconds 180
    # if the probe char landed as plain text (latin layout), undo it
    [void][AppProbe]::SendCtrl(0x5A)
    Start-Sleep -Milliseconds 150
    [void][AppProbe]::WinSpace()
    Start-Sleep -Milliseconds 450
  }
  $script:result.error = 'could not activate Weasel via Win+Space'
  return 0
}

try {
  switch ($Mode) {
    'password' {
      if (-not $Exe) { throw 'password mode needs -Exe' }
      $page = Join-Path $env:TEMP ('ime_matrix_pw_{0}.html' -f $PID)
      $html = @'
<!doctype html><html><head><meta charset="utf-8"><title>IME_PW_PAGE</title></head><body>
<textarea id="ta" autofocus style="width:420px;height:80px;font-size:20px"></textarea>
<input id="pw" type="password" autocomplete="off" style="width:420px;height:40px;font-size:20px">
<script>
function upd(){document.title='IME_PW|'+encodeURIComponent(document.getElementById('pw').value)+'|'+encodeURIComponent(document.getElementById('ta').value)+'|'+(document.activeElement?document.activeElement.id:'');}
setInterval(upd,100);document.addEventListener('keyup',upd);document.addEventListener('input',upd);upd();
</script></body></html>
'@
      Set-Content -Path $page -Value $html -Encoding UTF8
      $url = 'file:///' + ($page -replace '\\', '/')
      $profileDir = Join-Path $env:TEMP ('ime_matrix_pwprofile_{0}' -f $PID)
      $p = Start-Process -FilePath $Exe -ArgumentList @('--user-data-dir="' + $profileDir + '"', '--no-first-run', '--no-default-browser-check', '--new-window', $url) -PassThru
      $script:result.started_ok = $true
      $h = [IntPtr]::Zero
      for ($i = 0; $i -lt 30 -and $h -eq [IntPtr]::Zero; $i++) {
        Start-Sleep -Milliseconds 700
        $h = [AppProbe]::FindWindowByTitle('IME_PW_PAGE', 0)
        if ($h -eq [IntPtr]::Zero) { $h = [AppProbe]::FindWindowByTitle('IME_PW|', 0) }
      }
      if ($h -eq [IntPtr]::Zero) { $script:result.error = 'password page window not found' }
      else {
        $script:result.window_found = $true
        $script:result.window_title = [AppProbe]::WindowTitle($h)
        [AppProbe]::Focus($h)
        Start-Sleep -Milliseconds 900
        $script:result.activate_hr = Ensure-WeaselActive
        if ($script:result.activate_hr -ne 0) {
          # clear textarea left by the activation probe
          [void][AppProbe]::SendCtrl(0x41); Start-Sleep -Milliseconds 80
          [void][AppProbe]::SendVk(0x2E); Start-Sleep -Milliseconds 250
          $samples = @()
          $samples += ('before_tab:' + [AppProbe]::WindowTitle($h))
          [void][AppProbe]::SendVk(0x09)   # Tab -> password input
          Start-Sleep -Milliseconds 300
          $samples += ('after_tab:' + [AppProbe]::WindowTitle($h))
          foreach ($ch in $InputText.TrimEnd().ToCharArray()) {
            [void][AppProbe]::SendChar($ch)
            Start-Sleep -Milliseconds 70
            $ci = [AppProbe]::ClassInfo('WeaselPanel')
            $vis = $false
            if ($ci) {
              $parts = $ci.Split(',')
              if ($parts[0] -eq '1') { $vis = $true; $script:result.cand_seen = $true; $script:result.cand_rect = ($parts[1..4] -join ',') }
            }
            $script:result.cand_samples += [string]$vis
          }
          Start-Sleep -Milliseconds 300
          $samples += ('before_space:' + [AppProbe]::WindowTitle($h))
          [void][AppProbe]::SendChar(' ')
          Start-Sleep -Milliseconds 300
          $samples += ('after_space:' + [AppProbe]::WindowTitle($h))
          [void][AppProbe]::SendVk(0x1B)
          Start-Sleep -Milliseconds 200
          $samples += ('after_esc:' + [AppProbe]::WindowTitle($h))
          $script:result.notes = ($samples -join ' || ')
        }
      }
      try { Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue } catch {}
    }
    'notepad' {
      $tmp = Join-Path $env:TEMP ('ime_matrix_notepad_{0}.txt' -f $PID)
      Set-Content -Path $tmp -Value '' -Encoding UTF8 -NoNewline
      $p = Start-Process -FilePath 'notepad.exe' -ArgumentList ('"' + $tmp + '"') -PassThru
      $script:result.started_ok = $true
      $h = [IntPtr]::Zero
      $tag = [System.IO.Path]::GetFileName($tmp)
      for ($i = 0; $i -lt 20 -and $h -eq [IntPtr]::Zero; $i++) {
        Start-Sleep -Milliseconds 400
        $h = [AppProbe]::FindWindowByTitle($tag, 0)
      }
      if ($h -ne [IntPtr]::Zero) {
        $script:result.window_found = $true
        $script:result.window_title = [AppProbe]::WindowTitle($h)
        [AppProbe]::Focus($h)
        Start-Sleep -Milliseconds 500
        $script:result.activate_hr = Ensure-WeaselActive
        if ($script:result.activate_hr -eq 0) { break }
        # type and look for candidate panel mid-composition
        $text = $InputText.TrimEnd()
        Send-AllKeys -Text $text -Hwnd $h
        for ($k = 0; $k -lt 12 -and -not $script:result.cand_seen; $k++) {
          Start-Sleep -Milliseconds 100
          $ci = [AppProbe]::ClassInfo('WeaselPanel')
          $script:result.cand_samples += $ci
          if ($ci) {
            $parts = $ci.Split(',')
            if ($parts[0] -eq '1') { $script:result.cand_seen = $true; $script:result.cand_rect = ($parts[1..4] -join ',') }
          }
        }
        Start-Sleep -Milliseconds 150
        [void][AppProbe]::SendChar(' ')
        Start-Sleep -Milliseconds 250
        # save: Ctrl+S
        [void][AppProbe]::SendCtrl(0x53)
        Start-Sleep -Milliseconds 1200
        if (Test-Path $tmp) { $script:result.readback = [System.IO.File]::ReadAllText($tmp) }
        Start-Sleep -Milliseconds 200
        [AppProbe]::CloseWindow($h)
        Start-Sleep -Milliseconds 300
      }
      else { $script:result.error = 'notepad window not found' }
    }
    'browser' {
      if (-not $Exe) { throw 'browser mode needs -Exe' }
      $page = Join-Path $env:TEMP ('ime_matrix_page_{0}.html' -f $PID)
      $ctrl = if ($Field -eq 'password') { '<input id="f" type="password" autofocus style="width:400px;height:40px;font-size:20px">' }
              else { '<textarea id="f" autofocus style="width:400px;height:120px;font-size:20px"></textarea>' }
      $html = '<!doctype html><html><head><meta charset="utf-8"><title>IME_MATRIX_PAGE</title></head><body>' + $ctrl + '<script>window.addEventListener("load",function(){document.getElementById("f").focus();});</script></body></html>'
      Set-Content -Path $page -Value $html -Encoding UTF8
      $url = 'file:///' + ($page -replace '\\', '/')
      $profileDir = Join-Path $env:TEMP ('ime_matrix_profile_{0}' -f $PID)
      $p = Start-Process -FilePath $Exe -ArgumentList @('--user-data-dir="' + $profileDir + '"', '--no-first-run', '--no-default-browser-check', '--new-window', $url) -PassThru
      $script:result.started_ok = $true
      $h = [IntPtr]::Zero
      for ($i = 0; $i -lt 30 -and $h -eq [IntPtr]::Zero; $i++) {
        Start-Sleep -Milliseconds 700
        $h = [AppProbe]::FindWindowByTitle('IME_MATRIX_PAGE', 0)
        if ($h -eq [IntPtr]::Zero) { $h = [AppProbe]::FindWindowByTitle('IME_MATRIX_PAGE', [uint32]$p.Id) }
      }
      if ($h -ne [IntPtr]::Zero) {
        $script:result.window_found = $true
        $script:result.window_title = [AppProbe]::WindowTitle($h)
        [AppProbe]::Focus($h)
        Start-Sleep -Milliseconds 900
        $script:result.activate_hr = Ensure-WeaselActive
        if ($script:result.activate_hr -eq 0) { break }
        $text = $InputText.TrimEnd()
        Send-AllKeys -Text $text -Hwnd $h
        for ($k = 0; $k -lt 12 -and -not $script:result.cand_seen; $k++) {
          Start-Sleep -Milliseconds 100
          $ci = [AppProbe]::ClassInfo('WeaselPanel')
          $script:result.cand_samples += $ci
          if ($ci) {
            $parts = $ci.Split(',')
            if ($parts[0] -eq '1') { $script:result.cand_seen = $true; $script:result.cand_rect = ($parts[1..4] -join ',') }
          }
        }
        Start-Sleep -Milliseconds 150
        [void][AppProbe]::SendChar(' ')
        Start-Sleep -Milliseconds 250
        # select all + copy
        Set-Clipboard -Value '<<EMPTY>>'
        [void][AppProbe]::SendCtrl(0x41)
        Start-Sleep -Milliseconds 100
        [void][AppProbe]::SendCtrl(0x43)
        Start-Sleep -Milliseconds 400
        $script:result.readback = (Get-Clipboard -Raw)
      }
      else { $script:result.error = 'browser window not found' }
      try { Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue } catch {}
    }
    'terminal' {
      $out = Join-Path $env:TEMP ('ime_matrix_term_{0}.txt' -f $PID)
      if (Test-Path $out) { Remove-Item $out -Force -ErrorAction SilentlyContinue }
      $tag = 'IME_TERM_{0}' -f $PID
      # classic PowerShell console (conhost): title is set by the script itself
      $line = "`$Host.UI.RawUI.WindowTitle = '$tag'; `$s = Read-Host; [IO.File]::WriteAllText('$out', `$s, [Text.UTF8Encoding]::new(`$false))"
      $ps1 = Join-Path $env:TEMP ('ime_matrix_term_{0}.ps1' -f $PID)
      [System.IO.File]::WriteAllText($ps1, $line, [System.Text.UTF8Encoding]::new($true))
      $wt = Join-Path $env:LOCALAPPDATA 'Microsoft\WindowsApps\wt.exe'
      $p = Start-Process -FilePath $wt -ArgumentList @('--title', $tag, 'powershell.exe', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', ('"' + $ps1 + '"')) -PassThru
      $script:result.started_ok = $true
      $h = [IntPtr]::Zero
      for ($i = 0; $i -lt 40 -and $h -eq [IntPtr]::Zero; $i++) {
        Start-Sleep -Milliseconds 500
        $h = [AppProbe]::FindWindowByTitle($tag, 0)
      }
      if ($h -ne [IntPtr]::Zero) {
        $script:result.window_found = $true
        $script:result.window_title = [AppProbe]::WindowTitle($h)
        [AppProbe]::Focus($h)
        Start-Sleep -Milliseconds 900
        $script:result.activate_hr = Ensure-WeaselActive
        if ($script:result.activate_hr -eq 0) { break }
        Send-AllKeys -Text $InputText.TrimEnd() -Hwnd $h
        Start-Sleep -Milliseconds 200
        [void][AppProbe]::SendChar(' ')   # commit top candidate into the console line
        Start-Sleep -Milliseconds 300
        [void][AppProbe]::SendVk(0x0D)    # Enter submits Read-Host
        Start-Sleep -Milliseconds 1500
        if (Test-Path $out) { $script:result.readback = [System.IO.File]::ReadAllText($out) }
        else { $script:result.error = 'terminal readback file missing' }
      }
      else { $script:result.error = 'terminal window not found' }
    }
  }
}
catch { $script:result.error = $_.Exception.Message }

if ($OutFile) {
  $dir = Split-Path $OutFile -Parent
  if ($dir -and -not (Test-Path $dir)) { New-Item -ItemType Directory -Path $dir -Force | Out-Null }
  [System.IO.File]::WriteAllText($OutFile, ($script:result | ConvertTo-Json -Depth 4), [System.Text.UTF8Encoding]::new($false))
}
$script:result | ConvertTo-Json -Depth 4
