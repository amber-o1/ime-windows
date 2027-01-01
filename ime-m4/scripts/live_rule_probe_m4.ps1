#requires -Version 5.1
<#
  Live rule-fix probe for ime-windows M2.

  Opens a WinForms TextBox, activates the Weasel TSF profile, then for each
  case types the pinyin letters followed by Space and records the committed
  text. Used to verify the M2 rule fixes on the real machine after deploy.

  Writes one JSON record to -OutFile.
#>
param(
  [string]$OutFile = '',
  [int]$IntervalMs = 80
)

if (-not $OutFile) { $OutFile = Join-Path $PSScriptRoot '..\logs\live-rule-fix-probe.json' }

Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
. (Join-Path 'E:\WorkBuddyData\2026-12-31-10-48-41\ime-m1\scripts' 'ImeControl.ps1')

Add-Type @"
using System;
using System.Text;
using System.Collections.Generic;
using System.Runtime.InteropServices;
public static class LiveNative {
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left, Top, Right, Bottom; }
  public delegate bool EnumProc(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] static extern bool EnumWindows(EnumProc p, IntPtr l);
  [DllImport("user32.dll", CharSet = CharSet.Unicode)] static extern int GetClassName(IntPtr h, StringBuilder sb, int n);
  [DllImport("user32.dll", CharSet = CharSet.Unicode)] public static extern int GetClassNameW(IntPtr h, StringBuilder sb, int n);
  [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr hWnd);
  [DllImport("user32.dll")] static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] static extern bool SetForegroundWindow(IntPtr hWnd);
  [DllImport("user32.dll")] static extern IntPtr SetFocus(IntPtr hWnd);
  [DllImport("user32.dll")] static extern bool AttachThreadInput(uint a, uint b, bool attach);
  [DllImport("user32.dll")] static extern bool ShowWindow(IntPtr h, int cmd);
  [DllImport("user32.dll")] static extern bool BringWindowToTop(IntPtr h);
  [DllImport("kernel32.dll")] static extern uint GetCurrentThreadId();

  public static void ForceForeground(IntPtr hWnd) {
    IntPtr fg = GetForegroundWindow();
    uint pid; uint fgTid = GetWindowThreadProcessId(fg, out pid);
    uint curTid = GetCurrentThreadId();
    bool attached = false;
    if (fgTid != 0 && fgTid != curTid) attached = AttachThreadInput(curTid, fgTid, true);
    ShowWindow(hWnd, 9);
    BringWindowToTop(hWnd);
    SetForegroundWindow(hWnd);
    SetFocus(hWnd);
    if (attached) AttachThreadInput(curTid, fgTid, false);
  }
  [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);

  [StructLayout(LayoutKind.Sequential)]
  struct KEYBDINPUT { public ushort wVk; public ushort wScan; public uint dwFlags; public uint time; public IntPtr dwExtraInfo; }
  [StructLayout(LayoutKind.Explicit, Size = 40)]
  struct INPUT { [FieldOffset(0)] public uint type; [FieldOffset(8)] public KEYBDINPUT ki; }
  [DllImport("user32.dll", SetLastError = true)] static extern uint SendInput(uint n, INPUT[] inputs, int cbSize);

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
    ushort vk;
    if (c == ' ') vk = 0x20;
    else vk = (ushort)char.ToUpperInvariant(c);
    var a = new INPUT[] { Key(vk, 0), Key(vk, 2) };
    uint r = SendInput((uint)a.Length, a, Marshal.SizeOf(typeof(INPUT)));
    return (int)r;
  }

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
  [DllImport("user32.dll")] static extern bool GetWindowRect(IntPtr hWnd, out RECT r);
}
"@

