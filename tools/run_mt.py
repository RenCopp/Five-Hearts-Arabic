# -*- coding: utf-8 -*-
"""Run local MT on: (1) all missing entries, (2) all existing script entries (for screening)."""
import os, sys, json, time

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from mt import LocalMT  # noqa: E402

WORK = os.path.join(ROOT, "work")


def main():
    with open(os.path.join(WORK, "inventory.json"), encoding="utf-8") as f:
        entries = json.load(f)
    missing = [e for e in entries if not e["has_ar"] and e["en"].strip()]
    existing = [e for e in entries if e["has_ar"] and e["en"].strip()]
    print("missing:", len(missing), "existing:", len(existing))
    mt = LocalMT("hplt-game-en-ar-ct2")

    t0 = time.time()
    res_missing = mt.translate([e["en"] for e in missing], beam_size=4, batch=64)
    for e, (ar, sc) in zip(missing, res_missing):
        e["mt"] = ar
        e["mt_score"] = round(sc, 3)
    out_missing = [{k: e[k] for k in ("asset", "kind", "pos", "index", "en", "show", "hide", "mt", "mt_score")} for e in missing]
    with open(os.path.join(WORK, "mt_missing.json"), "w", encoding="utf-8") as f:
        json.dump(out_missing, f, ensure_ascii=False, indent=0)
    print("missing done", round(time.time() - t0, 1), "s")

    t0 = time.time()
    res_existing = mt.translate([e["en"] for e in existing], beam_size=2, batch=64)
    out_existing = []
    for e, (ar, sc) in zip(existing, res_existing):
        out_existing.append({"asset": e["asset"], "pos": e["pos"], "index": e["index"], "en": e["en"],
                             "ar": e["ar"], "mt": ar, "mt_score": round(sc, 3)})
    with open(os.path.join(WORK, "mt_existing.json"), "w", encoding="utf-8") as f:
        json.dump(out_existing, f, ensure_ascii=False, indent=0)
    print("existing done", round(time.time() - t0, 1), "s")


if __name__ == "__main__":
    main()
