# -*- coding: utf-8 -*-
import json, sys, re, collections, os
sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
inv = json.load(open(os.path.join(ROOT, "work", "inventory.json"), encoding="utf-8"))
ars = [(e["asset"], e["index"], e["en"], e["ar"]) for e in inv if e["has_ar"]]
text = "\n".join(a[3] for a in ars)

# count all Arabic-script tokens (split on non-Arabic-letter chars)
tok = re.findall(r"[\u0621-\u064A\u0671-\u06D3]+", text)
cnt = collections.Counter(tok)
cands = ["يومان", "يو", "يمان", "ييمان", "يومانة", "مال", "سوك", "ميل", "مين", "جونغ", "جونج", "جونق", "غران", "غرام", "جران", "يون", "اون", "أون", "بي", "سيونغ", "سونغ", "سونج", "سيونج", "أوبا", "اوبا", "اوبر", "ميلك", "غيرلز", "جيرلز", "فتيات", "الحليب", "مينغ", "مينج", "طماطم", "الطماطم", "توماتو", "كانغنام", "غانغنام", "نامسان", "هانبوك", "كيمباب", "رامن", "رامين", "جاجانغ", "جاجانج", "أيدول", "ايدول", "آيدول", "معبود", "المعبود", "فرقة", "الفرقة", "دونغ", "دونج"]
print("== token counts for candidate name/term tokens ==")
for c in cands:
    if cnt.get(c):
        print(f"  {c}: {cnt[c]}")

# bigrams containing these roots to spot variants
print("\n== bigrams with high frequency (top 60 that look like names/terms) ==")
bg = collections.Counter()
for a, b in zip(tok, tok[1:]):
    bg[a + " " + b] += 1
for k, v in bg.most_common(400):
    if any(r in k for r in ["يومان", "مال", "جونغ", "جونج", "غران", "يون", "أون", "سيونغ", "سونغ", "ميلك", "الحليب", "فتيات", "مينغ", "الطماطم", "طماطم", "فرقة"]):
        if v >= 2:
            print(f"  {k}: {v}")
