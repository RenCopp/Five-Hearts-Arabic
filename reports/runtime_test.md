# Runtime Test Log — Final Arabic Build (PC)

## 0. v1.0.2 Gran character-name correction + follow-up fixes verification (2026-12-27)

Build under test: **Five Hearts Under One Roof — Arabic v1.0.2** (Gran character-name fixes, literal-grandma rows preserved, follow-up translation/grammar fixes; includes the v1.0.1 `ArabicTextShaper` RTL fix).
- Plugin DLL SHA-256: `BC6D78E6380299C4D9B65C677A6718F5C3BD1EB83C97B90B94ACE41658A6193C`
- Dataset SHA-256: `A43E8B5587106F89CEE6997BAF1978A521EDB577B05B47F9150E9F5C49D00539`
- `plugin/dist/data/strings_ar.json` SHA-256: `3A964EFDDF09AB6F0FF6F878AF51E197184510C2DFE63993BBD27B9F6CB6FF6C` (unchanged: the literal-grandma speaker label `STRING#15` = `الجدة` was correctly preserved)
- `tools/verify_gran.py` → `work/verify_gran.txt`: `A_gran_ok=33, B_gran_but_ar_grandma=0, C_granma_en_kr=7, D_granma_but_ar_gran=0, E_gran_ar_no_src=0, F_other=2` (the 2 "other" rows are unrelated Latin-word matches: `EPISODE_2_33_0_0#18` "Dang" → `دانغ` and `STRING#31443` "Hide in a Circle"). Verified against the Korean source column: every character-name Gran row is `غران` (incl. 10 corrected script rows + `SELECT_3_10_3_2#15/#19` unified to `دونغ غران`), and all 7 literal `grandma` rows (Korean 할머니) remain `الجدة`/`جدتي`.
- `tools/validate.py --out`: `FAILS: 0`, `WARNINGS: 0`, `RESULT: PASS`; LQA report now 1,632 rows (critical 78, major 714, minor 813, dismissed false positives 27), including the 12 terminology rows and 10 follow-up fixes.
- Deployed with `robocopy plugin\dist "<game>\BepInEx\plugins\FiveHeartsArabic" /MIR` (exit 1 = success); deployed DLL hash and `data/scripts/ALBUM_2305.json` hash match `plugin\dist`.
- In-game launch (forced Arabic, 2560×1440): BepInEx log:
```
[Info   :   BepInEx] Loading [Five Hearts Under One Roof - Arabic 1.0.2]
[Info   :Five Hearts Under One Roof - Arabic] Five Hearts Under One Roof - Arabic v1.0.2 loading from D:\SteamLibrary\steamapps\common\Five Hearts Under One Roof\BepInEx\plugins\FiveHeartsArabic
[Info   :Five Hearts Under One Roof - Arabic] Bundled Arabic data loaded: strings_ar.json=38943 chars, runtime script files=512
[Info   :Five Hearts Under One Roof - Arabic] Harmony patches applied (...)
[Info   :Five Hearts Under One Roof - Arabic] Registered TextManager.kDICT_LANGUAGE_PAIR_TEXT["Arabic"] = 5119
[Info   :Five Hearts Under One Roof - Arabic] Added Arabic to LocalizationSettings.m_List (languages=18).
[Info   :Five Hearts Under One Roof - Arabic] STRING table substitution active (38943 chars).
[Info   :Five Hearts Under One Roof - Arabic] RTL shaping active (first text length=15, shaped length=15, activeMode=True).
```
- No exceptions or errors in the 35-line log. Screenshot: `reports/screenshots/v102-01-mainmenu.png` (main menu in Arabic: القصة / الترتيب / الألبوم / الإعدادات / متابعة). Game closed cleanly; original game files remain untouched.

---

## 0.1. v1.0.1 RTL punctuation/bracket fix verification (2026-12-24)

