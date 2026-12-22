# -*- coding: utf-8 -*-
import sys, json, re
sys.stdout.reconfigure(encoding="utf-8")
ds = json.load(open("build/ar_final_dataset.json", encoding="utf-8"))
def key(r):
    return f'{r["asset"]}#{r["pos"]}' if r["kind"] == "script" else f'STRING#{int(float(r["index"]))}'
print("=== search 'وصلت إلى هنا' / 'متى وصلت'")
for r in ds:
    ar = r.get("ar") or ""
    en = (r.get("en") or "")
    if "وصلت إلى هنا" in ar or "متى وصلت" in ar or re.search(r"when did (you|I|we) (get|arrive)", en, re.I):
        print(" ", key(r), "| EN:", repr(en[:110]), "| AR:", repr(ar[:110]))
print("=== English stutter patterns (letter-hyphen, repeated syllable before hyphen, caps repetition)")
pat1 = re.compile(r"(?<![A-Za-z])([A-Za-z])[-–—]\s*\1?([A-Za-z]*)", re.I)
cnt = 0
for r in ds:
    en = r.get("en") or ""
    ar = r.get("ar") or ""
    if re.search(r"(?<![A-Za-z])[A-Za-z]-[A-Za-z]", en) or re.search(r"\b([A-Za-z]{1,2})[-–]\1", en, re.I) or re.search(r"\b([A-Za-z]{1,3})-\1?", en) and re.search(r"[A-Za-z]-[A-Za-z]", en):
        cnt += 1
        if cnt <= 80:
            print(" ", key(r), "| EN:", repr(en[:90]), "| AR:", repr(ar[:90]))
print("stutter-ish rows:", cnt)
