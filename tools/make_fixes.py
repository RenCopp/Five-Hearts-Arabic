# -*- coding: utf-8 -*-
"""Write explicit LQA fix map + metadata to work/lqa_fixes.json and related files."""
import json, sys, os
sys.stdout.reconfigure(encoding="utf-8")
inv = json.load(open("work/inventory.json", encoding="utf-8"))
by_key = {f'{e["asset"]}#{e["pos"]}': e for e in inv if e["kind"] == "script"}

# key -> (new Arabic, issue_type, severity, comment)
fixes = {
    "SELECT_1_07_0_2#3": (
        "شوريوكين (لكمة التنين)!", "cjk_leftover", "critical",
        "Source line contains Japanese kanji 昇龍拳; replaced with Arabic transliteration + existing gloss of Dragon Punch. No CJK characters remain."),
    "ALBUM_2207#4": (
        "حسنًا، إنها أيدول، ولكن من فرقة فاشلة.", "mistranslation_terminology", "major",
        "‘idol’ was mistranslated as صنم (idol/statue); corrected to أيدول and feminine pronoun إنها; فرقة for group."),
    "ALBUM_2207#6": (
        "لكن بعد أن أصبحت حياة الأيدول صعبة،", "mistranslation_terminology", "major",
        "‘idol life’ was rendered as حياة المعبود (life of a deity/worshipped one); corrected to أيدول per glossary."),
    "EPISODE_5_16_3_0#23": (
        "من \"أيدول فاشل\".", "mistranslation_terminology", "major",
        "‘failed idol’ was mistranslated as صنم فاشل; corrected to أيدول فاشل."),
    "EPISODE_8_04_0_0#1": (
        "أعني، هناك الكثير من النجمات الجميلات والموهوبات...", "mistranslation_terminology", "major",
        "‘idols’ was rendered as الأصنام (statues); corrected to النجمات and fixed feminine plural agreement."),
    "EPISODE_2_22_1_0#4": (
        "لنخرج من هنا! اذهب! اذهب!", "omission", "major",
        "First sentence ‘Let's get out of here!’ was missing; restored."),
    "EPISODE_3_10_1_0#17": (
        "هل ترى أون بي كامرأة الآن بعد كل هذه الفترة؟", "untranslated_latin", "major",
        "Latin name ‘Eunbi’ left in Arabic; replaced with canonical أون بي and smoothed time clause."),
    "EPISODE_5_03_0_0#5": (
        "[تم توصيل جهاز يومان الآن.]", "untranslated_latin", "major",
        "Latin name ‘Yuman’ left in Arabic; replaced with canonical يومان."),
    "SELECT_4_08_0_1#29": (
        "تمامًا مثل قسيمة يومان!", "untranslated_latin", "major",
        "Latin name ‘Yuman’ left in Arabic; replaced with canonical يومان."),
    "SELECT_9_06_0_3#5": (
        "هل هذا ما يسمى بـ\"إم زي\" - إحدى سمات الجيل الجديد؟", "untranslated_latin", "major",
        "Latin abbreviation ‘MZ’ left in Arabic; transliterated as إم زي in quotes."),
    "SELECT_9_06_0_2#6": (
        "هل هذا ما يسمونه الجيل زد؟", "untranslated_latin", "major",
        "Latin letter ‘Z’ in ‘Gen Z’ left untransliterated; replaced with زد."),
    "ALBUM_2007#12": (
        "أنت نوعًا ما تذكرني بنيوجينز!", "untranslated_latin", "major",
        "Latin group name ‘NewJeans’ and awkward word order (بنوع من); transliterated and rephrased."),
    "ALBUM_2104#21": (
        "لا شيء - مجرد مشاهدة مسلسلات على نتفليكس أو ديزني+.", "untranslated_latin", "major",
        "Latin brand names Netflix/Disney+ transliterated to نتفليكس/ديزني+ per glossary."),
    "ALBUM_2206#33": (
        "أحب لعب ليج أوف ليجندز ومابل ستوري.", "untranslated_latin", "major",
        "Latin game titles transliterated to ليج أوف ليجندز and مابل ستوري."),
    "EPISODE_1_06_0_0#30": (
        "هل يمكنك تشغيل أغنية فرقة ميلك جيرلز؟", "untranslated_latin", "major",
        "Latin ‘Milk Girls’ replaced with glossary form فرقة ميلك جيرلز."),
    "EPISODE_1_18_0_0#13": (
        "(مرحلة المقابلة لموظف جديد في شركة الحليب)", "untranslated_latin", "major",
        "Latin ‘Milk Corporation’ replaced with glossary form شركة الحليب (consistent with other rows)."),
    "EPISODE_3_08_0_0#36": (
        "هل تريد الحضور إلى تدريب فرقة ميلك جيرلز اليوم؟", "untranslated_latin", "major",
        "Latin ‘Milk Girls’ replaced with glossary form فرقة ميلك جيرلز."),
    "EPISODE_3_15_3_0#15": (
        "هل يمكننا تشغيل أغاني فرقة ميلك جيرلز في الطريق؟", "untranslated_latin", "major",
        "Latin ‘Milk Girls’ replaced with glossary form فرقة ميلك جيرلز."),
    "EPISODE_1_22_0_0#0": (
        "وووهو، فتيات الحليب!", "terminology_grammar", "major",
        "Ungrammatical ‘الفتيات الحليب’ replaced with glossary form فتيات الحليب."),
    "EPISODE_4_20_2_0#9": (
        "فقط قراءة الأخبار والتنقل عبر إنستغرام.", "untranslated_latin", "major",
        "Latin ‘Instagram’ transliterated to إنستغرام per glossary."),
    "SELECT_1_21_0_1#1": (
        "لقد كنت من المعجبين بك منذ أن كنت في برنامج إم إس سيرفايفل!", "untranslated_latin", "major",
        "Latin ‘MS Survival’ transliterated to إم إس سيرفايفل; added برنامج for natural Arabic syntax."),
    "SELECT_2_06_0_1#5": (
        "ع-العمل؟", "untranslated_latin", "major",
        "Stutter was left as Latin ‘L-’; rendered with Arabic letter ع- to imitate hesitation on العمل."),
    "SELECT_2_09_0_1#6": (
        "يا ترى، ماذا تفعل؟ غيّر مكانك حتى لا أراك!", "dialect_leakage", "major",
        "Levantine dialect (‘شو عم تعمل’, ‘ما أشوفك’) in an MSA project; converted to MSA while keeping the teasing tone."),
    "SELECT_2_09_0_2#1": (
        "يا ترى، ماذا تفعل؟ غيّر مكانك حتى لا أراك!", "dialect_leakage", "major",
        "Levantine dialect (‘شو عم تعمل’, ‘ما أشوفك’) in an MSA project; converted to MSA while keeping the teasing tone."),
    "EPISODE_2_28_2_0#2": (
        "مينغ مينغ، أنت دائمًا تهتم بمشاعر الآخرين!", "mistranslation", "major",
        "‘considerate’ was rendered with adjective مراعي (grazing/pasturing); replaced with a natural MSA clause."),
    "SELECT_1_27_0_2#0": (
        "آآآآآآآآآآآآآه!!!!!!!!!!!!!!!!!", "mistranslation_tone", "major",
        "Scream was truncated to ‘أااااا ...’; restored a full Arabic scream with the source's exclamation intensity."),
    "EPISODE_2_22_1_0#6": (
        "انتظر، متى ظهر قطع آخر في جوربي؟ اللعنة..", "mistranslation", "minor",
        "‘get another run in my stockings’ (run = ladder/tear) was mistranslated as ‘ركضتُ في جواربي’; corrected to a torn-stocking expression."),
    "EPISODE_2_22_2_0#6": (
        "انتظر، متى ظهر قطع آخر في جوربي؟ اللعنة..", "mistranslation", "minor",
        "‘get another run in my stockings’ (run = ladder/tear) was mistranslated as ‘ركضتُ في جواربي’; corrected to a torn-stocking expression."),
}

