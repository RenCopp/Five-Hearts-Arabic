#requires -Version 5.1
<#
.SYNOPSIS
  Rollback / uninstall helper for the Five Hearts Under One Roof Arabic runtime patch.

.DESCRIPTION
  The patch never modifies original game files. Rollback therefore only removes
  or disables the added BepInEx loader and plugin folder.

  Default (no switches):
    Disables the Arabic plugin by moving
      <GameDir>\BepInEx\plugins\FiveHeartsArabic
    to
      <GameDir>\BepInEx\plugins_disabled\FiveHeartsArabic
    (outside BepInEx's plugin scan folder). The game then starts with the original
    built-in languages. Running the script again re-enables the plugin.

  -Full:
    Also removes the BepInEx loader files added during installation
    (winhttp.dll, doorstop_config.ini, .doorstop_version, changelog.txt, BepInEx\)
    and restores the game directory to its pre-patch state.

  -WhatIf:
    Prints the actions without changing anything.

.EXAMPLE
  .\tools\rollback.ps1 -WhatIf
  .\tools\rollback.ps1                 # disable plugin (reversible)
  .\tools\rollback.ps1 -Full           # full uninstall of loader + plugin
#>
[CmdletBinding(SupportsShouldProcess = $true)]
param(
    [string]$GameDir = 'D:\SteamLibrary\steamapps\common\Five Hearts Under One Roof',
    [switch]$Full
)

$ErrorActionPreference = 'Stop'

if (-not (Test-Path (Join-Path $GameDir 'MilkGame.exe'))) {
    throw "MilkGame.exe not found in '$GameDir'. Pass -GameDir '<game folder>'."
}

$bepinex = Join-Path $GameDir 'BepInEx'
$pluginDir = Join-Path $bepinex 'plugins\FiveHeartsArabic'
$disabledRoot = Join-Path $bepinex 'plugins_disabled'
$disabledDir = Join-Path $disabledRoot 'FiveHeartsArabic'
$legacyDisabledDir = Join-Path $bepinex 'plugins\FiveHeartsArabic.disabled'

# 0) Migrate a folder disabled by an older version of this script ---------------------
# BepInEx scans all DLLs under BepInEx\plugins recursively, so "*.disabled" inside
# plugins\ is still loaded; move it out of the scan path.
$migrated = $false
if (Test-Path $legacyDisabledDir) {
    if (-not (Test-Path $disabledDir)) {
        New-Item -ItemType Directory -Path $disabledRoot -Force | Out-Null
        if ($PSCmdlet.ShouldProcess($legacyDisabledDir, "Move legacy disabled plugin out of BepInEx\plugins to $disabledDir")) {
            Move-Item $legacyDisabledDir $disabledDir
            Write-Host "[OK] Moved legacy disabled plugin to $disabledDir"
            $migrated = $true
        }
    } else {
        if ($PSCmdlet.ShouldProcess($legacyDisabledDir, 'Remove duplicate legacy disabled plugin copy')) {
            Remove-Item $legacyDisabledDir -Recurse -Force
        }
    }
}

# 1) Disable the plugin (reversible) -------------------------------------------------
if ($migrated -and -not (Test-Path $pluginDir)) {
    Write-Host "[i] Plugin is disabled (migrated out of plugins\). Run this script again to re-enable it."
} elseif (Test-Path $pluginDir) {
    if (Test-Path $disabledDir) {
        if ($PSCmdlet.ShouldProcess($disabledDir, 'Remove previous disabled plugin copy')) {
            Remove-Item $disabledDir -Recurse -Force
        }
    }
    if ($PSCmdlet.ShouldProcess($pluginDir, "Disable plugin (move to $disabledDir)")) {
        New-Item -ItemType Directory -Path $disabledRoot -Force | Out-Null
        Move-Item $pluginDir $disabledDir
        Write-Host "[OK] Arabic plugin disabled: $disabledDir"
    }
} elseif (Test-Path $disabledDir) {
    if ($PSCmdlet.ShouldProcess($disabledDir, 'Re-enable Arabic plugin (move back to plugins)')) {
        Move-Item $disabledDir $pluginDir
        Write-Host "[OK] Arabic plugin re-enabled: $pluginDir"
    }
} else {
    Write-Host "[i] No FiveHeartsArabic plugin folder found under $bepinex\plugins"
}

# 2) Optional full removal of the loader --------------------------------------------
$loaderFiles = @('winhttp.dll', 'doorstop_config.ini', '.doorstop_version', 'changelog.txt')
if ($Full) {
    foreach ($f in $loaderFiles) {
        $p = Join-Path $GameDir $f
        if (Test-Path $p) {
            if ($PSCmdlet.ShouldProcess($p, 'Remove BepInEx loader file')) {
                Remove-Item $p -Force
                Write-Host "[OK] Removed $f"
            }
        }
    }
}
if ($Full -and (Test-Path $bepinex)) {
    if ($PSCmdlet.ShouldProcess($bepinex, 'Remove BepInEx folder (loader, config, cache, disabled plugin)')) {
        Remove-Item $bepinex -Recurse -Force
        Write-Host "[OK] Removed BepInEx folder: $bepinex"
    }
}

# 3) Verify original game files were never modified -----------------------------------
$hashFile = Join-Path $PSScriptRoot '..\reports\original_files_hashes.tsv'
if (Test-Path $hashFile) {
    $bad = 0
    Get-Content $hashFile | ForEach-Object {
        if ($_ -match '^([^\t]+)\t([0-9a-f]{64})\t') {
            $rel = $Matches[1]; $want = $Matches[2]
            $p = Join-Path $GameDir $rel
            if (Test-Path $p) {
                $got = (Get-FileHash $p -Algorithm SHA256).Hash.ToLower()
                if ($got -ne $want) { Write-Warning "HASH CHANGED: $rel"; $bad++ }
            }
        }
    }
    if ($bad -eq 0) { Write-Host '[OK] Original game files match the recorded SHA-256 hashes (untouched).' }
    else { Write-Warning "$bad original file hash(es) differ from the recorded baseline!" }
}

if ($WhatIfPreference) { Write-Host '[WhatIf] No changes were made.' }
