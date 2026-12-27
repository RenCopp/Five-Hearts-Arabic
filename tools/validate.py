# -*- coding: utf-8 -*-
"""Independent validation of Five Hearts Under One Roof Arabic deliverables.

Checks encoding/policy rules, parity with English source, resource integrity,
plugin runtime data integrity, TMX/CSV well-formedness, glossary rules and
coverage. Exits non-zero when a hard check fails.
"""
import csv, hashlib, json, math, os, re, sys, unicodedata, xml.etree.ElementTree as ET
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
os.chdir(ROOT)
if "--out" in sys.argv:
    Path("reports").mkdir(exist_ok=True)
    sys.stdout = open("reports/validate_report.txt", "w", encoding="utf-8", newline="\n")

FAILS = []
WARNS = []
def fail(msg):
    FAILS.append(msg)
def warn(msg):
    WARNS.append(msg)

def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)

# ------------------------------------------------------------------ policy constants
DIACRITIC_RE = re.compile("[\u0610-\u061A\u0640\u064B-\u065F\u0670\u06D6-\u06ED]")
ZW_RE = re.compile("[\u200B-\u200F\u202A-\u202E\u2066-\u2069\uFEFF]")
ARABIC_INDIC_RE = re.compile("[\u0660-\u0669\u06F0-\u06F9]")
NONSTD_PUNCT_RE = re.compile("[\u2026\u2014\u2013]")
CJK_RE = re.compile("[\u3040-\u30FF\u4E00-\u9FFF\uAC00-\uD7AF]")
LATIN_TOKEN_RE = re.compile(r"[A-Za-z][A-Za-z0-9'\.\-]*")
TAG_RE = re.compile(r"<[^>]+>|\{[0-9A-Za-z_]+\}")
DIGITS_RE = re.compile(r"\d+")
MBTI_CODES = {"ENFJ", "ENFP", "ISFJ", "ISTP", "ENTJ", "ESTJ", "INTJ", "ESTP", "INFJ", "INFP", "ISFP", "ESFJ", "ESFP", "ENTP", "ISTJ", "INTP"}
ALLOW_LATIN = {"MBTI", "ENFJ", "ENFP", "ISFJ", "ISTP", "ENTJ", "ESTJ", "INTJ", "ESTP", "INFJ", "INFP", "ISFP", "ESFJ", "ESFP", "ENTP", "ISTJ",
               "INTP", "P", "J", "T", "F", "OnlyMilk", "D", "CD", "SNS", "BF", "TV", "PC", "OK", "QR", "DJ", "SFX", "BGM", "ID", "F"}
HANGUL_ALLOWED = {"ㅠㅠ"}
ALLOW_IDENTICAL_INDEX = set(str(x) for x in range(5100, 5119)) | {str(x) for x in (
    5202, 5204, 5206, 5208, 5212, 5222, 5223, 5224, 5225, 5226, 5230, 5231, 5232, 5233, 5234, 5252, 5253, 5254, 5255,
    5302, 11702, 11703, 11704)}
EMPTY_EN_KEYS = {"ALBUM_2007#22", "ENDING_9_09_2_0#49", "SELECT_5_13_0_3#8"}
# Reviewed EN-digit idiom rows (numbers expressed as Arabic ordinals/words). Any
# other digit-parity flag is a hard failure until reviewed.
REVIEWED_DIGIT_IDIOMS = {
    "ALBUM_2006#54", "ALBUM_2006#64", "ALBUM_2404#20", "CHAT_SCRIPT_3#1", "CHAT_SCRIPT_3#11",
    "CHAT_SCRIPT_3#13", "CHAT_SCRIPT_5#0", "CHAT_SCRIPT_99#1", "CHAT_SCRIPT_99#11", "EPISODE_1_16_0_0#1",
    "EPISODE_2_30_2_0#7", "OBJECT_204#5", "SELECT_1_15_0_1#0", "SELECT_1_15_0_2#0", "SELECT_2_04_0_4#3",
    "STRING#11501", "STRING#11502",
}

def key_of(r):
    return f'{r["asset"]}#{r["pos"]}' if r["kind"] == "script" else f'STRING#{int(float(r["index"]))}'

