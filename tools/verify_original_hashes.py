# -*- coding: utf-8 -*-
"""Verify original game files against the baseline hash TSV."""
import hashlib, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(r"C:\Users\Risot\FiveHearts-Arabic")
GAME = Path(r"D:\SteamLibrary\steamapps\common\Five Hearts Under One Roof")
tsv = ROOT / "reports" / "original_files_hashes.tsv"
n = ok = 0
bad = []
for line in tsv.read_text(encoding="utf-8-sig").splitlines():
    parts = line.split("\t")
    if len(parts) < 2 or len(parts[1]) != 64:
        continue
    n += 1
    rel, want = parts[0], parts[1].lower()
    p = GAME / rel
    if not p.exists():
        bad.append((rel, "missing")); continue
    got = hashlib.sha256(p.read_bytes()).hexdigest()
    if got == want:
        ok += 1
    else:
        bad.append((rel, got[:12] + " != " + want[:12]))
print("baseline rows:", n, "ok:", ok, "bad:", len(bad))
for b in bad[:20]:
    print(" ", b)
