#requires -Version 5.1
<#
  Idle WinForms worker for the M3 concurrency probe.
  Shows a window with a TextBox, activates the Weasel TSF profile for this
  process, then idles so the controller can inject keys via SendInput while
  this window is foreground. Writes a ready file when set up.
#>
param(
  [Parameter(Mandatory = $true)][string]$Title,
  [Parameter(Mandatory = $true)][string]$ReadyFile,
  [int]$LifetimeSec = 180
)

Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
. (Join-Path 'E:\WorkBuddyData\2026-12-31-10-48-41\ime-m1\scripts' 'ImeControl.ps1')

Add-Type @"
using System;
using System.Runtime.InteropServices;
public static class ConcNative {
  [DllImport("user32.dll")] public static extern bool AllowSetForegroundWindow(int pid);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
}
"@

$script:actHr = $null
$script:form = New-Object System.Windows.Forms.Form
$script:form.Text = $Title
$script:form.Width = 420
$script:form.Height = 140
$script:form.StartPosition = 'CenterScreen'
$script:tb = New-Object System.Windows.Forms.TextBox
$script:tb.Left = 10; $script:tb.Top = 20; $script:tb.Width = 390
$script:tb.Font = New-Object System.Drawing.Font('Consolas', 14)
$script:form.Controls.Add($script:tb)

$script:deadline = (Get-Date).AddSeconds($LifetimeSec)
$script:heartbeat = New-Object System.Windows.Forms.Timer
$script:heartbeat.Interval = 250
$script:heartbeat.Add_Tick({
    if ((Get-Date) -gt $script:deadline) {
      $script:heartbeat.Stop()
      $script:form.Close()
    }
})

$script:form.Add_Shown({
    $script:form.Activate()
    $script:tb.Focus()
    try { [ConcNative]::AllowSetForegroundWindow(-1) | Out-Null } catch {}
    try { $script:actHr = Activate-WeaselProfile -Flags 0x10000000 } catch { $script:actHr = "ERR: $($_.Exception.Message)" }
    $tmp = "$ReadyFile.tmp"
    $info = [ordered]@{ pid = $PID; hwnd = $script:form.Handle.ToInt64(); act_hr = $script:actHr; ts = (Get-Date).ToString('o') }
    [System.IO.File]::WriteAllText($tmp, ($info | ConvertTo-Json -Compress), [System.Text.UTF8Encoding]::new($false))
    Move-Item -Force -Path $tmp -Destination $ReadyFile
    $script:heartbeat.Start()
})
[System.Windows.Forms.Application]::Run($script:form)
