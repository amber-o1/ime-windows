#requires -Version 5.1
<#
  Win32 password EDIT regression probe.

  Hosts two WinForms TextBox controls on one form:
    * tbNormal : plain EDIT (control)
    * tbPw     : EDIT with UseSystemPasswordChar = true (Win32 ES_PASSWORD)

  Flow (single STA UI thread, one process):
    1. activate Weasel TSF profile, probe 'a' -> candidate panel must appear
    2. focus tbPw, type "zhongguo " with SendInput, sampling candidate window
       visibility after every keystroke
    3. focus tbNormal, type "zhongguo " again and verify IME still works there

  Writes one JSON record to -OutFile for later analysis against the TSF trace
  and the Rime userdb snapshot.
#>
param(
  [string]$OutFile = '',
  [int]$IntervalMs = 70
)

if (-not $OutFile) { $OutFile = Join-Path $PSScriptRoot '..\logs\pw-edit-probe.json' }

Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
. (Join-Path $PSScriptRoot 'ImeControl.ps1')

Add-Type @"
using System;
using System.Text;
using System.Collections.Generic;
using System.Runtime.InteropServices;
public static class PwNative {
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left, Top, Right, Bottom; }
  public delegate bool EnumProc(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] static extern bool EnumWindows(EnumProc p, IntPtr l);
  [DllImport("user32.dll", CharSet = CharSet.Unicode)] static extern int GetClassName(IntPtr h, StringBuilder sb, int n);
  [DllImport("user32.dll", CharSet = CharSet.Unicode)] public static extern int GetClassNameW(IntPtr h, StringBuilder sb, int n);
  [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr hWnd);
  [DllImport("user32.dll")] static extern bool GetWindowRect(IntPtr hWnd, out RECT r);
  [DllImport("user32.dll", EntryPoint = "GetWindowLong")] static extern int GetWindowLong32(IntPtr hWnd, int nIndex);
  [DllImport("user32.dll", EntryPoint = "SendMessageW")] static extern IntPtr SendMessageW(IntPtr hWnd, uint msg, IntPtr wParam, IntPtr lParam);
  [DllImport("user32.dll")] static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll", CharSet = CharSet.Unicode)] static extern int GetWindowTextW(IntPtr hWnd, StringBuilder sb, int n);
  [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr hWnd, out uint pid);
  [DllImport("user32.dll")] static extern bool SetForegroundWindow(IntPtr hWnd);
  [DllImport("user32.dll")] static extern IntPtr SetFocus(IntPtr hWnd);
  public static string FgInfo() {
    IntPtr fg = GetForegroundWindow();
    var sb = new StringBuilder(256); GetWindowTextW(fg, sb, sb.Capacity);
    var cb = new StringBuilder(256); GetClassNameW(fg, cb, cb.Capacity);
    uint pid; GetWindowThreadProcessId(fg, out pid);
    return string.Format("hwnd={0} pid={1} cls={2} title={3}", fg, pid, cb, sb);
  }
  [DllImport("user32.dll")] static extern bool AttachThreadInput(uint a, uint b, bool attach);
  [DllImport("user32.dll")] static extern bool ShowWindow(IntPtr h, int cmd);
  [DllImport("user32.dll")] static extern bool BringWindowToTop(IntPtr h);
  [DllImport("kernel32.dll")] static extern uint GetCurrentThreadId();
  [DllImport("user32.dll")] static extern void keybd_event(byte vk, byte scan, uint flags, UIntPtr extra);
  public static bool SetFg(IntPtr h) { return SetForegroundWindow(h); }
  public static void FocusNative(IntPtr h) { SetFocus(h); }
  public static void ForceForeground(IntPtr hWnd) {
    IntPtr fg = GetForegroundWindow();
    uint pid; uint fgTid = GetWindowThreadProcessId(fg, out pid);
    uint curTid = GetCurrentThreadId();
    bool attached = false;
    if (fgTid != 0 && fgTid != curTid) attached = AttachThreadInput(curTid, fgTid, true);
    ShowWindow(hWnd, 9);                            // SW_RESTORE
    BringWindowToTop(hWnd);
    SetForegroundWindow(hWnd);
    SetFocus(hWnd);
    if (attached) AttachThreadInput(curTid, fgTid, false);
  }

  [StructLayout(LayoutKind.Sequential)]
  struct KEYBDINPUT { public ushort wVk; public ushort wScan; public uint dwFlags; public uint time; public IntPtr dwExtraInfo; }
  [StructLayout(LayoutKind.Explicit, Size = 40)]
  struct INPUT { [FieldOffset(0)] public uint type; [FieldOffset(8)] public KEYBDINPUT ki; }
  [DllImport("user32.dll", SetLastError = true)] static extern uint SendInput(uint n, INPUT[] inputs, int cbSize);

  public static string Lookup(string cls) {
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

  public static string WindowInfo(IntPtr h) {
    var sb = new StringBuilder(256);
    GetClassNameW(h, sb, sb.Capacity);
    int style = GetWindowLong32(h, -16);           // GWL_STYLE
    IntPtr pw = SendMessageW(h, 0x00D2, IntPtr.Zero, IntPtr.Zero); // EM_GETPASSWORDCHAR
    return string.Format("class={0}; style=0x{1:X8}; es_password={2}; password_char=0x{3:X}",
      sb.ToString(), style, ((style & 0x20) != 0) ? 1 : 0, pw.ToInt64());
  }

  static INPUT Key(ushort vk, uint flags) {
    INPUT i = new INPUT();
    i.type = 1;
    i.ki.wVk = vk;
    i.ki.dwFlags = flags;
    return i;
  }

  public static void SendVk(ushort vk) {
    var a = new INPUT[] { Key(vk, 0), Key(vk, 2) };
    SendInput((uint)a.Length, a, Marshal.SizeOf(typeof(INPUT)));
  }

  public static int SendChar(char c) {
    bool shift = char.IsUpper(c);
    char u = char.ToUpperInvariant(c);
    ushort vk;
    if (u == ' ') vk = 0x20;
    else if (u == ',') vk = 0xBC;
    else vk = (ushort)u;
    var list = new List<INPUT>();
    if (shift) list.Add(Key(0x10, 0));
    list.Add(Key(vk, 0));
    list.Add(Key(vk, 2));
    if (shift) list.Add(Key(0x10, 2));
    var a = list.ToArray();
    uint r = SendInput((uint)a.Length, a, Marshal.SizeOf(typeof(INPUT)));
    return (int)r;
  }
}
"@

