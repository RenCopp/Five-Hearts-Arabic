# -*- coding: utf-8 -*-
import json, sys, os, re
sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
inv = json.load(open(os.path.join(ROOT, "work", "inventory.json"), encoding="utf-8"))
keys = ["wish", "senior", "likeab", "affection", "ticket", "epilogue", "chapter", "landlord", "shared house", "boarding", "tenant", "gran", "Milk Girls", "idol", "internet cafe", "oppa", "housemate", "Milk Corporation"]
for k in keys:
    print("=====", k)
    n = 0
    for e in inv:
        if e["has_ar"] and k.lower() in e["en"].lower():
            print(f'  [{e["asset"]}#{e["index"]}] {e["en"][:95]!r}\n      -> {e["ar"][:120]}')
            n += 1
            if n >= 8:
                break
