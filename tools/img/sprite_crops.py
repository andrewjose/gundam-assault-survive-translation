#!/usr/bin/env python3
"""Sheet of every ARK sprite rect cut from a GIM: label 'n: u,v,w,h  ark#ids', original crop | other crop(s).
Usage (in a dir with fs/ and gdall/): sprite_crops.py NAME.gim OUT.png png1 [png2 ...] [--scale 3] [--bg r,g,b]"""
import os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sprites
a = sys.argv[1:]; sc = 3; bg = (70, 70, 90)
if '--bg' in a: i = a.index('--bg'); bg = tuple(int(x) for x in a[i + 1].split(',')); del a[i:i + 2]
if '--scale' in a: i = a.index('--scale'); sc = int(a[i + 1]); del a[i:i + 2]
name, out, pngs = a[0], a[1], a[2:]
res = sprites.find(['fs', 'gdall'], name)
ims = [Image.open(p).convert('RGBA') for p in pngs]
rows = []
for n, k in enumerate(sorted(res, key=lambda k: (k[1], k[0]))):
    u, v, w, h = k
    cs = [im.crop((u, v, u + w, v + h)).resize((w * sc, h * sc), Image.NEAREST) for im in ims]
    W = max(260, sum(c.width + 8 for c in cs)); H = 12 + max(c.height for c in cs)
    r = Image.new('RGBA', (W, H), bg + (255,)); d = ImageDraw.Draw(r)
    ids = ' '.join(sorted(set(x.split('/')[-1] for x in res[k])))[:60]
    d.text((2, 0), '%d: %d,%d,%d,%d  %s' % (n, u, v, w, h, ids), fill=(255, 255, 0, 255))
    x = 0
    for c in cs: r.alpha_composite(c, (x, 12)); x += c.width + 8
    rows.append(r)
cols = 1 if rows and rows[0].width > 400 else 2
colw = max(r.width for r in rows); per = (len(rows) + cols - 1) // cols
H = max(sum(r.height + 3 for r in rows[c * per:(c + 1) * per]) for c in range(cols))
S = Image.new('RGB', (colw * cols + 10 * (cols - 1), H), (30, 30, 30))
for c in range(cols):
    y = 0
    for r in rows[c * per:(c + 1) * per]: S.paste(r, (c * (colw + 10), y)); y += r.height + 3
S.save(out); print(out, S.size, len(rows))
