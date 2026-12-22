# -*- coding: utf-8 -*-
"""Final subtitle review pass: export integrity + residual linguistic/mechanics flags."""
import csv, json, os, re, sys, xml.etree.ElementTree as ET
from collections import defaultdict, Counter
sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
OUT = open("work/final_subs_review.txt", "w", encoding="utf-8")
def P(*a):
    print(*a, file=OUT)

ds = json.load(open("build/ar_final_dataset.json", encoding="utf-8"))
def key(r):
    return f'{r["asset"]}#{r["pos"]}' if r["kind"] == "script" else f'STRING#{int(float(r["index"]))}'
rows = [r for r in ds if (r.get("ar") or "").strip()]

# ---------------- 1. export integrity
P("== EXPORT INTEGRITY")
timing_rows = list(csv.DictReader(open("subtitles/subtitle_timing.csv", encoding="utf-8")))
by_asset = defaultdict(list)
for tr in timing_rows:
    by_asset[tr["asset"]].append(tr)
P("timing rows:", len(timing_rows), "assets:", len(by_asset), "srt:", len(list(__import__("pathlib").Path("subtitles/srt").glob("*.srt"))),
  "vtt:", len(list(__import__("pathlib").Path("subtitles/vtt").glob("*.vtt"))), "ttml:", len(list(__import__("pathlib").Path("subtitles/ttml").glob("*.ttml"))))
bad = []
for asset, trs in by_asset.items():
    srt = open(f"subtitles/srt/{asset}.srt", encoding="utf-8").read()
    vtt = open(f"subtitles/vtt/{asset}.vtt", encoding="utf-8").read()
    ttml = open(f"subtitles/ttml/{asset}.ttml", encoding="utf-8").read()
    if srt.count(" --> ") != len(trs): bad.append((asset, "srt cue count"))
    if vtt.count(" --> ") != len(trs) or not vtt.startswith("WEBVTT"): bad.append((asset, "vtt"))
    if ttml.count("<p ") != len(trs): bad.append((asset, "ttml p count"))
    try:
        ET.fromstring(ttml)
    except Exception as e:
        bad.append((asset, f"ttml xml: {e}"))
    # verify text appears
    for tr in trs[:1]:
        t = tr["text"]
        if t and t not in srt: bad.append((asset, "srt text mismatch"))
P("export integrity problems:", len(bad), bad[:10])

# ---------------- 2. newline / line-break review
P("\n== NEWLINE MISMATCHES (EN has newline, AR does not)")
for r in rows:
    en, ar = r.get("en") or "", r.get("ar") or ""
    if en.count("\n") > ar.count("\n"):
        P(f"{key(r)} | EN-nl={en.count(chr(10))} AR-nl={ar.count(chr(10))} | EN={en[:90]!r} | AR={ar[:110]!r}")
P("\n== rows with >2 explicit newlines or weird breaks")
for r in rows:
    ar = r.get("ar") or ""
    if ar.count("\n") >= 2:
        P(f"{key(r)} | nl={ar.count(chr(10))} | {ar[:110]!r}")

# ---------------- 3. residual mechanics scan
def scan(label, pred, limit=40):
    hits = [r for r in rows if pred(r.get("en") or "", r.get("ar") or "")]
    P(f"\n== {label}: {len(hits)}")
    for r in hits[:limit]:
        P(f"{key(r)} | EN={(r.get('en') or '')[:85]!r} | AR={(r.get('ar') or '')[:100]!r}")