function Read-Cand {
  $s = [PwNative]::Lookup('WeaselPanel')
  if (-not $s) { return @($false, '') }
  $p = $s.Split(',')
  $vis = ($p[0] -eq '1')
  $rect = ''
  if ($p.Length -ge 5) { $rect = "{0},{1},{2},{3}" -f $p[1], $p[2], $p[3], $p[4] }
  return @($vis, $rect)
}

function Now-Ft { return [DateTime]::UtcNow.ToFileTimeUtc() }

function Get-UserdbSnap {
  $ud = Join-Path $env:APPDATA 'Rime\rime_ice.userdb'
  $h = @{}
  if (Test-Path $ud) {
    Get-ChildItem $ud -File -ErrorAction SilentlyContinue | ForEach-Object {
      $name = $_.Name
      $size = -1; $ticks = 0
      try { $size = $_.Length; $ticks = $_.LastWriteTimeUtc.Ticks } catch {}
      $hash = 'LOCKED'
      try {
        # LevelDB keeps its active log/MANIFEST open; open with read/write share
        $fs = [System.IO.File]::Open($_.FullName, [System.IO.FileMode]::Open, [System.IO.FileAccess]::Read, [System.IO.FileShare]::ReadWrite)
        try {
          $sha1 = [System.Security.Cryptography.SHA1]::Create()
          $hash = [BitConverter]::ToString($sha1.ComputeHash($fs)).Replace('-', '')
          $sha1.Dispose()
        } finally { $fs.Dispose() }
      } catch { $hash = 'LOCKED' }
      $h[$name] = ('{0}:{1}:{2}' -f $size, $ticks, $hash)
    }
  }
  return $h
}

