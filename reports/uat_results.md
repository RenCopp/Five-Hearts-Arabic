# UAT Results — Arabic Localization (PC)

Companion to `reports/uat_plan.md`. Participant: project owner (Arabic native speaker). Session: 2026-12-21 → 2026-12-22.

## 1. Participant feedback log

| # | Date | Scenario | Participant feedback (verbatim / summary) | Severity | Action taken | Status |
|---|---|---|---|---|---|---|
| F1 | 2026-12-21 | Story prologue (`OBJECT_100`) | Subtitles appeared in English during Arabic play: “I slept so well!”, “Why do I feel so refreshed today?”, “Oh crap, I need to print my resume for the interview!” | Critical | Root cause found: `resources.assets` has two TextAssets named `OBJECT_100` (path 547 = story script, path 622 = hotspot table); the extractor kept the hotspot overwriting the script, so the script was never localized/served. Extraction fixed (first occurrence = script, duplicates saved separately), plugin now ignores `ObjectPos/*`, pipeline rebuilt (512 assets, +8 OBJECT_100 rows). Participant re-tested: **“its good now translated”**. | Resolved & confirmed |
| F2 | 2026-12-21 | Album profile / MBTI | MBTI shown only in Latin letters; asked to translate the personality meaning, not just keep letters: “for the MBTI in charachter is not translated so translated (i think this related to the personality so check what each one means then put the arabic meaning not letters only ok)” | Major | Label/card `MBTI` → `نمط الشخصية`; 9 type values → Arabic meaning with Latin code in parentheses (`الحرفي الواقعي (ISTP)` etc.); implemented via `work/lqa_string_fixes.json` (16 STRING overrides) and glossary; verified in-game on the profile card (`نمط الشخصية` / `الحرفي الواقعي (ISTP)`); dialogue keeps Latin codes. | Resolved |
| F3 | 2026-12-22 | Expressive speech (stutters) | Screenshot of `W-When did you get here?` → `س- متى وصلت إلى هنا؟` flagged as a mistake: “find mistakes like this in cut words letter should be same as word after w-when --> م-متى and so on”, with the 300-point mistake checklist and rules for elongated sounds, stutters, interjections, repeated punctuation. | Critical | Fixed `EPISODE_2_02_0_0#10` → `م-متى وصلت إلى هنا؟`; enforced rule in `REVIEW_ADDENDUM.md`; all 10 remaining lost/mismatched stutters fixed; validated by the stutter checker in `tools/merge_review_fixes.py`; elongation/interjection rules applied by the overhaul review. | Resolved |
| F4 | 2026-12-22 | Whole localization | “so now if you translate everything now make overhaul review of all translated texts” | Request | Full bilingual overhaul review of every non-empty row in 10 chunks (8 script + 2 STRING) using the user checklist; fixes merged, rebuilt, validated and deployed (details below). | Completed (see §2) |
| F5 | 2026-12-21 | Scope | “i found it online is it good or can it help you? to localize the game only no need to forward this into consoles (playstation)” (skill zip `arabic-game-localization-v5.3`) | Info | Skill reviewed as third-party reference only; PC-focused pipeline kept; no console/PlayStation parts used; scripts from the zip were not executed. | Closed |

## 2. Overhaul review outcome (response to F4)
- **Review rules:** `work/review/REVIEW_GUIDE.md` (accuracy, fluency, context, terminology, register, mechanics, hard constraints) and `REVIEW_ADDENDUM.md` (stutter/elongation/interjection/punctuation rules + condensed 300-point checklist).
- **Coverage:** all 5,797 non-empty rows (5,096 script + 701 STRING rows; total inventory 5,800 including 3 empty-source script rows) split into `scripts_01`…`scripts_08`, `strings_01`, `strings_02`; every row was reviewed in its chunk (script chunks read consecutive assets for context) plus 27 targeted manual fixes in `work/review/fixes_manual.json`.
- **Review interruption/retry:** the first pass completed chunks `scripts_01`, `scripts_02`, `scripts_07`, `scripts_08`, `strings_02`; five reviewer runs (`scripts_03`–`06`, `strings_01`) hit a provider usage limit and were re-run successfully; all ten chunk fix files were merged before the final rebuild.
- **Fixes merged:** see `work/review/merge_report.json` and `reports/qa_report.md` for accepted/rejected counts by chunk and severity. All proposed fixes passed the merge validator (0 rejected in the final merge; one `أنتِ` proposal was re-applied without the diacritic, and one `CD` Latin token proposal was re-phrased as `عليه توقيع` to respect the Latin whitelist), 0 protected MBTI overrides touched.
- **Final subtitle pass:** after the chunk review, a subtitle-focused scan (`tools/final_subs_review.py`, `work/final_subs_review.txt`) found 15 small residuals (5 remaining `اه` → `آه`, one `على ما يرام` → `حسنا`, boarding-house term consistency, idol plural wording, two over-long captions shortened, etc.); these were applied as manual overrides, rebuilt, re-validated and redeployed. Residual timing/length metrics: 11 captions over 2 wrapped lines, 465 over 42 chars/line, 2,779 below the `chars/13` display-time rate (game-authored timing, unchanged).
- **Verification:** `tools/build_final.py` rebuilt all 512 script assets, 702 strings, glossary, TMX, LQA report; `tools/validate.py` passed with zero failures; plugin rebuilt and redeployed; final in-game run and rollback test logged in `reports/runtime_test.md`.

## 3. Scenario results (final build)
| Scenario | Result | Evidence |
|---|---|---|
| U1 First launch / title menu | PASS | `reports/screenshots/01_launch_fmv_skip_arabic.png`, `02_main_menu_arabic.png` |
| U2 MBTI profile | PASS | `reports/screenshots/03_album_profile_mbti.png` (`نمط الشخصية` / `الحرفي الواقعي (ISTP)`) |
| U3 Story subtitles (OBJECT_100) | PASS | `reports/screenshots/08_story_object100_subtitle_arabic.png`, BepInEx log served `Scripts/Story/OBJECT_100`; participant confirmed “its good now translated” |
| U4 Settings / language dropdown | PASS | `reports/screenshots/04_settings_arabic.png`, `05_settings_language_dropdown_arabic.png` (`العربية` selected and shaped) |
| U5 Navigation / album / chapter map | PASS | `reports/screenshots/06_chapter_select_arabic.png`, `07_chapter1_map_arabic.png` |
| U6 Expressive speech spot-check | PASS | `tools/merge_review_fixes.py` stutter check: 0 remaining; final subtitle scan `work/final_subs_review.txt` (e.g. `م-متى`, `ح-حظا`, `ت-توقف`, `م-مرحبا`, `آآآآه!!!!!!`) |
| U7 Terminology spot-check | PASS | `tools/validate.py` → `reports/validate_report.txt` (0 failures; 17 forbidden variants absent) |
| U8 Rollback | PASS | `reports/runtime_test.md`, `reports/rollback.md`, `reports/screenshots/09_rollback_plugin_disabled_fmv.png`, `10_rollback_plugin_disabled_menu.png` |

## 4. Participant satisfaction and residuals
- All critical and major issues reported by the participant (F1–F3) were fixed and, for F1/F2, confirmed in-game by the participant; F3/F4 verified by automated checks and final in-game run.
- Remaining known limitations are non-blocking and documented: baked English graphics (`START CHAPTER`, `SEARCHING HOUSE`, FMV title art), game-authored subtitle timing vs Arabic character rate, no layout mirroring, no OS screen-reader integration (see `reports/qa_report.md`, `reports/accessibility_audit.md`).
