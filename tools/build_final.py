# -*- coding: utf-8 -*-
"""Build the final Arabic localization deliverables from inventory + MT drafts + LQA fixes.

All output text is NFC UTF-8 with diacritics/tashkeel/tatweel stripped and Western digits.
"""
import json, os, sys, re, unicodedata, shutil, csv, collections, math
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
os.chdir(ROOT)

def load(p):
    with open(p, encoding="utf-8-sig") as f:
        return json.load(f)

def dump(p, obj, indent=None):
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False, indent=indent, separators=(",", ":") if indent is None else None)

# ----------------------------------------------------------------------------- normalization
DIACRITIC_RE = re.compile("[\u0610-\u061A\u0640\u064B-\u065F\u0670\u06D6-\u06ED]")
ZW_RE = re.compile("[\u200B-\u200F\u202A-\u202E\u2066-\u2069\uFEFF]")
DIGIT_MAP = str.maketrans("\u0660\u0661\u0662\u0663\u0664\u0665\u0666\u0667\u0668\u0669\u06F0\u06F1\u06F2\u06F3\u06F4\u06F5\u06F6\u06F7\u06F8\u06F9\u066A\u066B\u066C",
                          "01234567890123456789%.,")
PUNCT_MAP = str.maketrans({"\u2026": "...", "\u2014": "-", "\u2013": "-", "\u00A0": " "})

def finalize_text(t):
    if t is None:
        return None
    s = unicodedata.normalize("NFC", str(t))
    s = DIACRITIC_RE.sub("", s)
    s = ZW_RE.sub("", s)
    s = s.translate(DIGIT_MAP).translate(PUNCT_MAP)
    # convert ASCII sentence punctuation to Arabic punctuation when the string contains Arabic letters
    if re.search("[\u0621-\u064A]", s):
        # do not touch placeholders / tags / URLs
        parts = re.split(r"(<[^>]*>|\{[^}]*\}|\[[^\]]*\]|https?://\S+)", s)
        for i in range(0, len(parts), 2):
            seg = parts[i]
            # only punctuation directly adjacent to Arabic letters or at end of an Arabic clause
            seg = re.sub(r"(?<=[\u0621-\u064A])[,;?](?=\s|$)", lambda m: {",": "\u060C", ";": "\u061B", "?": "\u061F"}[m.group()], seg)
            seg = re.sub(r"(?<=[\u0621-\u064A])[,;](?=[\u0621-\u064A])", lambda m: {",": "\u060C", ";": "\u061B"}[m.group()], seg)
            parts[i] = seg
        s = "".join(parts)
    # tidy spaces around newlines and ends
    s = "\n".join(line.strip() for line in s.split("\n"))
    return s.strip()

# ----------------------------------------------------------------------------- load inputs
inv = load("work/inventory.json")
fixes = load("work/lqa_fixes.json")
dismissed = load("work/lqa_dismissed.json")
ar_string_raw = load("work/ar_string.json")
ar_missing_raw = load("work/ar_missing_scripts.json")
string_fixes = load("work/lqa_string_fixes.json") if os.path.exists("work/lqa_string_fixes.json") else {}

# explicit STRING overrides (MBTI profile/choice localization etc.), applied before normalization
for _k, _meta in string_fixes.items():
    if _k not in ar_string_raw:
        raise SystemExit(f"STRING fix key not in ar_string: {_k}")
    ar_string_raw[_k] = _meta["ar"]

by_key = {f'{e["asset"]}#{e["pos"]}': e for e in inv if e["kind"] == "script"}
assert len(by_key) == sum(1 for e in inv if e["kind"] == "script"), len(by_key)

# ----------------------------------------------------------------------------- canonical name normalization
NAME_RULES = [
    ("مينجمينج", "مينغ مينغ", "Mingming variant مينجمينج"),
    ("مينغمينغ", "مينغ مينغ", "Mingming variant مينغمينغ"),
    ("مينجونغ", "مين جونغ", "Min-jung variant مينجونغ"),
    ("جونج", "جونغ", "Min-jung variant جونج"),
    ("إيونبي", "أون بي", "Eun-bi variant إيونبي"),
    ("يونبي", "أون بي", "Eun-bi variant يونبي"),
    ("اون بي", "أون بي", "Eun-bi variant اون بي"),
    ("مالسوك", "مال سوك", "Mal-sook variant مالسوك"),
    ("سونغ", "سيونغ", "Seung-yi variant سونغ"),
    ("يونام", "يومان", "Yuman variant يونام"),
    ("يوماان", "يومان", "Yuman variant يوماان"),
    ("نهر الهان", "نهر هان", "Han River variant نهر الهان"),
    ("دونج", "دونغ", "Dong variant دونج"),
]

