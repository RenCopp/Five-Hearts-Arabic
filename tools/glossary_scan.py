# -*- coding: utf-8 -*-
import json, sys, collections, os
sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
inv = json.load(open(os.path.join(ROOT, "work", "inventory.json"), encoding="utf-8"))
ars = [e["ar"] for e in inv if e["has_ar"]]
text = "\n".join(ars)
probes = ["يومان", "ييمان", "يمان", "مال", "مين", "جونغ", "جونج", "غران", "جران", "يون", "سيونغ", "سونغ", "سونج",
          "أوبا", "اوبا", "الحليب", "ميلك", "غيرلز", "فتيات", "سوق الطماطم", "توماتو", "طماطم", "كانغنام", "كنغنام",
          "نامسان", "هانبوك", "كيمباب", "رامن", "رامين", "جاجانغ", "أيدول", "آيدول", "معبود", "مقهى"]
for p in probes:
    print(f"{p}: {text.count(p)}")


def show(sub, limit=6):
    n = 0
    for e in inv:
        if e["has_ar"] and sub in (e["ar"] or ""):
            print(f'  [{e["asset"]}#{e["index"]}] {e["en"][:70]!r} -> {e["ar"][:90]}')
            n += 1
            if n >= limit:
                break


for sub in ["يومان", "مال", "مين", "غران", "يون", "سيونغ", "أوبا", "الحليب", "أيدول", "مقهى"]:
    print("==", sub)
    show(sub)
