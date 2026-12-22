# -*- coding: utf-8 -*-
"""Find fixes that can be propagated to other rows with the same EN and the same old AR."""
import json, sys, glob, os, re, collections
sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

def norm(s):
    return re.sub(r"\s+", " ", (s or "").strip())

ds = json.load(open("build/ar_final_dataset.json", encoding="utf-8"))
chunks = {}
for p in glob.glob("work/review/scripts_*.json") + glob.glob("work/review/strings_*.json"):
    c = json.load(open(p, encoding="utf-8"))
    for r in c["rows"]:
        chunks[r["key"]] = r

# index of current rows by (norm(en), norm(ar))
by_pair = collections.defaultdict(list)
for r in ds:
    if r["kind"] != "script":
        continue
    k = f'{r["asset"]}#{r["pos"]}'
    by_pair[(norm(r.get("en")), norm(r.get("ar")))].append(k)

fixes_by_key = {}
for p in glob.glob("work/review/fixes_scripts_*.json") + glob.glob("work/review/fixes_strings_*.json"):
    d = json.load(open(p, encoding="utf-8"))
    for f in d.get("fixes", []):
        if not f["key"].startswith("STRING#"):
            fixes_by_key[f["key"]] = f

props = []
for key, f in fixes_by_key.items():
    ch = chunks.get(key)
    if not ch:
        continue
    pair = (norm(ch["en"]), norm(ch.get("ar")))
    if not pair[0]:
        continue
    targets = [k for k in by_pair.get(pair, []) if k != key and k not in fixes_by_key]
    if targets:
        for t in targets:
            props.append((t, key, pair[0][:80], pair[1][:60], f["ar"][:80], f["severity"], f["issue_type"]))
print("propagatable targets:", len(props), "from fixes:", len(fixes_by_key))
for p in props[:120]:
    print(" ", p[0], "<-", p[1], "|", p[6], "|", p[2], "|", p[4])

# Also: same EN with different AR (inconsistent translations) not yet fixed -> list
seen = collections.defaultdict(set)
for r in ds:
    if r["kind"] != "script" or not (r.get("en") or "").strip():
        continue
    k = f'{r["asset"]}#{r["pos"]}'
    if k in fixes_by_key:
        continue
    seen[norm(r["en"])].add(k)
incons = [(en, ks) for en, ks in seen.items() if len({norm(ds[int(0)]["en"]) if False else "" for _ in []}) == 0 and len(ks) > 1]
# count only where distinct AR exists
def key_to_ar(k):
    r = chunks.get(k)
    return norm(r.get("ar")) if r else None
multi = []
for en, ks in seen.items():
    if len(ks) < 2:
        continue
    ars = collections.defaultdict(list)
    for k in ks:
        ar = key_to_ar(k)
        if ar is not None:
            ars[ar].append(k)
    if len(ars) > 1:
        multi.append((en, ars))
print("\nEN repeated with DIFFERENT current AR (unfixed):", len(multi))
for en, ars in multi[:60]:
    print("EN:", en[:90])
    for ar, ks in list(ars.items())[:3]:
        print("   ", ar[:80], "x", len(ks), "e.g.", ks[0])