def apply_names(s):
    applied = []
    for old, new, label in NAME_RULES:
        if old in s:
            s = s.replace(old, new)
            applied.append(label)
    return s, applied

# ----------------------------------------------------------------------------- build script texts
final_scripts = {}
auto_name_issues = []          # (key, old_raw, new_text, rules)
missing_issues = []            # keys filled from ar_missing_scripts
realign_keys = []

for e in inv:
    if e["kind"] != "script":
        continue
    key = f'{e["asset"]}#{e["pos"]}'
    en = e.get("en") or ""
    if not en.strip():
        final_scripts[key] = ""
        continue
    if not e.get("has_ar") or not (e.get("ar") or "").strip():
        if key not in ar_missing_raw:
            raise SystemExit(f"missing translation absent for {key}")
        raw = ar_missing_raw[key]
        missing_issues.append((key, raw))
    else:
        raw = e["ar"]
    final_scripts[key] = raw

# realign ENDING_5_16_7_1 positions 8..44 from ar_missing_scripts (fixes one-position shift)
for pos in range(8, 45):
    key = f"ENDING_5_16_7_1#{pos}"
    if key not in ar_missing_raw:
        raise SystemExit(f"missing ENDING realign key {key}")
    old_raw = by_key[key].get("ar")
    raw = ar_missing_raw[key]
    final_scripts[key] = raw
    realign_keys.append((key, old_raw, raw))

# explicit LQA fixes (existing rows)
for key, meta in fixes.items():
    if key not in by_key:
        raise SystemExit(f"fix key not in inventory {key}")
    if key not in final_scripts or not final_scripts[key]:
        raise SystemExit(f"fix key has no existing AR {key}")
    final_scripts[key] = meta["ar"]

# name normalization for all script rows
for key, raw in list(final_scripts.items()):
    if not raw:
        continue
    new_raw, applied = apply_names(raw)
    if applied:
        auto_name_issues.append((key, raw, new_raw, applied))
    final_scripts[key] = new_raw

# finalize (strip tashkeel etc.)
orig_scripts_for_report = {f'{e["asset"]}#{e["pos"]}': e.get("ar") for e in inv if e["kind"] == "script"}
tashkeel_rows_scripts = 0
for key, raw in list(final_scripts.items()):
    if not raw:
        final_scripts[key] = ""
        continue
    if DIACRITIC_RE.search(raw):
        tashkeel_rows_scripts += 1
    final_scripts[key] = finalize_text(raw)

# ----------------------------------------------------------------------------- strings
final_strings = {}
string_key_of_raw_index = {}
for k, raw in ar_string_raw.items():
    new_raw, applied = apply_names(raw)
    if applied:
        auto_name_issues.append(("STRING#" + k, raw, new_raw, applied))
    if DIACRITIC_RE.search(new_raw):
        pass
    final_strings[k] = finalize_text(new_raw)

# map raw STRING entry INDEX to key
raw_string = load("source/raw/STRING.json")

def idx_key(v):
    f = float(v)
    return str(int(f)) if f.is_integer() else str(f)

raw_indices = [idx_key(it["INDEX"]) for it in raw_string]
for k in raw_indices:
    if k == "61710":
        continue
    if k not in final_strings:
        raise SystemExit(f"STRING index {k} has no Arabic")
ar_extra = sorted(set(final_strings) - set(raw_indices) - {"5119"})
if ar_extra:
    raise SystemExit(f"unexpected ar_string keys: {ar_extra}")
if final_strings.get("5119") != "العربية":
    raise SystemExit(f"STRING 5119 unexpected: {final_strings.get('5119')!r}")

# ----------------------------------------------------------------------------- write localized script resources
out_scripts = ROOT / "build/ar/scripts"
plug_scripts = ROOT / "plugin/data/scripts"
if out_scripts.exists():
    shutil.rmtree(out_scripts)
out_scripts.mkdir(parents=True, exist_ok=True)
if plug_scripts.exists():
    shutil.rmtree(plug_scripts)