# Cases: name, letters, expected committed text (from offline evaluation)
$cases = @(
  @{ id = 'm2-zhonggu';     keys = 'zhonggu ';                    expect = '中国' },
  @{ id = 'm2-beijin';      keys = 'beijin ';                     expect = '北京' },
  @{ id = 'm2-niho';        keys = 'niho ';                       expect = '你好' },
  @{ id = 'm2-nihap';       keys = 'nihap ';                      expect = '你好' },
  @{ id = 'm2-long';        keys = 'jintiantianqihenha ';         expect = '今天天气很好' },
  @{ id = 'm3-zhonggou';    keys = 'zhonggou ';                   expect = '中国' },
  @{ id = 'm3-guangzou';    keys = 'guangzou ';                   expect = '广州' },
  @{ id = 'm3-shenzhn';     keys = 'shenzhn ';                    expect = '深圳' },
  @{ id = 'm3-sh';          keys = 'sh ';                         expect = '上海' },
  @{ id = 'm3-yx';          keys = 'yx ';                         expect = '邮箱' },
  @{ id = 'm3-nh';          keys = 'nh ';                         expect = '你好' },
  @{ id = 'm3-zg';          keys = 'zg ';                         expect = '中国' },
  @{ id = 'm3-docker-sent'; keys = 'wozaidockerlitianjiapeizhi '; expect = '我在DOCKER里添加配置' },
  @{ id = 'm3-k8s-sent';    keys = 'kubernetesjiqunbushu ';       expect = 'Kubernetes集群部署' },
  @{ id = 'm3-tok-sql';     keys = 'sql ';                        expect = 'SQL' },
  @{ id = 'm3-tok-gpu';     keys = 'gpu ';                        expect = 'GPU' },
  @{ id = 'm3-tok-sdk';     keys = 'sdk ';                        expect = 'SDK' },
  @{ id = 'm3-tok-bash';    keys = 'bash ';                       expect = 'Bash' },
  @{ id = 'm3-tok-docker';  keys = 'docker ';                     expect = 'DOCKER' },
  @{ id = 'ctl-ha';         keys = 'ha ';                         expect = '哈' },
  @{ id = 'ctl-gu';         keys = 'gu ';                         expect = '古' },
  @{ id = 'ctl-ho';         keys = 'ho ';                         expect = '后' },
  @{ id = 'ctl-pinggu';     keys = 'pinggu ';                     expect = '评估' },
  @{ id = 'ctl-hao';        keys = 'hao ';                        expect = '好' },
  @{ id = 'ctl-pingguo';    keys = 'pingguo ';                    expect = '苹果' },
  @{ id = 'ctl-nihao';      keys = 'nihao ';                      expect = '你好' },
  @{ id = 'm4-znogguo';     keys = 'znogguo ';                    expect = '中国' },
  @{ id = 'm4-mingtianjia'; keys = 'mingtianjia ';                expect = '明天见' }
)

$script:state = 'init'
$script:err = $null
$script:actHr = $null
$script:idx = 0
$script:charIdx = 0
$script:cur = $null
$script:tick = 0
$script:busy = $false
$script:results = New-Object System.Collections.ArrayList
$script:panelSeen = $false
$script:sendFails = 0
$script:probeTries = 0
$script:probeWait = 0
$script:probePanel = ''

$script:form = New-Object System.Windows.Forms.Form
$script:form.Text = 'IME_M2_LIVE_RULE_PROBE'
$script:form.Width = 720
$script:form.Height = 150
$script:form.StartPosition = 'CenterScreen'
$script:form.TopMost = $true

$script:tb = New-Object System.Windows.Forms.TextBox
$script:tb.Left = 12; $script:tb.Top = 30; $script:tb.Width = 680
$script:tb.Font = New-Object System.Drawing.Font('Consolas', 16)
$script:form.Controls.Add($script:tb)

