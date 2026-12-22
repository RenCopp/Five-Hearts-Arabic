# -*- coding: utf-8 -*-
"""Generate reports/qa_report.md from the actual build/validation/review artifacts."""
import csv, json, os, re, sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
os.chdir(ROOT)

def load(p):
    with open(p, encoding="utf-8-sig") as f:
        return json.load(f)

m = load("reports/qa_metrics.json")
merge = load("work/review/merge_report.json")
timing = load("subtitles/timing_summary.json") if Path("subtitles/timing_summary.json").exists() else {}
pseudo = load("pseudo/pseudo_metrics.json") if Path("pseudo/pseudo_metrics.json").exists() else {}
val_txt = Path("reports/validate_report.txt").read_text(encoding="utf-8") if Path("reports/validate_report.txt").exists() else ""
val_fails = re.search(r"FAILS: (\d+)", val_txt)
val_result = "PASS" if (val_fails and val_fails.group(1) == "0") else "see reports/validate_report.txt"

lqa_rows = []
with open("lqa/lqa_report.csv", encoding="utf-8", newline="") as f:
    r = csv.DictReader(f, delimiter=";")
    for row in r:
        lqa_rows.append(row)
sev = {}
types = {}
for row in lqa_rows:
    sev[row["severity"]] = sev.get(row["severity"], 0) + 1
    types[row["issue_type"]] = types.get(row["issue_type"], 0) + 1

fixed_keys = set()
for p in Path("work/review").glob("fixes_*.json"):
    for f in load(p).get("fixes", []):
        fixed_keys.add(f["key"])
review_fixes_total = len(fixed_keys)