# export
out = {}
for k, (ar, itype, sev, comment) in fixes.items():
    if k not in by_key:
        raise SystemExit(f"FIX KEY NOT IN INVENTORY: {k}")
    out[k] = {"ar": ar, "issue_type": itype, "severity": sev, "comment": comment}
json.dump(out, open("work/lqa_fixes.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# Dismissed screening hits (asset#pos -> reason)
dismissed = {
    "ALBUM_2006#54": "digit check: '1-on-1' is correctly rendered as idiom واحد لواحد; no numeric data lost.",
    "ALBUM_2006#64": "digit check: '2nd' rendered as ordinal الثانية; correct.",
    "ALBUM_2404#4": "Latin MBTI type acronyms (ENFJ, ISFJ, etc.) are intentionally kept in Latin per glossary.",
    "ALBUM_2404#5": "ENFP is a Latin MBTI acronym; untranslated heuristic false positive.",
    "ALBUM_2404#20": "digit check: '2D' correctly rendered as ثنائي الأبعاد; false positive.",
    "ENDING_7_09_2_0#2": "Source is the numeral '28!'; identical Arabic output is correct.",
    "EPISODE_1_16_0_0#1": "digit check: '1/2' rendered as النصف; mathematically equivalent, false positive.",
    "EPISODE_2_25_1_0#8": "Length heuristic only: translation لقد حدث سوء فهم is complete and accurate.",
    "EPISODE_2_25_2_0#7": "Length heuristic only: translation لقد حدث سوء فهم is complete and accurate.",
    "EPISODE_2_30_2_0#7": "digit check: '1st-gen' rendered as الجيل الأول; correct.",
    "EPISODE_3_19_0_0#5": "Source is an ellipsis '...'; identical Arabic output is correct.",
    "OBJECT_202#1": "Source is an ellipsis '...'; identical Arabic output is correct.",
    "OBJECT_204#5": "digit check: 'after 9' rendered with word التاسعة; correct, no data lost.",
    "SELECT_1_15_0_1#0": "digit check: '1st place' rendered as المركز الأول; correct.",
    "SELECT_1_15_0_2#0": "digit check: '2nd place' rendered as المركز الثاني; correct.",
    "SELECT_2_04_0_3#7": "Source is the numeral fragment '2...'; identical Arabic output is correct.",
    "SELECT_2_04_0_4#3": "digit check: '10 PM' rendered as الساعة العاشرة مساء; correct.",
    "SELECT_3_12_3_1#3": "Length heuristic only: translation ربما تم دفعه is complete and accurate.",
    "ALBUM_2306#9": "Length heuristic only: rhetorical question ألا تجهد نفسك؟ conveys source meaning and tone.",
}
json.dump(dismissed, open("work/lqa_dismissed.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# print verification table
for k, v in out.items():
    old = by_key[k].get("ar")
    print(f"{k}: {old!r} => {v['ar']!r}  [{v['severity']}/{v['issue_type']}]")
print("wrote", len(out), "fixes,", len(dismissed), "dismissed")
