# -*- coding: utf-8 -*-
import json, sys, re, glob
sys.stdout.reconfigure(encoding="utf-8")
ds = json.load(open("build/ar_final_dataset.json", encoding="utf-8"))
chunks = {}
for p in glob.glob("work/review/scripts_*.json") + glob.glob("work/review/strings_*.json"):
    c = json.load(open(p, encoding="utf-8"))
    for r in c["rows"]:
        chunks[r["key"]] = __import__("os").path.basename(p)
def key(r):
    return f'{r["asset"]}#{r["pos"]}' if r["kind"] == "script" else f'STRING#{int(float(r["index"]))}'
def find(label, pred):
    print("==", label)
    for r in ds:
        k = key(r)
        en, ar = r.get("en") or "", r.get("ar") or ""
        if pred(k, en, ar):
            print(f"{k} [{chunks.get(k, '?')}] EN={en!r}\n     AR={ar!r}")
find("Eun-bi variant", lambda k, en, ar: "يون بي" in ar)
find("Oppa variant", lambda k, en, ar: "اوبا" in ar)
find("detached waw", lambda k, en, ar: re.search(r"(?:^|\s)و\s+[\u0621-\u064A]", ar) is not None)
find("INTP row", lambda k, en, ar: k == "SELECT_2_29_2_2#0")
find("promised/other odd", lambda k, en, ar: "إستب" in ar)