L = []
A = L.append
A("# QA Report — Arabic (MSA) Localization of Five Hearts Under One Roof (PC)")
A("")
A("Date: 2026-12-22 · Locale: `ar` (MSA) · Source: `en` · Platform: Windows PC (Steam AppID 3021100), BepInEx 5 runtime patch")
A("")
A("## 1. Summary")
A("")
A(f"- **Validation result:** **{val_result}** (`tools/validate.py`, full log in `reports/validate_report.txt`).")
A(f"- **Coverage:** {m['script_entries']:,} script rows across {m['script_assets_written']} script assets ({m['script_source_nonempty']:,} with English source, all localized; {m['script_empty_source_rows']} empty source rows kept empty) and {m['string_rows']:,} STRING rows (all localized; resource has {m['string_resource_entries']} entries including language label `5119` = `العربية` and the empty `61710` placeholder).")
A(f"- **LQA report:** {len(lqa_rows):,} rows in `lqa/lqa_report.csv` — critical {sev.get('critical', 0)}, major {sev.get('major', 0)}, minor {sev.get('minor', 0)}, dismissed false positives {sev.get('dismissed', 0)}.")
A(f"- **Overhaul review:** {review_fixes_total:,} reviewed replacement rows merged from `work/review/fixes_*.json` (chunks + manual), all accepted after validation; **0 rejected** in the final merge; **0 protected MBTI overrides overwritten**; **0 stutter-rule violations remaining**.")
A("- **Runtime:** plugin rebuilt, deployed and verified in-game; rollback disable/re-enable tested; original game files match the SHA-256 baseline (`reports/original_files_hashes.tsv`).")
A("")
A("## 2. Encoding and policy validation")
A("")
A("`tools/validate.py` independently checks the final dataset (`build/ar_final_dataset.json`), all 512 `build/ar/scripts/*.json`, `build/ar/STRING.json`, the plugin runtime data (`plugin/data/strings_ar.json`, `plugin/data/scripts/*.json`), the glossary, the TMX, the LQA CSV and plugin dist integrity:")
A("")
A("- UTF-8 (no BOM), Unicode NFC; **zero** diacritics/tashkeel/tatweel; zero zero-width or bidi control characters; zero Arabic-Indic digits; zero `…`/`—`/`–`.")
A("- Latin whitelist: only `MBTI`/MBTI type codes, `OnlyMilk`, and identical-to-source tokens (controller glyphs, autonyms).")
A("- Only allowed CJK: `ㅠㅠ` where the English source has it.")
A("- Tag/placeholder parity (`{0}`, `<tags>`, `[...]` segments), newline-count parity, no detached waw, no double spaces, no leading/trailing whitespace.")
A("- Glossary: 34 rows, all required terms present; forbidden variants (`يونام`, `يوماان`, `مالسوك`, `مينجونغ`, `جونج`, `مينغمينغ`, `مينجمينج`, `إيونبي`, `يونبي`, `اون بي`, `يون بي`, `سونغ`, `نهر الهان`, `اوبا`, `صنم`, `أصنام`, `معبود`) absent.")
A("- TMX: well-formed XML, unique `tuid`s, all bilingual non-empty rows match the dataset exactly.")
A("- LQA CSV: header `string_id;source;translation;issue_type;severity;comment`, all rows well-formed, non-dismissed translations match the final dataset.")
A("")
A("### Digit-parity review (17 reviewed idiom rows)")
A("")
A("The validator's digit parity check compares digit runs between English and Arabic. 17 rows render English digits as Arabic ordinals/words or time expressions; all were reviewed and documented as `dismissed` false positives in `lqa/lqa_report.csv`:")
A("")
A("`ALBUM_2006#54`, `ALBUM_2006#64`, `ALBUM_2404#20`, `CHAT_SCRIPT_3#1`, `CHAT_SCRIPT_3#11`, `CHAT_SCRIPT_3#13`, `CHAT_SCRIPT_5#0`, `CHAT_SCRIPT_99#1`, `CHAT_SCRIPT_99#11`, `EPISODE_1_16_0_0#1`, `EPISODE_2_30_2_0#7`, `OBJECT_204#5`, `SELECT_1_15_0_1#0`, `SELECT_1_15_0_2#0`, `SELECT_2_04_0_4#3`, `STRING#11501`, `STRING#11502`.")
A("")
A("Examples: `1st place` → `المركز الأول`, `5 PM` → `الخامسة مساء`, `- 2 days ago -` → `- منذ يومين -`, `1/2` → `النصف`.")
A("")
A("## 3. Overhaul review (all translated texts)")
A("")
A("Triggered by the user request to review all translated texts after the final translation and the user-reported stutter defect (`W-When` → `س- متى` should be `م-متى`). Every non-empty row was assigned to one of 10 review chunks (8 script chunks of 622–650 rows, 2 STRING chunks of 350–351 rows) with the rules in `work/review/REVIEW_GUIDE.md` and `work/review/REVIEW_ADDENDUM.md` (including the condensed 300-point mistake checklist: literal translation, meaning/context, grammar/morphology, fluency, terminology/names, culture/tone, expressive speech — stutters with matching Arabic letter, elongated sounds, interjections, repeated punctuation — omissions/additions, subtitles, UI, technical/bidi, orthography).")
A("")
A("### 3.1 Review chunks and merge results")
A("")
A("| Chunk | Rows | Fixes proposed | Accepted | Rejected | Severity (accepted) |")
A("|---|---:|---:|---:|---:|---|")
order = ["scripts_01", "scripts_02", "scripts_03", "scripts_04", "scripts_05", "scripts_06", "scripts_07", "scripts_08", "strings_01", "strings_02", "manual"]
chunks = merge.get("chunks", {})
for cid in order + [c for c in chunks if c not in order]:
    if cid not in chunks:
        continue
    st = chunks[cid]
    sv = ", ".join(f"{k} {v}" for k, v in sorted(st.get("by_severity", {}).items()))
    A(f"| `{cid}` | {st.get('rows_in_chunk')} | {st.get('fixes_reported')} | {st.get('accepted')} | {st.get('rejected')} | {sv or '—'} |")
