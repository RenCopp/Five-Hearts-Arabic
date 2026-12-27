# Terminology Management and Glossary Governance

Companion to `glossary/glossary.csv` (machine-readable authoritative list) and `reports/style_guide.md` §3 (usage rules).

## 1. Glossary format
`glossary/glossary.csv` is UTF-8, semicolon-separated, quoted where needed, with header:
`source_term;preferred_arabic;transliteration;context;do_not_translate;notes`

- `source_term`: English source term as it appears in scripts/UI.
- `preferred_arabic`: approved Arabic rendering (canonical form).
- `transliteration`: Latin transliteration used for internal reference only (never displayed to players).
- `context`: where the term appears (character, UI, item, brand).
- `do_not_translate`: `true` only for brands intentionally kept in Latin (`OnlyMilk`); everything else is translated or transliterated into Arabic script.
- `notes`: normalization rules, forbidden variants, and special cases.

## 2. Governance rules
1. **Single source of truth:** if a term is in `glossary.csv`, every row in `build/ar_final_dataset.json`, `build/ar/scripts`, `plugin/data/scripts`, `tm/tm.tmx` and `subtitles/*` must use the `preferred_arabic` form. No local overrides per file.
2. **Change process:** new term or change request → add/modify a row in `glossary.csv` (with context + rationale) → run `py tools\build_final.py && py tools\validate.py` → review diff in QA report → bump version note here. Never change a term only inside rows without updating the glossary.
3. **Variants:** historical MT/original variants are normalized deterministically in `tools/build_final.py` (`NAME_RULES`) and enter `lqa/lqa_report.csv` as `terminology_inconsistency` (major). `tools/validate.py` hard-fails if any forbidden variant (`يونام`, `يوماان`, `مالسوك`, `مينجونغ`, `جونج`, `مينغمينغ`, `مينجمينج`, `إيونبي`, `يونبي`, `اون بي`, `يون بي`, `سونغ`, `نهر الهان`, `اوبا`, `صنم`, `أصنام`, `معبود`, `دونج`) appears.
4. **Do-not-translate list:** only `OnlyMilk` and technical/controller tokens (`A/B/...`, `L1`, `SPACE`, `MBTI` in dialogue, MBTI type codes) are allowed in Latin. The validator whitelist is in `tools/validate.py` (`ALLOW_LATIN`); any new Latin token fails validation until explicitly reviewed and added to the glossary/whitelist.
5. **Names:** Korean names are transliterated by established project decision (e.g., `أون بي` not `يون بي`; `سيونغ يي` not `سونغ`; `يومان` not `يو مان`). Names are never translated semantically.
6. **MBTI:** `نمط الشخصية` for the label/card; profile and choice-button values use Arabic meaning + Latin code in parentheses (`الحرفي الواقعي (ISTP)` etc.); bare codes are allowed only in running dialogue. The 16 MBTI overrides are protected from accidental overwrite in the review merge script.
7. **TM alignment:** `tm/tm.tmx` is generated from the same final dataset as the runtime files; any glossary change must be followed by a TMX regeneration (handled automatically by `tools/build_final.py`).

## 3. Core approved terms (quick reference)
| Source | Approved Arabic |
|---|---|
| Yuman | يومان |
| Mal-sook | مال سوك |
| Min-jung | مين جونغ |
| Mingming | مينغ مينغ |
| Eun-bi | أون بي |
| Seung-yi | سيونغ يي |
| Gran | غران (character name; never translated as a kinship term — literal `grandma`/할머니 lines keep الجدة/جدتي) |
| Oppa | أوبا |
| Manager Dong | المدير دونغ (Gran's professional title; used alongside غران) |
| Milk Girls | فرقة ميلك جيرلز / فتيات الحليب |
| Milk Corporation | شركة الحليب |
| OnlyMilk | OnlyMilk (Latin) |
| Five Hearts Under One Roof | خمسة قلوب تحت سقف واحد |
| Tomato Market | سوق الطماطم |
| Gangnam / Han River / Namsan | جانجنام / نهر هان / نامسان |
| Spicy Americano | أمريكانو حار |
| idol | أيدول (plural أيدولات) |
| hikikomori | هيكيكوموري |
| NewJeans / Instagram / Netflix | نيوجينز / إنستغرام / نتفليكس |
| Disney+ | ديزني+ |
| League of Legends / MapleStory | ليج أوف ليجندز / مابل ستوري |
| MS Survival / Gen Z / MZ | إم إس سيرفايفل / الجيل زد / إم زي |
| Sunbae / Ramen | سونباي / رامن |
| MBTI (label) | نمط الشخصية |
| MBTI values | الحرفي الواقعي (ISTP), المنفتح المتحمس (ENFP), المدير التنفيذي (ESTJ), القائد الحازم (ENTJ), المهندس المعماري (INTJ), المنطقي المفكر (INTP), المبادر العملي (ESTP), المستشار الحكيم (INFJ), الوسيط المثالي (INFP) |

The full 34-row table with notes is `glossary/glossary.csv`.

## 4. Overhaul-review terminology findings
The full bilingual review (10 chunks) applied the glossary and added ad-hoc consistency decisions where the glossary had no term; these are documented in `work/review/fixes_*.json` comments and the LQA report:
- `boarding house` → `بيت مشترك` (unified across all occurrences in the review).
- Gojo → `غوجو`, Jang → `جانغ` (transliteration consistency with existing `غو`).
- `Manager Gran` → `المديرة غران`.
- `Gran` (Korean 그란/동그란) is the character name `غران` and is never translated as the kinship term `الجدة` / `جدتي`. In v1.0.2 this was corrected in the 10 rows where the source refers to the character Gran (9 album/script rows + OBJECT_501; logged in `lqa/lqa_report.csv`). By contrast, literal kinship `grandma` (Korean 할머니, e.g. ALBUM_2005#1/#5/#8, EPISODE_1_03_0_0#7, EPISODE_1_25_0_0#0, EPISODE_1_28_0_0#0, and the separate speaker label STRING 15) is correctly rendered `الجدة` / `جدتي` and was deliberately left unchanged. `Manager Dong` → `المدير دونغ` when used as her professional title (never `الجدة` for the character); `دونج` is normalized to `دونغ`.
- `Production Staff` → `طاقم الإنتاج`; `crew`/`staff` follow context.
- Music terms: `off-pitch` → `نشاز` / `خارج النغمة` (not `خارج الملعب`), `solo album` → `ألبوم منفرد`, `title track` → `الأغنية الرئيسية`.
- `*peck*` stage direction → `*قبلة خاطفة*`.

Any term that recurs in future updates should be promoted into `glossary.csv` following §2.