plug_scripts.mkdir(parents=True, exist_ok=True)

script_assets = sorted({e["asset"] for e in inv if e["kind"] == "script"})
written_assets = 0
for asset in script_assets:
    raw_arr = load(f"source/raw/{asset}.json")
    if not isinstance(raw_arr, list):
        raise SystemExit(f"{asset}: expected list")
    changed = False
    for pos, item in enumerate(raw_arr):
        key = f"{asset}#{pos}"
        ar = final_scripts.get(key, "")
        if not ar:
            continue
        script = item.get("SCRIPT")
        if script is None:
            script = {}
            item["SCRIPT"] = script
        script["ARABIC"] = ar
        changed = True
    if changed:
        text = json.dumps(raw_arr, ensure_ascii=False, separators=(",", ":"))
        (out_scripts / f"{asset}.json").write_text(text, encoding="utf-8", newline="\n")
        # Runtime form for the plugin (Arabic mode): the game's ScriptData has no
        # ARABIC field and GetScript() falls back to ENGLISH when language is
        # unknown ("Arabic"), so we put the Arabic text into SCRIPT.ENGLISH.
        rt_arr = json.loads(text)
        for pos, item in enumerate(rt_arr):
            ar = final_scripts.get(f"{asset}#{pos}", "")
            script = item.get("SCRIPT")
            if script is None:
                continue
            script.pop("ARABIC", None)
            if ar:
                script["ENGLISH"] = ar
        rt_text = json.dumps(rt_arr, ensure_ascii=False, separators=(",", ":"))
        (plug_scripts / f"{asset}.json").write_text(rt_text, encoding="utf-8", newline="\n")
        written_assets += 1
print("script assets written:", written_assets, "of", len(script_assets))

# ----------------------------------------------------------------------------- write STRING resource (game format + plugin synthetic)
out_str = []
for item in raw_string:
    idx = idx_key(item["INDEX"])
    if idx == "61710":
        out_str.append({"INDEX": item["INDEX"]})
        continue
    script = dict(item.get("SCRIPT", {}))
    script["ARABIC"] = final_strings[idx]
    out_str.append({"INDEX": item["INDEX"], "SCRIPT": script})
out_str.append({"INDEX": 5119.0, "SCRIPT": {"ARABIC": final_strings["5119"]}})
dump("build/ar/STRING.json", out_str)

# plugin-friendly STRING array (numeric indices + SCRIPT wrapper expected by TextManager.ParseJsonToDictionary)
synthetic = []
for item in raw_string:
    idx = idx_key(item["INDEX"])
    if idx == "61710":
        continue
    synthetic.append({"INDEX": item["INDEX"], "SCRIPT": {"ARABIC": final_strings[idx]}})
synthetic.append({"INDEX": 5119.0, "SCRIPT": {"ARABIC": final_strings["5119"]}})
dump("plugin/data/strings_ar.json", synthetic)

# ----------------------------------------------------------------------------- final dataset
raw_en_by_index = {}
for item in raw_string:
    script = item.get("SCRIPT")
    if isinstance(script, dict):
        raw_en_by_index[idx_key(item["INDEX"])] = script.get("ENGLISH")

dataset = []
for e in inv:
    row = {"asset": e["asset"], "kind": e["kind"], "pos": e["pos"], "index": e.get("index"), "en": e.get("en")}
    if e["kind"] == "script":
        row["ar"] = final_scripts.get(f'{e["asset"]}#{e["pos"]}', "")
        row["show"] = e.get("show")
        row["hide"] = e.get("hide")
    else:
        k = idx_key(e["index"])
        row["ar"] = final_strings.get(k, "")
        if (row["en"] is None or row["en"] == "") and k in raw_en_by_index and isinstance(raw_en_by_index[k], (int, float)):
            row["en"] = str(raw_en_by_index[k])
    dataset.append(row)
dump("build/ar_final_dataset.json", dataset)

# ----------------------------------------------------------------------------- validation metrics
LATIN_WHITELIST = {"MBTI", "ENFJ", "ENFP", "ISFJ", "ISTP", "ENTJ", "ESTJ", "INTJ", "ESTP", "INFJ", "INFP", "ISFP", "ESFJ", "ESFP", "ENTP", "ISTJ",
                   "INTP", "P", "J", "T", "F", "OnlyMilk"}
