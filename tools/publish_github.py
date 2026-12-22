# -*- coding: utf-8 -*-
"""Publish the localization repository + release assets to GitHub (RenCopp/Five-Hearts-Arabic).

Uses the GitHub CLI (gh) for authentication/repo/release and dulwich for the git push
because git.exe is not installed on this machine.
"""
import os, shutil, subprocess, sys, json
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
os.chdir(ROOT)

REPO = "RenCopp/Five-Hearts-Arabic"
DESC = "Arabic (MSA) localization for Five Hearts Under One Roof (PC) - BepInEx runtime patch, installer, full translated data, glossary, TMX, LQA, subtitles and QA reports."
STAGING = Path(os.environ.get("TEMP", ".")) / "opencode" / "gh-publish" / "Five-Hearts-Arabic"
INCLUDE_DIRS = ["installer", "plugin", "build", "glossary", "tm", "lqa", "subtitles", "pseudo", "reports", "tools", "assets"]
INCLUDE_FILES = ["README.md", "LICENSE"]
EXCLUDE_PARTS = {"obj", "bin", "__pycache__", ".git", "node_modules"}

def run(cmd, **kw):
    print("+", " ".join(cmd) if isinstance(cmd, list) else cmd)
    return subprocess.run(cmd, check=True, capture_output=True, text=True, encoding="utf-8", **kw)

token = run(["gh", "auth", "token"]).stdout.strip()
print("token acquired:", bool(token))

# 1) create repo if needed
try:
    run(["gh", "api", f"repos/{REPO}"])
    print("repo already exists:", REPO)
except subprocess.CalledProcessError:
    out = run(["gh", "repo", "create", REPO, "--public", "--description", DESC])
    print(out.stdout.strip())
    print("repo created:", REPO)

# 2) stage content
if STAGING.exists():
    shutil.rmtree(STAGING)
STAGING.mkdir(parents=True)
copied = 0
for f in INCLUDE_FILES:
    src = ROOT / f
    if src.exists():
        shutil.copy2(src, STAGING / f)
        copied += 1
for d in INCLUDE_DIRS:
    src = ROOT / d
    if not src.exists():
        continue
    for p in src.rglob("*"):
        if p.is_dir():
            continue
        rel = p.relative_to(ROOT)
        if any(part in EXCLUDE_PARTS for part in rel.parts):
            continue
        dst = STAGING / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, dst)
        copied += 1
(STAGING / ".gitignore").write_text("__pycache__/\n*.pyc\nobj/\nbin/\n", encoding="utf-8", newline="\n")
print("staged files:", copied)

# 3) init repo + commit + push via dulwich
from dulwich import porcelain
from dulwich.repo import Repo

repo = Repo.init(str(STAGING))
# stage everything
paths = []
for p in STAGING.rglob("*"):
    if p.is_file():
        paths.append(p.relative_to(STAGING).as_posix())
print("staging paths:", len(paths))
porcelain.add(repo, paths=paths)
msg = "Initial release v1.0.0: Arabic (MSA) localization of Five Hearts Under One Roof (PC)"
author = b"RenCopp <267136760+RenCopp@users.noreply.github.com>"
sha = porcelain.commit(repo, message=msg.encode("utf-8"), author=author, committer=author)
print("commit:", sha.decode())
repo.refs[b"refs/heads/main"] = sha
try:
    del repo.refs[b"refs/heads/master"]
except KeyError:
    pass

remote_url = f"https://RenCopp:{token}@github.com/{REPO}.git"
print("pushing to GitHub ...")
porcelain.push(repo, remote_url, b"refs/heads/main:refs/heads/main")
print("push done")

# 4) release with assets
tag = "v1.0.0"
try:
    run(["gh", "release", "view", tag, "--repo", REPO])
    print("release already exists")
except subprocess.CalledProcessError:
    notes = (
        "## Five Hearts Under One Roof — Arabic Localization v1.0.0 (PC)\n\n"
        "Complete Modern Standard Arabic localization delivered as a non-destructive BepInEx runtime patch. Original game files are never modified.\n\n"
        "### Assets\n"
        "- **FiveHeartsArabic-Setup-1.0.0.exe** — Windows installer (auto-detects the Steam library, English/Arabic wizard, includes BepInEx loader, Arabic plugin, Noto Sans Arabic fonts, docs and uninstaller). Recommended.\n"
        "- **FiveHearts-Arabic-Player.zip** — portable manual-install layout (`BepInExLoader/`, `FiveHeartsArabic/`, docs, rollback script).\n"
        "- **FiveHearts-Arabic-Complete.zip** — complete localization package: localized resources, plugin source, glossary, TMX, LQA report, subtitles (SRT/WebVTT/TTML + timing table), pseudo-localization build, QA/UAT/accessibility/sign-off docs, tools and raw pipeline inputs.\n\n"
        "### Highlights\n"
        "- 5,800 rows (5,099 script + 701 STRING) across 512 script assets; all non-empty rows localized.\n"
        "- Full bilingual overhaul review (10 chunks, 1,458+ reviewed fixes merged) + final subtitle and choice-clarity passes.\n"
        "- Every choice option (107 episode choice groups / 316 options + 13 chat choices) reviewed for clarity; MBTI label/values in Arabic meaning + code.\n"
        "- Stutter rule enforced (`W-When` → `م-متى`), elongations and interjections preserved, no diacritics/tatweel, UTF-8 NFC, Western digits.\n"
        "- Validation PASS (0 failures) — see reports/qa_report.md and reports/validate_report.txt.\n"
        "- Tested rollback artifact (`tools/rollback.ps1` / Windows uninstaller); original game file hashes unchanged.\n"
    )
    out = run(["gh", "release", "create", tag, "--repo", REPO, "--title", "v1.0.0 — Arabic Localization (Installer + Plugin + Full Package)",
               "--notes", notes,
               "dist/FiveHeartsArabic-Setup-1.0.0.exe", "dist/FiveHearts-Arabic-Player.zip", "dist/FiveHearts-Arabic-Complete.zip"])
    print(out.stdout.strip())
print("PUBLISHED:", f"https://github.com/{REPO}")
