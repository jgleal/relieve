"""PNG icons for installing the web as an app (manifest and iOS home screen), drawn from
the same mountain glyph as assets/favicon.svg.
Usage: python3 scripts/icons.py   (writes assets/icon-*.png)
"""
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
GREEN, PAPER = (37, 77, 64), (244, 240, 229)
PATHS = [[(10, 47), (27, 17), (39, 37), (46, 25), (58, 47)], [(19, 47), (28, 31), (38, 47)]]  # favicon.svg, 64-unit box

def icon(size, rounded, glyph=1.0):
    s = 4  # supersampling
    im = Image.new('RGBA', (size * s, size * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    full = size * s
    if rounded:
        d.rounded_rectangle((0, 0, full - 1, full - 1), radius=full * 16 // 64, fill=GREEN)
    else:
        d.rectangle((0, 0, full, full), fill=GREEN)
    k = full / 64 * glyph; off = full * (1 - glyph) / 2
    for line in PATHS:
        pts = [(off + x * k, off + y * k) for x, y in line]
        d.line(pts, fill=PAPER, width=round(3 * k), joint='curve')
    return im.resize((size, size), Image.Resampling.LANCZOS)

icon(192, True).save(ROOT / 'assets/icon-192.png')
icon(512, True).save(ROOT / 'assets/icon-512.png')
# maskable: full bleed, glyph inside the central safe zone
icon(512, False, .72).save(ROOT / 'assets/icon-maskable.png')
# iOS rounds the corners itself and does not want transparency
icon(180, False, .9).convert('RGB').save(ROOT / 'assets/apple-touch-icon.png')
print('icons ok')
