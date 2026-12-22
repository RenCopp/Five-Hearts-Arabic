# -*- coding: utf-8 -*-
"""Export Arabic subtitles (SRT, WebVTT, TTML) and a subtitle timing table.

Source of truth: build/ar_final_dataset.json (asset, pos, en, ar, show, hide).
Game-authored display times are never altered; the timing table flags rows that
violate the project subtitle QA thresholds:
  * <= 2 wrapped lines at 42 chars/line
  * <= 42 chars per line
  * display time >= max(1.2, chars / 13)
"""
import csv, html, json, math, os, re, shutil, sys
from collections import defaultdict
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
os.chdir(ROOT)

OUT = Path("subtitles")
for sub in ("srt", "vtt", "ttml"):
    d = OUT / sub
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True, exist_ok=True)

def num(v):
    try:
        return float(v)
    except Exception:
        return None

def fmt_srt(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

def fmt_vtt(t):
    return fmt_srt(t).replace(",", ".")

def fmt_ttml(t):
    return fmt_vtt(t)

ds = json.load(open("build/ar_final_dataset.json", encoding="utf-8"))
by_asset = defaultdict(list)
skipped_bad_time = []
for r in ds:
    if r["kind"] != "script" or not (r.get("ar") or "").strip():
        continue
    if r.get("show") is None or r.get("hide") is None:
        continue
    s, h = num(r["show"]), num(r["hide"])
    if s is None or h is None:
        skipped_bad_time.append({"asset": r["asset"], "pos": r["pos"], "show": r["show"], "hide": r["hide"]})
        continue
    r["_s"], r["_h"] = s, h
    by_asset[r["asset"]].append(r)

timing_rows = []
summary = {"timed_rows": 0, "assets_with_subtitles": 0, "cues_over_2_lines": 0, "cues_over_42_chars_per_line": 0,
           "cues_below_min_display": 0, "cues_bad_duration": 0, "overlapping_cues": 0, "max_chars": 0,
           "chars_formula_violation": 0, "skipped_non_numeric_time": skipped_bad_time}

for asset in sorted(by_asset):
    rows = sorted(by_asset[asset], key=lambda r: (r["_s"], r["pos"]))
    srt_lines, vtt_lines = [], ["WEBVTT", ""]
    ttml_lines = ['<?xml version="1.0" encoding="UTF-8"?>',
                  '<tt xmlns="http://www.w3.org/ns/ttml" xmlns:tts="http://www.w3.org/ns/ttml#styling" xml:lang="ar">',
                  '  <head><styling><style xml:id="ar" tts:direction="rtl" tts:unicodeBidi="normal" tts:textAlign="right"/></styling></head>',
                  '  <body><div>']
    prev_end = None
    for cue_idx, r in enumerate(rows, 1):
        s, h = r["_s"], r["_h"]
        ar = r["ar"]
        if h <= s:
            summary["cues_bad_duration"] += 1
            h_eff = s + 0.5  # export-only guard; timing table keeps authored values
        else:
            h_eff = h
        overlap = prev_end is not None and s < prev_end - 1e-6
        if overlap:
            summary["overlapping_cues"] += 1
        prev_end = max(prev_end or 0.0, h)
        txt = re.sub(r"<[^>]+>", "", ar)
        dur = h - s
        chars = len(txt)
        lines = txt.split("\n")
        est_lines = sum(max(1, math.ceil(len(ln) / 42)) for ln in lines)
        max_line = max(len(ln) for ln in lines)
        min_disp = max(1.2, chars / 13.0)
        meets = dur >= min_disp - 1e-9
        summary["timed_rows"] += 1
        summary["max_chars"] = max(summary["max_chars"], chars)
        if est_lines > 2: summary["cues_over_2_lines"] += 1
        if max_line > 42: summary["cues_over_42_chars_per_line"] += 1
        if not meets: summary["cues_below_min_display"] += 1
        if chars > 84: summary["chars_formula_violation"] += 1
        flags = []
        if h <= s: flags.append("bad_duration")
        if overlap: flags.append("overlap_prev")
        if est_lines > 2: flags.append("over_2_lines")
        if max_line > 42: flags.append("over_42_per_line")
        if not meets: flags.append("below_min_display")
        timing_rows.append({
            "asset": asset, "pos": r["pos"], "cue_index": cue_idx, "start_s": f"{s:.3f}", "end_s": f"{h:.3f}",
            "duration_s": f"{dur:.3f}", "chars": chars, "min_display_s": f"{min_disp:.2f}", "meets_min_display": "yes" if meets else "no",
            "lines": len(lines), "est_wrapped_lines": est_lines, "over_2_lines": "yes" if est_lines > 2 else "no",
            "max_line_chars": max_line, "over_42_per_line": "yes" if max_line > 42 else "no", "flags": ",".join(flags),
            "text": txt,
        })
        # SRT
        srt_lines += [str(cue_idx), f"{fmt_srt(s)} --> {fmt_srt(h_eff)}", ar, ""]
        # WebVTT
        vtt_lines += [str(cue_idx), f"{fmt_vtt(s)} --> {fmt_vtt(h_eff)}", ar, ""]
        # TTML
        ttml_lines.append(f'    <p xml:id="{asset}_{r["pos"]}" begin="{fmt_ttml(s)}" end="{fmt_ttml(h_eff)}" style="ar">{html.escape(ar)}</p>')
    summary["assets_with_subtitles"] += 1
    (OUT / "srt" / f"{asset}.srt").write_text("\n".join(srt_lines).rstrip("\n") + "\n", encoding="utf-8", newline="\n")
    (OUT / "vtt" / f"{asset}.vtt").write_text("\n".join(vtt_lines).rstrip("\n") + "\n", encoding="utf-8", newline="\n")
    ttml_lines += ["  </div></body>", "</tt>"]
    (OUT / "ttml" / f"{asset}.ttml").write_text("\n".join(ttml_lines) + "\n", encoding="utf-8", newline="\n")

cols = ["asset", "pos", "cue_index", "start_s", "end_s", "duration_s", "chars", "min_display_s", "meets_min_display",
        "lines", "est_wrapped_lines", "over_2_lines", "max_line_chars", "over_42_per_line", "flags", "text"]
with open(OUT / "subtitle_timing.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols, quoting=csv.QUOTE_ALL, lineterminator="\n")
    w.writeheader()
    w.writerows(timing_rows)
(OUT / "timing_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
print(json.dumps(summary, ensure_ascii=True, indent=1))
print("timing table rows:", len(timing_rows))
