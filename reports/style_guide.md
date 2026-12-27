# Arabic (MSA) Localization Style Guide — Five Hearts Under One Roof

Version: 1.1 (overhaul review edition) · Locale: `ar` (Modern Standard Arabic, neutral pan-Arab) · Source locale: `en`
Target platform: Windows PC (Unity 2022 / TextMeshPro), runtime BepInEx 5 plugin. Original game files untouched.

---

## 1. Scope and non-negotiables

| Rule | Requirement |
|---|---|
| Language | Modern Standard Arabic (MSA) for all dialogue, UI, system strings, titles. No dialect leakage (no Egyptian/Gulf/Levantine/Maghrebi forms unless the English source itself uses slang; even then use neutral MSA colloquial equivalents such as `تمام`, `حسنا`, `هيا`). |
| Script encoding | UTF-8 without BOM, Unicode **NFC**. |
| Diacritics | **None at all.** No tashkeel (U+064B–U+065F, U+0670), no Quranic marks (U+06D6–U+06ED, U+0610–U+061A), and **no tatweel/kashida (U+0640)**. The letter `آ` (alef with maddah) is a normal letter and is allowed (`آه`, `آسف`). Shadda is never written (e.g. `أوبا` not `أوبّا`). |
| Digits | Western digits `0-9` only. Never Arabic-Indic digits (٠–٩ / ۰–۹). Number idioms may be rendered as ordinals or words where natural (`1st place` → `المركز الأول`, `5 PM` → `الخامسة مساء`), but never drop a number that carries information. |
| Punctuation | Arabic comma `،`, semicolon `؛`, question mark `؟`. Keep ASCII `!`, `.`, `:` (the game's UI/font renders them correctly) and keep `...` for ellipses and trailing off. No `…`, `—`, `–` characters anywhere in final text. No spaces before punctuation; one space after. Attach the conjunction waw to the following word (`وجوجو`, not `و جوجو`). |
| Quotation marks | Keep straight double quotes `"` as used by the source text (no curly quotes). |
| Placeholders / tags | Preserve `{0}`, `{1}`, `<tags>`, newline count and leading/trailing markers exactly. |
| Invisible characters | No ZWSP/ZWNJ/ZWJ, no bidi control characters, no BOM inside strings. RTL display is handled by the runtime shaper and TMP, not by embedded controls. |
| Empty source rows | Empty English rows stay empty in Arabic (untranslated developer leftovers). |
| Identical-to-source strings | Language autonyms, controller glyph/key names (`A`, `B`, `L1`, `SPACE`, …) and pure numeric strings stay identical after review. |

Rationale for the strict no-tashkeel policy: the game's UI font is replaced at runtime with Noto Sans Arabic; the shipped Arabic text was authored without diacritics, the title uses modern colloquial MSA UI style, and removing diacritics guarantees uniform rendering, searchability and TM matching. The QA validator fails any row containing a diacritic or tatweel.

---

## 2. Voice, register and character handling

- **Narration / inner monologue (Yuman):** light, self-deprecating, natural spoken MSA. Keep sentence fragments as fragments when the English is a fragment (they are separate subtitle captions timed to voice-over).
- **Yuman:** polite but casual with friends; uses `أوبا` only when quoting the women. Never `أخ` for oppa.
- **Mal-sook:** sharp, feisty, teasing; direct imperatives (`توقف عن العبث`), playful threats.
- **Min-jung / Mingming (idols):** bright, emotive; keep `~` and `!` intensity; `أوبا` is central to their voice.
- **Eun-bi:** shy, stuttering, easily flustered; preserve stutters and elongated vowels (see §5).
- **Seung-yi:** quiet, formal, slightly old-fashioned; uses complete sentences.
- **Gran:** blunt, commanding, comedic; uses `أوبا` teasingly and speaks in short punchlines.
- **Production staff / interview captions:** parentheses stay `(...)`, e.g. `(طاقم الإنتاج)` or `(فريق الإنتاج)` — both are accepted, do not mix within one line.
- **Register:** neutral MSA with light contemporary vocabulary. Avoid archaic words, avoid heavy `لقد`/`إنّ`/`كان` stacking, avoid `يتم + مصدر` passive chains, avoid literal `من أجل` where purpose is not meant. Prefer direct verbs and verbal sentences for actions.
- **No unsupported additions:** do not explain jokes, add honorifics, or complete unfinished lines. Intentional ambiguity is preserved.

---

## 3. Terminology and names

The authoritative table is `glossary/glossary.csv` (34 terms). Core entries:

| Source | Arabic | Notes |
|---|---|---|
| Yuman | يومان | Not `يونام`, `يوماان`, `يمان` |
| Mal-sook | مال سوك | Keep the space |
| Min-jung | مين جونغ | Normalize `جونج` → `جونغ` |
| Mingming | مينغ مينغ | Spaced; stage name / nickname |
| Eun-bi | أون بي | Normalize `يون بي`, `إيونبي`, `اون بي` |
| Seung-yi | سيونغ يي | Normalize `سونغ` → `سيونغ` |
| Gran | غران | Character name (Korean 그란/동그란); never a kinship term. Literal `grandma`/할머니 lines keep `الجدة` / `جدتي` |
| Oppa | أوبا | Never `أخ` |
| Manager Dong | المدير دونغ | |
| Milk Girls | فرقة ميلك جيرلز / فتيات الحليب | Never Latin, never `الفتيات الحليب` |
| Milk Corporation | شركة الحليب | |
| OnlyMilk | OnlyMilk | Whitelisted Latin brand |
| Five Hearts Under One Roof | خمسة قلوب تحت سقف واحد | Game title as a unit |
| Tomato Market | سوق الطماطم | |
| Gangnam / Han River / Namsan | جانجنام / نهر هان / نامسان | `نهر الهان` normalized |
| Spicy Americano | أمريكانو حار (full item: أمريكانو بالفلفل الحار) | |
| idol | أيدول (plural أيدولات) | Never `صنم/معبود` |
| hikikomori | هيكيكوموري | Keep gloss `شخص منعزل` |
| NewJeans / Instagram / Netflix | نيوجينز / إنستغرام / نتفليكس | Transliterate |
| Disney+ / League of Legends / MapleStory | ديزني+ / ليج أوف ليجندز / مابل ستوري | |
| MS Survival / Gen Z / MZ / Sunbae / Ramen | إم إس سيرفايفل / الجيل زد / إم زي / سونباي / رامن | |

### 3.1 MBTI wording (project decision)

The bare acronym is never shown as a standalone label. The field label `MBTI` and the chapter-2 title cards are `نمط الشخصية`. Personality values in profiles and choice buttons show the Arabic meaning of the type with the Latin code in parentheses:

| Code | Arabic (displayed) | Meaning |
|---|---|---|
| ISTP | الحرفي الواقعي (ISTP) | Realistic artisan |
| ENFP | المنفتح المتحمس (ENFP) | Enthusiastic free spirit |
| ESTJ | المدير التنفيذي (ESTJ) | Executive administrator |
| ENTJ | القائد الحازم (ENTJ) | Decisive commander |
| INTJ | المهندس المعماري (INTJ) | Architect |
| INTP | المنطقي المفكر (INTP) | Logical thinker |
| ESTP | المبادر العملي (ESTP) | Practical initiator |
| INFJ | المستشار الحكيم (INFJ) | Wise counselor |
| INFP | الوسيط المثالي (INFP) | Idealistic mediator |

In running dialogue, a bare Latin type code is acceptable (`ISTP`, `INTP`, `MBTI`) and is whitelisted by QA.

---

## 4. Formatting and mechanics

- **Double spaces, leading/trailing whitespace, detached waw (`و `):** forbidden; validator failures.
- **Punctuation spacing:** `مرحبا، كيف حالك؟` — no space before `،؛؟!.`, one space after.
- **Emotes:** `:D`, `;(`, `ㅠㅠ`, `♥`, `♡`, `T.T` are kept as-is when the source has them. `ㅠㅠ` is the only Hangul allowed in Arabic output.
- **Slash-separated lines** (`"Line A / Line B"`) keep the ` / ` separator and translate both segments.
- **Speaker labels inside a line** (`Min-jung: ... / Mal-sook: ...`) keep the structure and use the glossary spellings.
- **Onomatopoeia and interjections:** `Ah` → `آه`, `Oh` → `أوه`, `Huh?` → `هاه؟`, `Ugh` → `أوف`/`آه`, `Hmm` → `همم`, `Phew` → `أوف`, `Wow` → `واو`/`رائع` by context, laughter → `هاها`/`هاهاها` or `هههه` consistently within a scene, `Eek!` → `آه!`/`إيك!`.
- **`*peck*` stage direction:** `*قبلة خاطفة*` (not `* نقرة *`).
- **URLs / emails / hashtags:** never translate or reorder; not present in current scripts beyond brand names, but the validator's tag/placeholder check guards them.
- **Screen-graphic English text baked into images** (chapter card `START CHAPTER`, house screen `SEARCHING HOUSE`, opening FMV title art) cannot be changed by text injection and is documented as a known limitation in the accessibility/limitations sections of the QA report.

---

## 5. Expressive speech (overhaul-review rules)

These rules were added after a user-reported defect (`W-When` → `س- متى`, corrected to `م-متى`).

### 5.1 Cut words / stutters
- Preserve every stutter and false start; never delete it or replace it with the full word only.
- The stutter fragment uses the **first letter(s) of the Arabic word that follows**, joined by a hyphen without spaces: `W-When` → `م-متى`, `G-good` → `ح-حظا`, `S-stop` → `ت-توقف`, `H-Hello` → `م-مرحبا`, `L-let's go` → `ل-لنذهب`, `B-baby` → `ب-بيبي`, `M-manager` → `م-مدير`, `O-oppa` → `أ-أوبا`.
- If a word starts with `ال`, the stutter matches the first pronounced consonant or the alef; prefer a natural Arabic word starting with the English stutter's Arabic counterpart letter (e.g. `L-labor?` → `ع-عمل؟` or `ا-العمل؟`, not `ع-العمل` mixed forms without review).
- Preserve combinations of stutter + elongation: `O-o-ooooh` → `أو-أو-أووووه` (segmented cut + long vowel).
- Do **not** insert a space after the hyphen (`م-متى`, not `م- متى`).

### 5.2 Elongated sounds
- Preserve prolonged vowels with repeated Arabic vowel letters; relative duration should follow the source: `Aaaaah!!!!!!` → `آآآآه!!!!!!`, `Noooooooo!` → `لاااااااا!`, `Whaaat...!` → `مااااذا...!`, `Oppaaa~` → `أوباااا~`.
- Never collapse an elongated exclamation to a plain word, and never use tatweel `ـ` to stretch.
- Choose the vowel letter that matches the sound: `آ`/`ا` for long a, `و` for long u/oo, `ي` for long ee.

### 5.3 Repeated punctuation, words and fragments
- Keep punctuation intensity: `!!!!!!` stays six exclamation marks, `؟!؟!` / `؟!` mixes are acceptable, `...` pauses stay.
- Keep repeated words for emphasis (`No, no, no!` → `لا، لا، لا!`).
- Keep unfinished sentences unfinished; do not complete a line that the speaker abandons.
- Keep filler/hesitation devices (`Uh`, `Um`, `Hmm`) as sounds, not descriptions.

---

## 6. Subtitles and timing

- **Line limits (QA target):** at most 2 wrapped lines, at most 42 characters per line (84 characters total) at 16:9.
- **Display time formula:** `min_display = max(1.2, characters / 13)` seconds.
- **Game-authored timing:** start/end times come from the original script `TIME` blocks and are not modified. The timing table flags rows whose Arabic length exceeds the authored window or line thresholds. These are reported in `reports/qa_report.md` with the specific counts and mitigations (TMP auto-wrap, the runtime shaper/auto-size where available, and the option of a follow-up patch to extend hold times if the developer requests it).
- **Segmentation:** each script `INDEX` is a separate timed caption, as in English. Do not merge or split cues.
- **Exports:** `subtitles/srt/`, `subtitles/vtt/`, `subtitles/ttml/` contain one file per asset; `subtitles/subtitle_timing.csv` holds the full timing table.

---

## 7. RTL, font and runtime

- **RTL depth:** text-level RTL only — Arabic shaping (contextual presentation forms via the runtime shaper), the Noto Sans Arabic font bundled with the plugin, and right alignment (`isRightToLeft` / alignment) set per TMP component. No UI layout mirroring.
- **Font:** Noto Sans Arabic (Regular, Medium, SemiBold, Bold) with OFL license in `assets/fonts/` and bundled in the plugin distribution. TMP fallback is registered at runtime so all game TMP components can render Arabic.
- **Runtime injection:** the BepInEx + Harmony plugin intercepts resource loading and serves Arabic from `plugin/data/`. `SCRIPT.ENGLISH` carries the Arabic text at runtime because the game's `GetScript()` falls back to `ENGLISH` for unknown languages; the `ARABIC` key is removed from runtime payloads. Original `.assets`, DLLs, bundles and videos are never modified.
- **Duplicate-named assets:** `resources.assets` contains two TextAssets named `OBJECT_100` (path 547 = story script, path 622 = hotspot coordinate table). The pipeline keeps the first occurrence as the script and the duplicate in `source/raw_duplicates/`; the plugin only intercepts `Scripts/Story/…` requests and never `ObjectPos/…`, so the real script is localized while hotspot lookup stays intact.
- **Bidi with Latin codes:** parentheses around Latin codes (e.g. `(ISTP)`) are verified in-game under the shaper; avoid embedding Latin at the start/end of a sentence without Arabic context.

---

## 8. Review workflow and sign-off

1. Machine screening (`tools/screen_existing.py`, `tools/auto_scan_review.py`, `tools/expressive_audit.py`).
2. Full bilingual overhaul review in ten chunks (eight script chunks, two STRING chunks, every non-empty row) against `work/review/REVIEW_GUIDE.md` and `REVIEW_ADDENDUM.md`, plus targeted manual fixes (`work/review/manual.json`).
3. Merge with validation (`tools/merge_review_fixes.py`): rejects placeholders/tag/newline regressions, diacritics, non-NFC, Arabic-Indic digits, bidi controls and protected MBTI overrides.
4. Rebuild (`tools/build_final.py`), validate (`tools/validate.py`), deploy plugin, verify in-game.
5. Sign-off in `reports/signoff.md`.