HANGUL_ALLOWED = {"ㅠㅠ"}
# STRING entries that must stay identical to the source: language autonyms, controller glyphs/key names, numeric titles
ALLOW_IDENTICAL_INDEX = set(str(x) for x in range(5100, 5119)) | {str(x) for x in (
    5202, 5204, 5206, 5208, 5212, 5222, 5223, 5224, 5225, 5226, 5230, 5231, 5232, 5233, 5234, 5252, 5253, 5254, 5255,
    5302, 11702, 11703, 11704)}
CJK_RE = re.compile("[\u3040-\u30FF\u4E00-\u9FFF\uAC00-\uD7AF]")
LATIN_TOKEN_RE = re.compile(r"[A-Za-z][A-Za-z0-9'\.\-]*")
TAG_RE = re.compile(r"<[^>]+>|\{[0-9A-Za-z_]+\}")
DIGITS_RE = re.compile(r"\d+")
MBTI_CODES = {"ENFJ", "ENFP", "ISFJ", "ISTP", "ENTJ", "ESTJ", "INTJ", "ESTP", "INFJ", "INFP", "ISFP", "ESFJ", "ESFP", "ENTP", "ISTJ", "INTP"}

def latin_tokens(s):
    s = re.sub(r"T\.T|:D|:\)|:\(|;\)|ㅠㅠ", "", s)
    out = []
    for m in LATIN_TOKEN_RE.finditer(s):
        tok = m.group().rstrip(".")
        if tok and tok not in LATIN_WHITELIST:
            out.append(tok)
    return out

def check_row(row):
    en, ar = row.get("en") or "", row.get("ar") or ""
    errs = []
    ident = idx_key(row["index"]) if row["kind"] == "string" and row.get("index") is not None else None
    if ident in ALLOW_IDENTICAL_INDEX:
        if en.strip() and not ar.strip():
            errs.append("missing_ar")
        if ar and unicodedata.normalize("NFC", ar) != ar:
            errs.append("not_nfc")
        return errs
    if en.strip() and not ar.strip():
        errs.append("missing_ar")
    if not en.strip() and ar.strip():
        errs.append("ar_on_empty_en")
    if ar:
        if DIACRITIC_RE.search(ar): errs.append("tashkeel_left")
        if unicodedata.normalize("NFC", ar) != ar: errs.append("not_nfc")
        if ZW_RE.search(ar): errs.append("zero_width_left")
        if re.search("[\u0660-\u0669\u06F0-\u06F9\u066A]", ar): errs.append("arabic_indic_digit")
        if re.search("[\u2026\u2014\u2013]", ar): errs.append("nonstandard_punct")
        if CJK_RE.search(ar):
            found = set(CJK_RE.findall(ar))
            bad = [c for c in found if c not in HANGUL_ALLOWED or c not in en]
            if bad: errs.append("cjk:" + "".join(sorted(bad)))
        self_mbti = bool(en.strip()) and ar.strip() == en.strip() and en.strip() in MBTI_CODES
        if not self_mbti:
            toks = latin_tokens(ar)
            if toks: errs.append("latin:" + ",".join(sorted(set(toks))))
        if "\n" in ar and ar.count("\n") != en.count("\n"):
            errs.append("newline_mismatch")
        en_tags = collections.Counter(TAG_RE.findall(en))
        ar_tags = collections.Counter(TAG_RE.findall(ar))
        if en_tags != ar_tags: errs.append("tag_mismatch")
        en_nums = DIGITS_RE.findall(en)
        ar_nums = DIGITS_RE.findall(ar)
        if collections.Counter(en_nums) != collections.Counter(ar_nums):
            if en_nums and not ar_nums:
                errs.append("digits_missing")
            elif en_nums and ar_nums and collections.Counter(en_nums) != collections.Counter(ar_nums):
                errs.append("digits_mismatch")
    return errs

flag_rows = []
for row in dataset:
    errs = check_row(row)
    if errs:
        flag_rows.append((row, errs))
    # also strings not in dataset (5119)
for k, ar in final_strings.items():
    if k == "5119":
        continue

err_counter = collections.Counter()
for row, errs in flag_rows:
    for er in errs:
        err_counter[er.split(":")[0]] += 1