def latin_tokens(s):
    s = re.sub(r"T\.T|:D|:\)|:\(|;\)|ㅠㅠ", "", s)
    out = []
    for m in LATIN_TOKEN_RE.finditer(s):
        tok = m.group().rstrip(".")
        if tok and tok not in ALLOW_LATIN:
            out.append(tok)
    return out

# ------------------------------------------------------------------ 1. final dataset
ds = load("build/ar_final_dataset.json")
print("dataset rows:", len(ds), "scripts:", sum(1 for r in ds if r["kind"] == "script"),
      "strings:", sum(1 for r in ds if r["kind"] == "string"))
rows_by_key = {key_of(r): r for r in ds}
if len(rows_by_key) != len(ds):
    fail("duplicate row keys in final dataset")

flag_count = 0
policy_counts = {}
def bump(name):
    policy_counts[name] = policy_counts.get(name, 0) + 1

for r in ds:
    k = key_of(r)
    en, ar = r.get("en") or "", r.get("ar") or ""
    ident = str(int(float(r["index"]))) if r["kind"] == "string" and r.get("index") is not None else None
    if ident in ALLOW_IDENTICAL_INDEX:
        if en.strip() and not ar.strip():
            fail(f"{k}: missing AR for identical-allowed string")
        if ar and unicodedata.normalize("NFC", ar) != ar:
            fail(f"{k}: not NFC")
        continue
    if en.strip() and not ar.strip():
        fail(f"{k}: missing AR for non-empty EN")
        continue
    if not en.strip() and ar.strip():
        fail(f"{k}: AR present on empty EN")
    if not en.strip() and not ar.strip():
        if r["kind"] == "script" and k not in EMPTY_EN_KEYS:
            warn(f"{k}: both EN and AR empty (not in known list)")
        continue
    if k in EMPTY_EN_KEYS:
        fail(f"{k}: expected empty EN/AR but has text")
    # encoding / policy
    if ar != unicodedata.normalize("NFC", ar): fail(f"{k}: not NFC"); bump("not_nfc")
    if DIACRITIC_RE.search(ar): fail(f"{k}: diacritics/tatweel present"); bump("diacritics")
    if ZW_RE.search(ar): fail(f"{k}: zero-width/bidi control chars"); bump("zero_width")
    if ARABIC_INDIC_RE.search(ar): fail(f"{k}: Arabic-Indic digits"); bump("arabic_indic_digits")
    if NONSTD_PUNCT_RE.search(ar): fail(f"{k}: nonstandard punctuation …/—/–"); bump("nonstandard_punct")
    if CJK_RE.search(ar):
        found = set(CJK_RE.findall(ar))
        bad = [c for c in found if c not in HANGUL_ALLOWED or c not in en]
        if bad: fail(f"{k}: CJK leftover {bad}"); bump("cjk")
    self_mbti = ar.strip() == en.strip() and en.strip() in MBTI_CODES
    if not self_mbti:
        toks = latin_tokens(ar)
        if toks: fail(f"{k}: Latin token(s) {sorted(set(toks))}"); bump("latin")
    if ar.count("\n") != en.count("\n") and "\n" in ar:
        fail(f"{k}: newline count {en.count(chr(10))} -> {ar.count(chr(10))}"); bump("newline")
    if sorted(TAG_RE.findall(en)) != sorted(TAG_RE.findall(ar)):
        fail(f"{k}: tag/placeholder mismatch EN={TAG_RE.findall(en)} AR={TAG_RE.findall(ar)}"); bump("tags")
    en_nums, ar_nums = DIGITS_RE.findall(en), DIGITS_RE.findall(ar)
    if sorted(en_nums) != sorted(ar_nums):
        if k in REVIEWED_DIGIT_IDIOMS:
            bump("digit_idiom_reviewed")
        else:
            fail(f"{k}: unreviewed digit parity flag EN={en_nums} AR={ar_nums}")
            bump("digits_new")
        flag_count += 1
    if ar != ar.strip():
        fail(f"{k}: leading/trailing whitespace")
    if "  " in ar:
        fail(f"{k}: double space")
    if re.search(r"(?:^|\s)و\s+[\u0621-\u064A]", ar):
        fail(f"{k}: detached waw 'و '")
        bump("detached_waw")

