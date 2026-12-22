# -*- coding: utf-8 -*-
"""Build a unified inventory of every translatable entry."""
import os, sys, json, collections

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "source", "raw")
WORK = os.path.join(ROOT, "work")

LANGS = ["KOREAN", "ENGLISH", "CHINESE_SIMPLIFIED", "CHINESE_TRADITIONAL", "JAPANESE", "INDONESIAN",
         "PORTUGUESE", "RUSSIAN", "FRENCH", "THAI", "GERMAN", "SPANISH", "VIETNAMESE", "ITALIAN",
         "TURKISH", "POLISH", "UKRAINIAN", "MALAY", "TAGALOG", "ARABIC"]


def load_raw():
    out = {}
    for fn in sorted(os.listdir(RAW)):
        if not fn.endswith(".json"):
            continue
        name = fn[:-5]
        with open(os.path.join(RAW, fn), encoding="utf-8") as f:
            txt = f.read()
        try:
            out[name] = json.loads(txt)
        except Exception:
            out[name] = txt
    return out


def get_ar(sc):
    v = sc.get("ARABIC")
    return v if isinstance(v, str) else None


def main():
    raw = load_raw()
    entries = []
    stats = {}
    string_keys = collections.Counter()
    other_keys = collections.defaultdict(collections.Counter)
    dup_index = []
    for name, data in raw.items():
        if not isinstance(data, list) or not data or not isinstance(data[0], dict):
            continue
        first_keys = set()
        for it in data:
            if isinstance(it, dict):
                first_keys |= set(it.keys())
        other_keys[name] = collections.Counter({k: sum(1 for it in data if isinstance(it, dict) and k in it) for k in first_keys})
        if "SCRIPT" not in first_keys and name != "STRING":
            continue
        seen_idx = set()
        n = 0
        missing_ar = 0
        for pos, it in enumerate(data):
            if not isinstance(it, dict):
                continue
            sc = it.get("SCRIPT")
            if not isinstance(sc, dict):
                continue
            idx = it.get("INDEX")
            key = (name, idx)
            # duplicate INDEX detection
            idkey = json.dumps(idx)
            if idkey in seen_idx:
                dup_index.append((name, pos, idx))
            seen_idx.add(idkey)
            en = sc.get("ENGLISH") if isinstance(sc.get("ENGLISH"), str) else ""
            ar = get_ar(sc)
            tm = it.get("TIME") if isinstance(it.get("TIME"), dict) else None
            kind = "string" if name == "STRING" else "script"
            if kind == "string":
                for k in sc.keys():
                    string_keys[k] += 1
            e = {
                "asset": name, "kind": kind, "pos": pos, "index": idx,
                "en": en, "ar": ar,
                "show": tm.get("SHOW") if tm else None, "hide": tm.get("HIDE") if tm else None,
                "has_ar": bool(ar and ar.strip()),
                "langs": sorted(sc.keys()),
            }
            entries.append(e)
            n += 1
            if not (ar and ar.strip()):
                missing_ar += 1
        stats[name] = {"entries": n, "missing_ar": missing_ar}

    # STRING stats
    sc_entries = [e for e in entries if e["kind"] == "script"]
    st_entries = [e for e in entries if e["kind"] == "string"]
    summary = {
        "script_assets": len([k for k, v in stats.items() if k != "STRING"]),
        "script_entries": len(sc_entries),
        "script_with_ar": sum(1 for e in sc_entries if e["has_ar"]),
        "script_missing_ar": sum(1 for e in sc_entries if not e["has_ar"]),
        "string_entries": len(st_entries),
        "string_with_ar": sum(1 for e in st_entries if e["has_ar"]),
        "string_missing_ar": sum(1 for e in st_entries if not e["has_ar"]),
        "string_script_langs": dict(string_keys),
        "dup_index": dup_index[:50],
        "dup_index_count": len(dup_index),
        "string_en_chars": sum(len(e["en"]) for e in st_entries),
        "string_ar_chars": sum(len(e["ar"] or "") for e in st_entries),
        "script_en_chars": sum(len(e["en"]) for e in sc_entries if not e["has_ar"]),
    }
    with open(os.path.join(WORK, "inventory.json"), "w", encoding="utf-8") as f:
        json.dump(entries, f, ensure_ascii=False, indent=0)
    with open(os.path.join(WORK, "summary.json"), "w", encoding="utf-8") as f:
        json.dump({"summary": summary, "stats": stats, "other_keys": {k: dict(v) for k, v in other_keys.items() if k not in ("STRING",)}}, f, ensure_ascii=False, indent=1)
    print(json.dumps(summary, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
