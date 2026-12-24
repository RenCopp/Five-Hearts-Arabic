# Final Sign-off — Five Hearts Under One Roof Arabic Localization (PC)

Date: 2026-12-24 · Build: `v1.0.1` (RTL punctuation/bracket fix; initial sign-off v1.0.0 on 2026-12-22) · Locale: `ar` (MSA) · Platform: Windows PC (Steam AppID 3021100)

## 1. Acceptance summary

| Criterion | Result | Evidence |
|---|---|---|
| Linguistic — no critical LQA issues open; major issues resolved | PASS | `lqa/lqa_report.csv` (1617 rows; critical 78, major 699, minor 813), overhaul review 1502 accepted fixes, 0 rejected |
| Functional — no truncation/layout breakage on verified screens; placeholders intact | PASS | `reports/runtime_test.md`, `reports/screenshots/`, validator placeholder/tag checks, `reports/validate_report.txt` (PASS) |
| Legal — flagged legal strings reviewed; licenses verified | PASS / N/A | No in-game legal text; Noto Sans Arabic OFL 1.1 (`assets/fonts/OFL.txt`), BepInEx LGPL-2.1 unmodified, Harmony via BepInEx; original game files untouched |
| Accessibility — subtitles present/validated; RTL rendering verified; residuals documented | PASS with limitations | `reports/accessibility_audit.md`; timed captions 4,934, over-2-lines 11, over-42-chars/line 465, below-rate 2779 |
| Performance / rendering — validated on target device | PASS | In-game verification on 2560×1440 Windows PC with the built plugin (`reports/runtime_test.md`) |
| UAT — participant feedback addressed | PASS | `reports/uat_results.md` (F1–F4 resolved; F1/F2 confirmed in-game by participant) |
| Rollback — artifact present and tested | PASS | `reports/rollback.md`, `tools/rollback.ps1`, hash check |

## 2. Coverage and review metrics

- Script rows: 5099 total, 5096 with English source, 5096 localized, 512 script assets.
- STRING rows: 701 total, 701 with English source, 701 localized; resource entries 703.
- Overhaul review: 10 chunks + manual; accepted script fixes 1439, accepted STRING fixes 63; rejected 0; stutter violations remaining 0; protected MBTI skips 0.
- Validation: PASS; flagged rows in build: 17 ({'digits_missing': 17}) — all 17 reviewed digit idioms documented as dismissed false positives.
- Subtitles: 4,934 timed captions across 500 assets; SRT/VTT/TTML + timing table exported.

## 3. Artifact hashes (SHA-256)

| Artifact | SHA-256 |
|---|---|
| `plugin/dist/FiveHeartsArabic.dll` | `768c4f026bb7fc32ae83e78465da4acd75c4f5488e8f10bf9e7dd87e09a50666` |
| `build/ar_final_dataset.json` | `3529488dd83459d70f170ce0c14f484801f35416b2b76fc45fe6cbdbdd95245e` |
| `plugin/data/strings_ar.json` | `3a964efddf09ab6f0ff6f878af51e197184510c2dfe63993bbd27b9f6cb6ff6c` |
| `plugin/data/scripts/OBJECT_100.json` | `1fd9555e96f48ec14ee58350789e3b8efb5770d024586e6948032ba47d7db7b0` |
| `glossary/glossary.csv` | `de6e6bc7f8f9fc9b8caf463a93fbe4799307b0bfa01de5f81030501e3807147a` |
| `tm/tm.tmx` | `150466516927d131e9f8d8c8b16f5574a8660510741fda4f6c42037c212b2a73` |
| `lqa/lqa_report.csv` | `09b850edf34cb9dbca56c9b37c2148a4d0b3b230e05d36c76edd3a57c9b1e769` |
| `subtitles/subtitle_timing.csv` | `9fc88deebe5f46a2f52a1176752dafae7773ba60bc0bccef14f2c88cf75b4743` |
| `tools/validate.py` | `d2812300bda69f4ef4d57d7c4a88463ab691b088dfea21496246789271e0cb1c` |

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

Prepared by: Localization Engineer (AI pipeline) · Date: 2026-12-22

Product Owner acknowledgement: ______________________  Date: ____________
