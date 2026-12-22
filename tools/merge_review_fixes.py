# -*- coding: utf-8 -*-
"""Merge overhaul-review fixes (work/review/fixes_*.json) into the build inputs.

Script fixes -> work/lqa_fixes.json
String fixes -> work/lqa_string_fixes.json (existing MBTI entries are protected)

Validates every proposed fix before accepting it; rejected fixes are reported.
"""
import glob, json, os, re, sys, unicodedata, shutil, collections

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

DRY = "--dry-run" in sys.argv
REVIEW = os.path.join("work", "review")

DIACRITIC_RE = re.compile("[\u0610-\u061A\u0640\u064B-\u065F\u0670\u06D6-\u06ED]")
ZW_RE = re.compile("[\u200B-\u200F\u202A-\u202E\u2066-\u2069\uFEFF]")
ARABIC_INDIC_RE = re.compile("[\u0660-\u0669\u06F0-\u06F9]")
PLACEHOLDER_RE = re.compile(r"\{[^}]*\}|<[^>]*>|\[[^\]]*\]")
TAG_RE = re.compile(r"<[^>]*>|\{[^}]*\}")
STUTTER_EN_RE = re.compile(r"(?<![A-Za-z])([A-Za-z]{1,3})-([A-Za-z][A-Za-z']*)")
STUTTER_AR_RE = re.compile(r"(?:^|[\s\"'«(\[])([\u0621-\u064A]{1,3})-\s?([\u0621-\u064A]+)")

# MBTI strings are user-mandated wording; protect them from accidental overwrite
PROTECTED_STRING_KEYS = {
    "1002", "22810", "22820", "1102", "1202", "1302", "1402", "1502",
    "22911", "22912", "22913", "22914", "22921", "22922", "22923", "22924",
}

def load(p):
    with open(p, encoding="utf-8-sig") as f:
        return json.load(f)

def dump(p, obj):
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)

def en_stutter(en):
    for m in STUTTER_EN_RE.finditer(en or ""):
        frag, word = m.group(1), m.group(2)
        if m.group(0).lower() == "d-pad":
            continue
        if word.lower().startswith(frag.lower()) and len(frag) < len(word):
            return m.group(0)
        if len(frag) == 1 and frag.isupper():
            return m.group(0)
    return None

def ar_stutter_ok(ar, en):
    """If EN has a cut-word stutter, AR must keep a matching cut-word stutter."""
    enst = en_stutter(en)
    if not enst:
        return None
    ms = list(STUTTER_AR_RE.finditer(ar or ""))
    if not ms:
        return f"EN stutter {enst!r} lost in AR"
    ok = False
    detail = []
    for m in ms:
        frag, word = m.group(1), m.group(2)
        # same first letter; also accept definite article forms: ا-العمل / ع-العمل
        same = frag[0] == word[0] or (word.startswith("ال") and frag[0] == word[2:3])
        detail.append(f"{frag}-{word}")
        if same:
            ok = True
    if not ok:
        return f"EN stutter {enst!r} -> AR has {', '.join(detail)} (letter mismatch)"
    return None

def validate_fix(chunk_row, fix):
    """Return list of hard errors and list of soft warnings."""
    errs, warns = [], []
    en = chunk_row.get("en") or ""
    old = chunk_row.get("ar") or ""
    ar = fix.get("ar")
    if not isinstance(ar, str) or not ar.strip():
        return ["empty ar"], warns
    if ar == old:
        errs.append("ar identical to current text")
    if unicodedata.normalize("NFC", ar) != ar:
        errs.append("not NFC")
    if DIACRITIC_RE.search(ar):
        errs.append("contains diacritics/tatweel")
    if ZW_RE.search(ar):
        errs.append("contains zero-width/bidi control chars")
    if ARABIC_INDIC_RE.search(ar):
        errs.append("contains Arabic-Indic digits")
    for name, rx in (("placeholder", re.compile(r"\{[^}]*\}")), ("tag", re.compile(r"<[^>]*>"))):
        if sorted(rx.findall(en)) != sorted(rx.findall(ar)):
            errs.append(f"{name} mismatch EN={sorted(rx.findall(en))} AR={sorted(rx.findall(ar))}")
    en_br = re.findall(r"\[[^\]]*\]", en)
    ar_br = re.findall(r"\[[^\]]*\]", ar)
    if len(en_br) != len(ar_br):
        errs.append(f"bracket segment count mismatch EN={len(en_br)} AR={len(ar_br)}")
    if en.count("\n") != ar.count("\n"):
        warns.append(f"newline count EN={en.count(chr(10))} AR={ar.count(chr(10))}")
    en_digits = re.findall(r"\d+", en)
    ar_digits = re.findall(r"\d+", ar)
    if en_digits != ar_digits:
        warns.append(f"digit sequences differ EN={en_digits} AR={ar_digits}")
    if fix.get("severity") not in ("critical", "major", "minor"):
        errs.append(f"bad severity {fix.get('severity')!r}")
    if not fix.get("issue_type"):
        errs.append("missing issue_type")
    if not fix.get("comment"):
        errs.append("missing comment")
    return errs, warns

