# Five Hearts Under One Roof — Arabic Localization (PC)

Complete Modern Standard Arabic (MSA) localization of **Five Hearts Under One Roof** (Steam AppID 3021100) for Windows PC, delivered as data artifacts plus a playable **BepInEx 5 / Harmony runtime patch** that injects Arabic into the original game without modifying a single original game file.

> Status: final, post-overhaul-review build. All English script/STRING rows are covered; every row was reviewed bilingually in the overhaul review and validated by `tools/validate.py`.

---

## 1. Play the Arabic build

### Option A — Windows Installer (recommended)
Download **`FiveHeartsArabic-Setup-1.0.0.exe`** from the [Releases](../../releases/latest) page and run it.
The installer auto-detects the Steam library that contains *Five Hearts Under One Roof* (via Steam registry + `libraryfolders.vdf`), offers English/Arabic wizard UI, and only adds files — original game files are never modified. It includes the BepInEx loader, the Arabic plugin (DLL + runtime data + Noto Sans Arabic fonts), documentation and an uninstaller (Windows *Apps & features*, or the Start Menu entry).

Installer source: `installer/FiveHeartsArabic.iss` (Inno Setup 6); rebuild with:
```powershell
& "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe" installer\FiveHeartsArabic.iss
```
After installation, launch the game and pick **العربية** in **Settings → Language**, or use the forced-Arabic launch below.

### Option B — Manual install from the repository / Player zip
### Requirements
- Windows x64, legitimate Steam copy of *Five Hearts Under One Roof* (default path used in docs: `D:\SteamLibrary\steamapps\common\Five Hearts Under One Roof`).
- .NET Framework 4.7.2 runtime (present on Windows 10/11).

### Install (manual, one-time)
From the repository root, with the game closed:

```powershell
$game = 'D:\SteamLibrary\steamapps\common\Five Hearts Under One Roof'

# 1) BepInEx 5.4.23.6 loader (win x64) — only added files, originals untouched
Copy-Item .\plugin\vendor\bepinex\* $game -Recurse -Force

# 2) Arabic plugin (DLL + 512 runtime script JSONs + 702 strings + Noto Sans Arabic fonts)
robocopy .\plugin\dist "$game\BepInEx\plugins\FiveHeartsArabic" /MIR
# robocopy exit code 1 means "files copied" (success)
```
The `FiveHearts-Arabic-Player.zip` release asset bundles the same manual layout (`BepInExLoader/`, `FiveHeartsArabic/`, docs, `rollback.ps1`).

### Launch
- **Normal play:** start the game, open **Settings → Language** and choose **العربية** (the Arabic option is registered by the plugin). The language menu shows each language in its own script.
- **Forced Arabic (verification / troubleshooting):**
  ```powershell
  $env:FIVEHEARTS_FORCE_ARABIC = '1'
  Start-Process "$game\MilkGame.exe"
  ```
  Remove the variable (`Remove-Item Env:FIVEHEARTS_FORCE_ARABIC`) to return to normal selection.

### What the plugin does at runtime
- Hooks Unity resource loading and serves Arabic from `plugin/data/` for every `Scripts/Story/*` script request and for the STRING table. Requests under `Scripts/ObjectPos/*` (hotspot coordinate tables) are never intercepted — `resources.assets` contains two TextAssets named `OBJECT_100` (story script at path 547 and hotspot table at path 622), and both must keep working.
- Applies Arabic contextual shaping and right alignment on TextMeshPro components; registers **Noto Sans Arabic** as fallback font (bundled with the plugin, SIL OFL 1.1).
- `SCRIPT.ENGLISH` carries the Arabic text in the runtime payload because the game's `GetScript()` falls back to `ENGLISH` for unknown language names; `ARABIC` keys are stripped from the runtime payloads.
- The game's own built-in ARABIC fields in `resources.assets` are **not** edited. The original `resources.assets`, `Assembly-CSharp.dll`, bundles and videos remain byte-identical (see `reports/original_files_hashes.tsv`).

### Uninstall / rollback
Original game files are never modified, so rollback only removes the added loader/plugin:

```powershell
.\tools\rollback.ps1 -WhatIf     # preview
.\tools\rollback.ps1             # disable plugin (reversible; run again to re-enable)
.\tools\rollback.ps1 -Full       # remove BepInEx loader + plugin completely
```
The script verifies SHA-256 hashes of the original game files against `reports/original_files_hashes.tsv` after rollback. See `reports/rollback.md`.

---

## 2. Deliverables map

