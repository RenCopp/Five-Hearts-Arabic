param([int]$X, [int]$Y, [int]$Count = 1, [int]$DelayMs = 120)
Add-Type @"
using System;
using System.Runtime.InteropServices;
public static class WinMouse {
    [DllImport("user32.dll")] public static extern bool SetCursorPos(int X, int Y);
    [DllImport("user32.dll")] public static extern void mouse_event(uint dwFlags, uint dx, uint dy, uint dwData, UIntPtr dwExtraInfo);
}
"@
[WinMouse]::SetCursorPos($X, $Y) | Out-Null
Start-Sleep -Milliseconds 80
for ($i = 0; $i -lt $Count; $i++) {
    [WinMouse]::mouse_event(0x0002, 0, 0, 0, [UIntPtr]::Zero)
    Start-Sleep -Milliseconds 60
    [WinMouse]::mouse_event(0x0004, 0, 0, 0, [UIntPtr]::Zero)
    Start-Sleep -Milliseconds $DelayMs
}
Write-Output "clicked ($X,$Y) x$Count"
