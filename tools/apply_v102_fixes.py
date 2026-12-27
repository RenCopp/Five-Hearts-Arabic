# -*- coding: utf-8 -*-
"""Apply v1.0.2 corrections to work inputs.

Gran policy (verified against the Korean source column):
- Character name Gran (KR 그란 / 동그란, EN Gran) must be rendered غران.
- Literal kinship "grandma" (KR 할머니, EN Grandma) is NOT the character name and
  stays الجدة / جدتي (ALBUM_2005#1/#5/#8, EPISODE_1_03_0_0#7,
  EPISODE_1_25_0_0#0, EPISODE_1_28_0_0#0, STRING#15).
"""
import json, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(r"C:\Users\Risot\FiveHearts-Arabic")

def load(p):
    return json.loads((ROOT / p).read_text(encoding="utf-8-sig"))

def save(p, obj, indent=1):
    (ROOT / p).write_text(json.dumps(obj, ensure_ascii=False, indent=indent) + "\n", encoding="utf-8", newline="\n")

fixes = load("work/lqa_fixes.json")
string_fixes = load("work/lqa_string_fixes.json")

gran_comment = ("Character name Gran (Korean 그란/동그란, English Gran) was mistranslated as the kinship term الجدة. "
                "Replaced with the canonical glossary name غران (no definite article, not a kinship term). "
                "Literal 'grandma' (Korean 할머니) lines are intentionally left as الجدة/جدتي and were not changed.")

# Only rows where the Korean/English source refers to the character Gran.
gran_rows = {
    "ALBUM_2006#45": "(غران تلتقط الصور بزي الخادمة)",
    "ALBUM_2006#52": "(مين جونغ مندهشة من أرجل غران القوية)",
    "ALBUM_2305#19": "س. لماذا اختارت غران هذا البيت المشترك؟",
    "ALBUM_2305#20": "لماذا قد يختار شخص مثل غران هذا البيت المشترك؟",
    "ALBUM_2305#21": "حسنا، غران تعمل بجد",
    "ALBUM_2305#25": "أعتقد أن رغبة غران في الاعتماد على نفسها بشكل كامل،",
    "ALBUM_2305#37": "غران إلى الحياة في هذه اللعبة،",
    "ALBUM_2305#43": "لذا من فضلك أعط غران الكثير من الحب",
    "ALBUM_2306#1": "وألعب دور \"المدير دونغ أو غران\" في \"خمسة قلوب تحت سقف واحد\".",
    "OBJECT_501#0": "واو، حصلت غران على موافقة من الرئيس. (هذا هو اقتراح استراتيجية العمل الذي كتبته غران.)",
}
for key, ar in gran_rows.items():
    fixes[key] = {"ar": ar, "issue_type": "mistranslation_terminology", "severity": "major", "comment": gran_comment}

# Restore rows that were touched by the first (incorrect) pass: literal "grandma" lines stay as-is.
fixes.pop("ALBUM_2005#1", None)
fixes.pop("ALBUM_2005#5", None)
fixes.pop("ALBUM_2005#8", None)
fixes.pop("EPISODE_1_25_0_0#0", None)
fixes.pop("EPISODE_1_28_0_0#0", None)
fixes["EPISODE_1_03_0_0#7"] = {
    "ar": "الجدة!!",
    "issue_type": "terminology",
    "severity": "minor",
    "comment": "[review:supersedes earlier fix] المصدر يقول Grandma والمصطلح المعتمد «الجدة» لا «جدتي».",
}