$script:state = 'init'
$script:charIdx = 0
$script:err = $null
$script:actHr = $null
$script:busy = $false
$script:probeTries = 0
$script:probeWait = 0
$script:diag = @{}
$script:sendFails = 0
$script:pwCandSeen = $false
$script:normalCandSeen = $false
$script:pwSamples = @()
$script:normalSamples = @()
$script:pwRaw1 = ''
$script:pwRaw2 = ''
$script:pwFinal = ''
$script:normalFinal = ''
$script:ft = @{}
$script:udBefore = @{}
$script:udAfterPw = @{}
$script:probeAfterEsc = ''
$script:pwPanelAtFocus = ''
$script:pwPanelAtSettle = ''
$script:waitHidden = 0

$script:form = New-Object System.Windows.Forms.Form
$script:form.Text = 'IME_M1_PW_EDIT_PROBE'
$script:form.Width = 640
$script:form.Height = 190
$script:form.StartPosition = 'CenterScreen'
$script:form.TopMost = $true

$script:lbl1 = New-Object System.Windows.Forms.Label
$script:lbl1.Text = 'normal edit (control)'
$script:lbl1.Left = 12; $script:lbl1.Top = 8; $script:lbl1.Width = 300
$script:tbNormal = New-Object System.Windows.Forms.TextBox
$script:tbNormal.Left = 12; $script:tbNormal.Top = 28; $script:tbNormal.Width = 600
$script:tbNormal.Font = New-Object System.Drawing.Font('Consolas', 16)

$script:lbl2 = New-Object System.Windows.Forms.Label
$script:lbl2.Text = 'password edit (UseSystemPasswordChar)'
$script:lbl2.Left = 12; $script:lbl2.Top = 66; $script:lbl2.Width = 300
$script:tbPw = New-Object System.Windows.Forms.TextBox
$script:tbPw.Left = 12; $script:tbPw.Top = 86; $script:tbPw.Width = 600
$script:tbPw.Font = New-Object System.Drawing.Font('Consolas', 16)
$script:tbPw.UseSystemPasswordChar = $true

$script:form.Controls.AddRange(@($script:lbl1, $script:tbNormal, $script:lbl2, $script:tbPw))

