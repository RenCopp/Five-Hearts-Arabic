# -*- coding: utf-8 -*-
import json, sys, os, collections
sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.join(ROOT, "work")
inv = json.load(open(os.path.join(WORK, "inventory.json"), encoding="utf-8"))
mt = { (m["asset"], m["pos"]): m for m in json.load(open(os.path.join(WORK, "mt_missing.json"), encoding="utf-8")) }
by_asset = collections.defaultdict(list)
for e in inv:
    by_asset[e["asset"]].append(e)
out = []
for asset, es in by_asset.items():
    if asset == "STRING":
        continue
    es = sorted(es, key=lambda e: e["pos"])
    if not any(not e["has_ar"] for e in es):
        continue
    out.append(f"\n########## {asset} ({len(es)} entries, {sum(1 for e in es if not e['has_ar'])} missing AR)")
    for i, e in enumerate(es):
        mark = "  " if e["has_ar"] else ">>"
        t = ""
        if e.get("show") is not None:
            t = f" [{e.get('show')}-{e.get('hide')}]"
        en = (e["en"] or "").replace("\n", "\\n")
        if e["has_ar"]:
            ar = (e["ar"] or "").replace("\n", "\\n")
            out.append(f'{mark} pos={e["pos"]:>3} idx={e["index"]}{t} EN: {en}')
            out.append(f'        AR: {ar}')
        else:
            m = mt.get((asset, e["pos"]), {})
            out.append(f'{mark} pos={e["pos"]:>3} idx={e["index"]}{t} EN: {en}')
            out.append(f'        MT: {(m.get("mt") or "").replace(chr(10), " ")}')
open(os.path.join(WORK, "missing_scripts_review.txt"), "w", encoding="utf-8").write("\n".join(out))
print("lines:", len(out), "chars:", sum(len(x) for x in out))