script_fixes = load("work/lqa_fixes.json")
string_fixes = load("work/lqa_string_fixes.json")
if not os.path.exists("work/lqa_fixes.pre_review.json"):
    dump("work/lqa_fixes.pre_review.json", script_fixes)
if not os.path.exists("work/lqa_string_fixes.pre_review.json"):
    dump("work/lqa_string_fixes.pre_review.json", string_fixes)

report = {"chunks": {}, "accepted_scripts": 0, "accepted_strings": 0, "protected_skips": [],
          "rejected": [], "warnings": [], "stutter_remaining": []}

accepted_by_key = {}
_fix_paths = glob.glob(os.path.join(REVIEW, "fixes_*.json"))
_fix_paths.sort(key=lambda p: (os.path.basename(p) == "fixes_manual.json", p))
for cpath in _fix_paths:
    data = load(cpath)
    chunk_id = data.get("chunk") or os.path.basename(cpath)[len("fixes_"):-5]
    chunk = load(os.path.join(REVIEW, chunk_id + ".json"))
    rows = {r["key"]: r for r in chunk["rows"]}
    chunk_stats = {"reviewed_claimed": data.get("reviewed"), "rows_in_chunk": len(rows),
                   "fixes_reported": len(data.get("fixes") or []), "accepted": 0, "rejected": 0, "by_severity": {}}
    for fix in data.get("fixes") or []:
        key = fix.get("key")
        if key not in rows:
            report["rejected"].append((chunk_id, key, ["key not in chunk"]))
            chunk_stats["rejected"] += 1
            continue
        errs, warns = validate_fix(rows[key], fix)
        if errs:
            report["rejected"].append((chunk_id, key, errs))
            chunk_stats["rejected"] += 1
            continue
        for w in warns:
            report["warnings"].append((key, w))
        entry = {"ar": fix["ar"], "issue_type": fix["issue_type"], "severity": fix["severity"],
                 "comment": fix.get("comment") or ""}
        if key.startswith("STRING#"):
            idx = key.split("#", 1)[1]
            if idx in PROTECTED_STRING_KEYS:
                report["protected_skips"].append((chunk_id, key, fix["ar"]))
                chunk_stats["rejected"] += 1
                continue
            old_entry = string_fixes.get(idx)
            if old_entry:
                entry["comment"] = f"[review:overrides earlier LQA fix] {entry['comment']}"
            string_fixes[idx] = entry
            report["accepted_strings"] += 1
        else:
            old_entry = script_fixes.get(key)
            if old_entry:
                entry["comment"] = f"[review:supersedes earlier fix] {entry['comment']}"
            script_fixes[key] = entry
            report["accepted_scripts"] += 1
        accepted_by_key[key] = (fix["ar"], chunk_id, fix["severity"])
        chunk_stats["accepted"] += 1
        sev = fix["severity"]
        chunk_stats["by_severity"][sev] = chunk_stats["by_severity"].get(sev, 0) + 1
    report["chunks"][chunk_id] = chunk_stats

# check stutter rule against the effective final text for every EN stutter row
ds = load("build/ar_final_dataset.json")
for r in ds:
    en = r.get("en") or ""
    if not en_stutter(en):
        continue
    key = f'{r["asset"]}#{r["pos"]}' if r["kind"] == "script" else f'STRING#{int(float(r["index"]))}'
    if key in accepted_by_key:
        ar = accepted_by_key[key][0]
    elif r["kind"] == "string":
        idx = key.split("#", 1)[1]
        ar = string_fixes.get(idx, {}).get("ar") if idx in string_fixes else (r.get("ar") or "")
    else:
        ar = script_fixes.get(key, {}).get("ar", r.get("ar") or "")
    problem = ar_stutter_ok(ar or "", en)
    if problem:
        report["stutter_remaining"].append((key, en, ar, problem))

if not DRY:
    dump("work/lqa_fixes.json", script_fixes)
    dump("work/lqa_string_fixes.json", string_fixes)
dump(os.path.join(REVIEW, "merge_report.json"), report)

print("DRY RUN" if DRY else "MERGED")
for cid, st in report["chunks"].items():
    print(f"  {cid}: claimed={st['reviewed_claimed']} rows={st['rows_in_chunk']} fixes={st['fixes_reported']} accepted={st['accepted']} rejected={st['rejected']} sev={st['by_severity']}")
print("accepted scripts:", report["accepted_scripts"], "accepted strings:", report["accepted_strings"])
print("total lqa_fixes:", len(script_fixes), "lqa_string_fixes:", len(string_fixes))
print("\nREJECTED:", len(report["rejected"]))
for cid, key, errs in report["rejected"][:60]:
    print("  ", cid, key, "|", "; ".join(errs))
print("\nPROTECTED SKIPS:", len(report["protected_skips"]))
for cid, key, ar in report["protected_skips"]:
    print("  ", cid, key, "|", ar)
print("\nWARNINGS:", len(report["warnings"]))
for key, w in report["warnings"][:60]:
    print("  ", key, "|", w)
print("\nSTUTTER CHECK REMAINING:", len(report["stutter_remaining"]))
for key, en, ar, problem in report["stutter_remaining"]:
    print("  ", key, "|", problem)
    print("      EN:", en[:90])
    print("      AR:", (ar or "")[:90])
