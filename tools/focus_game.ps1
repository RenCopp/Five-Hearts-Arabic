param([string]$ProcName = "MilkGame")
Add-Type @"
using System;
using System.Runtime.InteropServices;
public static class WinFocus {
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);
    [DllImport("user32.dll")] public static extern bool BringWindowToTop(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern void keybd_event(byte bVk, byte bScan, uint dwFlags, UIntPtr dwExtraInfo);
    [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr hWnd, out RECT lpRect);
    [StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left, Top, Right, Bottom; }
}
"@
$p = Get-Process -Name $ProcName -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowHandle -ne 0 } | Select-Object -First 1
if (-not $p) { Write-Output "no window for $ProcName"; exit 1 }
$h = $p.MainWindowHandle
# ALT key press often lets SetForegroundWindow succeed
[WinFocus]::keybd_event(0x12, 0, 0, [UIntPtr]::Zero)
[WinFocus]::keybd_event(0x12, 0, 2, [UIntPtr]::Zero)
[WinFocus]::ShowWindow($h, 9) | Out-Null   # SW_RESTORE
[WinFocus]::BringWindowToTop($h) | Out-Null
[WinFocus]::SetForegroundWindow($h) | Out-Null
$r = New-Object WinFocus+RECT
[WinFocus]::GetWindowRect($h, [ref]$r) | Out-Null
Write-Output "hwnd=$h title=$($p.MainWindowTitle) rect=$($r.Left),$($r.Top),$($r.Right),$($r.Bottom)"
