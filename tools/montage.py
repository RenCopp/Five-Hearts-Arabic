"""Build a contact sheet from screenshots (crop bottom subtitle band or full frame).

Usage: py tools/montage.py <out.png> [--full] [--cols N] <img1> <img2> ...
"""
import sys
from PIL import Image, ImageDraw

def main():
    args = sys.argv[1:]
    full = False
    cols = 1
    out = None
    files = []
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--full":
            full = True
        elif a == "--cols":
            i += 1
            cols = int(args[i])
        elif out is None:
            out = a
        else:
            files.append(a)
        i += 1
    tiles = []
    for f in files:
        im = Image.open(f).convert("RGB")
        w, h = im.size
        if not full:
            # bottom 32% band (subtitles / dialogue) + a thin slice of the middle
            im = im.crop((0, int(h * 0.68), w, h))
        tw = 960
        th = int(im.height * tw / im.width)
        im = im.resize((tw, th), Image.LANCZOS)
        d = ImageDraw.Draw(im)
        label = f.replace("\\", "/").split("/")[-1]
        d.rectangle((0, 0, 9 * len(label) + 8, 18), fill=(0, 0, 0))
        d.text((4, 3), label, fill=(255, 255, 0))
        tiles.append(im)
    rows = (len(tiles) + cols - 1) // cols
    cw = max(t.width for t in tiles)
    ch = max(t.height for t in tiles)
    sheet = Image.new("RGB", (cw * cols, ch * rows), (20, 20, 20))
    for idx, t in enumerate(tiles):
        sheet.paste(t, ((idx % cols) * cw, (idx // cols) * ch))
    sheet.save(out)
    print("saved", out, sheet.size)

if __name__ == "__main__":
    main()