other_fixes = {
    "ENDING_9_09_1_0#2": {
        "ar": "مرحبا، السيد الرئيس / [الرئيس دونغ جو باك]",
        "issue_type": "terminology_inconsistency", "severity": "major",
        "comment": "Dong is canonically transliterated دونغ (glossary/NAME_RULES); fixed the variant دونج in 'Chairman Dong Gu-bak'.",
    },
    "ENDING_9_09_2_0#2": {
        "ar": "مرحبا، السيد الرئيس / [الرئيس دونغ جو باك]",
        "issue_type": "terminology_inconsistency", "severity": "major",
        "comment": "Dong is canonically transliterated دونغ (glossary/NAME_RULES); fixed the variant دونج in 'Chairman Dong Gu-bak'.",
    },
    "OBJECT_502#1": {
        "ar": "(إنها شارة هوية موظف مكتوب عليها \"المديرة غران\".)",
        "issue_type": "gender_agreement", "severity": "major",
        "comment": "Gran is female and is called المديرة غران elsewhere (SELECT_5_08_0_2); fixed masculine المدير on her employee ID badge to المديرة for consistency.",
    },
    "EPISODE_2_13_2_0#6": {
        "ar": "لقد تعرفت عليك بالفعل بالأمس",
        "issue_type": "mistranslation", "severity": "major",
        "comment": "Wrong line copied from the alternate route: AR said 'Do you work here, Mingming??' while EN says 'I actually recognized you yesterday'. Restored the correct meaning, matching EPISODE_2_13_4_0#3.",
    },
    "EPISODE_2_13_2_0#8": {
        "ar": "هل تعملين هنا يا مينغ مينغ؟؟",
        "issue_type": "gender_agreement", "severity": "major",
        "comment": "Yuman addresses Mingming (female); fixed masculine تعمل to feminine تعملين and aligned with the alternate route EPISODE_2_13_4_0#5.",
    },
    "SELECT_8_01_0_3#4": {
        "ar": "لقد كان سريعا!",
        "issue_type": "mistranslation", "severity": "major",
        "comment": "Wrong line copied from the next subtitle ('I called you because I wanted you to hear it first'); EN is 'That was fast!'. Restored the correct line, matching the alternate route SELECT_8_01_0_2#5.",
    },
    "EPISODE_4_09_1_0#5": {
        "ar": "أليست هذه هي الغرفة التي لا يمكننا الدخول إليها؟",
        "issue_type": "grammar", "severity": "major",
        "comment": "Agreement: الغرفة is feminine, so أليس هذه must be أليست هذه; fixed the interrogative copula.",
    },
    "EPISODE_4_10_2_0#7": {
        "ar": "أليست هذه هي الغرفة التي لا يمكننا الدخول إليها؟",
        "issue_type": "grammar", "severity": "major",
        "comment": "Agreement: الغرفة is feminine, so أليس هذه must be أليست هذه; fixed the interrogative copula.",
    },
    "EPISODE_4_10_2_0#8": {
        "ar": "أليست هذه هي لعبة الديناصور التي فقدتها منذ زمن طويل؟",
        "issue_type": "grammar", "severity": "major",
        "comment": "Agreement: لعبة is feminine and needs أليست هذه; also fixed the masculine demonstrative/predicate mismatch, matching EPISODE_4_09_1_0#9.",
    },
    "SELECT_3_10_3_2#15": {
        "ar": "دونغ غران...",
        "issue_type": "terminology_inconsistency", "severity": "major",
        "comment": "Korean 야 동그란 = Dong Gran (the character). The English variant 'Dong Geu-ran' was transliterated as دونغ جيو ران; normalized to the glossary name دونغ غران (same as ALBUM_2306#1).",
    },
    "SELECT_3_10_3_2#19": {
        "ar": "عندما تتصرف بهذه الطريقة، فإن ذلك يجعل دونغ غران حزينة للغاية!",
        "issue_type": "terminology_inconsistency", "severity": "major",
        "comment": "Korean 그란이는 = Dong Gran referring to herself in the third person; replaced the variant transliteration دونغ جيو ران with the glossary name دونغ غران.",
    },
    "SELECT_4_06_0_1#2": {
        "ar": "ألا تحتاج إلى تناول شيء آخر؟",
        "issue_type": "mistranslation", "severity": "minor",
        "comment": "The negative rhetorical question 'Don't you need to eat something else?' was flattened to a neutral yes/no question; restored ألا to preserve the source meaning.",
    },
}
fixes.update(other_fixes)

# STRING 15 is a separate speaker label: Korean 할머니 = literal Grandma, not Gran. Keep الجدة.
string_fixes.pop("15", None)

save("work/lqa_fixes.json", fixes)
save("work/lqa_string_fixes.json", string_fixes)

for fname in ["work/ar_string.json", "work/ar_string_p1.json"]:
    p = ROOT / fname
    if p.exists():
        d = json.loads(p.read_text(encoding="utf-8-sig"))
        if "15" in d:
            d["15"] = "الجدة"
            p.write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
            print("restored", fname)

p = ROOT / "work/ar_missing_scripts.json"
d = json.loads(p.read_text(encoding="utf-8-sig"))
if "EPISODE_1_28_0_0#0" in d:
    d["EPISODE_1_28_0_0#0"] = "لم تمزقه الجدة..."
    p.write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
    print("restored ar_missing_scripts")

print("fixes", len(fixes), "string_fixes", len(string_fixes))
if "15" in string_fixes or "15" in load("work/ar_string.json") and load("work/ar_string.json")["15"] != "الجدة":
    raise SystemExit("STRING 15 revert failed")