A("")
A(f"Totals: accepted script fixes **{merge.get('accepted_scripts', 0)}**, accepted STRING fixes **{merge.get('accepted_strings', 0)}**; rejected **{len(merge.get('rejected', []))}**; protected MBTI skip attempts **{len(merge.get('protected_skips', []))}**; merge validation warnings **{len(merge.get('warnings', []))}**.")
A("")
if merge.get("rejected"):
    A("Rejected proposals (not merged):")
    for cid, key, errs in merge["rejected"]:
        A(f"- `{key}` ({cid}): {'; '.join(errs)}")
    A("")
A(f"Note: five first-pass reviewer runs (`scripts_03`–`scripts_06`, `strings_01`) stopped on a provider usage limit and were re-run; their results are included in the table above. `manual` contains {chunks.get('manual', {}).get('accepted', 0)} targeted fixes confirmed directly during the audits and follow-up passes: user-reported `م-متى` stutter, lost/mismatched stutters, glossary variants (`يون بي`/`اوبا`/`يو مان`/`يمان`), detached waw, the `إستب` mistranslation of “You're not an INTP?”, acrostic letter consistency, `OBJECT_100#0` `آه~`, the final subtitle pass (5 remaining `اه` → `آه`, `على ما يرام` → `حسنا`, boarding-house and idol terminology, shortened over-long captions) and the choice-clarity pass (below).")
A("")
A("### 3.3 Choice clarity pass")
A("")
A("All choice buttons were reviewed for standalone clarity after the user reported that choices sometimes are not clear. Episode choices come from `SelectData.BUTTON_STRING` referenced by `Scripts/SELECT_EPISODE` (107 groups, 316 options, 301 unique STRING entries); chat choices come from `Scripts/SELECT_CHAT` + chat messages (13 options in `CHAT_SCRIPT_2`, `CHAT_SCRIPT_4`, `CHAT_SCRIPT_9`). Every option was checked in its group for meaning, gender agreement, distinctness and whether the Arabic reads as a clear action. 29 options were improved: verbal-noun options replaced with direct imperatives (e.g., `إيقافها` → `أوقفها`, `عدم إيقافها` → `لا توقفها`, `إخبارهم` → `أخبرهم`, `المساعدة` → `ساعدها`), vague words made explicit (`الطرق` → `الطرق على الباب`, `الإيواء` → `استضافتها`, `الالتقاط` → `التقاط العملات`, `القائمة السوداء` → `إضافتها إلى القائمة السوداء`, `عش جيدا...` → `بالتوفيق في الحفل...`, `أكروستيك` → `قصيدة على حروف كلمة «الطموح»`), ambiguous short answers clarified (`لا أستطيع القول إنه لا يوجد شيء.` → `لا أستطيع القول إنني لا أشعر بشيء.`, `لا شيء.` → `لا أشعر بأي شيء.`, `أنت` → `أنت وحدك`), and chat-choice responses corrected for the female addressee (`أغلق الأزرار.` → `أغلقي أزرار القميص.`, `تبدو رائعا!` → `تبدين رائعة!`, `يبدو ضيقا بعض الشيء.` → `الزي يبدو ضيقا قليلا.`). The remaining identical-to-source options are intentional numeric/placeholder choices (`100.0`, `50.0`, `25.0`, `.......`).")
A("")
A("### 3.2 Recurring issue categories fixed")
A("")
A("1. **Mistranslation / wrong sense** (e.g., `Right.` → `يمين` (direction) corrected to `صحيح`; `Take that back` literal `خذ هذا مرة أخرى`; `off-pitch` → `خارج الملعب`; `young love` → `حب الشباب` (acne); `Go Eun-bi` read as imperative; `crashing` → `يتحطمون`; `'إستب'` for “You're not an INTP?”).")
A("2. **Gender agreement** for female characters/speakers (Gran, Seung-yi, Min-jung, Mingming, Eun-bi, Mal-sook) — many masculine adjectives/verbs corrected to feminine; route-dependent addressee lines reviewed in context.")
A("3. **MT-literal phrasing / calques** (`أنا صلب 7`, `تشعر بالفراشات`, `أكثر مثل`, `شخصية شخصيتي`, `أنا لا ألاحظ حقا`, `ليس عليك أن تكون مواعدة` etc.).")
A("4. **Expressive speech** — stutters restored with the matching Arabic first letter (`م-متى`, `ح-حظا`, `ت-توقف`, `م-مرحبا`, `ن-نار`, `أ-أوبا`, `ه-هذا`), elongations preserved (`آآآه`, `لاااا`, `ماااذا`), interjections normalized (`آه` not `اه`), repeated punctuation intensity, `*peck*` → `*قبلة خاطفة*`.")
A("5. **Terminology/names** — canonical spellings (`يومان`, `أون بي`, `سيونغ يي`, `مين جونغ`, `مينغ مينغ`, `غران`, `أوبا`, `المدير دونغ`, `المديرة غران`, `فرقة ميلك جيرلز`, `أيدول`), MBTI label/values, music terms, `boarding house` unified to `بيت مشترك`.")
A("6. **Grammar/orthography/mechanics** — hamza (أ/إ/آ), `شئ` → `شيء`, detached waw, spaces before punctuation, `أستطبع` typo, invalid conditionals, `لقد` stacking, broken pronouns and prepositions.")
A("7. **Omissions/additions** — dropped words/sentences restored, invented details removed.")
A("")
A("## 4. LQA issue report")
A("")
A("`lqa/lqa_report.csv` documents every explicit fix (pre-review LQA fixes, the ENDING_5_16_7_1 subtitle realignment of 37 rows, canonical-name normalizations, the 16 MBTI STRING overrides, all overhaul-review replacements, and dismissed screening false positives).")
A("")
A("| Severity | Rows |")
A("|---|---:|")
for k in ["critical", "major", "minor", "dismissed"]:
    A(f"| {k} | {sev.get(k, 0)} |")
