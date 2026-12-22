# -*- coding: utf-8 -*-
import sys, json, re
sys.stdout.reconfigure(encoding="utf-8")
ds = json.load(open("build/ar_final_dataset.json", encoding="utf-8"))
def key(r):
    return f'{r["asset"]}#{r["pos"]}' if r["kind"] == "script" else f'STRING#{int(float(r["index"]))}'
rows = [(key(r), r.get("en") or "", r.get("ar") or "") for r in ds if (r.get("en") or "").strip()]

# English stutter: fragment 1-3 letters + hyphen + word starting with same fragment (case-insensitive)
stut_re = re.compile(r"(?<![A-Za-z])([A-Za-z]{1,3})-([A-Za-z][A-Za-z']*)")
stutters = []
for k, en, ar in rows:
    for m in stut_re.finditer(en):
        frag, word = m.group(1), m.group(2)
        if word.lower().startswith(frag.lower()) and len(frag) < len(word):
            if frag.lower() in ("mal", "min", "yu", "go", "jo", "eun", "seung", "park", "dong", "five", "anti", "x", "t", "e"):
                # still include, we'll manually filter names
                pass
            stutters.append((k, m.group(0), en, ar))
            break
print("== English hyphenated stutters (fragment matches word):", len(stutters))
for k, m, en, ar in stutters:
    print(f"{k} | {m!r} | EN: {en[:100]!r}\n      AR: {ar[:110]!r}")

# Arabic hyphenated cut patterns in AR: letter(s) + hyphen at start of a word/sentence
ar_hyp = []
for k, en, ar in rows:
    if re.search(r"(?:^|\s|['\"])([\u0600-\u06FF]{1,3})-", ar) and " - " not in ar and " -" not in ar:
        ar_hyp.append((k, en, ar))
print("\n== Arabic rows with letter-hyphen token (no spaced dash):", len(ar_hyp))
for k, en, ar in ar_hyp[:80]:
    print(f"{k} | EN: {en[:95]!r}\n      AR: {ar[:105]!r}")