print("digit-parity flagged rows:", flag_count, "(reviewed idioms:", len(REVIEWED_DIGIT_IDIOMS), ")")
print("policy counters:", policy_counts)
for k in sorted(REVIEWED_DIGIT_IDIOMS - {x for x in rows_by_key if sorted(DIGITS_RE.findall(rows_by_key[x].get("en") or "")) != sorted(DIGITS_RE.findall(rows_by_key[x].get("ar") or ""))}):
    warn(f"reviewed digit idiom {k} no longer flagged (fine if numbers were added/removed by a review fix)")

# ------------------------------------------------------------------ 2. script resources
def script_files(dirpath):
    return sorted(p.name for p in Path(dirpath).glob("*.json"))

build_assets = script_files("build/ar/scripts")
plugin_assets = script_files("plugin/data/scripts")
if len(build_assets) != 512: fail(f"build/ar/scripts has {len(build_assets)} files, expected 512")
if build_assets != plugin_assets: fail("build/ar/scripts and plugin/data/scripts file lists differ")
print("script assets: build", len(build_assets), "plugin", len(plugin_assets))

# verify all raw script assets are covered
raw_assets = sorted(p.name for p in Path("source/raw").glob("*.json") if p.name not in ("STRING.json",))
ds_assets = sorted({r["asset"] for r in ds if r["kind"] == "script"})
if sorted(a + ".json" for a in ds_assets) != build_assets:
    fail("script asset set in dataset != written resources")

mismatch_build = mismatch_rt = az_in_rt = 0
for fname in build_assets:
    asset = fname[:-5]
    b = load(f"build/ar/scripts/{fname}")
    p = load(f"plugin/data/scripts/{fname}")
    if not isinstance(b, list) or not isinstance(p, list) or len(b) != len(p):
        fail(f"{asset}: resource shape mismatch"); continue
    for pos, (bi, pi) in enumerate(zip(b, p)):
        k = f"{asset}#{pos}"
        want = rows_by_key[k]["ar"] if k in rows_by_key else ""
        bs = (bi.get("SCRIPT") or {})
        ps = (pi.get("SCRIPT") or {})
        if "ARABIC" in ps: az_in_rt += 1
        if want:
            if bs.get("ARABIC") != want: mismatch_build += 1
            if ps.get("ENGLISH") != want: mismatch_rt += 1
        else:
            if "ARABIC" in bs: fail(f"{k}: ARABIC written for empty row")
if mismatch_build: fail(f"build script resources: {mismatch_build} rows differ from dataset")
if mismatch_rt: fail(f"plugin runtime script JSON: {mismatch_rt} rows differ from dataset")
if az_in_rt: fail(f"plugin runtime script JSON still contains ARABIC key in {az_in_rt} items")
print("script resource cross-check done")

# ------------------------------------------------------------------ 3. STRING resources
string_raw = load("build/ar/STRING.json")
plugin_str = load("plugin/data/strings_ar.json")
string_ds = {int(float(r["index"])): r["ar"] for r in ds if r["kind"] == "string"}
raw_ar = {}
raw_no_script = []
for it in string_raw:
    idx = int(float(it["INDEX"]))
    if "SCRIPT" not in it or not it["SCRIPT"]:
        raw_no_script.append(idx); continue
    if "ARABIC" in it["SCRIPT"]:
        raw_ar[idx] = it["SCRIPT"]["ARABIC"]
    if idx != 5119 and "ENGLISH" not in it["SCRIPT"]:
        fail(f"STRING {idx}: ENGLISH removed from build resource")
