# -*- coding: utf-8 -*-
import json, re, os, sys
ROOT = r"C:\Users\Risot\FiveHearts-Arabic"
RAW = os.path.join(ROOT, "source", "raw")
rows = json.load(open(os.path.join(ROOT, "build", "ar_final_dataset.json"), encoding="utf-8"))
_cache = {}
def raw_asset(asset):
    if asset not in _cache:
        p = os.path.join(RAW, asset + ".json")
        try:
            _cache[asset] = json.load(open(p, encoding="utf-8-sig")) if os.path.exists(p) else None
        except Exception:
            _cache[asset] = None
    return _cache[asset]
_string_raw = None
def raw_string(idx):
    global _string_raw
    if _string_raw is None:
        _string_raw = {}
        for r in json.load(open(os.path.join(RAW, "STRING.json"), encoding="utf-8-sig")):
            sc = r.get("SCRIPT")
            if isinstance(sc, dict):
                try: _string_raw[int(float(r["INDEX"]))] = sc
                except Exception: pass
    return _string_raw.get(idx)

def get_lang(r, lang):
    if r["kind"] == "string":
        sc = raw_string(int(r["index"])) or {}
        return sc.get(lang)
    arr = raw_asset(r["asset"])
    if not isinstance(arr, list) or r["pos"] >= len(arr):
        return None
    sc = arr[r["pos"]].get("SCRIPT") or {}
    return sc.get(lang)

ar_gran = re.compile(r"غران|غران")
ar_granma = re.compile(r"(?<![ء-ي])(?:ال)?جد(?:ة|تي|تها|تنا|تك|تهم|ته|ي)(?![ء-ي])")
kr_gran = re.compile(r"그란|동그란")
kr_granma = re.compile(r"할머니|할매|할멈")
en_gran = re.compile(r"\bGran\b")
en_granma = re.compile(r"\b(?:grandma|grandmother|granny|grandmom|granma)\b", re.I)

out = []
buckets = {"A_gran_ok": [], "B_gran_but_ar_grandma": [], "C_granma_en_kr": [], "D_granma_but_ar_gran": [], "E_gran_ar_no_src": [], "F_other": []}
for r in rows:
    if r["kind"] not in ("script", "string"): continue
    ar = str(r.get("ar") or "")
    en = str(r.get("en") or "")
    kr = str(get_lang(r, "KOREAN") or "")
    ja = str(get_lang(r, "JAPANESE") or "")
    key = f"{r['asset']}#{r.get('pos') if r['kind']=='script' else int(r['index'])}"
    has_ar_gran = bool(ar_gran.search(ar))
    has_ar_gm = bool(ar_granma.search(ar))
    has_kr_gran = bool(kr_gran.search(kr))
    has_kr_gm = bool(kr_granma.search(kr))
    has_en_gran = bool(en_gran.search(en))
    has_en_gm = bool(en_granma.search(en))
    # Gran-name rows in source (KR uses 그란/동그란, or EN Gran without grandma wording)
    src_gran = has_kr_gran or (has_en_gran and not has_kr_gm and not has_en_gm)
    src_gm = has_kr_gm or has_en_gm
    rec = f"[{key}] KR={kr!r} EN={en!r} AR={ar!r}"
    if has_ar_gran or has_ar_gm or src_gran or src_gm or (('gran' in ar) if False else False):
        if src_gran and not src_gm:
            if has_ar_gran: buckets["A_gran_ok"].append(rec)
            elif has_ar_gm: buckets["B_gran_but_ar_grandma"].append(rec)
            else: buckets["F_other"].append("GRAN-SRC-NO-NAME " + rec)
        elif src_gm and not src_gran:
            if has_ar_gm: buckets["C_granma_en_kr"].append(rec)
            elif has_ar_gran: buckets["D_granma_but_ar_gran"].append(rec)
            else: buckets["F_other"].append("GRANDMA-SRC-CHECK " + rec)
        elif src_gran and src_gm:
            buckets["F_other"].append("BOTH-SRC " + rec)
        elif has_ar_gran:
            buckets["E_gran_ar_no_src"].append(rec)
        elif has_ar_gm:
            buckets["F_other"].append("AR-GRANDMA-NO-SRC " + rec)

for k in ["B_gran_but_ar_grandma", "D_granma_but_ar_gran", "E_gran_ar_no_src", "F_other", "A_gran_ok", "C_granma_en_kr"]:
    out.append(f"\n===== {k}: {len(buckets[k])} =====")
    out.extend(buckets[k])
open(os.path.join(ROOT, "work", "verify_gran.txt"), "w", encoding="utf-8").write("\n".join(out) + "\n")
print({k: len(v) for k, v in buckets.items()})
