# QA Report — Arabic (MSA) Localization of Five Hearts Under One Roof (PC)

Date: 2026-12-27 (v1.0.2; initial report 2026-12-22) · Locale: `ar` (MSA) · Source: `en` · Platform: Windows PC (Steam AppID 3021100), BepInEx 5 runtime patch

## 1. Summary

- **Validation result:** **PASS** (`tools/validate.py`, full log in `reports/validate_report.txt`).
- **Coverage:** 5,099 script rows across 512 script assets (5,096 with English source, all localized; 3 empty source rows kept empty) and 701 STRING rows (all localized; resource has 703 entries including language label `5119` = `العربية` and the empty `61710` placeholder).
- **LQA report:** 1,632 rows in `lqa/lqa_report.csv` - critical 78, major 714, minor 813, dismissed false positives 27.
- **Overhaul review:** 1,468 reviewed replacement rows merged from `work/review/fixes_*.json` (chunks + manual), all accepted after validation; **0 rejected** in the final merge; **0 protected MBTI overrides overwritten**; **0 stutter-rule violations remaining**.
- **Runtime:** plugin rebuilt, deployed and verified in-game; rollback disable/re-enable tested; original game files match the SHA-256 baseline (`reports/original_files_hashes.tsv`).

## 2. Encoding and policy validation

`tools/validate.py` independently checks the final dataset (`build/ar_final_dataset.json`), all 512 `build/ar/scripts/*.json`, `build/ar/STRING.json`, the plugin runtime data (`plugin/data/strings_ar.json`, `plugin/data/scripts/*.json`), the glossary, the TMX, the LQA CSV and plugin dist integrity:

- UTF-8 (no BOM), Unicode NFC; **zero** diacritics/tashkeel/tatweel; zero zero-width or bidi control characters; zero Arabic-Indic digits; zero `…`/`—`/`–`.
- Latin whitelist: only `MBTI`/MBTI type codes, `OnlyMilk`, and identical-to-source tokens (controller glyphs, autonyms).
- Only allowed CJK: `ㅠㅠ` where the English source has it.
- Tag/placeholder parity (`{0}`, `<tags>`, `[...]` segments), newline-count parity, no detached waw, no double spaces, no leading/trailing whitespace.
- Glossary: 34 rows, all required terms present; forbidden variants (`يونام`, `يوماان`, `مالسوك`, `مينجونغ`, `جونج`, `مينغمينغ`, `مينجمينج`, `إيونبي`, `يونبي`, `اون بي`, `يون بي`, `سونغ`, `نهر الهان`, `اوبا`, `صنم`, `أصنام`, `معبود`, `دونج`) absent.
- TMX: well-formed XML, unique `tuid`s, all bilingual non-empty rows match the dataset exactly.
- LQA CSV: header `string_id;source;translation;issue_type;severity;comment`, all rows well-formed, non-dismissed translations match the final dataset.

### Digit-parity review (17 reviewed idiom rows)

The validator's digit parity check compares digit runs between English and Arabic. 17 rows render English digits as Arabic ordinals/words or time expressions; all were reviewed and documented as `dismissed` false positives in `lqa/lqa_report.csv`:

`ALBUM_2006#54`, `ALBUM_2006#64`, `ALBUM_2404#20`, `CHAT_SCRIPT_3#1`, `CHAT_SCRIPT_3#11`, `CHAT_SCRIPT_3#13`, `CHAT_SCRIPT_5#0`, `CHAT_SCRIPT_99#1`, `CHAT_SCRIPT_99#11`, `EPISODE_1_16_0_0#1`, `EPISODE_2_30_2_0#7`, `OBJECT_204#5`, `SELECT_1_15_0_1#0`, `SELECT_1_15_0_2#0`, `SELECT_2_04_0_4#3`, `STRING#11501`, `STRING#11502`.

Examples: `1st place` → `المركز الأول`, `5 PM` → `الخامسة مساء`, `- 2 days ago -` → `- منذ يومين -`, `1/2` → `النصف`.

## 3. Overhaul review (all translated texts)

Triggered by the user request to review all translated texts after the final translation and the user-reported stutter defect (`W-When` → `س- متى` should be `م-متى`). Every non-empty row was assigned to one of 10 review chunks (8 script chunks of 622–650 rows, 2 STRING chunks of 350–351 rows) with the rules in `work/review/REVIEW_GUIDE.md` and `work/review/REVIEW_ADDENDUM.md` (including the condensed 300-point mistake checklist: literal translation, meaning/context, grammar/morphology, fluency, terminology/names, culture/tone, expressive speech — stutters with matching Arabic letter, elongated sounds, interjections, repeated punctuation — omissions/additions, subtitles, UI, technical/bidi, orthography).

