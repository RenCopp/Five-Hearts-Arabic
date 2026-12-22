# -*- coding: utf-8 -*-
import json, sys
sys.stdout.reconfigure(encoding="utf-8")
chunk = sys.argv[1] if len(sys.argv) > 1 else "strings_01"
c = json.load(open(f"work/review/{chunk}.json", encoding="utf-8"))
out = []
for r in c["rows"]:
    en = (r.get("en") or "").replace("\n", "\\n")
    ar = (r.get("ar") or "").replace("\n", "\\n")
    out.append(f"{r['key']} | {en}  =>  {ar}")
open(f"work/dump_{chunk}.txt", "w", encoding="utf-8").write("\n".join(out) + "\n")
print("written", len(out))
