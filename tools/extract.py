# -*- coding: utf-8 -*-
"""Extract all TextAssets from the game's resources.assets into source/raw/.

Some TextAssets share the same m_Name (currently OBJECT_100: the story script under
Scripts/Story/OBJECT_100 and the hotspot-position table under Scripts/ObjectPos/OBJECT_100).
The first occurrence keeps the plain <name>.json file; later occurrences with the same
name are written to source/raw_duplicates/<name>__<path_id>.json so no data is lost.
"""
import os, sys, json, hashlib, collections
import UnityPy

sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME_DATA = r"D:\SteamLibrary\steamapps\common\Five Hearts Under One Roof\MilkGame_Data"
RAW_DIR = os.path.join(ROOT, "source", "raw")
DUP_DIR = os.path.join(ROOT, "source", "raw_duplicates")
os.makedirs(RAW_DIR, exist_ok=True)
os.makedirs(DUP_DIR, exist_ok=True)


def main():
    for d in (RAW_DIR, DUP_DIR):
        for f in os.listdir(d):
            os.remove(os.path.join(d, f))
    env = UnityPy.load(os.path.join(GAME_DATA, "resources.assets"))
    seen = collections.defaultdict(list)
    meta = []
    for o in env.objects:
        if o.type.name != "TextAsset":
            continue
        d = o.read()
        raw = d.m_Script
        if isinstance(raw, str):
            raw = raw.encode("utf-8", "surrogatepass")
        text = raw.decode("utf-8-sig", "replace")
        name = d.m_Name
        if name in seen:
            fn = os.path.join(DUP_DIR, f"{name}__{o.path_id}.json")
            rel = os.path.join("raw_duplicates", f"{name}__{o.path_id}.json")
        else:
            fn = os.path.join(RAW_DIR, f"{name}.json")
            rel = os.path.join("raw", f"{name}.json")
        seen[name].append(o.path_id)
        with open(fn, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        meta.append({
            "name": name, "path_id": o.path_id, "chars": len(text), "file": rel,
            "sha1": hashlib.sha1(text.encode("utf-8")).hexdigest(),
            "json": text.lstrip()[:1] in "[{",
        })
    dups = {k: v for k, v in seen.items() if len(v) > 1}
    meta.sort(key=lambda m: m["name"])
    with open(os.path.join(ROOT, "source", "meta.json"), "w", encoding="utf-8") as f:
        json.dump({"duplicates": dups, "assets": meta}, f, ensure_ascii=False, indent=1)
    print("TextAssets:", len(meta), "unique:", len(set(m["name"] for m in meta)))
    print("duplicates:", dups)
    print("non-json:", [m["name"] for m in meta if not m["json"]])


if __name__ == "__main__":
    main()
