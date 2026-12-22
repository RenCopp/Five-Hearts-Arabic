# -*- coding: utf-8 -*-
"""Create balanced review chunks for the full overhaul review."""
import os, sys, json, math

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
OUT = os.path.join("work", "review")
os.makedirs(OUT, exist_ok=True)

ds = json.load(open("build/ar_final_dataset.json", encoding="utf-8"))
scripts = [r for r in ds if r["kind"] == "script" and (r.get("en") or "").strip()]
strings = [r for r in ds if r["kind"] == "string" and (r.get("en") or "").strip()]

def write_chunk(name, kind, rows):
    def key_of(r):
        return f'{r["asset"]}#{r["pos"]}' if kind == "script" else f'STRING#{int(float(r["index"]))}'
    out = {
        "chunk": name,
        "kind": kind,
        "rows": [
            {"key": key_of(r), "asset": r["asset"], "pos": r["pos"],
             **({"index": int(float(r["index"]))} if r.get("index") is not None else {}),
             "en": r["en"], "ar": r.get("ar") or ""}
            for r in rows
        ],
    }
    with open(os.path.join(OUT, name + ".json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(name, kind, "rows", len(rows), "assets", len(set(r["asset"] for r in rows)),
          "bytes", os.path.getsize(os.path.join(OUT, name + ".json")))

# scripts: partition contiguous assets into 8 groups balanced by row count
from collections import OrderedDict
by_asset = OrderedDict()
for r in scripts:
    by_asset.setdefault(r["asset"], []).append(r)
assets = list(by_asset.keys())
total = len(scripts)
n_chunks = 8
# greedy contiguous split by cumulative row target
target = total / n_chunks
chunks = [[] for _ in range(n_chunks)]
acc = 0
ci = 0
for i, a in enumerate(assets):
    rows = by_asset[a]
    # start a new chunk if adding this asset overshoots the target (keep at least 1 asset per chunk)
    remaining_assets = len(assets) - i
    remaining_chunks = n_chunks - ci
    if ci < n_chunks - 1 and acc > 0 and (acc + len(rows) / 2 > target * (ci + 1) or remaining_assets < remaining_chunks):
        ci += 1
    chunks[ci].extend(rows)
    acc += len(rows)
for k, rows in enumerate(chunks, 1):
    write_chunk(f"scripts_{k:02d}", "script", rows)

# strings sorted by numeric index, split into 2 chunks
def sidx(r):
    try:
        return float(r["index"])
    except Exception:
        return 0.0
strings_sorted = sorted(strings, key=sidx)
half = (len(strings_sorted) + 1) // 2
write_chunk("strings_01", "string", strings_sorted[:half])
write_chunk("strings_02", "string", strings_sorted[half:])
