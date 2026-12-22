# -*- coding: utf-8 -*-
import sys, json, re, collections
sys.stdout.reconfigure(encoding="utf-8")
ds = json.load(open("build/ar_final_dataset.json", encoding="utf-8"))
rows = [r for r in ds if (r.get("en") or "").strip() and (r.get("ar") or "").strip()]
AR = r"\u0600-\u06FF"
def key(r):
    return f'{r["asset"]}#{r["pos"]}' if r["kind"] == "script" else f'STRING#{int(float(r["index"]))}'
def show(name, pred, limit=12):
    h = [r for r in rows if pred(r["en"], r["ar"])]
    print(f"== {name}: {len(h)}")
    for r in h[:limit]:
        print("   ", key(r), "|", (r["en"] or "")[:70].replace("\n", " / "), "=>", (r["ar"] or "")[:95].replace("\n", " / "))
show("standalone waw", lambda en, ar: re.search(r"(?:^|\s)و(?:\s|$)", ar) is not None)
show("waw + space + arabic", lambda en, ar: re.search(r"(?:^|\s)و\s+[" + AR + r"]", ar) is not None)
show("tilde attached to arabic", lambda en, ar: re.search(r"[" + AR + r"]~|~[" + AR + r"]", ar) is not None, 8)
show("tilde with space", lambda en, ar: re.search(r"\s~|~\s", ar) is not None, 8)
show("space before dot/exclam", lambda en, ar: re.search(r"\s[.!]", ar) is not None)
show("space before ellipsis", lambda en, ar: re.search(r"\s\.\.\.", ar) is not None)
show("literal min ajl", lambda en, ar: "من أجل" in ar, 12)
show("literal la tujad tariqa", lambda en, ar: "لا توجد طريقة" in ar or "لا توجد وسيلة" in ar, 10)
show("bijaddiya", lambda en, ar: "بجدية" in ar, 10)
show("straight double quote", lambda en, ar: '"' in ar, 10)
show("AR short <0.5 (en>=15)", lambda en, ar: len(en) >= 15 and len(ar.replace(" ", "")) / max(1, len(en.replace(" ", ""))) < 0.5, 15)
show("AR long >2.2 (en>=15)", lambda en, ar: len(en) >= 15 and len(ar.replace(" ", "")) / max(1, len(en.replace(" ", ""))) > 2.2, 15)
show("spaces around slash", lambda en, ar: re.search(r" / |/ | /", ar) is not None, 10)
show("empty lines", lambda en, ar: "\n\n" in ar, 5)
show("leading el- before latin", lambda en, ar: re.search(r"[" + AR + r"](?:[A-Za-z]{2,})", ar) is not None, 12)