print("flagged rows:", len(flag_rows), "by type:", dict(err_counter))
for row, errs in flag_rows[:120]:
    ident = idx_key(row["index"]) if row["kind"] == "string" else row["pos"]
    print(f'  [{row["asset"]}#{ident}] {errs} EN={(row.get("en") or "")[:70]!r} AR={row["ar"][:90]!r}')

# subtitle / timing / length metrics
sub_stats = {"rows_with_timing": 0, "over_2_wrapped_lines": 0, "over_42_per_line": 0, "cps_violation": 0, "max_chars": 0, "rows_over_84_chars": 0}
sub_examples = []
for row in dataset:
    if row["kind"] != "script" or not row["ar"] or row.get("show") is None or row.get("hide") is None:
        continue
    try:
        show = float(row["show"]); hide = float(row["hide"])
    except (TypeError, ValueError):
        continue
    sub_stats["rows_with_timing"] += 1
    ar = row["ar"]
    dur = hide - show
    txt = re.sub(r"<[^>]+>", "", ar)
    lines = txt.split("\n")
    est_lines = sum(max(1, math.ceil(len(ln) / 42)) for ln in lines)
    maxline = max(len(ln) for ln in lines)
    sub_stats["max_chars"] = max(sub_stats["max_chars"], len(txt))
    if len(txt) > 84:
        sub_stats["rows_over_84_chars"] += 1
    if est_lines > 2:
        sub_stats["over_2_wrapped_lines"] += 1
        if len(sub_examples) < 15: sub_examples.append((row["asset"], row["pos"], len(txt), est_lines, dur, txt[:80]))
    if maxline > 42:
        sub_stats["over_42_per_line"] += 1
    if dur < max(1.2, len(txt) / 13.0):
        sub_stats["cps_violation"] += 1
print("subtitle stats:", sub_stats)

