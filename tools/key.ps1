param([string]$Key = "SPACE", [int]$HoldMs = 80, [int]$Times = 1)
Add-Type @"
using System;
using System.Runtime.InteropServices;
public static class WinKey {
    [DllImport("user32.dll")] public static extern void keybd_event(byte bVk, byte bScan, uint dwFlags, UIntPtr dwExtraInfo);
}
"@
function Get-Vk([string]$name) {
    switch ($name.ToUpper()) {
        "SPACE" { 0x20 } "ESC" { 0x1B } "ESCAPE" { 0x1B }
        "LEFT" { 0x25 } "UP" { 0x26 } "RIGHT" { 0x27 } "DOWN" { 0x28 }
        "ENTER" { 0x0D } "TAB" { 0x09 } "BACKSPACE" { 0x08 }
        default {
            if ($name.Length -eq 1) { [byte][char]$name.ToUpper()[0] } else { 0 }
        }
    }
}
$vk = [byte](Get-Vk $Key)
for ($i = 0; $i -lt $Times; $i++) {
    [WinKey]::keybd_event($vk, 0, 0, [UIntPtr]::Zero)
    Start-Sleep -Milliseconds $HoldMs
    [WinKey]::keybd_event($vk, 0, 2, [UIntPtr]::Zero)
    Start-Sleep -Milliseconds 120
}
Write-Output "key $Key x$Times"
