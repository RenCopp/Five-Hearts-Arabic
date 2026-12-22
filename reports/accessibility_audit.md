# Accessibility Audit — Arabic Localization (PC)

Audit date: 2026-12-22 · Scope: Arabic runtime patch and localized content for the Windows PC build (Unity 2022 / TextMeshPro, 2560×1440 test display).

## 1. Surfaces and applicable standards
This is a native Unity desktop game. There is no DOM/web UI, so WCAG 2.1 SC 4.1.2 (Name, Role, Value), ARIA labels and web alt text have **no surface** in the product. The applicable checks are the game equivalents:

| Spec checklist item | Applicability | Result |
|---|---|---|
| Alt text | Not applicable (no images with localizable alt text; Unity has no alt-text channel) | N/A |
| ARIA labels | Not applicable (no web/HTML content) | N/A |
| Screen-reader labels on prompts | Not implementable without game-code/engine-level accessibility work; not added by the text patch | Limitation documented |
| Subtitles present and validated | Applicable | Pass with caveats (§3) |
| RTL rendering / reading order | Applicable | Pass (§2) |
| Font legibility and coverage | Applicable | Pass (§2) |
| Truncation / overflow | Applicable | Pass for verified screens; pseudo-loc stress build provided (§4) |
| Contrast | Original game UI colours unchanged; Arabic text uses the same TMP colours/outlines as the source | Pass (unchanged from original) |
| Motion / flashing | Original game content unchanged | Out of localization scope |

## 2. RTL text rendering, font and reading order
- **Font:** Noto Sans Arabic (Regular/Medium/SemiBold/Bold, SIL OFL) is registered at runtime as the TMP fallback so Arabic glyphs render in all text components; no missing-glyph boxes (tofu) were observed in verified screens.
- **Shaping / bidi:** The plugin applies contextual Arabic shaping to `TMP_Text` content and marks Arabic text right-to-left. Parentheses around Latin MBTI codes render correctly in-game: profile card shows `نمط الشخصية` and `الحرفي الواقعي (ISTP)` with the code inside parentheses in the right order.
- **Reading order:** Right-to-left within each line; mixed Latin codes/brands (`INTP`, `OnlyMilk`, `Disney+`) keep their internal left-to-right order under the shaper. ASCII digits render Western `0-9`.
- **No diacritics:** the delivered text has no tashkeel or tatweel, which improves legibility at the game's small subtitle sizes and ensures uniform glyph widths.
- **Layout mirroring:** out of scope by project decision (text-level RTL only). Menu containers, icons, back arrows and HUD positions stay in their original left/right positions; Arabic labels are right-aligned inside their own TMP components. This means mixed-direction layouts (e.g., icon on the left with right-aligned Arabic label) can look asymmetric, but no text is clipped or inverted in verified screens.

## 3. Subtitles and dialogue accessibility
- **Coverage:** Every timed script row with an English source has Arabic text (4,934 timed captions across 500 assets; full coverage confirmed by `tools/validate.py`). Previously untranslated story segments (the `OBJECT_100` duplicate-asset defect) now render Arabic subtitles in-game; the project owner confirmed after the fix: “its good now translated”.
- **Line/reading-time targets:** QA thresholds are ≤ 2 wrapped lines, ≤ 42 characters/line, display time ≥ `max(1.2, chars/13)` seconds. Because cue times are authored by the original game and are not modified, **the final build reports residuals**: 11 captions exceed 2 wrapped lines, 465 exceed 42 chars/line (9 exceed 84 characters total), and 2,779 have a display time below the character-rate target (see `reports/qa_report.md` §5 and `subtitles/timing_summary.json`). These are readability risks for slow readers and users with low vision, not missing translations.
- **Mitigation:** TMP auto-wrap displays the text; line breaks stay natural; no timing changes were made to keep original files untouched. A follow-up would be extending specific cue hold times in the injected runtime script payload (non-destructive, supported by the pipeline) — listed as a recommended post-release accessibility improvement.
- **Known non-localizable English text:** the chapter intro graphic `START CHAPTER`, the house-selection screen text `SEARCHING HOUSE` and the opening FMV title art are baked into images/video and remain English. A spearate patch to repaint those assets would be required if full Arabic visuals are wanted; signs/menus with baked English are also not covered.

## 4. Pseudo-localization stress test
A pseudo-localized build is generated (`tools/make_pseudo.py`, artifacts under `pseudo/`, rules in `reports/pseudo_localization.md`): all 5,797 non-empty rows are wrapped in `[ ... ]` and expanded ~30–40 % with tatweel (only in this disposable stress data; mean string-length ratio ×1.558 including brackets). This approximates worst-case expansion for fixed-width UI labels and subtitles. The pseudo build is ready to deploy with the manual procedure in `reports/pseudo_localization.md`; in-game pseudo screenshots were not captured in this session (the session ended with the participant checking the final Arabic build), so `reports/pseudo_screenshots/` is intentionally absent rather than populated with fabricated evidence.

## 5. Outstanding accessibility limitations and recommendations
| ID | Finding | Severity | Status / recommendation |
|---|---|---|---|
| A11Y-01 | No OS screen-reader / TTS integration (Unity game has no accessibility tree; patch is text-only) | Major (platform limitation) | Out of scope for text localization; requires engine-level work by developer |
| A11Y-02 | 2,779 captions shorter than the `chars/13` reading-rate target; 465 over 42 chars/line; 11 over 2 wrapped lines | Major (readability for slow readers) | Documented; TMP wrap mitigates visually; the longest captions were shortened in the final subtitle pass; recommend extending hold times for the remaining longest captions in a follow-up data patch |
| A11Y-03 | Baked English graphics (`START CHAPTER`, `SEARCHING HOUSE`, FMV title art) | Minor (mixed-language visuals) | Documented; requires artwork/video localization by developer |
| A11Y-04 | No mirrored UI layout | Minor | Accepted scope decision; Arabic labels are right-aligned per component |
| A11Y-05 | Colour/contrast unchanged from original English UI | Informational | Not a localization regression; any contrast issue exists in the source game |
| A11Y-06 | Icons/controller glyphs without text labels (e.g., `A`, `B`, `L1`) are identical to source | Informational | Glyph names are whitelisted as identical-to-source strings; physical controller labels are standard |

## 6. Conclusion
The Arabic build provides complete, shaped, right-aligned Arabic text with an OFL-licensed Arabic font and full subtitle coverage, verified in-game. The main accessibility residuals are inherited platform/design limits (no screen reader, non-mirrored layout, baked English art) and the game-authored subtitle timing vs Arabic character rate; none is a blocker for the text localization, and each is documented with a mitigation or follow-up recommendation.
