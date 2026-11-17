#!/usr/bin/env python3
"""Before/after sheet: each row = label + images side by side (or stacked with --vert) on a checker/grey bg.
Usage: stack_sheet.py OUT.png [--scale N] [--bg r,g,b] [--vert] -- label png1 png2 [png3] , label png1 ...
(rows separated by a lone ',')"""
import sys
from PIL import Image, ImageDraw
a = sys.argv[1:]; out = a.pop(0); sc = 1; bg = (90, 90, 110); vert = False
while a and a[0] != '--':
    k = a.pop(0)
    if k == '--scale': sc = int(a.pop(0))
    elif k == '--bg': bg = tuple(int(x) for x in a.pop(0).split(','))
    elif k == '--vert': vert = True
a.pop(0)
rows = [[]]
for t in a:
    if t == ',': rows.append([])
    else: rows[-1].append(t)
rows = [r for r in rows if r]
R = []
for r in rows:
    ims = [Image.open(p).convert('RGBA') for p in r[1:]]
    ims = [i.resize((i.width * sc, i.height * sc), Image.NEAREST) for i in ims]
    if vert:
        w = max(i.width for i in ims); h = sum(i.height + 4 for i in ims)
    else:
        w = sum(i.width + 6 for i in ims); h = max(i.height for i in ims)
    c = Image.new('RGBA', (w, h + 12), bg + (255,)); d = ImageDraw.Draw(c); d.text((2, 0), r[0], fill=(255, 255, 0, 255))
    x = y = 0
    for i in ims:
        c.alpha_composite(i, (x, 12 + y))
        if vert: y += i.height + 4
        else: x += i.width + 6
    R.append(c)
W = max(c.width for c in R); H = sum(c.height + 4 for c in R)
S = Image.new('RGB', (W, H), (40, 40, 40)); y = 0
for c in R: S.paste(c, (0, y)); y += c.height + 4
S.save(out); print(out, S.size)
