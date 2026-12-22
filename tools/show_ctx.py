# -*- coding: utf-8 -*-
import json, sys
sys.stdout.reconfigure(encoding="utf-8")
ds = json.load(open("build/ar_final_dataset.json", encoding="utf-8"))
def show(prefix):
    print("=====", prefix)
    fixes = {}
    for p in ["scripts_01", "scripts_02", "scripts_07", "scripts_08", "strings_02"]:
        try:
            d = json.load(open(f"work/review/fixes_{p}.json", encoding="utf-8"))
            for f in d["fixes"]:
                fixes[f["key"]] = f
        except Exception:
            pass
    for r in ds:
        if r["kind"] == "script" and f'{r["asset"]}#{r["pos"]}'.startswith(prefix):
            k = f'{r["asset"]}#{r["pos"]}'
            f = fixes.get(k)
            print(f"{k} | EN={r['en']!r}\n   OLD={r['ar']!r}" + (f"\n   FIX={f['ar']!r}  [{f['issue_type']}/{f['severity']}] {f['comment'][:100]}" if f else ""))
show("SELECT_9_08_0_3")
