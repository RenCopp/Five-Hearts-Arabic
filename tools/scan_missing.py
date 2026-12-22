# -*- coding: utf-8 -*-
"""Targeted defect scanner for the chunks whose reviewer runs failed (scripts_03..06, strings_01)
plus global policy/consistency checks on the rebuilt dataset."""
import json, sys, re, glob, os, collections, random
sys.stdout.reconfigure(encoding="utf-8")
if "--out" in sys.argv:
    sys.stdout = open("work/scan_missing.txt", "w", encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

MISSING = {"scripts_03", "scripts_04", "scripts_05", "scripts_06", "strings_01"}
key_chunk = {}
for p in glob.glob("work/review/scripts_*.json") + glob.glob("work/review/strings_*.json"):
    c = json.load(open(p, encoding="utf-8"))
    cid = os.path.basename(p)[:-5]
    for r in c["rows"]:
        key_chunk[r["key"]] = cid
fixed_keys = set()
for p in glob.glob("work/review/fixes_*.json"):
    d = json.load(open(p, encoding="utf-8"))
    for f in d.get("fixes", []):
        fixed_keys.add(f["key"])

ds = json.load(open("build/ar_final_dataset.json", encoding="utf-8"))
def key(r):
    return f'{r["asset"]}#{r["pos"]}' if r["kind"] == "script" else f'STRING#{int(float(r["index"]))}'
rows = []
for r in ds:
    if not (r.get("ar") or "").strip():
        continue
    k = key(r)
    ch = key_chunk.get(k, "?")
    rows.append((k, ch, "MISSING" if ch in MISSING else "reviewed", r.get("en") or "", r.get("ar") or ""))

def scan(label, pred, limit=80, only_missing=True):
    hits = [x for x in rows if pred(x[0], x[1], x[2], x[3], x[4]) and (not only_missing or x[2] == "MISSING")]
    print(f"\n===== {label}: {len(hits)}" + ("" if only_missing else " (all rows)"))
    for k, ch, tag, en, ar in hits[:limit]:
        print(f"{k} [{tag}:{ch}] EN={en[:95]!r}\n      AR={ar[:110]!r}")
    return hits

# --- orthography / common errors
scan("interjection اه without maddah at start", lambda k, ch, t, en, ar: re.search(r"(?:^|[\s\"'(])اه(?:[\s~،.!؟]|$)", ar) is not None)
scan("شئ (should شيء)", lambda k, ch, t, en, ar: re.search(r"(?<![\u0621-\u064A])شئ(?![^\s])|شئ\b", ar) is not None)
scan("أنتي/انتي", lambda k, ch, t, en, ar: re.search(r"أنتي|انتي", ar) is not None)
scan("مسؤل/مسئول", lambda k, ch, t, en, ar: re.search(r"مسؤل|مسئول", ar) is not None)
scan("هاذا/هذة/لاكن/إنشاء الله", lambda k, ch, t, en, ar: re.search(r"هاذا|هذة|لاكن|إنشاء الله|بأذن", ar) is not None)
scan("الان without hamza (الان standalone)", lambda k, ch, t, en, ar: re.search(r"(?<![\u0621-\u064A])الان(?=[\s،.!؟]|$)", ar) is not None)
scan("double space / space before punct", lambda k, ch, t, en, ar: "  " in ar or re.search(r"\s[،؛؟!.:]", ar) is not None)
scan("detached waw", lambda k, ch, t, en, ar: re.search(r"(?:^|\s)و\s+[\u0621-\u064A]", ar) is not None)

# --- MT-literal / known error patterns
scan("أكثر مثل (more like)", lambda k, ch, t, en, ar: "أكثر مثل" in ar)
scan("شخصية شخصيتي", lambda k, ch, t, en, ar: "شخصية شخصيتي" in ar)
scan("أنا صلب", lambda k, ch, t, en, ar: "أنا صلب" in ar or "صلب 7" in ar)
scan("خارج الملعب", lambda k, ch, t, en, ar: "خارج الملعب" in ar)
scan("ملعب with non-stadium EN", lambda k, ch, t, en, ar: "ملعب" in ar and not re.search(r"stadium|field|court|pitch|ground|soccer|football|baseball|park|playground", en, re.I))
scan("حب الشباب", lambda k, ch, t, en, ar: "حب الشباب" in ar)
scan("بالفراشات", lambda k, ch, t, en, ar: "بالفراشات" in ar)
scan("مجرد مزاح (just kidding)", lambda k, ch, t, en, ar: "مجرد مزاح" in ar and re.search(r"kidding|joking", en, re.I) is not None)
scan("خذ ... مرة أخرى (take back)", lambda k, ch, t, en, ar: re.search(r"خذ(?:ها|ه|ي)? .{0,12}مرة أخرى", ar) is not None and re.search(r"\bback\b", en, re.I) is not None)
scan("يمين for Right agreement", lambda k, ch, t, en, ar: "يمين" in ar and re.search(r"^\s*right\b", en.strip(), re.I) is not None and not re.search(r"left|direction|turn", en, re.I))
scan("على ما يرام for Alright/OK", lambda k, ch, t, en, ar: "على ما يرام" in ar and re.search(r"alright|all right|okay|ok\b|fine\b", en, re.I) is not None)
scan("لا توجد طريقة", lambda k, ch, t, en, ar: "لا توجد طريقة" in ar or "لا توجد وسيلة" in ar)
scan("من أجل (literal for)", lambda k, ch, t, en, ar: "من أجل" in ar, limit=60)
scan("أستطبع", lambda k, ch, t, en, ar: "أستطبع" in ar or "أستطيع" in ar and False)
scan("متشابهين", lambda k, ch, t, en, ar: "متشابهين" in ar)
scan("خطوط when EN lines=script lines", lambda k, ch, t, en, ar: "الخطوط" in ar and re.search(r"lines?", en, re.I) is not None and re.search(r"practic|script|adlib|memory|deliver", en, re.I) is not None)
scan("figure EN", lambda k, ch, t, en, ar: re.search(r"\bfigure\b", en, re.I) is not None and ("شخصية" in ar or "شكل" in ar))
scan("crashing EN", lambda k, ch, t, en, ar: re.search(r"crash", en, re.I) is not None and "يتحطم" in ar)
scan("يا... standalone (Hey...)", lambda k, ch, t, en, ar: re.search(r"^\s*يا[.،…]*\s*$", ar) is not None)

# --- name / term variants (flexible)
scan("Yuman variants", lambda k, ch, t, en, ar: re.search(r"يو\s+مان|يو\s+مان|ي\s*و\s*م\s*ا\s*ن|يمان|يوماان|يونام|يو مين", ar) is not None and "يومان" not in ar)
scan("Eun-bi variants", lambda k, ch, t, en, ar: re.search(r"يون\s*بي|أون\s*بي|اون\s*بي|إيون|أونبي|اونبي|أون\s*بى", ar) is not None and "أون بي" not in ar)
scan("Oppa variants", lambda k, ch, t, en, ar: re.search(r"اوبا|أبا|أوبا|أبّا|اوبّا|أبّـا", ar) is not None and "أوبا" not in ar)
scan("Seung-yi variants", lambda k, ch, t, en, ar: re.search(r"سونغ|شيونغ|سيونغي|سيونغ\s*يي|سنغ", ar) is not None and "سيونغ يي" not in ar)
scan("Min-jung variants", lambda k, ch, t, en, ar: re.search(r"جونج|مين\s*جونغ|مينجونغ|مين\s*جونق", ar) is not None and "مين جونغ" not in ar)
scan("Mingming variants", lambda k, ch, t, en, ar: re.search(r"مينغ\s*مينغ|مينج\s*مينج|مينغمينغ|مينجمينج|مين\s*مينغ|مينغ\s*مينج", ar) is not None and "مينغ مينغ" not in ar)
scan("Mal-sook variants", lambda k, ch, t, en, ar: re.search(r"مالسوك|مال\s*سوك|مال\s*سوق|مالسوق", ar) is not None and "مال سوك" not in ar)
scan("Gran variants", lambda k, ch, t, en, ar: re.search(r"جران|غراند|غرين|جراند", ar) is not None and "غران" not in ar)
scan("forbidden idol translations", lambda k, ch, t, en, ar: re.search(r"(?<![\u0621-\u064A])صنم|أصنام|معبود", ar) is not None)
scan("Milk Girls Latin/other", lambda k, ch, t, en, ar: re.search(r"Milk|ميلك|جليز|جيرل", ar) is not None and "فرقة ميلك جيرلز" not in ar)
scan("Gangnam/Han River variants", lambda k, ch, t, en, ar: re.search(r"كانغنام|كنغنام|كانجنم|نهر\s+الهان|هان\s+ريفر|هانغ\s*كانغ", ar) is not None)
scan("Asian/other Latin leftovers", lambda k, ch, t, en, ar: re.search(r"يومان|مال سوك|مين جونغ|مينغ مينغ|غران", ar) is not None and re.search(r"\b(Yuman|Mal-sook|Min-jung|Mingming|Gran|Eun-bi|Seung-yi|Oppa|Gangnam|Namsan|NewJeans|Instagram|Netflix|Disney|Ramen|Sunbae|hikikomori)\b", ar) is not None)
scan("Manager Dong variants", lambda k, ch, t, en, ar: re.search(r"المدير\s*دون[جق]|المدير\s*دونغ|مدير\s+دونغ", ar) is not None and "المدير دونغ" not in ar)

# --- stutter check
STUTTER_EN_RE = re.compile(r"(?<![A-Za-z])([A-Za-z]{1,3})-([A-Za-z][A-Za-z']*)")
STUTTER_AR_RE = re.compile(r"(?:^|[\s\"'«(\[])([\u0621-\u064A]{1,3})-\s?([\u0621-\u064A]+)")
def stut(en):
    out = []
    for m in STUTTER_EN_RE.finditer(en or ""):
        frag, word = m.group(1), m.group(2)
        if m.group(0).lower() == "d-pad":
            continue
        if (word.lower().startswith(frag.lower()) and len(frag) < len(word)) or (len(frag) == 1 and frag.isupper()):
            out.append(m.group(0))
    return out
def bad_stut(k, ch, t, en, ar):
    es = stut(en)
    if not es:
        return False
    ms = list(STUTTER_AR_RE.finditer(ar))
    if not ms:
        return True
    for m in ms:
        frag, word = m.group(1), m.group(2)
        if frag[0] == word[0] or (word.startswith("ال") and frag[0] == word[2:3]):
            return False
    return True
scan("stutter bad/lost", bad_stut)

# --- Turkish/Arabic style double quotes check
scan("curly quotes", lambda k, ch, t, en, ar: re.search(r"[\u2018\u2019\u201C\u201D]", ar) is not None)
# --- repeated words
scan("repeated adjacent word", lambda k, ch, t, en, ar: re.search(r"(?<![\w\u0621-\u064A])([\u0621-\u064A]{2,})\s+\1(?![\w\u0621-\u064A])", ar) is not None, limit=40)
# --- len ratio outliers (missing or added meaning)
def ratio_short(k, ch, t, en, ar):
    if len(en) < 25: return False
    return len(ar.replace(" ", "")) / max(1, len(en.replace(" ", ""))) < 0.42
scan("AR very short (<0.42 ratio, EN>=25)", ratio_short, limit=80)
# --- same EN, inconsistent AR across missing chunks
by_en = collections.defaultdict(lambda: collections.defaultdict(list))
for k, ch, tag, en, ar in rows:
    n = re.sub(r"\s+", " ", en.strip()).lower()
    if not n: continue
    by_en[n][re.sub(r"\s+", " ", ar.strip())].append((k, tag, ch))
incons = []
for en, d in by_en.items():
    if len(d) > 1 and sum(len(v) for v in d.values()) > 1:
        # only report if at least one occurrence is in MISSING chunks
        if any(tag == "MISSING" for v in d.values() for (_, tag, _) in v):
            incons.append((en, d))
print(f"\n===== repeated EN with differing AR touching missing chunks: {len(incons)}")
for en, d in incons[:100]:
    print("EN:", en[:95])
    for ar, ks in list(d.items())[:4]:
        print("    ", ar[:90], "|", ", ".join(f"{k}({tag[0]})" for k, tag, _ in ks[:3]))

# --- random sample of missing rows for manual reading
random.seed(11)
miss = [x for x in rows if x[2] == "MISSING"]
print(f"\n===== MISSING rows total {len(miss)}; random sample 70")
for k, ch, tag, en, ar in random.sample(miss, 70):
    print(f"{k} [{ch}] EN={en[:90]!r}\n      AR={ar[:105]!r}")