| Path | Contents |
|---|---|
| `build/ar/scripts/*.json` | 512 localized script resources (game JSON format, `SCRIPT.ARABIC` populated) |
| `build/ar/STRING.json` | Localized STRING resource (703 entries; index 5119 = `العربية`) |
| `build/ar_final_dataset.json` | Single source of truth: 5,800 rows (5,099 script + 701 STRING) with `en`, `ar`, timing and metadata |
| `plugin/dist/` | Ready-to-deploy plugin: `FiveHeartsArabic.dll`, `data/` (runtime scripts + strings), `fonts/` |
| `plugin/src/`, `plugin/FiveHeartsArabic.csproj` | Plugin source (C# / Harmony) |
| `plugin/vendor/` | BepInEx 5.4.23.6 win x64 loader (unmodified upstream) |
| `glossary/glossary.csv` | 34-term authoritative glossary (semicolon-separated) |
| `tm/tm.tmx` | TMX 1.4 translation memory (all bilingual non-empty rows) |
| `lqa/lqa_report.csv` | LQA issue/bug list (`string_id;source;translation;issue_type;severity;comment`) |
| `subtitles/srt/`, `subtitles/vtt/`, `subtitles/ttml/` | Subtitle exports per asset (500 assets with timed captions) |
| `subtitles/subtitle_timing.csv`, `subtitles/timing_summary.json` | Timing table and summary metrics |
| `pseudo/` | Pseudo-localized stress build (plugin-format data + metrics) |
| `reports/style_guide.md` | Style guide and terminology documentation (incl. expressive-speech rules, MBTI wording, RTL scope) |
| `reports/qa_report.md`, `reports/qa_metrics.json` | QA report, coverage, validation, LQA and subtitle metrics |
| `reports/validate_report.txt` | Output of the final `tools/validate.py` run |
| `reports/runtime_test.md` | In-game test log with evidence screenshots |
| `reports/uat_plan.md`, `reports/uat_results.md` | UAT plan and results / participant feedback |
| `reports/accessibility_audit.md` | Accessibility audit report |
| `reports/signoff.md`, `reports/final_checklist.md` | Final sign-off checklist and approval record |
| `reports/rollback.md`, `reports/original_files_hashes.tsv` | Rollback artifact documentation and original-file hashes |
| `reports/screenshots/`, `reports/pseudo_screenshots/` | Evidence screenshots |
| `tools/` | Reproducible pipeline: extraction, inventory, build, validation, review merge, subtitle/pseudo export, screenshots, rollback |
| `work/`, `source/` | Working inputs, raw extracts, review chunks/fixes and logs (do not ship to players) |

---

## 3. Rebuild from source

```powershell
# 1) Rebuild data deliverables from work inputs (inventory + fixes + MBTI overrides)
py tools\build_final.py

# 2) Rebuild plugin dist (DLL + data + fonts)
cd plugin
dotnet build FiveHeartsArabic.csproj -c Release -v minimal
cd ..

# 3) Validate deliverables, TMX, plugin data and policy rules
py tools\validate.py | Tee-Object reports\validate_report.txt

# 4) Optional: export subtitles / pseudo build
py tools\export_subtitles.py
py tools\make_pseudo.py

# 5) Deploy to the game
robocopy plugin\dist "$game\BepInEx\plugins\FiveHeartsArabic" /MIR
```

### Overhaul review pipeline (already completed, reproducible)
```powershell
py tools\make_review_chunks.py              # 8 script + 2 STRING chunks (every non-empty row)
#   chunk fixes are written to work\review\fixes_<chunk>.json under the rules in
#   work\review\REVIEW_GUIDE.md and REVIEW_ADDENDUM.md (+ fixes_manual.json)
py tools\merge_review_fixes.py --dry-run    # validate proposals
py tools\merge_review_fixes.py              # merge into work\lqa_fixes.json / work\lqa_string_fixes.json
py tools\build_final.py
```

---

## 4. Localization policy highlights
- Modern Standard Arabic, neutral pan-Arab register; UTF-8 NFC.
- **No diacritics/tashkeel/tatweel anywhere** in the delivered Arabic; Western digits `0-9`; Arabic punctuation `، ؛ ؟`; `...` kept for ellipses.
- Glossary-governed names and terms (يومان، مال سوك، مين جونغ، مينغ مينغ، أون بي، سيونغ يي، غران، أوبا، المدير دونغ، شركة الحليب، فتيات الحليب / فرقة ميلك جيرلز، سوق الطماطم، جانجنام، نهر هان، نامسان، أمريكانو حار، أيدول).
- MBTI: label `نمط الشخصية`; profile/chapter values show Arabic type meaning + Latin code, e.g. `الحرفي الواقعي (ISTP)`; bare Latin codes remain allowed in running dialogue.
- Expressive speech is preserved: stutters keep the **same first letter as the following Arabic word** (`W-When` → `م-متى`), elongated vowels are kept with repeated vowel letters (`Aaaaah` → `آآآه`), interjections stay sounds, punctuation intensity and repeated words are kept.
- RTL scope is **text-level only**: runtime Arabic shaping, Arabic font, right alignment per TMP component; no UI layout mirroring.

Full details: `reports/style_guide.md` and `glossary/glossary.csv`.

---

## 5. Known limitations
- **Baked English graphics:** chapter card `START CHAPTER`, house screen `SEARCHING HOUSE` and the opening FMV title art are images/video text hard-baked into the original assets; text injection cannot change them without repainting assets (out of scope; original files stay untouched).
- **Game-authored subtitle timing:** the Arabic text follows the original English cue timing. Rows that exceed the QA line/length or display-time thresholds are counted and explained in `reports/qa_report.md`; the game's TMP wrapping handles display, and extending hold times would require modifying original script timing (not done).
- **No layout mirroring** of background UI (by project decision).
- **No OS-level screen-reader integration** is added by the patch (the original Unity game exposes no accessibility tree/ARIA surface); see `reports/accessibility_audit.md`.

## 6. Licenses and attribution
- **BepInEx 5.4.23.6** — LGPL-2.1, unmodified upstream loader in `plugin/vendor/` (license inside the BepInEx distribution).
- **Noto Sans Arabic** — SIL Open Font License 1.1; fonts + `OFL.txt` in `assets/fonts/` and `plugin/dist/fonts/`.
- **Harmony (0Harmony.dll)** — shipped with BepInEx (MIT).
- Game content © its respective rights holders; this repository contains only localization data, tooling and a runtime patch, and no original game executables or assets.