# ----------------------------------------------------------------------------- glossary
GLOSSARY = [
    ("Yuman", "يومان", "Yūmān", "Character name (male lead); UI, dialogue, device status", "false", "Canonical spelling. Normalize variants يونام and يوماان to يومان."),
    ("Mal-sook", "مال سوك", "Māl Sūk", "Character name (female lead, 20-year friend)", "false", "Keep the space. Normalize variant مالسوك."),
    ("Min-jung", "مين جونغ", "Mīn Jūngh", "Character name (idol, Park Min-jung)", "false", "Normalize variants جونج and مينجونغ."),
    ("Mingming", "مينغ مينغ", "Mīngh Mīngh", "Mingming, idol stage name / in-game nickname", "false", "Spaced form. Normalize مينغمينغ and مينجمينج."),
    ("Eun-bi", "أون بي", "Ūn Bī", "Character name (Go Eun-bi)", "false", "Normalize إيونبي, يونبي and اون بي."),
    ("Seung-yi", "سيونغ يي", "Siyūngh Yī", "Character name (Jo Seung-yi)", "false", "Normalize سونغ to سيونغ."),
    ("Gran", "غران", "Ghirān", "Character name / stage name of Dong Gran (female supervisor)", "false", "Never translate the character name as الجدة/جدتي or any kinship term. Use غران in dialogue, narration, UI labels and all references to the character. Literal kinship 'grandma' (Korean 할머니, e.g. ALBUM_2005, EPISODE_1_03_0_0, EPISODE_1_25_0_0, STRING 15) stays الجدة/جدتي and is not the character name."),
    ("Oppa", "أوبا", "Ūbā", "Korean term of address (used by younger women)", "false", "No shadda (project diacritic policy); do not translate as أخ."),
    ("Manager Dong", "المدير دونغ", "al-Mudīr Dūngh", "Gran's professional title", "false", "Used alongside غران (المديرة غران for 'Manager Gran'); never substitute الجدة for the character. Normalize the spelling دونج to دونغ."),
    ("Milk Girls", "فرقة ميلك جيرلز / فتيات الحليب", "Firqat Mīlk Jīrlz / Fatayāt al-Ḥalīb", "Idol group name", "false", "Use فتيات الحليب in flowing dialogue and فرقة ميلك جيرلز for emphasis or clarity; never الفتيات الحليب or Latin Milk Girls."),
    ("Milk Corporation", "شركة الحليب", "Sharikat al-Ḥalīb", "Company where Yuman works", "false", "Do not leave Milk Corporation in Latin."),
    ("OnlyMilk", "OnlyMilk", "OnlyMilk", "Fan-community / platform brand name", "true", "Brand name kept in Latin by product convention; whitelisted in QA."),
    ("Five Hearts Under One Roof", "خمسة قلوب تحت سقف واحد", "Khamsat Qulūb taḥt Saqf Wāḥid", "Game title (in-game album/interview mentions)", "false", "Keep the full title as a unit."),
    ("Tomato Market", "سوق الطماطم", "Sūq al-Ṭamāṭim", "Second-hand deals platform", "false", "In-game app name; translate."),
    ("Gangnam", "جانجنام", "Jānjnām", "Seoul district / station area", "false", "Gangnam Station = محطة جانجنام."),
    ("Han River", "نهر هان", "Nahr Hān", "Seoul landmark", "false", "Normalize نهر الهان to نهر هان."),
    ("Namsan", "نامسان", "Nāmsān", "Seoul landmark (Namsan Tower area)", "false", "Transliterated place name."),
    ("Spicy Americano", "أمريكانو حار", "Amrīkānū Ḥārr", "Signature drink / item name", "false", "Descriptive variant: أمريكانو بالفلفل الحار."),
    ("Spicy Pepper Americano", "أمريكانو بالفلفل الحار", "Amrīkānū bi-l-Filfil al-Ḥārr", "Signature drink (full descriptive line)", "false", "Use for the longer festival item name."),
    ("idol", "أيدول", "Aydūl", "K-pop performer (idol life, failed idol, idols)", "false", "Do not mistranslate as صنم/أصنام or معبود. Plural أيدولات or النجمات where stylistically natural (e.g. النجمات الجميلات والموهوبات)."),
    ("hikikomori", "هيكيكوموري", "Hīkīkūmūrī", "Recluse / shut-in (Seung-yi profile)", "false", "Keep the following gloss: شخص منعزل."),
    ("NewJeans", "نيوجينز", "Nyūjīnz", "K-pop group reference (album Q&A)", "false", "Transliterate; do not leave Latin NewJeans in Arabic text."),
    ("Instagram", "إنستغرام", "Instaghrām", "Social media app", "false", "Transliterate."),
    ("Netflix", "نتفليكس", "Natflīks", "Streaming service", "false", "Transliterate."),
    ("Disney+", "ديزني+", "Dīznī+", "Streaming service", "false", "Keep the plus sign adjacent to ديزني."),
    ("League of Legends", "ليج أوف ليجندز", "Līj Awf Lījandz", "Video game title", "false", "Transliterate the full title."),
    ("MapleStory", "مابل ستوري", "Mābil Stūrī", "Video game title", "false", "Transliterate."),
    ("MS Survival", "إم إس سيرفايفل", "Im Is Sīrfāyfil", "TV survival show reference", "false", "Add برنامج when grammatically needed."),
    ("MBTI", "نمط الشخصية", "Namṭ al-Shakhṣiyyah", "Personality-type test (Myers-Briggs) and profile label", "false", "UI labels and chapter-2 title card use نمط الشخصية. In flowing dialogue the test name may remain MBTI or be spelled out as مؤشر مايرز بريجز; do not leave the bare acronym as a standalone field label."),
    ("MBTI type codes", "المعنى العربي (CODE)", "al-Maʿnā al-ʿArabī (CODE)", "Personality-type values in character profiles and chapter-2 MBTI choice buttons", "false", "Show the Arabic type meaning with the Latin code in parentheses: ISTP الحرفي الواقعي, ENFP المنفتح المتحمس, ESTJ المدير التنفيذي, ENTJ القائد الحازم, INTJ المهندس المعماري, INTP المنطقي المفكر, ESTP المبادر العملي, INFJ المستشار الحكيم, INFP الوسيط المثالي. In running dialogue the Latin code may appear alone (e.g. ISTP) as a type mention."),
    ("Gen Z", "الجيل زد", "al-Jīl Zād", "Generation label", "false", "Do not leave Latin Z."),
    ("MZ", "إم زي", "Im Zī", "Korean 'MZ generation' label", "false", "Transliterate; place in quotes when used as a metalinguistic label."),
    ("Sunbae", "سونباي", "Sūnbāy", "Korean term for senior colleague", "false", "Used in Rina-sunbae = رينا سونباي."),
    ("Ramen", "رامن / الرامن", "Rāman", "Food item", "false", "Both forms occur in existing text; keep definite article where the syntax requires it."),
]
Path("glossary").mkdir(exist_ok=True)
with open("glossary/glossary.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, delimiter=";", quoting=csv.QUOTE_MINIMAL, lineterminator="\n")
    w.writerow(["source_term", "preferred_arabic", "transliteration", "context", "do_not_translate", "notes"])
    for r in GLOSSARY:
        w.writerow(r)

# ----------------------------------------------------------------------------- TMX
from xml.sax.saxutils import escape as xesc

def tmx_seg(s):
    s = s or ""
    s = "".join(ch for ch in s if ch in "\t\n\r" or ord(ch) >= 0x20)
    return xesc(s)

tmx_lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<tmx version="1.4">',
             '  <header creationtool="FiveHearts-Arabic pipeline" creationtoolversion="1.0" datatype="plaintext" segtype="sentence" adminlang="en-US" srclang="en" o-tmf="FiveHeartsArabic" creationdate="20261221T000000Z"/>',
             '  <body>']
