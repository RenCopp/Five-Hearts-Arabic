# -*- coding: utf-8 -*-
import json, sys, re, collections, unicodedata
sys.stdout.reconfigure(encoding="utf-8")
inv = json.load(open("work/inventory.json", encoding="utf-8"))
ars = [e for e in inv if e.get("has_ar") and e["kind"] == "script"]

# 1. all words containing candidate stems
stems = {
    "yuman": "\u064a\u0648\u0645\u0627\u0646",
    "yuman_yeh": "\u064a\u0648\u0646\u0627\u0645",
    "yuman_alef": "\u064a\u0648\u0645\u0627\u0627\u0646",
    "eunbi": "\u0623\u0648\u0646",
    "eunbi_hamza": "\u0625\u064a\u0648\u0646",
    "eunbi_yeh": "\u064a\u0648\u0646\u0628",
    "seung": "\u0633\u064a\u0648\u0646\u063a",
    "seung2": "\u0633\u0648\u0646\u063a",
    "jung": "\u062c\u0648\u0646\u063a",
    "jung2": "\u062c\u0648\u0646\u062c",
    "ming": "\u0645\u064a\u0646\u063a",
    "ming2": "\u0645\u064a\u0646\u062c",
    "malsook": "\u0645\u0627\u0644",
    "gran": "\u063a\u0631\u0627\u0646",
}
for label, st in stems.items():
    words = collections.Counter()
    for e in ars:
        for m in re.finditer(r"[\u0600-\u06FF\u064B-\u065F]+", e["ar"]):
            w = m.group()
            if st in w and (label != "malsook" or w.startswith("\u0645\u0627\u0644\u0633") or w.startswith("\u0645\u0627\u0644\u0634") or w.startswith("\u0645\u0627\u0644\u0635") or w.startswith("\u0645\u0627\u0644\u0627")):
                words[w] += 1
    print("==", label, st)
    print("  ", sorted(words.items(), key=lambda kv: -kv[1])[:25])

# 2. all Latin tokens with counts, grouped by token
c = collections.Counter()
for e in ars:
    for m in re.finditer(r"[A-Za-z][A-Za-z0-9'\.\-\+]*", e["ar"]):
        c[m.group()] += 1
print("== LATIN TOKENS", len(c))
for w, n in c.most_common():
    print(f"  {n:3d} {w}")

# 3. rows with Latin tokens not in whitelist
wl = {"MBTI", "ENFJ", "ENFP", "ISFJ", "ISTP", "ENTJ", "ESTJ", "INTJ", "ESTP", "INFJ", "P", "J", "T", "F"}
print("== LATIN NON-WHITELIST ROWS")
for e in ars:
    toks = re.findall(r"[A-Za-z][A-Za-z0-9'\.\-\+]*", e["ar"])
    bad = [t for t in toks if t not in wl]
    if bad:
        print(f'  [{e["asset"]}#{e["pos"]}] idx={e["index"]} {bad} EN={e["en"][:90]!r} AR={e["ar"][:140]!r}')

# 4. chars outside basic Arabic + ASCII + newline
print("== NON BASIC CHARS")
cc = collections.Counter()
for e in ars:
    for ch in e["ar"]:
        o = ord(ch)
        if o < 128 or 0x0621 <= o <= 0x064A or ch in "\u060C\u061B\u061F":
            continue
        cc[ch] += 1
for ch, n in cc.most_common():
    print(f"  U+{ord(ch):04X} {unicodedata.name(ch, '?')} count={n}")

# 5. rows containing suspicious chars (tashkeel etc)
pat = re.compile("[\u0610-\u061A\u0640\u064B-\u065F\u0670\u06D6-\u06ED]")
cs = [e for e in ars if pat.search(e["ar"])]
print("== TASHKEEL/TATWEEL ROWS", len(cs))
for e in cs[:80]:
    print(f'  [{e["asset"]}#{e["pos"]}] {e["ar"][:120]!r}')
