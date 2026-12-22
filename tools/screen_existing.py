# -*- coding: utf-8 -*-
"""Screen existing Arabic (4,903 entries) for defects and rank candidates for review."""
import os, sys, json, re, collections, unicodedata

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.join(ROOT, "work")

AR_RANGE = "\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF"
LATIN_RE = re.compile(r"[A-Za-z][A-Za-z'\-]{1,}")
CJK_RE = re.compile(r"[\u3040-\u30FF\u3400-\u4DBF\u4E00-\u9FFF\uAC00-\uD7AF]")
ARABIC_INDIC = "\u0660-\u0669\u06F0-\u06F9"
PUNCT = "\u060C\u061B\u061F.,;?!:()\"'\u2018\u2019\u201C\u201D-\u2026\u2013\u2014"

# Latin tokens allowed to stay in Arabic text (brands/ranks/formats).
ALLOW_LATIN = {
    "MBTI", "ISTP", "ENFP", "ESTJ", "INFP", "INTP", "ENTJ", "INTJ", "ESTP", "INFJ", "ISFP", "ESFP", "ISFJ", "ESFJ", "ENTP",
    "CD", "SNS", "BF", "DJ", "SFX", "BGM", "TV", "OK", "PC", "QR", "ID", "K", "M", "F", "A", "B", "X", "Y", "O", "L", "R",
    "L1", "R1", "L2", "R2", "P", "S", "G", "N", "E", "W", "D", "T", "V", "U", "C", "H", "J", "Q", "Z", "I",
    "Milk", "Girls", "Corporation", "Tomato", "Market", "SNS", "www", "com", "http", "https", "kg", "cm", "lbs", "ft",
    "NFC", "Nano", "Gangnam", "Central", "Park", "Oppa", "Unni", "Noona", "Hyung", "Sunbae", "Hoobae", "Aegyo",
    "Man", "Won", "Samsung", "Galaxy", "iPhone", "Kakao", "KakaoTalk", "Band", "Naver", "Melon", "Inkigayo", "MCountdown",
    "Hangang", "Han", "River", "Seoul", "Busan", "Korea", "Korean", "BTS", "EXO", "Blackpink", "Twice", "IU", "SNSD",
    "Jjajang", "Ramen", "Kimbap", "Tteokbokki", "Soju", "Makgeolli", "Kimchi", "Bulgogi", "Bibimbap", "Chimaek", "Chicken",
    "Hwaiting", "Fighting", "Daebak", "Jinjjayo", "Mwo", "Wae", "Arasseo", "Ne", "Aniyo", "Yah", "Ya", "Sunbae-nim",
    "PS", "P.S", "T.T", "T_T", "T^T", "o", "x", "v", "u", "r", "n", "p", "h", "k", "s", "a", "b", "c", "d", "e", "f", "g",
    "i", "j", "l", "m", "q", "t", "w", "y", "z",
}
ALLOW_LATIN = {w.upper() for w in ALLOW_LATIN}

BLACKLIST = {
    "صنم": "idol translated as statue/idol-object",
    "أصنام": "idol translated as statue/idol-object",
    "الأصنام": "idol translated as statue/idol-object",
    "الصنم": "idol translated as statue/idol-object",
    "الإنترنت كافيه": "Internet cafe awkward MT",
}

DIGIT_RE = re.compile(r"\d+")
HANGUL_RE = re.compile(r"[\uAC00-\uD7AF]")
PLACEHOLDER_RE = re.compile(r"\{[^{}]*\}")


def ar_digits_to_western(s):
    out = []
    for ch in s:
        o = ord(ch)
        if 0x0660 <= o <= 0x0669:
            out.append(chr(ord("0") + o - 0x0660))
        elif 0x06F0 <= o <= 0x06F9:
            out.append(chr(ord("0") + o - 0x06F0))
        else:
            out.append(ch)
    return "".join(out)


def norm(s):
    s = ar_digits_to_western(s or "")
    s = s.replace("\u0640", "")
    # strip tashkeel
    s = re.sub(r"[\u064B-\u0652\u0670]", "", s)
    s = re.sub(r"[^" + AR_RANGE + r"A-Za-z0-9]+", " ", s)
    return s.strip()


def norm_ar_letters(s):
    s = norm(s)
    for a, b in (("أ", "ا"), ("إ", "ا"), ("آ", "ا"), ("ى", "ي"), ("ة", "ه"), ("ؤ", "و"), ("ئ", "ي"), ("ء", "")):
        s = s.replace(a, b)
    return s


def grams(s):
    return collections.Counter(s[i:i + 2] for i in range(len(s) - 1))


def dice(a, b):
    A, B = grams(a), grams(b)
    if not A or not B:
        return 0.0
    return 2.0 * sum((A & B).values()) / (sum(A.values()) + sum(B.values()))


