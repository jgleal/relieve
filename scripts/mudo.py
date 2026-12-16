"""Blank Iberian map for the aguas syllabus: land, sea, coast and borders, no names and no
rivers (the app draws the rivers of the syllabus on top, as an exam map would).

Same frame and projection as the colour Iberian maps: equirectangular, 11W..4.5E, 35N..45.5N,
so it shares their coordinates (1000 x 885 map units). Data: Natural Earth 1:10m vector
(public domain). NE_CACHE=<dir> reuses downloaded files.
Usage: python3 scripts/mudo.py   (writes assets/mudo-iberia.webp)
"""
import json, os, urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
from shapely.geometry import shape, box

ROOT = Path(__file__).resolve().parents[1]
REV = 'ca96624a56bd078437bca8184e78163e5039ad19'
W, H = 3000, 2655
X0, X1, Y0, Y1 = -11, 4.5, 35, 45.5
SEA, LAND, COAST, BORDER = (214, 230, 238), (247, 244, 234), (92, 98, 96), (170, 166, 156)

def layer(name):
    cache = os.environ.get('NE_CACHE')
    local = Path(cache or '.') / f'{name}.geojson'
    if cache and local.exists():
        return json.loads(local.read_text())['features']
    url = f'https://raw.githubusercontent.com/nvkelso/natural-earth-vector/{REV}/geojson/{name}.geojson'
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'relieve-build/1.0'}), timeout=120) as r:
        return json.load(r)['features']

px = lambda lon, lat: ((lon - X0) / (X1 - X0) * W, (Y1 - lat) / (Y1 - Y0) * H)
frame = box(X0 - 1, Y0 - 1, X1 + 1, Y1 + 1)
im = Image.new('RGB', (W, H), SEA)
d = ImageDraw.Draw(im)
rings = []
for f in layer('ne_10m_land'):
    g = shape(f['geometry'])
    if not g.intersects(frame):
        continue
    g = g.intersection(frame)
    for p in getattr(g, 'geoms', [g]):
        if p.geom_type == 'Polygon':
            rings.append([px(*c) for c in p.exterior.coords])
for r in rings:
    d.polygon(r, fill=LAND)
for f in layer('ne_10m_admin_0_boundary_lines_land'):
    g = shape(f['geometry'])
    if g.intersects(frame):
        for l in getattr(g, 'geoms', [g]):
            pts = [px(*c) for c in l.coords]
            for i in range(0, len(pts) - 1, 2):  # dashed
                d.line(pts[i:i + 2], fill=BORDER, width=3)
for r in rings:
    d.line(r + r[:1], fill=COAST, width=3, joint='curve')
im = im.filter(ImageFilter.SMOOTH)
im.save(ROOT / 'assets/mudo-iberia.webp', quality=90, method=6)
print('mudo-iberia', im.size)
