# Pseudo-Localization Rules and Artifact

## Purpose
Pseudo-localization stress-tests the Arabic UI and dialogue layout without needing a second full translation. It exposes truncated labels, overflowing buttons, clip-heavy line breaks and hard-coded strings that bypass the runtime `SCRIPT` pipeline.

## Transformation rules (implemented in `tools/make_pseudo.py`)
1. **Scope:** all non-empty Arabic rows from the final dataset (script rows and STRING rows). Empty source rows stay empty. Original game files are never touched; the pseudo build is a disposable plugin data set.
2. **Expansion:** every Arabic word of three or more letters gets a tatweel (`ـ`, U+0640) inserted after every second letter, producing roughly +30–40 % rendered width (pseudo-loc target). Words of one or two letters are unchanged.
3. **Visible delimiters:** each string is wrapped in ASCII brackets `[ ... ]` so strings that bypass the patch or fall back to English are immediately visible; brackets are kept ASCII so the same Noto Sans Arabic / TMP fallback stack renders them.
4. **Protected tokens:** placeholders `{0}`, `{1}`, rich-text/XML tags, `[...]` segments, URLs and `$`/`@`/`#` handles are split out before expansion and copied verbatim. They must never be expanded or reordered.
5. **Numbers and punctuation:** Western digits, `، ؛ ؟ ! ... :` and quotation marks stay as they are; expansion only inserts tatweel inside Arabic letter runs.
6. **Diacritics/tatweel policy:** tatweel is used **only** in this disposable pseudo build, never in the delivered Arabic (`tools/validate.py` fails the real dataset on any U+0640).
7. **Runtime form:** `pseudo/data/scripts/*.json` follows the plugin runtime format (`SCRIPT.ENGLISH` = pseudo text, no `ARABIC` key); `pseudo/data/strings_ar.json` follows the synthetic STRING array. Layout is identical to the real Arabic build, so any clipping seen there is a layout property of the same string length class.

## Artifacts
| Path | Description |
|---|---|
| `pseudo/pseudo_dataset.json` | Final dataset rows plus `ar_pseudo` text |
| `pseudo/data/scripts/*.json` | Plugin-format runtime scripts (pseudo text in `ENGLISH`, 512 assets) |
| `pseudo/data/strings_ar.json` | Plugin-format STRING array (pseudo text) |
| `pseudo/pseudo_metrics.json` | Expansion statistics (mean/median/min/max) and transform description |
| `tools/make_pseudo.py` | Generator (deterministic, re-runnable after any rebuild) |

## How to run the pseudo build (manual QA session)
1. Close the game.
2. Rename `plugin\data` to `plugin\data.ar_backup`; copy `pseudo\data` to `plugin\data`.
3. Deploy the plugin (`robocopy plugin\dist "<game>\BepInEx\plugins\FiveHeartsArabic" /MIR`) and launch `MilkGame.exe` with `FIVEHEARTS_FORCE_ARABIC=1`.
4. Inspect main menu, Settings, Album profile card, chapter map, in-game HUD, dialogue history and phone/chat screens for truncation, overlap or overflow. Take screenshots into `reports/pseudo_screenshots/`.
5. Restore: delete `plugin\data`, rename `plugin\data.ar_backup` back to `plugin\data`, redeploy, launch with `FIVEHEARTS_FORCE_ARABIC=1`, confirm Arabic is restored.

## Expected findings in this game
- **Dialogue subtitles:** TMP auto-wrap is the primary mechanism; the +35 % pseudo expansion shows the same rows that fail the 2-line/84-char QA threshold in the real build (see `reports/qa_report.md` §Subtitle timing and length).
- **Fixed-width UI labels:** buttons/menus in the original game use auto-size or generous boxes; the normal Arabic build already shows shorter-than-pseudo text, so pseudo width is a worst-case bound.
- **Source-graphic English text** (`START CHAPTER`, `SEARCHING HOUSE`, opening FMV title art) is baked into images; it stays English even in the pseudo build — documented limitation, not fixable by the text pipeline.
- **Layout mirroring:** the project scope is text-level RTL only (shaping + Arabic font + right alignment per TMP component); pseudo-localization does not test mirrored layouts because mirroring is out of scope.

## Status
- Generator: implemented; artifacts generated from the final post-review dataset (`pseudo/pseudo_metrics.json`: 5,797 non-empty rows, 512 runtime script files, 702 STRING entries, mean string-length ratio ×1.558 including brackets).
- In-game pseudo screenshots: not captured in this session. The pseudo data is ready in `pseudo/data/`; follow the procedure above during a dedicated layout-QA session and save captures in `reports/pseudo_screenshots/`. Any layout finding should be cross-referenced in `reports/qa_report.md`.
