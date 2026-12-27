# -*- coding: utf-8 -*-
"""Publish the v1.0.2 Arabic release and assets to GitHub, then remove v1.0.1."""
import subprocess, sys
sys.stdout.reconfigure(encoding="utf-8")

REPO = "RenCopp/Five-Hearts-Arabic"
TAG = "v1.0.2"
OLD_TAG = "v1.0.1"
TITLE = "خمسة قلوب تحت سقف واحد — التعريب العربي v1.0.2 (الحاسوب)"
DESC = "تعريب عربي كامل بالعربية الفصحى للعبة خمسة قلوب تحت سقف واحد (Five Hearts Under One Roof) على الحاسوب — إضافة تشغيل BepInEx ومثبّت وبيانات مترجمة كاملة ومسرد وTMX وتقرير جودة وترجمات نصية وتقارير فحص واعتماد. الإصدار 1.0.2 يصحّح اسم الشخصية غران (Gran) وأخطاء ترجمة إضافية."
ASSETS = [
    "dist/FiveHeartsArabic-Setup-1.0.2.exe",
    "dist/FiveHearts-Arabic-Player.zip",
    "dist/FiveHearts-Arabic-Complete.zip",
]

def run(args, check=True):
    print("+", " ".join(args[:4]), "..." if len(args) > 4 else "")
    r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        print("  rc=", r.returncode, "out=", r.stdout[-800:], "err=", r.stderr[-1500:])
        if check:
            sys.exit(1)
    elif r.stdout.strip():
        print("  ", r.stdout.strip()[-700:])
    return r

run(["gh", "repo", "edit", REPO, "--description", DESC])

r = run(["gh", "release", "view", TAG, "--repo", REPO, "--json", "tagName"], check=False)
if r.returncode == 0:
    print("release exists, editing")
    run(["gh", "release", "edit", TAG, "--repo", REPO, "--title", TITLE, "--notes-file", "work/release_notes.md"])
    run(["gh", "release", "upload", TAG, "--repo", REPO, "--clobber"] + ASSETS)
else:
    print("creating release")
    run(["gh", "release", "create", TAG, "--repo", REPO, "--target", "main", "--latest",
         "--title", TITLE, "--notes-file", "work/release_notes.md"] + ASSETS)

# Remove superseded release and tag
r = run(["gh", "release", "delete", OLD_TAG, "--repo", REPO, "--yes", "--cleanup-tag"], check=False)
print("delete", OLD_TAG, "rc=", r.returncode)

run(["gh", "release", "view", TAG, "--repo", REPO, "--json", "tagName,name,isLatest,isDraft,isPrerelease,url,assets"])
r = run(["gh", "release", "list", "--repo", REPO, "--limit", "10", "--json", "tagName,isLatest,isDraft"])
print(r.stdout)
r = run(["gh", "api", f"repos/{REPO}/git/matching-refs/tags"])
print(r.stdout)
