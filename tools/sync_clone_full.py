# -*- coding: utf-8 -*-
"""Copy every git-tracked file from the workspace into the GitHub clone, plus new v1.0.2 files."""
import os, shutil, subprocess, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
WS = Path(r"C:\Users\Risot\FiveHearts-Arabic")
CL = Path(os.environ["TEMP"]) / "opencode" / "gh-test"
GIT = str(Path(os.environ["TEMP"]) / "opencode" / "mingit" / "cmd" / "git.exe")

tracked = subprocess.run([GIT, "-C", str(CL), "ls-files"], capture_output=True, text=True, encoding="utf-8").stdout.splitlines()
new_files = [
    "reports/screenshots/v102-01-mainmenu.png",
    "tools/apply_v102_fixes.py",
    "tools/verify_gran.py",
    "tools/sync_clone_full.py",
]
copied = 0
missing = []
for rel in tracked + new_files:
    src = WS / rel
    dst = CL / rel
    if not src.exists():
        missing.append(rel)
        continue
    dst.parent.mkdir(parents=True, exist_ok=True)
    if (not dst.exists()) or (src.stat().st_size != dst.stat().st_size) or (src.read_bytes() != dst.read_bytes()):
        shutil.copy2(src, dst)
        copied += 1
print("tracked:", len(tracked), "copied:", copied, "missing in workspace:", len(missing))
for m in missing[:20]:
    print("  MISSING", m)
for rel in new_files:
    r = subprocess.run([GIT, "-C", str(CL), "add", "--", rel], capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        print("add failed", rel, r.stderr[-300:])
r = subprocess.run([GIT, "-C", str(CL), "status", "--short"], capture_output=True, text=True, encoding="utf-8")
lines = r.stdout.splitlines()
print("changed entries:", len(lines))
for ln in lines[:40]:
    print(" ", ln)
