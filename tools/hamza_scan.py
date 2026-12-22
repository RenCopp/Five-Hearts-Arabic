# -*- coding: utf-8 -*-
import json, re, sys, collections
sys.stdout.reconfigure(encoding="utf-8")
ds = json.load(open("build/ar_final_dataset.json", encoding="utf-8"))
def key(r):
    return f'{r["asset"]}#{r["pos"]}' if r["kind"] == "script" else f'STRING#{int(float(r["index"]))}'
rows = [(key(r), r.get("en") or "", r.get("ar") or "") for r in ds if (r.get("ar") or "").strip()]
probes = ["انا", "انت", "الى", "او", "اذا", "الا", "اهم", "اول", "اخر", "اهلا", "اوه", "اوف", "ام", "ايه", "اوكي", "الان", "هلا", "يا الهي", "لا باس", "من فضلك"]
for p in probes:
    rx = re.compile(r"(?<![\u0621-\u064A])" + re.escape(p) + r"(?![\u0621-\u064A])")
    hits = [(k, en, ar) for k, en, ar in rows if rx.search(ar)]
    print(f"== {p}: {len(hits)}")
    for k, en, ar in hits[:8]:
        print(f"   {k} | EN={en[:70]!r} | AR={ar[:80]!r}")