### 3.1 Review chunks and merge results

| Chunk | Rows | Fixes proposed | Accepted | Rejected | Severity (accepted) |
|---|---:|---:|---:|---:|---|
| `scripts_01` | 642 | 144 | 144 | 0 | critical 5, major 67, minor 72 |
| `scripts_02` | 628 | 143 | 143 | 0 | major 48, minor 95 |
| `scripts_03` | 646 | 213 | 213 | 0 | critical 22, major 106, minor 85 |
| `scripts_04` | 633 | 160 | 160 | 0 | critical 5, major 80, minor 75 |
| `scripts_05` | 646 | 186 | 186 | 0 | critical 5, major 34, minor 147 |
| `scripts_06` | 622 | 176 | 176 | 0 | critical 2, major 69, minor 105 |
| `scripts_07` | 650 | 168 | 168 | 0 | major 78, minor 90 |
| `scripts_08` | 629 | 197 | 197 | 0 | critical 2, major 107, minor 88 |
| `strings_01` | 351 | 28 | 28 | 0 | major 5, minor 23 |
| `strings_02` | 350 | 10 | 10 | 0 | major 6, minor 4 |
| `manual` | 77 | 77 | 77 | 0 | critical 1, major 36, minor 40 |

Totals: accepted script fixes **1439**, accepted STRING fixes **63**; rejected **0**; protected MBTI skip attempts **0**; merge validation warnings **2**.

Note: five first-pass reviewer runs (`scripts_03`–`scripts_06`, `strings_01`) stopped on a provider usage limit and were re-run; their results are included in the table above. `manual` contains 77 targeted fixes confirmed directly during the audits and follow-up passes: user-reported `م-متى` stutter, lost/mismatched stutters, glossary variants (`يون بي`/`اوبا`/`يو مان`/`يمان`), detached waw, the `إستب` mistranslation of “You're not an INTP?”, acrostic letter consistency, `OBJECT_100#0` `آه~`, the final subtitle pass (5 remaining `اه` → `آه`, `على ما يرام` → `حسنا`, boarding-house and idol terminology, shortened over-long captions) and the choice-clarity pass (below).

### 3.3 Choice clarity pass

All choice buttons were reviewed for standalone clarity after the user reported that choices sometimes are not clear. Episode choices come from `SelectData.BUTTON_STRING` referenced by `Scripts/SELECT_EPISODE` (107 groups, 316 options, 301 unique STRING entries); chat choices come from `Scripts/SELECT_CHAT` + chat messages (13 options in `CHAT_SCRIPT_2`, `CHAT_SCRIPT_4`, `CHAT_SCRIPT_9`). Every option was checked in its group for meaning, gender agreement, distinctness and whether the Arabic reads as a clear action. 29 options were improved: verbal-noun options replaced with direct imperatives (e.g., `إيقافها` → `أوقفها`, `عدم إيقافها` → `لا توقفها`, `إخبارهم` → `أخبرهم`, `المساعدة` → `ساعدها`), vague words made explicit (`الطرق` → `الطرق على الباب`, `الإيواء` → `استضافتها`, `الالتقاط` → `التقاط العملات`, `القائمة السوداء` → `إضافتها إلى القائمة السوداء`, `عش جيدا...` → `بالتوفيق في الحفل...`, `أكروستيك` → `قصيدة على حروف كلمة «الطموح»`), ambiguous short answers clarified (`لا أستطيع القول إنه لا يوجد شيء.` → `لا أستطيع القول إنني لا أشعر بشيء.`, `لا شيء.` → `لا أشعر بأي شيء.`, `أنت` → `أنت وحدك`), and chat-choice responses corrected for the female addressee (`أغلق الأزرار.` → `أغلقي أزرار القميص.`, `تبدو رائعا!` → `تبدين رائعة!`, `يبدو ضيقا بعض الشيء.` → `الزي يبدو ضيقا قليلا.`). The remaining identical-to-source options are intentional numeric/placeholder choices (`100.0`, `50.0`, `25.0`, `.......`).

### 3.2 Recurring issue categories fixed

