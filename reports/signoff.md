# Final Sign-off — Five Hearts Under One Roof Arabic Localization (PC)

Date: 2026-12-27 · Build: `v1.0.2` (Gran character-name correction + follow-up fixes; v1.0.1 RTL punctuation/bracket fix on 2026-12-24; initial sign-off v1.0.0 on 2026-12-22) · Locale: `ar` (MSA) · Platform: Windows PC (Steam AppID 3021100)

## 1. Acceptance summary

| Criterion | Result | Evidence |
|---|---|---|
| Linguistic — no critical LQA issues open; major issues resolved | PASS | `lqa/lqa_report.csv` (1,632 rows; critical 78, major 714, minor 813, dismissed 27); v1.0.2 Gran audit: 12 character-name rows corrected, 7 literal-grandma rows verified and preserved; overhaul review 0 rejected fixes |
| Functional — no truncation/layout breakage on verified screens; placeholders intact | PASS | `reports/runtime_test.md`, `reports/screenshots/`, validator placeholder/tag checks, `reports/validate_report.txt` (PASS) |
| Legal — flagged legal strings reviewed; licenses verified | PASS / N/A | No in-game legal text; Noto Sans Arabic OFL 1.1 (`assets/fonts/OFL.txt`), BepInEx LGPL-2.1 unmodified, Harmony via BepInEx; original game files untouched |
| Accessibility — subtitles present/validated; RTL rendering verified; residuals documented | PASS with limitations | `reports/accessibility_audit.md`; timed captions 4,934, over-2-lines 11, over-42-chars/line 465, below-rate 2,777 (export table; strict threshold count 2,835) |
| Performance / rendering — validated on target device | PASS | In-game verification on 2560×1440 Windows PC with the built plugin (`reports/runtime_test.md`) |
| UAT — participant feedback addressed | PASS | `reports/uat_results.md` (F1–F4 resolved; F1/F2 confirmed in-game by participant) |
| Rollback — artifact present and tested | PASS | `reports/rollback.md`, `tools/rollback.ps1`, hash check |

## 2. Coverage and review metrics

- Script rows: 5099 total, 5096 with English source, 5096 localized, 512 script assets.
- STRING rows: 701 total, 701 with English source, 701 localized; resource entries 703.
- Overhaul review: 10 chunks + manual; rejected 0; stutter violations remaining 0; protected MBTI skips 0. v1.0.2 follow-up: 22 rows updated in `work/lqa_fixes.json` (12 Gran character-name rows + 10 other translation/grammar corrections): 13 newly added to the LQA log and 9 existing LQA entries refined (net +13 LQA rows → 1,632).
- Gran audit (`tools/verify_gran.py`): 33 rows correctly use `غران` for Gran-source rows, 7 rows correctly keep literal `الجدة`/`جدتي` for Korean 할머니/English Grandma rows, 0 mismatches in either direction.
- Validation: PASS; flagged rows in build: 17 ({'digits_missing': 17}) — all 17 reviewed digit idioms documented as dismissed false positives.
- Subtitles: 4,934 timed captions across 500 assets; SRT/VTT/TTML + timing table exported.

## 3. Artifact hashes (SHA-256)

| Artifact | SHA-256 |
|---|---|
| `plugin/dist/FiveHeartsArabic.dll` | `bc6d78e6380299c4d9b65c677a6718f5c3bd1eb83c97b90b94ace41658a6193c` |
| `build/ar_final_dataset.json` | `a43e8b5587106f89cee6997baf1978a521edb577b05b47f9150e9f5c49d00539` |
| `plugin/data/strings_ar.json` | `3a964efddf09ab6f0ff6f878af51e197184510c2dfe63993bbd27b9f6cb6ff6c` |
| `plugin/data/scripts/OBJECT_100.json` | `1fd9555e96f48ec14ee58350789e3b8efb5770d024586e6948032ba47d7db7b0` |
| `glossary/glossary.csv` | `77dfcd8eab55979df8b09a057ac144b2404bdef3c45dabc99a5edd82255ce03e` |
| `tm/tm.tmx` | `a5dad8b29e546f3dca9bef0ca860cb4951e44313e8e488ada903829a3cfc460a` |
| `lqa/lqa_report.csv` | `416c0efbb604b15a75d8001d291664cc89fee512b61dc7b4c502e50ded1d9f96` |
| `subtitles/subtitle_timing.csv` | `56c518820118590938b3e0996a1ef763944aee47463b6056196ae570b92455a5` |
| `tools/validate.py` | `189002f1bd00ce8bc527f1c591a73cb8c81b291cd191cef15d26d968fb21c8ea` |

Original game files baseline: `reports/original_files_hashes.tsv` (matches after all tests and rollback runs).

## 4. Stakeholder approvals

| Role | Name / owner | Scope of approval | Status |
|---|---|---|---|
| Localization PM | Project owner (participant) | Scope, glossary, MBTI wording, style decisions, UAT acceptance | Approved in UAT log for F1–F4; final post-review build delivered for acknowledgement |
| Localization Engineer | Arabic localization pipeline (this project) | Extraction, build, runtime plugin, data packaging, rebuild after review | Completed — validator PASS, plugin rebuilt/deployed, in-game verified |
| QA Lead | Automated validators + bilingual overhaul review | Coverage, encoding policy, placeholders, glossary, LQA closure, runtime & rollback tests | Completed — 0 failures, 0 rejected review fixes, 0 open critical/major issues |
| Product Owner | Project owner | Acceptance of final build and known limitations | Accepts known limitations L1–L6 (`reports/qa_report.md` §7); final in-game confirmation after delivery |
| Legal Reviewer | License review (no in-game legal strings) | OFL 1.1 (Noto Sans Arabic), LGPL-2.1 (BepInEx), MIT (Harmony); no original assets redistributed | Completed |
| UX Designer | Not engaged — text-level RTL only, no layout mirroring (project decision) | Reading direction/alignment per TMP component, font legibility, pseudo-loc artifacts | N/A (scoped out); pseudo-loc build provided if later needed |

## 5. Declaration

The Arabic localization build above is complete for its declared scope: every non-empty script and STRING row is localized, validated against the project's encoding/terminology/format policy, bilingually reviewed, rebuilt into the runtime plugin, deployed and verified in-game, with a tested rollback artifact and a documented list of non-blocking limitations.

Prepared by: Localization Engineer (AI pipeline) · Date: 2026-12-27 (v1.0.2)

Product Owner acknowledgement: ______________________  Date: ____________
