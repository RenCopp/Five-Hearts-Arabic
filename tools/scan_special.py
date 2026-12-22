# -*- coding: utf-8 -*-
import json, sys, re, collections, unicodedata
sys.stdout.reconfigure(encoding="utf-8")
inv = json.load(open("work/inventory.json", encoding="utf-8"))
ars = [e for e in inv if e.get("has_ar") and e["kind"] == "script"]

# special char classes
classes = {
    "arabic-indic": "\u0660-\u0669\u066A",
    "other-harakat": "\u0640\u064E-\u065F\u0670\u06D6-\u06ED\u0610-\u061A",
    "breaks": "\u200B\u200C\u200D\u200E\u200F\uFEFF",
    "cjk/hangul": "\u3040-\u30FF\u3130-\u318F\uAC00-\uD7AF\u4E00-\u9FFF",
    "weird-punct": "\u2010\u2011\u2012\u2013\u2014\u2018\u2019\u201C\u201D\u2026\u00AB\u00BB",
    "ascii-punct-in-ar": ",;?",
}
for label, pat in classes.items():
    rx = re.compile("[" + pat + "]")
    rows = [e for e in ars if rx.search(e["ar"])]
    print("=====", label, len(rows))
    if label == "other-harakat":
        # only print rows with marks other than fathatan
        rows = [e for e in rows if re.search("[\u0640\u064E\u064F\u0650\u0651\u064C\u064D\u0652-\u065F\u0670\u06D6-\u06ED]", e["ar"])]
        print("  non-fathatan rows", len(rows))
    for e in rows[:45]:
        print(f'  [{e["asset"]}#{e["pos"]}] EN={e["en"][:60]!r} AR={e["ar"][:130]!r}')