plugin_ar = {int(float(it["INDEX"])): it["SCRIPT"].get("ARABIC") for it in plugin_str if isinstance(it.get("SCRIPT"), dict)}
print("STRING build entries:", len(string_raw), "with ARABIC:", len(raw_ar), "plugin entries:", len(plugin_str))
if 5119 not in raw_ar or raw_ar[5119] != "العربية": fail("STRING 5119 Arabic label missing/wrong")
if plugin_ar.get(5119) != "العربية": fail("plugin STRING 5119 missing/wrong")
for idx, ar in raw_ar.items():
    if idx == 5119:
        continue
    if idx not in string_ds: fail(f"STRING {idx}: in resource but not dataset"); continue
    if string_ds[idx] != ar: fail(f"STRING {idx}: build resource != dataset")
    if plugin_ar.get(idx) != ar: fail(f"STRING {idx}: plugin data != dataset")
for idx in string_ds:
    if idx not in raw_ar: fail(f"STRING {idx}: dataset row missing from build resource")
if sorted(plugin_ar) != sorted(raw_ar): fail("plugin strings_ar.json index set != build STRING ARABIC set")
if 61710 in raw_ar or 61710 in plugin_ar: fail("STRING 61710 should have no Arabic payload")
if len(raw_no_script) != 1 or raw_no_script[0] != 61710: warn(f"STRING entries without SCRIPT: {raw_no_script}")

# ------------------------------------------------------------------ 4. glossary checks
with open("glossary/glossary.csv", encoding="utf-8", newline="") as f:
    gl = list(csv.reader(f, delimiter=";"))
if gl[0] != ["source_term", "preferred_arabic", "transliteration", "context", "do_not_translate", "notes"]:
    fail(f"glossary header wrong: {gl[0]}")
gl_terms = {r[0] for r in gl[1:]}
required_terms = {"Yuman", "Mal-sook", "Min-jung", "Mingming", "Eun-bi", "Seung-yi", "Gran", "Oppa", "Manager Dong",
                  "Milk Girls", "Milk Corporation", "Tomato Market", "Gangnam", "Han River", "Namsan", "Spicy Americano",
                  "idol", "MBTI", "MBTI type codes"}
missing_terms = required_terms - gl_terms
if missing_terms: fail(f"glossary missing required terms: {sorted(missing_terms)}")
print("glossary rows:", len(gl) - 1)

forbidden = ["يونام", "يوماان", "مالسوك", "مينجونغ", "جونج", "مينغمينغ", "مينجمينج", "إيونبي", "يونبي", "اون بي",
             "سونغ", "نهر الهان", "اوبا", "يون بي", "صنم", "أصنام", "معبود", "دونج"]
texts = [(key_of(r), (r.get("ar") or "")) for r in ds if (r.get("ar") or "").strip()]
for probe in forbidden:
    hits = [(k, ar) for k, ar in texts if probe in ar]
    if hits:
        # 'صنم' could be a legitimate word for statue in some contexts; report all as failures to review
        fail(f"forbidden glossary variant {probe!r} in {len(hits)} row(s): {[h[0] for h in hits[:6]]}")
# canonical terms present
canon = ["يومان", "مال سوك", "مين جونغ", "غران", "أون بي", "سيونغ يي", "أوبا", "أيدول", "نهر هان", "سوق الطماطم"]
counts = {c: sum(1 for _, ar in texts if c in ar) for c in canon}
print("canonical term hits:", counts)
for c in ["يومان", "مال سوك", "مين جونغ", "غران", "أون بي", "سيونغ يي", "أوبا", "أيدول"]:
    if counts[c] == 0: fail(f"canonical term {c} absent from all rows")

# ------------------------------------------------------------------ 5. TMX
try:
    tree = ET.parse("tm/tm.tmx")
    root = tree.getroot()
    tus = root.findall(".//tu")
    tuids = [tu.get("tuid") for tu in tus]
    if len(tuids) != len(set(tuids)): fail("TMX duplicate tuid")
    nonempty_ds = sum(1 for r in ds if (r.get("en") or "").strip() and (r.get("ar") or "").strip())
    expected_tus = nonempty_ds + 1  # STRING#5119
    if len(tus) != expected_tus: fail(f"TMX has {len(tus)} TUs, expected {expected_tus}")
    XML_LANG = "{http://www.w3.org/XML/1998/namespace}lang"
    tmx_ar = {}
    for tu in tus:
        en_seg = tu.find(f"tuv[@{XML_LANG}='en']/seg")
        ar_seg = tu.find(f"tuv[@{XML_LANG}='ar']/seg")
        if en_seg is None or ar_seg is None: fail(f"TMX {tu.get('tuid')} missing lang tuv"); continue
        tmx_ar[tu.get("tuid")] = (en_seg.text or "", ar_seg.text or "")
    diff = 0
    for r in ds:
        k = key_of(r)
        en, ar = r.get("en") or "", r.get("ar") or ""
        if not en.strip() or not ar.strip(): continue
        if tmx_ar.get(k) != (en, ar): diff += 1
    if diff: fail(f"TMX differs from dataset in {diff} TUs")
    print("TMX TUs:", len(tus))