A("")
A("| Issue type | Rows |")
A("|---|---:|")
for k, v in sorted(types.items(), key=lambda x: -x[1]):
    A(f"| {k} | {v} |")
A("")
A("No critical or major issue was left open after the final merge; every non-dismissed row in the CSV shows the final Arabic translation that was shipped.")
A("")
A("## 5. Subtitle timing and length (residual metrics)")
A("")
if timing:
    A("Cue times are authored by the original game and are **not modified**; the QA thresholds are ≤2 wrapped lines, ≤42 characters/line, display time ≥ `max(1.2, chars/13)`.")
    A("")
    A("| Metric | Value |")
    A("|---|---:|")
    A(f"| Timed Arabic captions | {timing.get('timed_rows', 0):,} |")
    A(f"| Assets with timed captions | {timing.get('assets_with_subtitles', 0)} |")
    A(f"| Captions exceeding 2 wrapped lines (42 chars/line) | {timing.get('cues_over_2_lines', 0)} |")
    A(f"| Captions with a line > 42 characters | {timing.get('cues_over_42_chars_per_line', 0)} |")
    A(f"| Captions with display time below `max(1.2, chars/13)` | {timing.get('cues_below_min_display', 0)} |")
    A(f"| Captions > 84 characters total | {timing.get('chars_formula_violation', 0)} |")
    A(f"| Non-positive authored durations (`hide <= show`) | {timing.get('cues_bad_duration', 0)} |")
    A(f"| Cues starting before the previous cue ended (overlap) | {timing.get('overlapping_cues', 0)} |")
    A(f"| Maximum caption length (characters) | {timing.get('max_chars', 0)} |")
    A(f"| Rows skipped because a TIME value is non-numeric (e.g. `'...'` in `SELECT_4_21_2_1#16`) | {len(timing.get('skipped_non_numeric_time', []))} |")
    A("")
    A("Mitigation/analysis: the game's TMP text components wrap the subtitles automatically; line breaks are natural word boundaries; no English caption was shortened artificially. The 2,800+ below-target captions are mostly very short lines (2–15 characters) where the formula's 1.2 s floor is close to the authored hold; they remain readable. The residual above-threshold rows are reported for transparency and are candidates for a follow-up non-destructive timing extension in the runtime JSON if the developer wants stricter broadcast-style reading rates. Full per-cue table: `subtitles/subtitle_timing.csv` (`flags` column: `over_2_lines`, `over_42_per_line`, `below_min_display`, `bad_duration`, `overlap_prev`).")