$script:timer = New-Object System.Windows.Forms.Timer
$script:timer.Interval = $IntervalMs
$script:timer.Add_Tick({
    if ($script:busy) { return }
    $script:busy = $true
    try {
      switch ($script:state) {
        'start' {
          [LiveNative]::ForceForeground($script:form.Handle)
          $script:tb.Focus()
          try { $script:actHr = Activate-WeaselProfile -Flags 0x10000000 } catch { $script:actHr = "ERR: $($_.Exception.Message)" }
          $script:state = 'probe'
        }
        'probe' {
          [LiveNative]::ForceForeground($script:form.Handle)
          $script:tb.Text = ''
          $script:tb.Focus()
          [void][LiveNative]::SendChar('a')
          $script:probeWait = 0
          $script:state = 'probeCheck'
        }
        'probeCheck' {
          $s = [LiveNative]::Lookup('WeaselPanel')
          if ($s -and $s.Split(',')[0] -eq '1') {
            $script:probePanel = $s
            $script:panelSeen = $true
            $script:state = 'probeEsc'
          } else {
            $script:probeWait++
            if ($script:probeWait -lt 8) { break }
            $script:probeWait = 0
            if ($script:probeTries -lt 4) {
              $script:probeTries++
              try { $script:actHr = Activate-WeaselProfile -Flags 0x10000000 } catch {}
              $script:state = 'probe'
            } else { throw "Weasel TSF profile not active after retries (hr=$($script:actHr))" }
          }
        }
        'probeEsc' {
          [LiveNative]::SendVk(0x1B)
          $script:state = 'settle'
        }
        'settle' {
          # wait until the first-run schema tip hides
          $s = [LiveNative]::Lookup('WeaselPanel')
          $vis = $false
          if ($s) { $vis = ($s.Split(',')[0] -eq '1') }
          if ((-not $vis) -or $script:tick -ge 25) {
            $script:tick = 0
            $script:idx = 0
            $script:state = 'caseFocus'
          } else { $script:tick++ }
        }
        'caseFocus' {
          $script:cur = $cases[$script:idx]
          [LiveNative]::ForceForeground($script:form.Handle)
          $script:tb.Text = ''
          $script:tb.Focus()
          $script:charIdx = 0
          $script:tick = 0
          $script:state = 'caseType'
        }
        'caseType' {
          if ($script:charIdx -ge $script:cur.keys.Length) {
            $script:tick = 0
            $script:state = 'caseRead'
            break
          }
          $ch = $script:cur.keys[$script:charIdx]
          if ([LiveNative]::SendChar([char]$ch) -eq 0) { $script:sendFails++ }
          $script:charIdx++
        }
        'caseRead' {
          $script:tick++
          if ($script:tick -lt 3) { break }
          $text = $script:tb.Text
          [void]$script:results.Add([ordered]@{
            id = $script:cur.id
            keys = $script:cur.keys.TrimEnd()
            expect = $script:cur.expect
            got = $text
            ok = ($text -eq $script:cur.expect)
          })
          $script:idx++
          if ($script:idx -ge $cases.Count) { $script:state = 'done' } else { $script:state = 'caseFocus' }
        }
        'done' {
          $passed = 0
          foreach ($r in $script:results) { if ($r.ok) { $passed++ } }
          $rec = [ordered]@{
            probe = 'live_rule_fix'
            pid = $PID
            ts = [DateTime]::Now.ToString('yyyy-MM-dd HH:mm:ss')
            activate_hr = $script:actHr
            panel_seen = $script:panelSeen
            send_fails = $script:sendFails
            passed = $passed
            total = $script:results.Count
            results = $script:results
          }
          $dir = Split-Path $OutFile -Parent
          if ($dir -and -not (Test-Path $dir)) { New-Item -ItemType Directory -Path $dir -Force | Out-Null }
          $rec | ConvertTo-Json -Depth 6 | Set-Content -Path $OutFile -Encoding UTF8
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
    $script:tb.Focus()
    $script:state = 'start'
    $script:timer.Start()
})
[System.Windows.Forms.Application]::Run($script:form)
if ($script:err) {
  $dir = Split-Path $OutFile -Parent
  if ($dir -and -not (Test-Path $dir)) { New-Item -ItemType Directory -Path $dir -Force | Out-Null }
  @{ probe = 'live_rule_fix'; pid = $PID; error = $script:err; state = $script:state; activate_hr = $script:actHr; results = $script:results } |
    ConvertTo-Json -Depth 6 | Set-Content -Path $OutFile -Encoding UTF8
  exit 2
}
