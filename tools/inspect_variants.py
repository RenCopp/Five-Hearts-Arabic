# -*- coding: utf-8 -*-
import json, sys, re, collections
sys.stdout.reconfigure(encoding="utf-8")
inv = json.load(open("work/inventory.json", encoding="utf-8"))
rows = [e for e in inv if e.get("has_ar") and e["kind"] == "script"]

def show(label, sub, limit=40):
    print("=====", label, ascii(sub), sum(1 for e in rows if sub in e["ar"]))
    n = 0
    for e in rows:
        if sub in e["ar"]:
            print(f'  [{e["asset"]}#{e["pos"]}] EN={e["en"][:75]!r} AR={e["ar"][:140]!r}')
            n += 1
            if n >= limit:
                break

variants = {
    "yuman_typo1": "\u064a\u0648\u0646\u0627\u0645",
    "yuman_typo2": "\u064a\u0648\u0645\u0627\u0627\u0646",
    "malsook_nospace": "\u0645\u0627\u0644\u0633\u0648\u0643",
    "mingming_jeem": "\u0645\u064a\u0646\u062c\u0645\u064a\u0646\u062c",
    "mingming_ghain": "\u0645\u064a\u0646\u063a\u0645\u064a\u0646\u063a",
    "jung_jeem": "\u062c\u0648\u0646\u062c",
    "jung_ghain": "\u062c\u0648\u0646\u063a",
    "seung_sin": "\u0633\u064a\u0648\u0646\u063a",
    "seung_sin2": "\u0633\u0648\u0646\u063a",
    "eunbi_hamza": "\u0625\u064a\u0648\u0646\u0628\u064a",
    "eunbi_yeh": "\u064a\u0648\u0646\u0628\u064a",
    "eunbi_short": "\u0623\u0648\u0646 \u0628\u064a",
    "eunbi_short2": "\u0627\u0648\u0646",
}
for k, v in variants.items():
    show(k, v)


# brand occurrences
for label, sub in [
    ("onlymilk", "OnlyMilk"),
    ("milk girls ar", "\u0645\u064a\u0644\u0643 \u062c\u064a\u0631\u0644\u0632"),
    ("milk girls ar2", "\u0641\u062a\u064a\u0627\u062a \u0627\u0644\u062d\u0644\u064a\u0628"),
    ("milk corp ar", "\u0634\u0631\u0643\u0629 \u0627\u0644\u062d\u0644\u064a\u0628"),
    ("newjeans", "\u0646\u064a\u0648\u062c\u064a\u0646\u0632"),
    ("instagram ar", "\u0625\u0646\u0633\u062a\u063a\u0631\u0627\u0645"),
    ("netflix ar", "\u0646\u062a\u0641\u0644\u064a\u0643\u0633"),
    ("yuman canonical space", "\u064a\u0648\u0645\u0627\u0646"),
    ("malsook canonical", "\u0645\u0627\u0644 \u0633\u0648\u0643"),
]:
    print("#####", label, sum(1 for e in rows if sub in e["ar"]))