Build under test: **Five Hearts Under One Roof — Arabic v1.0.1** (new `ArabicTextShaper` replacing `RTLSupport.FixRTL` + `Reverse`, plus two spacing fixes).
- Plugin DLL SHA-256: `02BD09C9797E97716718D0E03BB09E930639781F0FD44E844B5B16F84F658E4A`
- Dataset SHA-256: `92618C61689D2DD38B281F50E49F85353959A3956EE2BEE81A08FE3D00D703E0`
- `plugin/dist/data/strings_ar.json` SHA-256: `3A964EFDDF09AB6F0FF6F878AF51E197184510C2DFE63993BBD27B9F6CB6FF6C`
- Harness (`%TEMP%\opencode\proj2`) compared old vs new rendering output for all 5,797 non-empty rows: 338 rows changed (35 bracket rows, 189 ellipsis/question/exclamation rows, 32 digit rows, 22 Latin rows, 9 tilde rows, plus mixed lines); all reviewed, no regressions in the 5,459 unchanged rows.
- `tools/validate.py --out`: `FAILS: 0`, `WARNINGS: 0`, `RESULT: PASS`; LQA report now 1,619 rows (minor 815, major 699, critical 78, dismissed 27).
- Deployed with `robocopy plugin\dist "<game>\BepInEx\plugins\FiveHeartsArabic" /MIR` (exit 1 = success); deployed DLL hash matches `plugin\dist`.
- In-game launch (forced Arabic, 2560×1440): BepInEx log:
```
[Info   :   BepInEx] Loading [Five Hearts Under One Roof - Arabic 1.0.1]
[Info   :Five Hearts Under One Roof - Arabic] Bundled Arabic data loaded: strings_ar.json=38943 chars, runtime script files=512
[Info   :Five Hearts Under One Roof - Arabic] Active language: Arabic [Arabic plugin active]
[Info   :Five Hearts Under One Roof - Arabic] RTL shaping active (first text length=15, shaped length=15, activeMode=True).
```
- No exceptions or errors in the log. Screenshots captured on the 1.0.1 build: `reports/screenshots/rtl-fix-01-mainmenu.png` (startup FMV with Arabic `تخطي`), `reports/screenshots/rtl-fix-02-mainmenu.png` (chapter 3 map with Arabic title/labels and `25% 50% 75% 100%` progress values). Game was closed cleanly; original game files remain untouched.

---

Build under test: **Five Hearts Under One Roof — Arabic v1.0.0 (post-overhaul-review + final subtitle polish)**
- Plugin DLL SHA-256: `768c4f026bb7fc32ae83e78465da4acd75c4f5488e8f10bf9e7dd87e09a50666`
- Dataset SHA-256: `8641617ba7026350b3b62fdb464ec31416ac0825f406a60a7e2991a2a21d2fc3`
- Environment: Windows PC, game at `D:\SteamLibrary\steamapps\common\Five Hearts Under One Roof`, BepInEx 5.4.23.6 (win x64), 2560×1440 fullscreen, launched with `FIVEHEARTS_FORCE_ARABIC=1`.
- Deployed by `robocopy plugin\dist "<game>\BepInEx\plugins\FiveHeartsArabic" /MIR` (exit code 1 = files copied); deployed DLL and data hashes matched `plugin\dist` (including a sample runtime script `ALBUM_2305.json`).

## 1. BepInEx log (final launch)
```
[Info   :Five Hearts Under One Roof - Arabic] Bundled Arabic data loaded: strings_ar.json=38874 chars, runtime script files=512
[Info   :Five Hearts Under One Roof - Arabic] Harmony patches applied (ResourceManager.LoadResourceJson, TextManager.ParseJsonToDictionary x2, LocalizationSettings.SetLanguage, LocalizedFontAsset.Initialization, FontInitializer.UpdateFont, TMP_Text.set_text).
[Info   :Five Hearts Under One Roof - Arabic] Registered TextManager.kDICT_LANGUAGE_PAIR_TEXT["Arabic"] = 5119
[Info   :Five Hearts Under One Roof - Arabic] Added Arabic to LocalizationSettings.m_List (languages=18).
[Info   :Five Hearts Under One Roof - Arabic] Active language: Arabic [Arabic plugin active]
[Info   :Five Hearts Under One Roof - Arabic] Font fallbacks wired: Noto Sans Arabic -> 6 fallback font(s); main fonts=5.
[Info   :Five Hearts Under One Roof - Arabic] Runtime script JSON served: Scripts/Story/OBJECT_100   (previous verification launch)
[Info   :Five Hearts Under One Roof - Arabic] RTL shaping active (first text length=15, shaped length=15, activeMode=True).
```
No exceptions/errors in the log.

