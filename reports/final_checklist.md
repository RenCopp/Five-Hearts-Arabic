# Final Sign-off Checklist — Arabic Localization (PC)

Build: **Five Hearts Under One Roof - Arabic patch v1.0.1 (RTL punctuation/bracket fix)**, 2026-12-24 (initial sign-off v1.0.0: 2026-12-22)
Evidence root: repository `FiveHearts-Arabic/` · Game: Steam AppID 3021100, Windows x64

| # | Check (spec §Final Checklist) | Applicable check in this PC game | Status | Evidence |
|---|---|---|---|---|
| 1 | **Encoding** — UTF-8 NFC validated | UTF-8 no BOM + NFC on dataset, 512 script resources, STRING resource, plugin runtime data, TMX, subtitles; no diacritics/tatweel/zero-width/bidi controls/Arabic-Indic digits | PASS | `tools/validate.py` → `reports/validate_report.txt` (`FAILS: 0`, `RESULT: PASS`) |
| 2 | **Placeholders** — named, intact, grammatically validated | 10 STRING entries use `{0}`/`{1}` (e.g., `النهاية {0}`, `{0}%`, `انتهى الفصل {0}`); all intact, none in script dialogue | PASS | validator placeholder/tag parity check; `reports/qa_report.md` §2 |
| 3 | **ICU syntax** — validated and tested | No ICU MessageFormat/plural syntax exists in this game's text (`ParseJsonToDictionary` plain strings) | N/A (verified absent) | `reports/qa_report.md` §2 |
| 4 | **RTL rendering** — verified in UI | Runtime shaping + right alignment on TMP components; Arabic font Noto Sans Arabic registered; verified in-game on title menu, main menu, Album profile (incl. `الحرفي الواقعي (ISTP)` parentheses), story subtitles | PASS | `reports/runtime_test.md`, `reports/screenshots/` |
| 5 | **Truncation** — no overflow on target devices | Verified on 2560×1440 main menu, settings, album/profile, story HUD; pseudo-loc stress build generated (+30–40 % expansion) | PASS with noted residuals | `reports/runtime_test.md`, `reports/pseudo_localization.md`, `pseudo/` |
| 6 | **Terminology** — matches glossary | 34-term glossary; canonical names/terms present; 17 forbidden variants absent; MBTI label & values per decision; review-applied consistency terms documented | PASS | `reports/validate_report.txt`, `glossary/glossary.csv`, `reports/terminology.md` |
| 7 | **Tone** — matches content type | MSA neutral register style guide; character voice rules; expressive speech (stutters/elongation/interjections) preserved | PASS | `reports/style_guide.md`, review fixes in `lqa/lqa_report.csv` |
| 8 | **Cultural** — imagery/references appropriate | Arabic religious/cultural references and brand names handled per glossary (idol → أيدول, real brands transliterated, no invented cultural substitutions) | PASS | `glossary/glossary.csv`, `reports/qa_report.md` §3.2 |
| 9 | **Legal** — legal text reviewed and signed off | Game contains no legal/EULA/privacy text in its scripts/UI (Steam EULA is outside the game); third-party licenses verified (Noto Sans Arabic OFL 1.1 with license file; BepInEx LGPL-2.1 unmodified; Harmony MIT via BepInEx); no original game files redistributed | PASS / N/A for in-game legal strings | `README.md` §6, `assets/fonts/OFL.txt`, `plugin/vendor/` |
| 10 | **Accessibility** — alt text and ARIA present | No web/DOM/ARIA surface in Unity game; subtitle coverage 100 % of non-empty timed rows; Arabic font legibility; residuals (no screen reader, subtitle timing, baked English art) documented | PASS with documented limitations | `reports/accessibility_audit.md` |
| 11 | **SEO** — meta tags and keywords localized | Not applicable (offline Unity PC game, no web pages/store metadata in scope) | N/A | — |
| 12 | **QA** — LQA pass and functional QA pass | Validator PASS; LQA CSV complete; in-game functional test U1–U7 PASS; rollback U8 PASS | PASS | `reports/validate_report.txt`, `lqa/lqa_report.csv`, `reports/runtime_test.md`, `reports/qa_report.md` |
| 13 | **UAT** — user testing feedback addressed | F1 (English prologue subtitles) resolved & confirmed; F2 (MBTI) resolved & verified; F3 (stutter rule) resolved & enforced; F4 (overhaul review) completed | PASS (final build evidence in `reports/runtime_test.md`) | `reports/uat_plan.md`, `reports/uat_results.md` |
| 14 | **Rollback artifact** — present and tested | `tools/rollback.ps1` disable/re-enable tested; original file SHA-256 baseline unchanged; documentation present | PASS | `reports/rollback.md`, `reports/original_files_hashes.tsv` |
| 15 | **Overhaul review** (user request) | All 5,797 non-empty rows reviewed in 10 chunks + 27 manual fixes; merge validation; rebuilt, re-validated and re-deployed | PASS | `reports/qa_report.md` §3, `work/review/merge_report.json` |
| 16 | **Original game files untouched** | `resources.assets`, `resources.assets.resS`, `sharedassets0.assets`, `Assembly-CSharp.dll`, `MilkGame.exe`, `UnityPlayer.dll` hashes match baseline | PASS | `reports/original_files_hashes.tsv`, `tools/rollback.ps1` hash check |

## Open items
- No blocking open item. Non-blocking limitations L1–L6 are listed in `reports/qa_report.md` §7.
- Final human product-owner acknowledgement of the post-review build is recorded in `reports/signoff.md`.