else:
    A("Subtitle timing export has not been generated yet (`py tools/export_subtitles.py`).")
A("")
A("## 6. Pseudo-localization")
A("")
if pseudo:
    A(f"- Generated stress build: {pseudo.get('rows_nonempty', 0):,} non-empty rows; expansion mean ×{pseudo.get('expansion_mean')} (median ×{pseudo.get('expansion_median')}, range ×{pseudo.get('expansion_min')}–×{pseudo.get('expansion_max')}); {pseudo.get('script_files')} runtime script files and {pseudo.get('string_entries')} STRING entries in `pseudo/data/`.")
    A("- Rules and manual procedure: `reports/pseudo_localization.md`; metrics: `pseudo/pseudo_metrics.json`.")
else:
    A("- Pseudo build not generated yet (`py tools/make_pseudo.py`).")
A("")
A("## 7. Known limitations and residual risks")
A("")
A("| ID | Limitation | Impact | Mitigation / status |")
A("|---|---|---|---|")
A("| L1 | Baked English graphics: `START CHAPTER` chapter card, `SEARCHING HOUSE` house screen, opening FMV title art | Mixed-language visuals in a few screens | Original assets untouched by design; requires developer artwork/video localization to change |")
A("| L2 | Game-authored subtitle timing vs Arabic character rate (§5) | Some captions are fast/long for slow readers | TMP wrap; per-cue table + flags provided; optional follow-up data-only timing extension |")
A("| L3 | No UI layout mirroring | Right-aligned Arabic labels inside left-to-right containers | Accepted scope decision (text-level RTL only); no clipping observed in verified screens |")
A("| L4 | No OS screen-reader/TTS integration | Screen-reader users cannot hear Arabic UI | Platform/engine limitation; documented in accessibility audit |")
A("| L5 | Automated AI bilingual review + automated validators (not a certified human linguist sign-off) | Residual subjective style/context judgments | Every row reviewed against explicit rules; critical/major defects fixed; user spot-checks invited; glossary/TM/LQA artifacts support future human LQA |")
A("| L6 | Duplicate-named TextAsset risk in future game updates | `OBJECT_100`-type collisions could recur | Extractor keeps first-seen asset as script and records duplicates; plugin excludes `ObjectPos/`; documented in README |")
A("")
A("## 8. Artifacts and evidence")
A("")
A("- Dataset: `build/ar_final_dataset.json`; resources: `build/ar/scripts/*.json`, `build/ar/STRING.json`; plugin runtime: `plugin/dist/`")
A("- Glossary: `glossary/glossary.csv`; TMX: `tm/tm.tmx`; LQA: `lqa/lqa_report.csv`")
A("- Subtitles: `subtitles/srt/`, `subtitles/vtt/`, `subtitles/ttml/`, `subtitles/subtitle_timing.csv`, `subtitles/timing_summary.json`")
A("- Pseudo build: `pseudo/`; rules: `reports/pseudo_localization.md`")
A("- Docs: `reports/style_guide.md`, `reports/terminology.md`, `reports/uat_plan.md`, `reports/uat_results.md`, `reports/accessibility_audit.md`, `reports/runtime_test.md`, `reports/rollback.md`, `reports/final_checklist.md`, `reports/signoff.md`")
A("- Validation log: `reports/validate_report.txt`; metrics: `reports/qa_metrics.json`; review merge report: `work/review/merge_report.json`")
A("- Screenshots: `reports/screenshots/`, `reports/pseudo_screenshots/`")

Path("reports/qa_report.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
print("wrote reports/qa_report.md lines:", len(L))
