#!/usr/bin/env python3
"""List every ARK sprite rect (TXOS) that cuts from a given GIM, across all .ark files, and
optionally render the crops into a labeled sheet.
Usage: sprites.py ROOT gimname.gim [ROOT2 ...] [--png decoded.png --out sheet.png]"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ark
def find(roots, name):
    res = {}
    for root in roots:
        for r, ds, fs in os.walk(root):
            for f in fs:
                if not f.endswith('.ark'): continue
                p = os.path.join(r, f); a = ark.parse(open(p, 'rb').read())
                for s in a['sprites']:
                    if s['tex'] < len(a['textures']) and a['textures'][s['tex']].lower() == name.lower():
                        res.setdefault((s['u'], s['v'], s['w'], s['h']), []).append('%s#%d' % (os.path.relpath(p, root), s['i']))
    return res
if __name__ == '__main__':
    args = sys.argv[1:]; png = out = None
    if '--png' in args: i = args.index('--png'); png = args[i + 1]; del args[i:i + 2]
    if '--out' in args: i = args.index('--out'); out = args[i + 1]; del args[i:i + 2]
    name = args[-1]; roots = args[:-1]
    res = find(roots, name)
    for k in sorted(res, key=lambda k: (k[1], k[0])): print(k, res[k][:4])
    if png and out:
        from PIL import Image, ImageDraw
        im = Image.open(png).convert('RGBA'); S = int(os.environ.get('SCALE', '4'))
        big = Image.new('RGBA', im.size, (120, 120, 130, 255)); big.alpha_composite(im)
        big = big.resize((im.width * S, im.height * S), Image.NEAREST); d = ImageDraw.Draw(big)
        for n, (u, v, w, h) in enumerate(sorted(res, key=lambda k: (k[1], k[0]))):
            d.rectangle([u * S, v * S, (u + w) * S - 1, (v + h) * S - 1], outline=(255, 0, 0, 255))
            d.text((u * S + 2, v * S + 1), str(n), fill=(255, 255, 0, 255))
        big.convert('RGB').save(out)