scan("interjection اه (no maddah)", lambda en, ar: re.search(r"(?:^|[\s\"'(])اه(?:[\s~،.!؟]|$)", ar) is not None)
scan("شئ", lambda en, ar: re.search(r"شئ(?![^\s])|شئ\b", ar) is not None)
scan("detached waw", lambda en, ar: re.search(r"(?:^|\s)و\s+[\u0621-\u064A]", ar) is not None)
scan("double space", lambda en, ar: "  " in ar)
scan("space before Arabic punct/!/./:", lambda en, ar: re.search(r"\s[،؛؟!.:]", ar) is not None)
scan("missing space after Arabic comma/semicolon/question", lambda en, ar: re.search(r"[،؛؟][^\s،؛؟.!:\"')\]\d]|$", ar) is not None or re.search(r"[،؛؟][\u0621-\u064A]", ar) is not None)
scan("ASCII ? , ; after Arabic letter", lambda en, ar: re.search(r"[\u0621-\u064A][,;?](?=\s|$)", ar) is not None or re.search(r"[\u0621-\u064A][,;](?=[\u0621-\u064A])", ar) is not None)
scan("leading/trailing whitespace", lambda en, ar: ar != ar.strip())
scan("curly quotes", lambda en, ar: re.search(r"[\u2018\u2019\u201C\u201D]", ar) is not None)
scan("ellipsis/dash chars", lambda en, ar: re.search(r"[\u2026\u2014\u2013]", ar) is not None)
scan("يمين for Right", lambda en, ar: "يمين" in ar and re.search(r"^\s*right\b", en.strip(), re.I) is not None)
scan("على ما يرام for Alright", lambda en, ar: "على ما يرام" in ar and re.search(r"alright|all right|okay|ok\b", en, re.I) is not None)
scan("وبفضل/من أجل review", lambda en, ar: "من أجل" in ar, limit=60)

# ---------------- 4. stutter & elongation review
STUTTER_EN_RE = re.compile(r"(?<![A-Za-z])([A-Za-z]{1,3})-([A-Za-z][A-Za-z']*)")
STUTTER_AR_RE = re.compile(r"(?:^|[\s\"'«(\[])([\u0621-\u064A]{1,3})-\s?([\u0621-\u064A]+)")
def en_stutters(en):
    out = []
    for m in STUTTER_EN_RE.finditer(en or ""):
        frag, word = m.group(1), m.group(2)
        if m.group(0).lower() == "d-pad":
            continue
        if (word.lower().startswith(frag.lower()) and len(frag) < len(word)) or (len(frag) == 1 and frag.isupper()):
            out.append(m.group(0))
    return out
P("\n== STUTTER RULE CHECK")
bad_st = []
for r in rows:
    en, ar = r.get("en") or "", r.get("ar") or ""
    es = en_stutters(en)
    if not es:
        continue
    ms = list(STUTTER_AR_RE.finditer(ar))
    ok = any((m.group(1)[0] == m.group(2)[0]) or (m.group(2).startswith("ال") and m.group(1)[0] == m.group(2)[2:3]) for m in ms)
    if not ok:
        bad_st.append((key(r), es, ar))
P("EN stutter rows failing rule:", len(bad_st))
for x in bad_st:
    P("  ", x)

P("\n== AR stutter tokens (manual sanity list)")
cnt = 0
for r in rows:
    ar = r.get("ar") or ""
    if re.search(r"(?:^|[\s\"'«(\[])[\u0621-\u064A]{1,3}-\s?[\u0621-\u064A]", ar):
        cnt += 1
        if cnt <= 80:
            P(f"{key(r)} | EN={(r.get('en') or '')[:80]!r} | AR={ar[:95]!r}")
P("total AR stutter rows:", cnt)

ELONG_RE = re.compile(r"([A-Za-z])\1{2,}")
P("\n== EN ELONGATION rows")
for r in rows:
    en, ar = r.get("en") or "", r.get("ar") or ""
    hits = [t for t in re.findall(r"[A-Za-z]+", en) if ELONG_RE.search(t)]
    if hits:
        P(f"{key(r)} | {hits} | EN={en[:80]!r} | AR={ar[:95]!r}")

# ---------------- 5. over-length captions
P("\n== OVER-LENGTH CAPTIONS (est wrapped lines > 2 OR chars > 84)")
for tr in timing_rows:
    if tr["over_2_lines"] == "yes" or int(tr["chars"]) > 84:
        P(f"{tr['asset']}#{tr['pos']} | chars={tr['chars']} est_lines={tr['est_wrapped_lines']} maxline={tr['max_line_chars']} dur={tr['duration_s']} | {tr['text'][:110]!r}")

# ---------------- 6. random subtitle sample (final text)
import random
random.seed(23)
P("\n== RANDOM FINAL SUBTITLE SAMPLE (40)")
for tr in random.sample(timing_rows, 40):
    r = next(x for x in ds if x["kind"] == "script" and x["asset"] == tr["asset"] and str(x["pos"]) == tr["pos"])
    P(f"{tr['asset']}#{tr['pos']} | EN={(r.get('en') or '')[:85]!r} | AR={(r.get('ar') or '')[:100]!r}")

OUT.close()
print("written work/final_subs_review.txt")
