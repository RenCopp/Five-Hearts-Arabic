# -*- coding: utf-8 -*-
"""Generate a pseudo-localized (pseudo-loc) Arabic build for layout/truncation QA.

Transformation (applied to the FINAL Arabic text only; original game files are
never touched):
  * every Arabic word of 3+ letters gets tatweel (U+0640) inserted after every
    second letter, expanding rendered width by roughly 30-40 % (the standard
    pseudo-loc expansion target);
  * the whole string is wrapped in ASCII brackets `[ ... ]` so untranslated /
    clipped spots are easy to spot;
  * placeholders / tags / URLs are preserved verbatim and never expanded;
  * empty source rows stay empty.

Outputs:
  pseudo/pseudo_dataset.json      final rows + pseudo text
  pseudo/data/scripts/*.json      plugin-format runtime scripts (pseudo in ENGLISH)
  pseudo/data/strings_ar.json     plugin-format STRING array (pseudo in ARABIC)
  pseudo/pseudo_metrics.json      expansion statistics

To try the pseudo build in-game (optional, manual):
  1. Close the game.
  2. Rename plugin\\data to plugin\\data.ar_backup, copy pseudo\\data to plugin\\data.
  3. Deploy plugin\\dist and launch with FIVEHEARTS_FORCE_ARABIC=1.
  4. Screenshot menus/dialogue, then restore plugin\\data from the backup.
"""
import json, os, re, shutil, statistics, sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
os.chdir(ROOT)

SPLIT_RE = re.compile(r"(<[^>]*>|\{[^}]*\}|\[[^\]]*\]|https?://\S+|[$@#][A-Za-z0-9_]+)")
AR_WORD_RE = re.compile(r"[\u0621-\u064A]+")

def elongate_word(m):
    w = m.group(0)
    if len(w) <= 2:
        return w
    out = []
    for i, ch in enumerate(w):
        out.append(ch)
        if i % 2 == 1 and i < len(w) - 1 and ch != "\u0640":
            out.append("\u0640")
    return "".join(out)

def pseudo_text(s):
    if not s or not s.strip():
        return ""
    parts = SPLIT_RE.split(s)
    for i in range(0, len(parts), 2):
        parts[i] = AR_WORD_RE.sub(elongate_word, parts[i])
    return "[ " + "".join(parts) + " ]"

ds = json.load(open("build/ar_final_dataset.json", encoding="utf-8"))
ratios = []
pseudo_by_key = {}
pseudo_ds = []
for r in ds:
    ar = r.get("ar") or ""
    pt = pseudo_text(ar)
    if ar.strip():
        ratios.append(len(pt) / len(ar))
    row = dict(r)
    row["ar_pseudo"] = pt
    pseudo_ds.append(row)
    key = f'{r["asset"]}#{r["pos"]}' if r["kind"] == "script" else f'STRING#{int(float(r["index"]))}'
    pseudo_by_key[key] = pt

out = Path("pseudo")
if out.exists():
    shutil.rmtree(out)
(out / "data" / "scripts").mkdir(parents=True, exist_ok=True)
(out / "pseudo_dataset.json").write_text(json.dumps(pseudo_ds, ensure_ascii=False, separators=(",", ":")), encoding="utf-8", newline="\n")

# runtime script files (same format as plugin/data/scripts)
for sp in sorted(Path("plugin/data/scripts").glob("*.json")):
    arr = json.load(open(sp, encoding="utf-8"))
    asset = sp.stem
    changed = False
    for pos, item in enumerate(arr):
        script = item.get("SCRIPT")
        if not isinstance(script, dict):
            continue
        script.pop("ARABIC", None)
        pt = pseudo_by_key.get(f"{asset}#{pos}", "")
        if pt:
            script["ENGLISH"] = pt
            changed = True
    (out / "data" / "scripts" / sp.name).write_text(json.dumps(arr, ensure_ascii=False, separators=(",", ":")), encoding="utf-8", newline="\n")

# runtime STRING array (same synthetic format as plugin/data/strings_ar.json)
strs = json.load(open("plugin/data/strings_ar.json", encoding="utf-8"))
pseudo_strs = []
for it in strs:
    idx = int(float(it["INDEX"]))
    pt = pseudo_by_key.get(f"STRING#{idx}", "")
    pseudo_strs.append({"INDEX": it["INDEX"], "SCRIPT": {"ARABIC": pt}})
(out / "data" / "strings_ar.json").write_text(json.dumps(pseudo_strs, ensure_ascii=False, separators=(",", ":")), encoding="utf-8", newline="\n")

metrics = {
    "rows_nonempty": len(ratios),
    "expansion_mean": round(statistics.mean(ratios), 3),
    "expansion_median": round(statistics.median(ratios), 3),
    "expansion_min": round(min(ratios), 3),
    "expansion_max": round(max(ratios), 3),
    "script_files": len(list((out / "data" / "scripts").glob("*.json"))),
    "string_entries": len(pseudo_strs),
    "transform": "[ ... ] wrapping + tatweel insertion after every 2nd letter in Arabic words of 3+ letters; placeholders/tags/URLs preserved; empty rows stay empty",
    "known_limitation": "Tatweel is used only in this disposable pseudo-loc stress build, never in the real localization (project no-tatweel rule).",
}
(out / "pseudo_metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
print(json.dumps({k: metrics[k] for k in ("rows_nonempty", "expansion_mean", "expansion_median", "expansion_min", "expansion_max", "script_files", "string_entries")}, indent=1))
