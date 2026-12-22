# -*- coding: utf-8 -*-
import sys, json, re, collections
sys.stdout.reconfigure(encoding="utf-8")
ds = json.load(open("build/ar_final_dataset.json", encoding="utf-8"))
def key(r):
    return f'{r["asset"]}#{r["pos"]}' if r["kind"] == "script" else f'STRING#{int(float(r["index"]))}'
rows = [(key(r), r.get("en") or "", r.get("ar") or "") for r in ds if (r.get("en") or "").strip() and (r.get("ar") or "").strip()]
show_all = "--all" in sys.argv

def dump(name, items, limit=300):
    print(f"\n===== {name}: {len(items)}")
    for k, en, ar, extra in items[:limit]:
        print(f"{k} | {extra} | EN: {en[:100]!r}\n      AR: {ar[:110]!r}")

# 1. English elongation: a letter repeated 3+ times inside a word
elong = []
for k, en, ar in rows:
    toks = re.findall(r"[A-Za-z]+", en)
    hits = [t for t in toks if re.search(r"([A-Za-z])\1{2,}", t)]
    # ignore common laughter etc separately
    if hits:
        elong.append((k, en, ar, ",".join(hits)))
dump("EN elongation (3+ repeated letters)", elong, 200)

# 2. All hyphenated fragments in EN (1-3 letters, not names/compounds)
hyph = []
for k, en, ar in rows:
    ms = [m.group(0) for m in re.finditer(r"(?<![A-Za-z])([A-Za-z]{1,3})-([A-Za-z][A-Za-z']*)", en)]
    if ms:
        # keep if fragment is prefix of next word OR fragment is 1 letter OR fragment ends with repeated letter pattern
        keep = []
        for m in re.finditer(r"(?<![A-Za-z])([A-Za-z]{1,3})-([A-Za-z][A-Za-z']*)", en):
            a, b = m.group(1), m.group(2)
            if len(a) == 1 or b.lower().startswith(a.lower()):
                keep.append(m.group(0))
        if keep:
            hyph.append((k, en, ar, ",".join(keep)))
dump("EN hyphen fragments (1 letter or prefix)", hyph, 100)

# 3. Repeated punctuation intensity mismatch
def run(s, ch):
    return max([len(m.group(0)) for m in re.finditer(re.escape(ch) + r"+", s)] or [0])
punct = []
for k, en, ar in rows:
    e_ex, a_ex = run(en, "!"), run(ar, "!")
    e_q, a_q = run(en, "?") + run(en, "؟"), run(ar, "؟") + run(ar, "?")
    if (e_ex >= 2 and a_ex < e_ex) or (e_q >= 2 and a_q < e_q):
        punct.append((k, en, ar, f"! {e_ex}->{a_ex}, ? {e_q}->{a_q}"))
dump("Repeated !/? weakened (EN run > AR run)", punct, 120)

# 4. ALL-CAPS shouting words (3+ letters) in EN where AR has no ! / elongation
shout = []
for k, en, ar in rows:
    caps = re.findall(r"\b[A-Z]{3,}\b", en)
    if caps and not re.search(r"[!؟]{1,}|[اآوي]{3,}", ar):
        shout.append((k, en, ar, ",".join(caps[:4])))
dump("EN ALL-CAPS words", shout, 100)

# 5. Short interjection-only lines
interj = collections.defaultdict(list)
for k, en, ar in rows:
    e = re.sub(r"[\s!?.,~…\"'‘’“”()\-]+", " ", en).strip().lower()
    if len(e) <= 18 and not re.search(r"[a-z]{4,}\s+[a-z]{4,}", e):
        interj[e].append((k, ar))
print(f"\n===== short/interjection lines: {sum(len(v) for v in interj.values())} rows, {len(interj)} distinct EN")
for e in sorted(interj, key=lambda x: (-len(interj[x]), x)):
    if len(interj[e]) >= 1 and re.fullmatch(r"[a-z\s'\-~]*", e):
        vals = collections.Counter(a for _, a in interj[e])
        if len(e) <= 14:
            print(f"  {e!r} ({len(interj[e])}): " + " | ".join(f"{a} x{c}" for a, c in vals.most_common(4)))