## 2. Scenario results
| # | Step | Observed | Evidence | Status |
|---|---|---|---|---|
| U1 | Launch with forced Arabic, wait for startup FMV | Startup FMV plays with Arabic skip button `تخطي` rendered/shaped correctly; game window title is Arabic `خمسة قلوب تحت سقف واحد`; menu reaches main screen | `reports/screenshots/01_launch_fmv_skip_arabic.png` | PASS |
| U1b | Skip FMV → main menu | Main menu labels Arabic: `القصة`, `الترتيب`, `الألبوم`, `الإعدادات`, `متابعة` (+ `Discord` brand kept Latin) | `reports/screenshots/02_main_menu_arabic.png` | PASS |
| U2 | Click `الألبوم` (Album) → profile card | Label `نمط الشخصية`; value `الحرفي الواقعي (ISTP)` rendered with correct parentheses/bidi; reviewed job title `موظفة بدوام جزئي في مقهى إنترنت` (feminine fix from strings_01 review) | `reports/screenshots/03_album_profile_mbti.png` | PASS (also confirms user-requested MBTI Arabic meaning) |
| U4 | Album back → `الإعدادات` → open language dropdown | Settings labels Arabic (`إعدادات اللعبة`, `اللغة`, `الظهور`, `صوت يومان`, `مستوى الصوت`, `مفتاح الاختصار` …); dropdown shows `العربية` selected and autonyms `ENGLISH`, `한국어`, `中文(简体)`, `日本語`, `BAHASA INDONESIA`, `PORTUGUÊS` in their own scripts; Arabic label `العربية` is shaped correctly | `reports/screenshots/04_settings_arabic.png`, `reports/screenshots/05_settings_language_dropdown_arabic.png` | PASS |
| U5 | Back to main menu → `القصة` | Story screen Arabic: title `القصة`, `افتح الفصل!`, chapter 1 title `مطلوب مستأجر` (reviewed STRING#100 fix), chapter 2–3 lock labels `يمكن الحصول عليه في الفصل 2/3` | `reports/screenshots/06_chapter_select_arabic.png` | PASS |
| U5b | Select chapter 1 | Chapter map Arabic: `الفصل 1`, `مطلوب مستأجر`, progress bar `التقدم 25% 50% 75% 100%`, `الحالي`; baked English graphic `START CHAPTER` and Korean photo thumbnails remain as in the original assets (known limitation L1) | `reports/screenshots/07_chapter1_map_arabic.png` | PASS (with documented L1) |
| U3 | Story dialogue subtitles (`OBJECT_100` prologue) | Arabic subtitle `الساعة 11؟؟؟` displayed on the story scene; BepInEx log served `Scripts/Story/OBJECT_100` (Arabic `OBJECT_100` subtitles, previously English — user confirmed “its good now translated” after the duplicate-TextAsset fix) | `reports/screenshots/08_story_object100_subtitle_arabic.png` (captured on the post-fix build; `OBJECT_100` text unchanged by the later polish except `#0` `آه~`) | PASS |
| U6 | Stutter / expressive spot-check | Automated stutter rule check in `tools/merge_review_fixes.py`: 0 remaining; final subtitle scan: examples `W-When` → `م-متى وصلت إلى هنا؟`, `G-good` → `ح-حظا سعيدا!`, `S-stop` → `ت-توقف عن العبث....`, `O-oppa` → `أ-أوبا...؟`, `H-Hello` → `م-مرحبا!`, `Aaaaah!!!!!!` → `آآآآه!!!!!!` | `work/final_subs_review.txt`, `work/review/merge_report.json` | PASS |
| U7 | Terminology spot-check | Validator: 0 forbidden variants, canonical forms present; glossary 34 rows; MBTI wording as user requested | `reports/validate_report.txt` (`RESULT: PASS`) | PASS |
| U8 | Rollback: `tools\rollback.ps1` | First test with folder renamed inside `plugins\*.disabled` showed BepInEx still loads it (script fixed to move to `BepInEx\plugins_disabled\`). Re-test: `BepInEx\plugins` empty, game launches without plugin (English window title `Five Hearts Under One Roof`, no Arabic `تخطي` overlay, log has no FiveHeartsArabic plugin loaded); second run re-enables plugin; original file hashes match baseline | `reports/screenshots/09_rollback_plugin_disabled_fmv.png`, `reports/screenshots/10_rollback_plugin_disabled_menu.png`, `reports/rollback.md` | PASS |

## 3. Notes
- **Review build vs final polish:** screenshots 01–07 were captured on the complete post-review build (all 10 review chunks + manual fixes merged, `tools/validate.py` PASS). Afterwards, the final subtitle review pass found 15 small residuals (5 remaining `اه` interjections → `آه`, one `على ما يرام` → `حسنا`, boarding-house term consistency, `النجمات الجميلات والموهوبات`, two over-long captions shortened, etc.), which were merged as manual fixes, rebuilt, re-validated (`FAILS: 0`, `RESULT: PASS`) and redeployed. The final deployed build was launched once more: BepInEx log confirms `Bundled Arabic data loaded: strings_ar.json=38874 chars, runtime script files=512`, `Active language: Arabic`, font fallbacks wired, no exceptions; the game was then closed cleanly.
- The final deployed plugin files match `plugin/dist` (DLL, `data/strings_ar.json`, script JSONs) — ready for the participant's own in-game check.
- The temporary modal `إنهاء اللعبة؟` (Quit game confirmation) appeared once during navigation due to a test click landing on the quit path; it rendered Arabic correctly (`إنهاء اللعبة`, `هل تريد إنهاء اللعبة؟`, `إلغاء`, `تأكيد`) and is not a defect.