$script:timer = New-Object System.Windows.Forms.Timer
$script:timer.Interval = $IntervalMs
$script:timer.Add_Tick({
    if ($script:busy) { return }
    $script:busy = $true
    try {
      switch ($script:state) {
        'start' {
          [PwNative]::ForceForeground($script:form.Handle)
          $script:tbNormal.Text = ''
          $script:tbPw.Text = ''
          [void][PwNative]::FocusNative($script:tbNormal.Handle)
          $script:tbNormal.Focus()
          $script:diag['fg_at_start'] = [PwNative]::FgInfo()
          try { $script:actHr = Activate-WeaselProfile -Flags 0x10000000 } catch { $script:actHr = "ERR: $($_.Exception.Message)" }
          $script:state = 'probeWait0'
        }
        'probeWait0' {
          [PwNative]::ForceForeground($script:form.Handle)
          [void][PwNative]::FocusNative($script:tbNormal.Handle)
          $script:diag['fg_before_probe'] = [PwNative]::FgInfo()
          $script:state = 'probe'
        }
        'probe' {
          [void][PwNative]::SendChar('a')
          $script:probeWait = 0
          $script:state = 'probeCheck'
        }
        'probeCheck' {
          $ci = Read-Cand
          if ([bool]$ci[0]) { $script:state = 'probeEsc' }
          else {
            $script:probeWait++
            if ($script:probeWait -lt 6) { break }
            $script:probeWait = 0
            if ($script:probeTries -lt 4) {
              $script:probeTries++
              try { $script:actHr = Activate-WeaselProfile -Flags 0x10000000 } catch {}
              $script:state = 'probe'
            }
            else {
              $script:diag['probe_text'] = $script:tbNormal.Text
              $script:diag['fg_at_fail'] = [PwNative]::FgInfo()
              $script:diag['form_hwnd'] = $script:form.Handle.ToInt64()
              $script:diag['tb_hwnd'] = $script:tbNormal.Handle.ToInt64()
              throw "Weasel TSF profile not active after retries (hr=$($script:actHr))"
            }
          }
        }
        'probeEsc' {
          [PwNative]::SendVk(0x1B)
          $script:probeAfterEsc = [PwNative]::Lookup('WeaselPanel')
          $script:waitHidden = 0
          $script:state = 'probeSettle'
        }
        'probeSettle' {
          # After the first key of a fresh server session Weasel may show a
          # transient schema/tip toast that auto-hides (~1.2s). Wait until the
          # panel is hidden so the password phase starts from a clean baseline.
          $cur = [PwNative]::Lookup('WeaselPanel')
          $vis = $false
          if ($cur) { $vis = ($cur.Split(',')[0] -eq '1') }
          if ((-not $vis) -or $script:waitHidden -ge 25) {
            $script:diag['probe_settle_panel'] = $cur
            $script:diag['probe_settle_ticks'] = $script:waitHidden
            $script:state = 'pwFocus'
          } else { $script:waitHidden++ }
        }
        'pwFocus' {
          $script:probeAtPwFocus = [PwNative]::Lookup('WeaselPanel')
          $script:pwPanelAtFocus = [PwNative]::Lookup('WeaselPanel')
          [PwNative]::ForceForeground($script:form.Handle)
          $script:tbNormal.Text = ''
          $script:tbPw.Text = ''
          [void][PwNative]::FocusNative($script:tbPw.Handle)
          $script:tbPw.Focus()
          $script:ft['pw_prep'] = Now-Ft
          $script:udBefore = Get-UserdbSnap
          $script:state = 'pwSettle'
        }
        'pwSettle' {
          $script:pwPanelAtSettle = [PwNative]::Lookup('WeaselPanel')
          $script:tbPw.Text = ''
          $script:tbPw.Focus()
          $script:ft['pw_start'] = Now-Ft
          $script:charIdx = 0
          $script:state = 'typePw'
        }
        'typePw' {
          $ci = Read-Cand
          $script:pwSamples += ("{0}:{1}" -f $script:charIdx, $(if ($ci[0]) { '1' } else { '0' }))
          if ([bool]$ci[0]) { $script:pwCandSeen = $true }
          if ($script:charIdx -ge 8) { $script:state = 'pwAfterLetters'; break }
          $ch = 'zhongguo'[$script:charIdx]
          if ([PwNative]::SendChar([char]$ch) -eq 0) { $script:sendFails++ }
          $script:charIdx++
        }
        'pwAfterLetters' {
          $script:pwRaw1 = $script:tbPw.Text
          $script:ft['pw_letters'] = Now-Ft
          $script:state = 'pwSpace'
        }
        'pwSpace' {
          if ([PwNative]::SendChar([char]' ') -eq 0) { $script:sendFails++ }
          $script:state = 'pwAfterSpace'
        }
        'pwAfterSpace' {
          $ci = Read-Cand
          if ([bool]$ci[0]) { $script:pwCandSeen = $true }
          $script:pwRaw2 = $script:tbPw.Text
          $script:state = 'pwSettle2'
        }
        'pwSettle2' {
          $script:pwFinal = $script:tbPw.Text
          $script:ft['pw_end'] = Now-Ft
          $script:state = 'pwSnap'
        }
        'pwSnap' {
          $script:udAfterPw = Get-UserdbSnap
          $script:state = 'pwSnap2'
        }
        'pwSnap2' {
          $script:udAfterPw = Get-UserdbSnap
          $script:state = 'normalFocus'
        }
        'normalFocus' {
          [PwNative]::ForceForeground($script:form.Handle)
          $script:tbNormal.Text = ''
          $script:tbNormal.Focus()
          $script:state = 'normalSettle'
        }
        'normalSettle' {
          $script:tbNormal.Text = ''
          $script:tbNormal.Focus()
          $script:ft['normal_start'] = Now-Ft
          $script:charIdx = 0
          $script:state = 'typeNormal'
        }
        'typeNormal' {
          $ci = Read-Cand
          $script:normalSamples += ("{0}:{1}" -f $script:charIdx, $(if ($ci[0]) { '1' } else { '0' }))
          if ([bool]$ci[0]) { $script:normalCandSeen = $true }
          if ($script:charIdx -ge 9) { $script:state = 'normalAfter'; break }
          $ch = 'zhongguo '[$script:charIdx]
          if ([PwNative]::SendChar([char]$ch) -eq 0) { $script:sendFails++ }
          $script:charIdx++
        }
        'normalAfter' {
          $script:normalFinal = $script:tbNormal.Text
          $script:ft['normal_end'] = Now-Ft
          $script:state = 'done'
        }
        'done' {
          $rec = [ordered]@{
            probe = 'pw_edit'
            pid = $PID
            probe_tries = $script:probeTries
            activate_hr = $script:actHr
            send_fails = $script:sendFails
            pw_control = [PwNative]::WindowInfo($script:tbPw.Handle)
            normal_control = [PwNative]::WindowInfo($script:tbNormal.Handle)
            pw_cand_seen = $script:pwCandSeen
            pw_raw_after_letters = $script:pwRaw1
            pw_raw_after_space = $script:pwRaw2
            pw_final = $script:pwFinal
            pw_samples = $script:pwSamples
            normal_cand_seen = $script:normalCandSeen
            normal_final = $script:normalFinal
            normal_samples = $script:normalSamples
            windows = $script:ft
            userdb_before_pw = $script:udBefore
            userdb_after_pw = $script:udAfterPw
            diag = $script:diag
            panel_probe_after_esc = $script:probeAfterEsc
            panel_at_pw_focus = $script:pwPanelAtFocus
            panel_at_pw_settle = $script:pwPanelAtSettle
            ts = [DateTime]::Now.ToString('HH:mm:ss.fff')
          }
          $dir = Split-Path $OutFile -Parent
          if ($dir -and -not (Test-Path $dir)) { New-Item -ItemType Directory -Path $dir -Force | Out-Null }
          [System.IO.File]::WriteAllText($OutFile, ($rec | ConvertTo-Json -Compress -Depth 5), [System.Text.UTF8Encoding]::new($false))
          $script:timer.Stop()
          $script:form.Close()
        }
      }
    }
    catch {
      $script:err = $_.Exception.Message
      try { $script:timer.Stop(); $script:form.Close() } catch {}
    }
    finally { $script:busy = $false }
  })

$script:form.Add_Shown({
    $script:form.Activate()
    $script:tbNormal.Focus()
    $script:state = 'start'
    $script:timer.Start()
  })
[System.Windows.Forms.Application]::Run($script:form)
if ($script:err) {
  $dir = Split-Path $OutFile -Parent
  if ($dir -and -not (Test-Path $dir)) { New-Item -ItemType Directory -Path $dir -Force | Out-Null }
  [System.IO.File]::WriteAllText($OutFile, (@{ probe = 'pw_edit'; pid = $PID; error = $script:err; state = $script:state; diag = $script:diag; activate_hr = $script:actHr } | ConvertTo-Json -Compress -Depth 5), [System.Text.UTF8Encoding]::new($false))
  exit 2
}
