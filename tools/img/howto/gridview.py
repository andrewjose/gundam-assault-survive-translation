"""2x/3x view of a page with a 10px coordinate grid (helper for writing the layout spec).
usage: python3 -I gridview.py SRC.png OUT.png [scale]"""
import sys
from PIL import Image, ImageDraw
src, dst = sys.argv[1], sys.argv[2]; S = int(sys.argv[3]) if len(sys.argv) > 3 else 3
im = Image.open(src).convert('RGBA'); W, H = im.size
bg = Image.new('RGBA', im.size, (40, 40, 40, 255)); im = Image.alpha_composite(bg, im)
M = 24
big = Image.new('RGB', (W * S + M, H * S + M), (255, 255, 255))
big.paste(im.resize((W * S, H * S), Image.NEAREST).convert('RGB'), (M, M))
d = ImageDraw.Draw(big)
for x in range(0, W + 1, 10):
    c = (255, 0, 0) if x % 50 == 0 else (0, 160, 255)
    for y in range(M, H * S + M, 2 if x % 50 else 1): d.point((M + x * S, y), fill=c)
    if x % 20 == 0: d.text((M + x * S - 6, 2 if x % 40 else 12), str(x), fill=(0, 0, 0))
for y in range(0, H + 1, 10):
    c = (255, 0, 0) if y % 50 == 0 else (0, 160, 255)
    for x in range(M, W * S + M, 2 if y % 50 else 1): d.point((x, M + y * S), fill=c)
    d.text((0, M + y * S - 5), str(y), fill=(0, 0, 0))
big.save(dst)
