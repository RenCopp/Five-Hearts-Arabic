# -*- coding: utf-8 -*-
"""Append choice-clarity overrides to work/review/manual.json + fixes_manual.json."""
import json, sys
sys.stdout.reconfigure(encoding="utf-8")

# key: (new_ar, issue_type, severity, comment)
FIXES = {
    "STRING#20404": ("اجلسي في حجري", "choice_clarity", "minor", "Choice option: addressee is female (Mal-sook); feminine imperative اجلسي removes the gender ambiguity of اجلس."),
    "STRING#20721": ("التدلل", "choice_clarity", "minor", "Choice option 'Act Cute' rendered التلطف (courtesy) is vague; التدلل is the natural Arabic term for acting cute/aegyo."),
    "STRING#20901": ("أوقفها", "choice_clarity", "major", "Choice option 'Stop Her' rendered as a bare verbal noun إيقافها; direct imperative أوقفها is clearer as an action."),
    "STRING#20902": ("لا توقفها", "choice_clarity", "major", "Choice option \"Don't Stop Her\" rendered عدم إيقافها; direct negative imperative لا توقفها is clearer."),
    "STRING#21201": ("ساعدها", "choice_clarity", "major", "Choice option 'Help' rendered as noun المساعدة; the context (helping Ming-Ming) calls for clear imperative ساعدها."),
    "STRING#21202": ("لا تساعدها", "choice_clarity", "major", "Choice option \"Don't Help\" rendered عدم المساعدة; clear negative imperative لا تساعدها."),
    "STRING#22001": ("أخبرهم", "choice_clarity", "major", "Choice option 'Tell Them' rendered إخبارهم; direct imperative أخبرهم is clearer."),
    "STRING#22002": ("لا تخبرهم", "choice_clarity", "major", "Choice option \"Don't Tell Them\" rendered عدم إخبارهم; clear negative imperative لا تخبرهم."),
    "STRING#23113": ("البنية", "choice_clarity", "minor", "Choice option 'Size' about a person's build: البنية is natural Arabic; الحجم ('volume/size of an object') is vague for a person."),
    "STRING#23123": ("البنية", "choice_clarity", "minor", "Choice option 'Size' about a person's build: البنية is natural Arabic; الحجم is vague for a person."),
    "STRING#30102": ("الطرق على الباب", "choice_clarity", "minor", "Choice option 'Knock' rendered الطرق alone; adding على الباب makes the action unambiguous."),
    "STRING#30303": ("المرور من أمامه", "choice_clarity", "minor", "Choice option 'Pass By' rendered المرور alone; المرور من أمامه states the action clearly."),
    "STRING#31023": ("تدريب التدلل", "choice_clarity", "minor", "Choice option 'Act Cute Practice': consistent with التدلل for 'Act Cute'."),
    "STRING#40401": ("إخراج الحليب من الثلاجة", "choice_clarity", "minor", "Choice option 'Get the milk out' rendered إخراج الحليب; the source implies taking it out of the fridge — added من الثلاجة for clarity."),
    "STRING#40801": ("استضافتها", "choice_clarity", "major", "Choice option 'Take in' rendered الإيواء (shelter), vague; استضافتها states taking her in."),
    "STRING#40802": ("طردها", "choice_clarity", "minor", "Choice option 'Kick out' rendered الطرد; طردها makes the object explicit and matches the paired option."),
    "STRING#41711": ("الانزلاق على الحبل", "choice_clarity", "minor", "Choice option 'Zip line': الانزلاق على الحبل is clearer than the coined الانزلاق الحبلي."),
    "STRING#42321": ("التقاط العملات", "choice_clarity", "minor", "Choice option 'Pick up' rendered الالتقاط alone; the following scene is about picking up coins — التقاط العملات is clear."),
    "STRING#42323": ("البقاء دون حراك", "choice_clarity", "minor", "Choice option 'Stay still': البقاء دون حراك is clearer than البقاء ساكنا."),
    "STRING#70402": ("إضافتها إلى القائمة السوداء", "choice_clarity", "major", "Choice option 'Blacklist' was rendered as the noun القائمة السوداء ('the blacklist'); the option is an action, so إضافتها إلى القائمة السوداء makes it clear."),
    "STRING#90803": ("قصيدة على حروف كلمة «الطموح»", "choice_clarity", "minor", "Choice option 'Acrostic poem with Ambition': replaced the obscure loanword أكروستيك with the clear Arabic description."),
    "STRING#110103": ("بالتوفيق في الحفل...", "choice_clarity", "major", "Choice option 'Have a good live...' was rendered literally عش جيدا ('live well'); the intended meaning is wishing a good live performance."),
    "STRING#110201": ("لا أستطيع القول إنني لا أشعر بشيء.", "choice_clarity", "major", "Choice option 'I can't say there's none.' rendered literally إنه لا يوجد شيء; the context is feelings, so the clearer sentence names the feeling."),
    "STRING#110202": ("لا أشعر بأي شيء.", "choice_clarity", "major", "Choice option 'Nothing.' is an answer about feelings; Arabic لا شيء alone is ambiguous, so لا أشعر بأي شيء makes it clear."),
    "CHAT_SCRIPT_2#6": ("حصلت على الوظيفة!", "choice_clarity", "minor", "Chat choice 'I got it!' (about the job interview) rendered لقد نجحت!; naming the job makes the choice immediately clear."),
    "CHAT_SCRIPT_4#12": ("الزي يبدو ضيقا قليلا.", "choice_clarity", "minor", "Chat choice 'It looks a bit tight.' — يبدو alone left the subject unclear; الزي names it."),
    "CHAT_SCRIPT_4#13": ("أغلقي أزرار القميص.", "choice_clarity", "major", "Chat choice 'Button it up.' was masculine and vague; addressing the female boss, أغلقي أزرار القميص is correct and explicit."),
    "CHAT_SCRIPT_4#14": ("تبدين رائعة!", "choice_clarity", "major", "Chat choice 'You look great!' was rendered with a masculine/vague form تبدو رائعا; the addressee is female — تبدين رائعة is correct and natural."),
    "CHAT_SCRIPT_4#23": ("أنت وحدك", "choice_clarity", "minor", "Chat choice 'You' (flirty reply to 'What do you want for lunch?') rendered أنت alone, which is ambiguous; أنت وحدك conveys the flirty meaning clearly."),
}

ds = json.load(open("build/ar_final_dataset.json", encoding="utf-8"))
def key(r):
    return f'{r["asset"]}#{r["pos"]}' if r["kind"] == "script" else f'STRING#{int(float(r["index"]))}'
by_key = {key(r): r for r in ds}

manual = json.load(open("work/review/manual.json", encoding="utf-8"))
fixes = json.load(open("work/review/fixes_manual.json", encoding="utf-8"))
have_rows = {r["key"] for r in manual["rows"]}
have_fixes = {f["key"] for f in fixes["fixes"]}
added = 0
for k, (new_ar, itype, sev, comment) in FIXES.items():
    r = by_key[k]
    if k not in have_rows:
        manual["rows"].append({"key": k, "en": r.get("en") or "", "ar": r.get("ar") or ""})
    if k not in have_fixes:
        fixes["fixes"].append({"key": k, "ar": new_ar, "issue_type": itype, "severity": sev, "comment": comment})
        added += 1
manual["reviewed"] = len(manual["rows"])
fixes["reviewed"] = len(manual["rows"])
for p, obj in (("work/review/manual.json", manual), ("work/review/fixes_manual.json", fixes)):
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
print("added choice fixes:", added, "manual rows:", len(manual["rows"]), "manual fixes:", len(fixes["fixes"]))
