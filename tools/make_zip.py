# -*- coding: utf-8 -*-
"""Create final distribution zips in dist/.

  dist/FiveHearts-Arabic-Player.zip    : ready-to-install runtime patch + loader + README + key docs
  dist/FiveHearts-Arabic-Complete.zip  : complete localization deliverables, tools and QA documentation
"""
import os, sys, zipfile
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
os.chdir(ROOT)
DIST = Path("dist")
DIST.mkdir(exist_ok=True)

EXCLUDE_DIRS = {"dist", "obj", "bin", "__pycache__", ".git", "node_modules"}

def add_tree(zf, base, arc_root=None, exclude=()):
    base = Path(base)
    if not base.exists():
        return 0
    n = 0
    for p in sorted(base.rglob("*")):
        if p.is_dir():
            continue
        rel = p.relative_to(base)
        if any(part in EXCLUDE_DIRS for part in rel.parts):
            continue
        if any(str(rel).replace("\\", "/").startswith(e) for e in exclude):
            continue
        arc = str(Path(arc_root) / rel).replace("\\", "/") if arc_root else p.as_posix()
        zf.write(p, arc)
        n += 1
    return n

def add_files(zf, files):
    n = 0
    for f in files:
        p = Path(f)
        if p.exists():
            zf.write(p, p.as_posix())
            n += 1
    return n

# ---------------------------------------------------------------- player zip
with zipfile.ZipFile(DIST / "FiveHearts-Arabic-Player.zip", "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
    n = 0
    n += add_tree(zf, "plugin/dist", "FiveHeartsArabic")
    n += add_tree(zf, "plugin/vendor/bepinex", "BepInExLoader")
    n += add_files(zf, ["README.md", "LICENSE", "reports/style_guide.md", "reports/rollback.md", "reports/original_files_hashes.tsv",
                        "tools/rollback.ps1", "assets/fonts/OFL.txt", "glossary/glossary.csv"])
    print("player zip files:", n)

# ---------------------------------------------------------------- complete zip
with zipfile.ZipFile(DIST / "FiveHearts-Arabic-Complete.zip", "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
    n = 0
    for item in ["README.md", "LICENSE", "build", "plugin", "glossary", "tm", "lqa", "subtitles", "pseudo", "reports",
                 "tools", "assets", "installer", "work", "source"]:
        p = Path(item)
        if p.is_dir():
            n += add_tree(zf, p)
        elif p.exists():
            zf.write(p, p.as_posix()); n += 1
    print("complete zip files:", n)

for p in sorted(DIST.glob("*.zip")):
    print(p.as_posix(), round(p.stat().st_size / 1048576, 2), "MB")
