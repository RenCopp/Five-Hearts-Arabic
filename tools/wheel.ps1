param([int]$X, [int]$Y, [int]$Delta = -120, [int]$Times = 1)
Add-Type @"
using System;
using System.Runtime.InteropServices;
public static class WinWheel {
    [DllImport("user32.dll")] public static extern bool SetCursorPos(int X, int Y);
    [DllImport("user32.dll")] public static extern void mouse_event(uint dwFlags, int dx, int dy, int dwData, UIntPtr dwExtraInfo);
}
"@
[WinWheel]::SetCursorPos($X, $Y) | Out-Null
Start-Sleep -Milliseconds 80
for ($i = 0; $i -lt $Times; $i++) {
    [WinWheel]::mouse_event(0x0800, 0, 0, $Delta, [UIntPtr]::Zero)
    Start-Sleep -Milliseconds 90
}
Write-Output "wheel at ($X,$Y) delta=$Delta x$Times"
