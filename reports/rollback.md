# Rollback Artifact and Procedure

## Design
The Arabic localization is a **non-destructive runtime patch**. Installation only *adds* files to the game folder:

- BepInEx loader files in the game root: `winhttp.dll`, `doorstop_config.ini`, `.doorstop_version`, `changelog.txt`, and the `BepInEx\` folder (core, config, plugins).
- The plugin folder: `BepInEx\plugins\FiveHeartsArabic\` (`FiveHeartsArabic.dll`, `data\`, `fonts\`).

No original game file (`MilkGame.exe`, `UnityPlayer.dll`, `MilkGame_Data\resources.assets`, `resources.assets.resS`, `sharedassets0.assets`, `MilkGame_Data\Managed\Assembly-CSharp.dll`, bundles, videos) is modified at install time or at runtime. Their SHA-256 baseline is recorded in `reports/original_files_hashes.tsv`.

## Artifact
`tools/rollback.ps1` (PowerShell 5.1+, idempotent, supports `-WhatIf`):

| Invocation | Effect |
|---|---|
| `.\tools\rollback.ps1 -WhatIf` | Prints planned actions, removes/renames nothing, verifies original-file hashes |
| `.\tools\rollback.ps1` | **Disables** the plugin by moving `BepInEx\plugins\FiveHeartsArabic` → `BepInEx\plugins_disabled\FiveHeartsArabic` (outside BepInEx's plugin scan folder). The game starts with its original built-in languages. Run again to re-enable. |
| `.\tools\rollback.ps1 -Full` | Disables/removes the plugin **and** removes the BepInEx loader files/folder added at install. The game folder returns to its pre-patch state. |

> Note: BepInEx recursively loads every plugin DLL under `BepInEx\plugins`, including folders renamed to `*.disabled`. The first rollback test exposed this (the plugin was still loaded from `plugins\FiveHeartsArabic.disabled`), so the script now moves the folder to `BepInEx\plugins_disabled\` instead and migrates any legacy `plugins\FiveHeartsArabic.disabled` folder automatically.

After any action the script re-computes SHA-256 for every file in `reports/original_files_hashes.tsv` and reports `[OK] Original game files match the recorded SHA-256 hashes (untouched).`

## Acceptance test (performed)
1. `tools\rollback.ps1 -WhatIf` — preview listed the planned actions; hash check OK; no files changed.
2. First implementation (rename to `plugins\FiveHeartsArabic.disabled`) — test showed BepInEx still loaded the plugin from the `.disabled` folder; script corrected to move the plugin to `BepInEx\plugins_disabled\FiveHeartsArabic`.
3. `tools\rollback.ps1` — plugin moved to `BepInEx\plugins_disabled\FiveHeartsArabic`; `BepInEx\plugins` empty; game launched: BepInEx log shows no `FiveHeartsArabic` plugin loaded, window title back to `Five Hearts Under One Roof`, FMV plays without Arabic overlay (`rb2_disabled.png`, `rb3_disabled_menu.png`).
4. `tools\rollback.ps1` (second run) — plugin moved back to `BepInEx\plugins\FiveHeartsArabic`; Arabic build re-verified (see `reports/runtime_test.md`).
5. Original-file hashes re-checked after each step: all match the baseline.

See `reports/runtime_test.md` for the test log and `reports/screenshots/` for evidence.

## Emergency hotfix path (if a bad data build is ever deployed)
1. Replace `BepInEx\plugins\FiveHeartsArabic\data` with the previous known-good `plugin\dist\data` (or disable the plugin with `tools\rollback.ps1`).
2. Rebuild data with `py tools\build_final.py`, redeploy with `robocopy plugin\dist "<game>\BepInEx\plugins\FiveHeartsArabic" /MIR`.
3. Re-run `py tools\validate.py` and the runtime test scenarios U1–U3.
