# -*- coding: utf-8 -*-
"""Extract all choice buttons (episode SelectData.BUTTON_STRING + chat SELECT_CHAT options) for clarity review."""
import json, sys, collections
sys.stdout.reconfigure(encoding="utf-8")
ds = json.load(open("build/ar_final_dataset.json", encoding="utf-8"))
str_by_idx = {int(float(r["index"])): r for r in ds if r["kind"] == "string"}
sel = json.load(open("source/raw/SELECT_EPISODE.json", encoding="utf-8"))
chat_sel = json.load(open("source/raw/SELECT_CHAT.json", encoding="utf-8"))
raw_string = json.load(open("source/raw/STRING.json", encoding="utf-8"))

# any other references? group codes
groups = collections.defaultdict(list)
missing_btn = []
for it in sel:
    bs = int(float(it.get("BUTTON_STRING", 0) or 0))
    gc = int(float(it.get("GROUP_CODE", 0) or 0))
    if bs == 0:
        continue
    if bs not in str_by_idx:
        missing_btn.append((it.get("INDEX"), gc, bs))
        continue
    groups[gc].append((int(float(it.get("INDEX", 0))), bs, int(float(it.get("NEXT_EPISODE_INDEX", 0) or 0)),
                       str_by_idx[bs].get("en") or "", str_by_idx[bs].get("ar") or ""))
print("SELECT_EPISODE entries:", len(sel), "with BUTTON_STRING!=0:", sum(len(v) for v in groups.values()), "groups:", len(groups),
      "unique BUTTON_STRING:", len({b for v in groups.values() for (_, b, _, _, _) in v}), "missing btn:", len(missing_btn))

# are there STRING choice-looking entries not referenced by SELECT_EPISODE? Check ranges 10xxx/50xxx/80xxx etc that look like options
referenced = {b for v in groups.values() for (_, b, _, _, _) in v}
print("\n== STRING rows NOT referenced by SELECT_EPISODE but EN looks like choice/short option (indices 50000+ or within select ranges)")
unref = []
for idx, r in sorted(str_by_idx.items()):
    if idx in referenced:
        continue
    en = r.get("en") or ""
    # heuristics: short sentence/question in select-y ranges
    if 10000 <= idx <= 11999 or 50000 <= idx <= 59999 or 80000 <= idx <= 89999:
        unref.append((idx, en, r.get("ar") or ""))
print("unreferenced in select-like ranges:", len(unref))
for u in unref[:120]:
    print("  ", u[0], "|", u[1][:80], "=>", u[2][:80])

# chat choices
chat_rows = {}
for r in ds:
    if r["kind"] == "script":
        chat_rows.setdefault(r["asset"], []).append(r)
print("\n== SELECT_CHAT entries:", chat_sel)
out = []
out.append("# Episode choice groups (SELECT_EPISODE)\n")
for gc in sorted(groups):
    opts = sorted(groups[gc])
    out.append(f"\n## GROUP {gc} ({len(opts)} options)\n")
    for idx, bs, nxt, en, ar in opts:
        out.append(f"- [SELECT idx {idx} | BUTTON_STRING {bs} | next {nxt}]\n  EN: {en}\n  AR: {ar}")
out.append("\n\n# Chat choices (SELECT_CHAT)\n")
for it in chat_sel:
    gc = int(float(it["GROUP_CODE"])); bi = int(float(it["BUTTON_INDEX"]))
    # find chat rows whose first cell/INDEX matches BUTTON_INDEX and group? search all chat assets for index == bi and nearby group code context
    out.append(f"\n## CHAT GROUP {gc} BUTTON_INDEX {bi}")
    # heuristic: look in CHAT_SCRIPT assets; group code probably maps to chapter/episode; print chat rows with INDEX==bi across assets
    for a, rows in chat_rows.items():
        for r in rows:
            if int(float(r.get("index") or -1)) == bi:
                out.append(f"- [{a}#{r['pos']}] EN: {r.get('en')} | AR: {r.get('ar')}")
open("work/choice_review.txt", "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
print("written work/choice_review.txt", len("\n".join(out)))
