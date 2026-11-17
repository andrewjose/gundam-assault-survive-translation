#!/usr/bin/env python3
"""Contact sheets from PNG lists.
Usage: contact.py LIST.tsv OUTPREFIX [--cols 5] [--cell 300x190] [--per 30] [--trio]
LIST.tsv lines: label<TAB>png_path[<TAB>png_path2]  (2nd path -> drawn side-by-side, e.g. orig | v1.1)
Images are composited on a dark checker so white/alpha text is visible; small images
are upscaled by an integer factor (nearest), big ones downscaled."""
import sys
from PIL import Image, ImageDraw, ImageFont
args = sys.argv[1:]
lst, out = args[0], args[1]
args = [a for a in args if a != '--trio']
opt = dict(zip(args[2::2], args[3::2]))
cols = int(opt.get('--cols', 5)); per = int(opt.get('--per', 30))
cw, ch = map(int, opt.get('--cell', '300x190').split('x'))
LH = 14
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 11)
def checker(w, h):
    bg = Image.new('RGBA', (w, h), (118, 118, 128, 255)); d = ImageDraw.Draw(bg)
    for y in range(0, h, 8):
        for x in range(0, w, 8):
            if (x // 8 + y // 8) % 2: d.rectangle([x, y, x + 7, y + 7], fill=(138, 138, 148, 255))
    return bg
TRIO = '--trio' in sys.argv
def trio(im):
    """white bg | black bg | alpha mask, stacked vertically (or side by side if tall)"""
    im = im.convert('RGBA'); w, h = im.size
    a = Image.new('RGBA', im.size, (255, 255, 255, 255)); a.alpha_composite(im)
    b = Image.new('RGBA', im.size, (0, 0, 0, 255)); b.alpha_composite(im)
    m = im.getchannel('A').convert('RGBA')
    if w >= h:
        o = Image.new('RGBA', (w, h * 3 + 4), (255, 0, 255, 255)); o.paste(a, (0, 0)); o.paste(b, (0, h + 2)); o.paste(m, (0, 2 * h + 4))
    else:
        o = Image.new('RGBA', (w * 3 + 4, h), (255, 0, 255, 255)); o.paste(a, (0, 0)); o.paste(b, (w + 2, 0)); o.paste(m, (2 * w + 4, 0))
    return o
def fit(im, w, h):
    im = im.convert('RGBA')
    if TRIO: im = trio(im)
    s = min(w / im.width, h / im.height)
    if s >= 1: s = max(1, min(int(s), 4)); im = im.resize((im.width * s, im.height * s), Image.NEAREST)
    else: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    bg = checker(im.width, im.height); bg.alpha_composite(im); return bg
rows = [l.rstrip('\n').split('\t') for l in open(lst, encoding='utf-8') if l.strip()]
for si in range(0, len(rows), per):
    chunk = rows[si:si + per]; nr = (len(chunk) + cols - 1) // cols
    S = Image.new('RGBA', (cols * cw, nr * (ch + LH)), (16, 16, 16, 255)); D = ImageDraw.Draw(S)
    for i, r in enumerate(chunk):
        x0 = (i % cols) * cw; y0 = (i // cols) * (ch + LH)
        paths = r[1:]
        sub = (cw - 4 - 4 * (len(paths) - 1)) // len(paths)
        for j, p in enumerate(paths):
            try: t = fit(Image.open(p), sub, ch - 4)
            except Exception as e: t = Image.new('RGBA', (sub, 20), (128, 0, 0, 255))
            S.paste(t, (x0 + 2 + j * (sub + 4), y0 + 2))
        D.text((x0 + 2, y0 + ch), r[0][-46:], font=font, fill=(255, 255, 0, 255))
    S.convert('RGB').save('%s_%03d.png' % (out, si // per))
    print('%s_%03d.png' % (out, si // per), len(chunk))