def main():
    inv = json.load(open(os.path.join(WORK, "inventory.json"), encoding="utf-8"))
    mts = json.load(open(os.path.join(WORK, "mt_existing.json"), encoding="utf-8"))
    mt_map = {(m["asset"], m["pos"]): m for m in mts}
    rows = []
    for e in inv:
        if not e["has_ar"]:
            continue
        m = mt_map.get((e["asset"], e["pos"]))
        mt = m["mt"] if m else ""
        a = e["ar"]
        en = e["en"]
        issues = []
        sev = {"critical": 0, "major": 0, "minor": 0}
        # untranslated / leftovers
        if a.strip() == en.strip():
            issues.append(("untranslated_en", "critical"))
        latin = [w for w in LATIN_RE.findall(a) if w.upper() not in ALLOW_LATIN]
        if latin:
            issues.append(("latin_leftover:" + ",".join(sorted(set(latin))[:6]), "major"))
        if CJK_RE.search(a):
            issues.append(("cjk_leftover", "critical"))
        # placeholders
        pe, pa = sorted(PLACEHOLDER_RE.findall(en)), sorted(PLACEHOLDER_RE.findall(a))
        if pe != pa:
            issues.append(("placeholder_mismatch", "critical"))
        # digits
        de, da = sorted(DIGIT_RE.findall(ar_digits_to_western(en))), sorted(DIGIT_RE.findall(ar_digits_to_western(a)))
        if de != da:
            issues.append(("digit_mismatch:" + "/".join(de) + "->" + "/".join(da), "major"))
        if re.search("[" + ARABIC_INDIC + "]", a):
            issues.append(("arabic_indic_digits", "minor"))
        # punctuation style
        if re.search(r"[A-Za-z\u0600-\u06FF]\?", a) or a.rstrip().endswith("?"):
            issues.append(("latin_question_mark", "minor"))
        if re.search(r"[A-Za-z\u0600-\u06FF],", a) and "http" not in a:
            issues.append(("latin_comma", "minor"))
        # length
        le, la = len(norm(en).replace(" ", "")), len(norm(a).replace(" ", ""))
        ratio = (la / le) if le else 1.0
        if le >= 8 and la == 0:
            issues.append(("empty_ar", "critical"))
        elif le >= 20 and ratio < 0.45:
            issues.append(("too_short_%.2f" % ratio, "major"))
        elif le >= 12 and ratio < 0.55:
            issues.append(("short_%.2f" % ratio, "minor"))
        # blacklist
        for bad, why in BLACKLIST.items():
            if bad in a:
                issues.append(("blacklist:" + bad, "major"))
        # similarity to fresh MT
        sim = dice(norm_ar_letters(mt), norm_ar_letters(a))
        for kind, s in issues:
            sev[s] += 1
        rows.append({
            "asset": e["asset"], "pos": e["pos"], "index": e["index"], "en": en, "ar": a,
            "mt": mt, "mt_score": m["mt_score"] if m else 0.0, "sim": round(sim, 3),
            "ratio": round(ratio, 2), "issues": issues, "sev": sev,
        })

    with open(os.path.join(WORK, "screen_existing.json"), "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=0)

    tot = collections.Counter()
    for r in rows:
        for k, s in r["issues"]:
            tot[k.split(":")[0] + ":" + s] += 1
        if r["sev"]["critical"]:
            tot["entries_critical"] += 1
        if r["sev"]["major"]:
            tot["entries_major"] += 1
    print("entries:", len(rows))
    for k, v in tot.most_common(40):
        print(f"  {k}: {v}")

    # similarity distribution
    sims = sorted(r["sim"] for r in rows)
    import statistics
    print("sim mean %.3f median %.3f p10 %.3f p25 %.3f" % (statistics.mean(sims), statistics.median(sims), sims[int(len(sims) * .1)], sims[int(len(sims) * .25)]))
    for th in (0.1, 0.2, 0.3, 0.4, 0.5, 0.6):
        print(f"  sim < {th}: {sum(1 for x in sims if x < th)}")

    # per-asset offset alignment check
    by_asset = collections.defaultdict(list)
    for r in rows:
        by_asset[r["asset"]].append(r)
    shifted = []
    for asset, rs in by_asset.items():
        rs = sorted(rs, key=lambda x: x["pos"])
        if len(rs) < 4:
            continue
        scores = {}
        for off in (-1, 0, 1):
            vals = []
            for i in range(len(rs)):
                j = i + off
                if 0 <= j < len(rs):
                    vals.append(dice(norm_ar_letters(rs[j]["mt"]), norm_ar_letters(rs[i]["ar"])))
            scores[off] = sum(vals) / max(1, len(vals))
        if scores[0] < 0.45 and max(scores[-1], scores[1]) > scores[0] + 0.08:
            shifted.append((asset, len(rs), {k: round(v, 2) for k, v in scores.items()}))
    print("possibly shifted assets:", shifted)


if __name__ == "__main__":
    main()