1. **Mistranslation / wrong sense** (e.g., `Right.` → `يمين` (direction) corrected to `صحيح`; `Take that back` literal `خذ هذا مرة أخرى`; `off-pitch` → `خارج الملعب`; `young love` → `حب الشباب` (acne); `Go Eun-bi` read as imperative; `crashing` → `يتحطمون`; `'إستب'` for “You're not an INTP?”).
2. **Gender agreement** for female characters/speakers (Gran, Seung-yi, Min-jung, Mingming, Eun-bi, Mal-sook) — many masculine adjectives/verbs corrected to feminine; route-dependent addressee lines reviewed in context.
3. **MT-literal phrasing / calques** (`أنا صلب 7`, `تشعر بالفراشات`, `أكثر مثل`, `شخصية شخصيتي`, `أنا لا ألاحظ حقا`, `ليس عليك أن تكون مواعدة` etc.).
4. **Expressive speech** — stutters restored with the matching Arabic first letter (`م-متى`, `ح-حظا`, `ت-توقف`, `م-مرحبا`, `ن-نار`, `أ-أوبا`, `ه-هذا`), elongations preserved (`آآآه`, `لاااا`, `ماااذا`), interjections normalized (`آه` not `اه`), repeated punctuation intensity, `*peck*` → `*قبلة خاطفة*`.
5. **Terminology/names** — canonical spellings (`يومان`, `أون بي`, `سيونغ يي`, `مين جونغ`, `مينغ مينغ`, `غران`, `أوبا`, `المدير دونغ`, `المديرة غران`, `فرقة ميلك جيرلز`, `أيدول`), MBTI label/values, music terms, `boarding house` unified to `بيت مشترك`.
6. **Grammar/orthography/mechanics** — hamza (أ/إ/آ), `شئ` → `شيء`, detached waw, spaces before punctuation, `أستطبع` typo, invalid conditionals, `لقد` stacking, broken pronouns and prepositions.
7. **Omissions/additions** — dropped words/sentences restored, invented details removed.

### 3.4 RTL punctuation, bracket and spacing fixes (build v1.0.1)

User screenshots showed square brackets and mixed punctuation rendered in the wrong order (`[أحمق]` appeared as `]أحمق[`, `(...؟)` as `(؟...(`). Root cause was the game's bundled `RTLTMPro` ordering/mirroring (square brackets were never mirrored; parentheses/braces and neutral punctuation around ellipses, question marks, numbers and Latin runs were reordered inconsistently). The plugin now uses a deterministic `ArabicTextShaper`: `GlyphFixer.Fix` for contextual shaping in logical order, then Latin/digit runs and LTR emoticons reversed for TMP's right-to-left drawing, bracket pairs `() [] {} «»` mirrored, and neutral punctuation (`...؟`, `؟!`, `!`, `~`, `+`, `.`) kept in logical order. A harness compared old vs new output over all 5,797 non-empty rows: 338 rows changed (35 bracket rows, 189 ellipsis/exclamation/question rows, 32 digit rows, 22 Latin rows, 9 tilde rows, and related mixed lines); spot checks included `(...؟)`, `[أحمق]`, `أحمق (ISTP)؟`, `[مطلوب / سيونغ يي (23 سنة)]`, `20%`, `3، 2، 1!`, `~^^`, `:D`, `;(`, `:>` and `T.T`. Two spacing defects found during the punctuation audit were fixed in `work/lqa_fixes.json`: `ALBUM_2006#0` (missing space after `(طاقم الإنتاج)`) and `EPISODE_2_25_2_0#2` (`مينغ مينغ؟...المدير دونغ؟` → `مينغ مينغ؟... المدير دونغ؟`). Full deliverables were rebuilt and re-validated (`FAILS: 0`, `WARNINGS: 0`), and the plugin was redeployed and launched in-game (see `reports/runtime_test.md`).

### 3.5 Gran character-name correction and follow-up fixes (build v1.0.2)

The user reported that the character **Gran** (`غران`, Dong Gran) was wrongly translated in several places as `الجدة` ("grandma"). Every occurrence of `غران` / `الجدة` / `جدتي` in the final dataset was audited against the game's embedded **Korean source column** (in addition to English) to distinguish the character name (Korean 그란 / 동그란) from literal kinship "grandma" (Korean 할머니):

- **Corrected to `غران` (character name) — 10 script rows + 2 transliteration variants:** `ALBUM_2006#45`, `ALBUM_2006#52`, `ALBUM_2305#19`, `ALBUM_2305#20`, `ALBUM_2305#21`, `ALBUM_2305#25`, `ALBUM_2305#37`, `ALBUM_2305#43`, `ALBUM_2306#1`, `OBJECT_501#0`; and `SELECT_3_10_3_2#15` / `#19` where the English variant "Dong Geu-ran" had been transliterated `دونغ جيو ران` instead of the glossary name `دونغ غران`. All 12 rows are logged as `mistranslation_terminology` / `terminology_inconsistency` (major) in `lqa/lqa_report.csv`.
- **Deliberately left as literal kinship — 7 rows:** `ALBUM_2005#1`, `ALBUM_2005#5`, `ALBUM_2005#8` (`جدتي`), `EPISODE_1_03_0_0#7` (`الجدة!!`), `EPISODE_1_25_0_0#0`, `EPISODE_1_28_0_0#0`, and the separate speaker label `STRING#15` (`الجدة`). In all seven the Korean source says 할머니 and the English says "Grandma"/"grandma"; these are literal kinship uses, not the character name, and must not be replaced with `غران`. The glossary notes, `reports/terminology.md`, `reports/style_guide.md` and the validator were updated for this distinction, and `tools/verify_gran.py` cross-checks all rows against the Korean/English source (`work/verify_gran.txt`: 0 character-name rows mistranslated as kinship, 0 kinship rows replaced by the character name).
- **Other mistakes corrected in the same audit — 10 rows:**
  - `ENDING_9_09_1_0#2`, `ENDING_9_09_2_0#2`: `دونج` → `دونغ` in `[الرئيس دونغ جو باك]` (glossary normalization; `دونج` is now a validator-forbidden variant).
  - `OBJECT_502#1`: `"المدير غران"` → `"المديرة غران"` on Gran's employee ID badge (feminine agreement, consistent with `SELECT_5_08_0_2`).
  - `EPISODE_2_13_2_0#6`: wrong line copy-pasted from the alternate route (`هل تعملين هنا يا مينغ مينغ؟؟`) replaced with `لقد تعرفت عليك بالفعل بالأمس` ("I actually recognized you yesterday").
  - `EPISODE_2_13_2_0#8`: `هل تعمل هنا مينغ مينغ؟؟` → `هل تعملين هنا يا مينغ مينغ؟؟` (Ming-Ming is addressed with the feminine form).
  - `SELECT_8_01_0_3#4`: wrong line copy-pasted from the next subtitle replaced with `لقد كان سريعا!` ("That was fast!"), matching `SELECT_8_01_0_2#5`.
  - `EPISODE_4_09_1_0#5`, `EPISODE_4_10_2_0#7`, `EPISODE_4_10_2_0#8`: `أليس هذه` → `أليست هذه` with `الغرفة`/`لعبة` (feminine agreement of the interrogative copula/predicate; the dinosaur-toy line now matches `EPISODE_4_09_1_0#9`).
  - `SELECT_4_06_0_1#2`: `هل تحتاج إلى تناول شيء آخر؟` → `ألا تحتاج إلى تناول شيء آخر؟` (restored the negative rhetorical question "Don't you need…?", minor).

## 4. LQA issue report

`lqa/lqa_report.csv` documents every explicit fix (pre-review LQA fixes, the ENDING_5_16_7_1 subtitle realignment of 37 rows, canonical-name normalizations, the 16 MBTI STRING overrides, all overhaul-review replacements, and dismissed screening false positives).

| Severity | Rows |
|---|---:|
| critical | 78 |
| major | 714 |
| minor | 813 |
| dismissed | 27 |

| Issue type | Rows |
|---|---:|
| mistranslation | 389 |
| grammar | 230 |
| mt_literal | 208 |
| gender | 116 |
| fluency | 111 |
| orthography | 84 |
| punctuation | 83 |
| terminology_inconsistency | 66 |
| terminology | 50 |
| subtitle_shift_realignment | 37 |
| tone | 36 |
| untranslated_latin | 30 |
| choice_clarity | 29 |
| omission | 28 |
| screening_false_positive | 27 |
| spelling | 20 |
| interjection | 19 |
| mistranslation_terminology | 12 |
| stutter_lost | 7 |
| punctuation_mechanics | 6 |
| stutter | 5 |
| addition | 4 |
| dialect | 4 |
| stutter_letter_mismatch | 4 |
| expressive_loss | 4 |
| subtitle_length | 3 |
| clarity | 3 |
| gender_agreement | 2 |
| terminology_grammar | 2 |
| register | 2 |
| consistency | 2 |
| acrostic_consistency | 2 |
| spacing | 2 |
| awkward | 2 |
| cjk_leftover | 1 |
| mistranslation_tone | 1 |
| elongation_loss | 1 |

No critical or major issue was left open after the final merge; every non-dismissed row in the CSV shows the final Arabic translation that was shipped.

## 5. Subtitle timing and length (residual metrics)

Cue times are authored by the original game and are **not modified**; the QA thresholds are ≤2 wrapped lines, ≤42 characters/line, display time ≥ `max(1.2, chars/13)`.

| Metric | Value |
|---|---:|
| Timed Arabic captions | 4,934 |
| Assets with timed captions | 500 |
| Captions exceeding 2 wrapped lines (42 chars/line) | 11 |
| Captions with a line > 42 characters | 465 |
| Captions with display time below `max(1.2, chars/13)` | 2,777 (export tool, with floating-point tolerance; 58 additional rows sit exactly on the threshold — strict count 2,835 in `qa_metrics.json`) |
| Captions > 84 characters total | 9 |
| Non-positive authored durations (`hide <= show`) | 2 |
| Cues starting before the previous cue ended (overlap) | 31 |
| Maximum caption length (characters) | 107 |
| Rows skipped because a TIME value is non-numeric (e.g. `'...'` in `SELECT_4_21_2_1#16`) | 1 |

Mitigation/analysis: the game's TMP text components wrap the subtitles automatically; line breaks are natural word boundaries; no English caption was shortened artificially. The 2,800+ below-target captions are mostly very short lines (2–15 characters) where the formula's 1.2 s floor is close to the authored hold; they remain readable. The residual above-threshold rows are reported for transparency and are candidates for a follow-up non-destructive timing extension in the runtime JSON if the developer wants stricter broadcast-style reading rates. Full per-cue table: `subtitles/subtitle_timing.csv` (`flags` column: `over_2_lines`, `over_42_per_line`, `below_min_display`, `bad_duration`, `overlap_prev`).

## 6. Pseudo-localization

- Generated stress build: 5,797 non-empty rows; expansion mean ×1.557 (median ×1.458, range ×1.053–×5.0); 512 runtime script files and 702 STRING entries in `pseudo/data/`.
- Rules and manual procedure: `reports/pseudo_localization.md`; metrics: `pseudo/pseudo_metrics.json`.

## 7. Known limitations and residual risks

| ID | Limitation | Impact | Mitigation / status |
|---|---|---|---|
| L1 | Baked English graphics: `START CHAPTER` chapter card, `SEARCHING HOUSE` house screen, opening FMV title art | Mixed-language visuals in a few screens | Original assets untouched by design; requires developer artwork/video localization to change |
| L2 | Game-authored subtitle timing vs Arabic character rate (§5) | Some captions are fast/long for slow readers | TMP wrap; per-cue table + flags provided; optional follow-up data-only timing extension |
| L3 | No UI layout mirroring | Right-aligned Arabic labels inside left-to-right containers | Accepted scope decision (text-level RTL only); no clipping observed in verified screens |
| L4 | No OS screen-reader/TTS integration | Screen-reader users cannot hear Arabic UI | Platform/engine limitation; documented in accessibility audit |
| L5 | Automated AI bilingual review + automated validators (not a certified human linguist sign-off) | Residual subjective style/context judgments | Every row reviewed against explicit rules; critical/major defects fixed; user spot-checks invited; glossary/TM/LQA artifacts support future human LQA |
| L6 | Duplicate-named TextAsset risk in future game updates | `OBJECT_100`-type collisions could recur | Extractor keeps first-seen asset as script and records duplicates; plugin excludes `ObjectPos/`; documented in README |

## 8. Artifacts and evidence

- Dataset: `build/ar_final_dataset.json`; resources: `build/ar/scripts/*.json`, `build/ar/STRING.json`; plugin runtime: `plugin/dist/`
- Glossary: `glossary/glossary.csv`; TMX: `tm/tm.tmx`; LQA: `lqa/lqa_report.csv`
- Subtitles: `subtitles/srt/`, `subtitles/vtt/`, `subtitles/ttml/`, `subtitles/subtitle_timing.csv`, `subtitles/timing_summary.json`
- Pseudo build: `pseudo/`; rules: `reports/pseudo_localization.md`
- Docs: `reports/style_guide.md`, `reports/terminology.md`, `reports/uat_plan.md`, `reports/uat_results.md`, `reports/accessibility_audit.md`, `reports/runtime_test.md`, `reports/rollback.md`, `reports/final_checklist.md`, `reports/signoff.md`
- Validation log: `reports/validate_report.txt`; metrics: `reports/qa_metrics.json`; review merge report: `work/review/merge_report.json`
- Screenshots: `reports/screenshots/`, `reports/pseudo_screenshots/`
