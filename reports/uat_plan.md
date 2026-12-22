# UAT Plan — Arabic Localization (PC)

## 1. Scope and objectives
Validate, with the project owner as participant, that the Arabic runtime patch delivers a readable, faithful and playable Arabic experience on Windows PC without modifying original game files.

Objectives:
- **O1 Coverage:** main menus, Settings, Album profile/MBTI, chapter map, story dialogue/subtitles, chat/phone strings, choices and endings display Arabic.
- **O2 Fidelity:** MSA wording is accurate, natural, consistent with the glossary, and expressive speech (stutters, elongated sounds, interjections) is preserved.
- **O3 Runtime:** BepInEx plugin loads, RTL shaping + Noto Sans Arabic font render correctly, no crashes, English mode still works.
- **O4 Rollback:** the patch can be disabled/removed cleanly; original game files remain untouched.

## 2. Participants and roles
| Role | Who | Responsibility |
|---|---|---|
| Participant (Product Owner / end user) | Project owner (Arabic native speaker) | Plays the Arabic build, reports linguistic and visual defects |
| Localization engineer | The build pipeline / reviewer agent | Fixes, rebuilds, redeploys, documents |
| QA reviewer | Automated validators + bilingual overhaul review | Ensures fixes meet policy and coverage gates |

## 3. Test environment
- Windows PC, Steam version of *Five Hearts Under One Roof* (AppID 3021100), installed at `D:\SteamLibrary\steamapps\common\Five Hearts Under One Roof`.
- BepInEx 5.4.23.6 (win x64) + `FiveHeartsArabic` plugin (runtime resource injection, Arabic shaping hook, Arabic font registration).
- Launch: `FIVEHEARTS_FORCE_ARABIC=1` environment variable before starting `MilkGame.exe` (forces the Arabic path for verification); normal play uses the in-game language dropdown `العربية`.
- Resolution: 2560x1440 fullscreen.

## 4. Test scenarios and pass criteria
| # | Scenario | Steps | Pass criteria |
|---|---|---|---|
| U1 | First launch and language | Launch with forced Arabic; skip opening FMV | Game reaches title without crash; Arabic title menu labels (القصة، الألبوم، الإعدادات، متابعة) |
| U2 | MBTI profile | Album → character profile card | Label `نمط الشخصية`; value shows Arabic meaning + code in parentheses e.g. `الحرفي الواقعي (ISTP)` rendered with correct parentheses/bidi |
| U3 | Story subtitles | Start/resume Story scene (`OBJECT_100`) | Arabic subtitles appear on screen, including `لقد نمت جيدا!`, `لماذا أشعر بالانتعاش اليوم؟`, `يا إلهي، أحتاج إلى طباعة سيرتي الذاتية للمقابلة!`; no English fallback |
| U4 | Settings / language list | Settings → language dropdown | `العربية` label renders shaped; selecting English switches back and Arabic is disabled (English mode unaffected) |
| U5 | Navigation and album | Back to main menu, open Album, chapter map | Labels Arabic; no missing glyph boxes (tofu) |
| U6 | Expressive speech spot-check | Play/review lines with stutters/elongations | e.g. `W-When did you get here?` → `م-متى وصلت إلى هنا؟`; stutter letter matches following word; elongations preserved |
| U7 | Terminology spot-check | Review character names, oppa, idol, MBTI, brands | Matches glossary; no `يون بي`, `اوبا`, `صنم` etc. |
| U8 | Rollback | Run `tools/rollback.ps1` (disable), launch, then re-enable | Game launches in original language without Arabic plugin; re-enable restores Arabic; hashes of original files match baseline |

## 5. Defect reporting and triage
- Reported defects get the LQA fields: `string_id`, source, translation, issue type, severity (`critical` = wrong meaning / broken line / loss of a user-visible feature; `major` = clearly wrong, inconsistent, or noticeably unnatural; `minor` = polish/mechanics).
- Critical and major issues are fixed before sign-off; minor issues are fixed when part of the same line and otherwise logged in `lqa/lqa_report.csv`.
- Each fix is merged through `tools/merge_review_fixes.py`, rebuilt, validated by `tools/validate.py`, redeployed and re-tested.

## 6. Exit criteria
- No open critical issues; all major issues resolved or explicitly accepted with rationale.
- Validator passes with zero failures.
- All UAT scenarios U1–U8 pass on the final build, with evidence screenshots and logs in `reports/`.
- Participant confirms the previously reported defects are fixed.