for row in dataset:
    en, ar = row.get("en") or "", row.get("ar") or ""
    if not en.strip() or not ar.strip():
        continue
    if row["kind"] == "script":
        tuid = f'{row["asset"]}#{row["pos"]}'
        prop = f'<prop type="x-asset">{xesc(row["asset"])}</prop><prop type="x-index">{row.get("index")}</prop>'
    else:
        idx = idx_key(row["index"])
        tuid = f'STRING#{idx}'
        prop = f'<prop type="x-asset">STRING</prop><prop type="x-index">{idx}</prop>'
    tmx_lines.append(f'    <tu tuid="{xesc(tuid)}">{prop}<tuv xml:lang="en"><seg>{tmx_seg(en)}</seg></tuv><tuv xml:lang="ar"><seg>{tmx_seg(ar)}</seg></tuv></tu>')
tmx_lines.append('    <tu tuid="STRING#5119"><prop type="x-asset">STRING</prop><prop type="x-index">5119</prop><tuv xml:lang="en"><seg>Arabic</seg></tuv><tuv xml:lang="ar"><seg>العربية</seg></tuv></tu>')
tmx_lines.append('  </body>')
tmx_lines.append('</tmx>')
Path("tm").mkdir(exist_ok=True)
Path("tm/tm.tmx").write_text("\n".join(tmx_lines) + "\n", encoding="utf-8", newline="\n")

# ----------------------------------------------------------------------------- LQA report
lqa_rows = []
# 1) explicit fixes
for key, meta in fixes.items():
    lqa_rows.append({"asset": by_key[key]["asset"], "pos": by_key[key]["pos"],
                     "string_id": key, "source": by_key[key].get("en") or "",
                     "translation": final_scripts[key], "issue_type": meta["issue_type"],
                     "severity": meta["severity"], "comment": meta["comment"]})
# 2) ENDING realignment
for key, old_raw, raw in realign_keys:
    if key == "ENDING_5_16_7_1#44":
        old_raw = None
    lqa_rows.append({"asset": "ENDING_5_16_7_1", "pos": int(key.split("#")[1]),
                     "string_id": key, "source": by_key[key].get("en") or "",
                     "translation": final_scripts[key], "issue_type": "subtitle_shift_realignment",
                     "severity": "critical",
                     "comment": f"Shipped ARABIC array was shifted one slot from position 8 onward (old ARABIC at this slot: {old_raw!r}). Realigned to the matching ENGLISH line; INDEX/TIME and other languages untouched; pos8 has no INDEX/TIME in raw data and is dropped by the game."})
# 3) auto name normalization
for key, old_raw, new_raw, applied in auto_name_issues:
    if key.startswith("STRING#"):
        idx = key.split("#", 1)[1]
        e = next((x for x in inv if x["kind"] == "string" and idx_key(x["index"]) == idx), None)
        asset, pos, en = "STRING", int(idx) if idx.isdigit() else idx, (e or {}).get("en") or ""
    else:
        asset, pos = key.split("#"); pos = int(pos); en = by_key[key].get("en") or ""
    lqa_rows.append({"asset": asset, "pos": pos, "string_id": key, "source": en,
                     "translation": final_strings[key.split("#", 1)[1]] if key.startswith("STRING#") else final_scripts[key],
                     "issue_type": "terminology_inconsistency", "severity": "major",
                     "comment": "Canonical-name normalization applied: " + "; ".join(applied) + ". Old text: " + old_raw})
