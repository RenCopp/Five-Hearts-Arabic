# -*- coding: utf-8 -*-
import sys, json, re, collections
sys.stdout.reconfigure(encoding="utf-8")
ds = json.load(open("build/ar_final_dataset.json", encoding="utf-8"))
def key(r):
    return f'{r["asset"]}#{r["pos"]}' if r["kind"] == "script" else f'STRING#{int(float(r["index"]))}'
texts = [(key(r), r.get("en") or "", r.get("ar") or "") for r in ds if (r.get("ar") or "").strip()]
probes = {
 "يون بي": None, "إيون بي": None, "أونبي": None, "اون بي": None, "أون بي": "أون بي",
 "يونبي": None, "إيونبي": None,
 "مالسوك": None, "مال سوك": "مال سوك", "مالسوق": None,
 "مين جونغ": "مين جونغ", "مينجونغ": None, "مين جونق": None, "مينجونج": None,
 "مينغ مينغ": "مينغ مينغ", "مينج مينج": None, "مينغمينغ": None, "مينجمينج": None, "مين مينغ": None,
 "سيونغ يي": "سيونغ يي", "سونغ يي": None, "سيونغي": None, "سيونغ": None, "سونغ": None, "شيونغ": None,
 "غران": "غران", "جران": None, "غوران": None, "جوران": None, "غراند": None,
 "أوبا": "أوبا", "اوبا": None, "أوبا": None, "أوبا": None,
 "المدير دونغ": "المدير دونغ", "المدير دونج": None, "المدير دونق": None,
 "صنم": None, "أصنام": None, "معبود": None, "معبودة": None,
 "يومان": "يومان", "يونام": None, "يوماان": None, "يمان": None, "ييمان": None,
 "رينا": "رينا", "راينا": None, "لوا": "لوا", "لوا": None,
 "توماتو": None, "طماطم": "سوق الطماطم", "كانغنام": None, "كنغنام": None,
 "نيوجينز": None, "نيوجينس": None, "نيو جينز": None, "نيوجانز": None,
 "إنستغرام": None, "انستغرام": None, "إنستجرام": None, "انستجرام": None, "إنستقرام": None,
 "نتفليكس": None, "نتفلكس": None, "ديزني": None, "ليج أوف ليجندز": None, "مابل ستوري": None,
 "إم إس سيرفايفل": None, "إم إس": None, "سونباي": None, "الجيل زد": None, "إم زي": None,
 "هيكيكوموري": None, "أيدول": "أيدول", "أيدولات": None, "آيدول": None, "ايدول": None,
}
for p, good in probes.items():
    if good is not None:
        continue
    hits = [(k, en, ar) for k, en, ar in texts if p in ar]
    if hits:
        print(f"== {p!r}: {len(hits)}")
        for k, en, ar in hits[:5]:
            print("   ", k, "|", en[:65].replace("\n", " / "), "=>", ar[:95].replace("\n", " / "))
# Name frequency of likely variants with space
for pat in [r"ي\s*و\s*ن\s*ب\s*ي", r"س\s*و\s*ن\s*غ", r"م\s*ي\s*ن\s*ج"]:
    pass