except Exception as e:
    fail(f"TMX parse error: {e}")

# ------------------------------------------------------------------ 6. LQA CSV
with open("lqa/lqa_report.csv", encoding="utf-8", newline="") as f:
    lqa = list(csv.reader(f, delimiter=";"))
if lqa[0] != ["string_id", "source", "translation", "issue_type", "severity", "comment"]:
    fail(f"LQA header wrong: {lqa[0]}")
sev_ok = {"critical", "major", "minor", "dismissed"}
lqa_sev = {}
lqa_ids = set()
for row in lqa[1:]:
    if len(row) != 6: fail(f"LQA row malformed: {row[:2]}"); continue
    sid, src, tr, itype, sev, comment = row
    if sev not in sev_ok: fail(f"LQA {sid}: bad severity {sev}")
    if not comment.strip(): fail(f"LQA {sid}: empty comment")
    if sid in rows_by_key:
        if sev != "dismissed" and tr != rows_by_key[sid].get("ar"):
            fail(f"LQA {sid}: translation column does not match final dataset")
    else:
        warn(f"LQA {sid}: string_id not in final dataset (dismissed/legacy row)")
    lqa_sev[sev] = lqa_sev.get(sev, 0) + 1
    lqa_ids.add(sid)
print("LQA rows:", len(lqa) - 1, lqa_sev)
for k in REVIEWED_DIGIT_IDIOMS:
    r = rows_by_key.get(k)
    if r and sorted(DIGITS_RE.findall(r.get("en") or "")) != sorted(DIGITS_RE.findall(r.get("ar") or "")):
        if k not in lqa_ids:
            warn(f"digit idiom {k} not documented in lqa_report.csv")

# ------------------------------------------------------------------ 7. plugin data / vendor sanity
for p in ["plugin/dist/FiveHeartsArabic.dll", "plugin/data/strings_ar.json", "plugin/data/scripts/OBJECT_100.json",
          "plugin/dist/data/strings_ar.json", "plugin/dist/data/scripts/OBJECT_100.json",
          "plugin/dist/fonts/NotoSansArabic-Regular.ttf"]:
    if not Path(p).exists(): fail(f"plugin file missing: {p}")
    elif Path(p).suffix == ".json":
        if Path(p).read_bytes() != Path(p.replace("plugin/dist/", "plugin/")).read_bytes():
            fail(f"plugin/dist copy out of sync: {p}")
obj = load("plugin/data/scripts/OBJECT_100.json")
obj_ar = [(i.get("SCRIPT") or {}).get("ENGLISH", "") for i in obj]
if not any("لقد نمت جيدا" in x for x in obj_ar): fail("OBJECT_100 runtime script does not contain Arabic subtitles")
dist_fonts = sorted(p.name for p in Path("plugin/dist/fonts").glob("*.ttf"))
print("plugin.dist fonts:", dist_fonts)
if len(dist_fonts) < 1: fail("no Arabic font bundled in plugin/dist/fonts")
if sorted(p.name for p in Path("plugin/dist/data/scripts").glob("*.json")) != build_assets:
    fail("plugin/dist/data/scripts file list != build script assets")

# ------------------------------------------------------------------ summary
print("\n" + "=" * 60)
print("FAILS:", len(FAILS))
for m in FAILS[:80]:
    print("  FAIL:", m)
print("WARNINGS:", len(WARNS))
for m in WARNS[:40]:
    print("  WARN:", m)
print("RESULT:", "PASS" if not FAILS else "FAIL")
sys.exit(1 if FAILS else 0)