# 4) explicit STRING fixes (MBTI profile values, labels, chapter title, choice buttons)
for k, meta in string_fixes.items():
    row = next((x for x in inv if x["kind"] == "string" and x.get("index") is not None and idx_key(x["index"]) == k), None)
    lqa_rows.append({"asset": "STRING", "pos": int(k) if k.isdigit() else k, "string_id": "STRING#" + k,
                     "source": (row or {}).get("en") or "", "translation": final_strings[k],
                     "issue_type": meta["issue_type"], "severity": meta["severity"], "comment": meta["comment"]})
# 5) dismissed screening false positives
for key, reason in dismissed.items():
    if key.startswith("STRING#"):
        idx = key.split("#", 1)[1]
        e = next((x for x in inv if x["kind"] == "string" and idx_key(x["index"]) == idx), None)
    else:
        e = by_key.get(key)
    if e is None:
        raise SystemExit(f"dismissed key not in inventory: {key}")
    if e["kind"] == "script":
        old_ar = e.get("ar") or ""
        asset, pos = e["asset"], e["pos"]
    else:
        old_ar = (e.get("ar") or "")
        asset, pos = e["asset"], e["pos"]
    lqa_rows.append({"asset": asset, "pos": pos, "string_id": key, "source": e.get("en") or "",
                     "translation": old_ar, "issue_type": "screening_false_positive", "severity": "dismissed",
                     "comment": reason})

def sort_key(r):
    p = r["pos"]
    return (r["asset"], p if isinstance(p, int) else 0, r["string_id"], r["issue_type"])
lqa_rows.sort(key=sort_key)
Path("lqa").mkdir(exist_ok=True)
with open("lqa/lqa_report.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, delimiter=";", quoting=csv.QUOTE_ALL, lineterminator="\n")
    w.writerow(["string_id", "source", "translation", "issue_type", "severity", "comment"])
    for r in lqa_rows:
        w.writerow([r["string_id"], r["source"], r["translation"], r["issue_type"], r["severity"], r["comment"]])

# ----------------------------------------------------------------------------- metrics JSON
sev_counts = collections.Counter(r["severity"] for r in lqa_rows)
type_counts = collections.Counter(r["issue_type"] for r in lqa_rows)
script_rows = [r for r in dataset if r["kind"] == "script"]
str_rows = [r for r in dataset if r["kind"] == "string"]
nonempty_script = [r for r in script_rows if (r.get("en") or "").strip()]
nonempty_string = [r for r in str_rows if (r.get("en") or "").strip()]
metrics = {
    "locale": "ar",
    "encoding": "UTF-8 (no BOM), Unicode NFC",
    "script_entries": len(script_rows),
    "script_source_nonempty": len(nonempty_script),
    "script_arabic_nonempty": sum(1 for r in nonempty_script if (r.get("ar") or "").strip()),
    "script_empty_source_rows": sum(1 for r in script_rows if not (r.get("en") or "").strip()),
    "script_missing_filled_from_new_translation": len(missing_issues),
    "string_rows": len(str_rows),
    "string_source_nonempty": len(nonempty_string),
    "string_arabic_nonempty": sum(1 for r in nonempty_string if (r.get("ar") or "").strip()),
    "string_resource_entries": len(out_str),
    "string_extra_language_name_5119": final_strings["5119"],
    "script_assets_written": written_assets,
    "tashkeel_rows_cleaned_scripts": tashkeel_rows_scripts,
    "name_normalization_rows": len(auto_name_issues),
    "string_fix_rows": len(string_fixes),
    "ending_realigned_rows": len(realign_keys),
    "lqa_issue_rows": len(lqa_rows),
    "lqa_by_severity": dict(sev_counts),
    "lqa_by_issue_type": dict(type_counts),
    "validation_flag_rows": len(flag_rows),
    "validation_flag_types": dict(err_counter),
    "subtitle_stats": sub_stats,
    "subtitle_examples_over_2_lines": sub_examples,
}
dump("reports/qa_metrics.json", metrics, indent=1)
print(json.dumps({k: v for k, v in metrics.items() if k not in ("subtitle_examples_over_2_lines",)}, ensure_ascii=False, indent=1))
print("DONE build_final")
