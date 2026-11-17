#!/usr/bin/env python3
"""Draft English replacements for label GIMs (preview + GIM), using the original GIM as template.
Each rect is cleared and the English text is drawn in the original ink colour, then pixels are
mapped to the nearest existing palette entry (palette unchanged), and encoded with gimcodec.
Usage: draft_labels.py SPEC.json OUTDIR
SPEC: [{"gim": path, "name": out-basename, "font": ttf, "size": px, "ink": [r,g,b],
        "labels": [[u,v,w,h,"Text"], ...], "align": "left"|"center", "condense": 1.0}]"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gimcodec as G

def render_text(text, font, h, ink, condense):
    # render at 4x then downsample for clean AA
    S = 4
    f = ImageFont.truetype(font[0], font[1] * S, index=font[2] if len(font) > 2 else 0)
    l, t, r, b = f.getbbox(text)
    im = Image.new('L', (r - l + 4 * S, h * S), 0)
    asc, desc = f.getmetrics()
    y = (h * S - (asc + desc)) // 2
    ImageDraw.Draw(im).text((2 * S - l, y), text, font=f, fill=255)
    w = max(1, int(round(im.width * condense / S)))
    a = im.resize((w, h), Image.LANCZOS)
    rgba = Image.new('RGBA', a.size, tuple(ink) + (0,))
    rgba.putalpha(a)
    # trim empty columns
    bb = a.getbbox()
    return rgba.crop((bb[0], 0, bb[2], h)) if bb else rgba

def main(spec, out):
    os.makedirs(out, exist_ok=True)
    for s in json.load(open(spec)):
        d = open(s['gim'], 'rb').read()
        r0 = G.decode(d)[0]; src = r0['img']
        pal = G._png_palette(src)
        img = src.convert('RGBA'); arr = np.array(img)
        for u, v, w, h, text in s['labels']:
            arr[v:v + h, u:u + w] = 0
            t = render_text(text, (s['font'], s['size']) + tuple(s.get('font_index', [])), h, s['ink'], s.get('condense', 1.0))
            if t.width > w:
                t = t.resize((w, h), Image.LANCZOS); print('  squeezed:', s['name'], text, 'to', w)
            x = u + (0 if s.get('align', 'left') == 'left' else (w - t.width) // 2)
            tile = Image.fromarray(arr[v:v + h, u:u + w].copy(), 'RGBA')
            tile.alpha_composite(t, (x - u, 0))
            arr[v:v + h, u:u + w] = np.array(tile)
        # map to nearest palette entry (alpha weighted)
        P = pal.astype(np.int32); A = arr.reshape(-1, 4).astype(np.int32)
        dd = ((A[:, None, :] - P[None, :, :]) ** 2 * np.array([1, 1, 1, 3])).sum(2)
        idx = dd.argmin(1).astype(np.uint8).reshape(arr.shape[:2])
        pim = Image.fromarray(idx, 'P'); pim.putpalette(pal.astype(np.uint8).tobytes(), 'RGBA')
        new = G.encode(d, [pim])
        open(os.path.join(out, s['name'] + '.gim'), 'wb').write(new)
        pim.save(os.path.join(out, s['name'] + '.png'))
        # before/after preview on a light button grey and dark bg, 4x
        def show(im, bg):
            b = Image.new('RGBA', im.size, bg); b.alpha_composite(im.convert('RGBA'))
            return b.resize((im.width * 4, im.height * 4), Image.NEAREST)
        bgs = s.get('preview_bg', [[200, 200, 200, 255], [40, 40, 50, 255]])
        tiles = [show(src, tuple(bg)) for bg in bgs] + [show(pim, tuple(bg)) for bg in bgs]
        W = sum(t.width for t in tiles) + 8 * len(tiles); H = max(t.height for t in tiles)
        pv = Image.new('RGBA', (W, H + 18), (16, 16, 16, 255)); x = 0
        dr = ImageDraw.Draw(pv)
        for i, t in enumerate(tiles):
            pv.paste(t, (x, 18)); dr.text((x, 2), ('before' if i < len(bgs) else 'after'), fill=(255, 255, 0, 255)); x += t.width + 8
        pv.convert('RGB').save(os.path.join(out, s['name'] + '_preview.png'))
        # verify the GIM decodes to the drafted indices
        chk = np.array(G.decode(new)[0]['img']); assert (chk == idx).all()
        print('ok', s['name'])

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
