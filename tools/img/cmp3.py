#!/usr/bin/env python3
"""JP / old / new comparison strip from layo_render_deep.py outputs NAME_jp/old/new.png (rendered at --scale 2).
usage: cmp3.py DIR NAME x0 y0 x1 y1 [scale]  -> DIR/NAME_cmp.png (box in screen px)"""
import sys
from PIL import Image, ImageDraw
D, name = sys.argv[1], sys.argv[2]; box = [int(v) * 2 for v in sys.argv[3:7]]; sc = float(sys.argv[7]) if len(sys.argv) > 7 else 1
ims = [Image.open('%s/%s_%s.png' % (D, name, k)).crop(box) for k in ('jp', 'old', 'new')]
w, h = ims[0].size; S = Image.new('RGB', (w, (h + 14) * 3), (255, 255, 255)); d = ImageDraw.Draw(S)
for i, (k, im) in enumerate(zip(('JP', 'v0.4', 'new'), ims)): d.text((2, i * (h + 14)), k, fill=(0, 0, 0)); S.paste(im, (0, i * (h + 14) + 12))
if sc != 1: S = S.resize((int(S.width * sc), int(S.height * sc)))
S.save('%s/%s_cmp.png' % (D, name))
