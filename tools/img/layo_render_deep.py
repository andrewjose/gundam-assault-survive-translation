#!/usr/bin/env python3
"""Like layo_render.py but follows type-4 nodes into child layers (type-4 'spr' = index of the child layer in LAYO
order), drawing each child at the node's first key position. Animation is ignored (first key only).
Usage: layo_render_deep.py file.ark LAYER OUT.png TEXDIR [TEXDIR2 ...] [--scale 3] [--w 480 --h 272] [--box] [--final]
--final: use each node's last-key colour/alpha (end state of fade-in animations)."""
import os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ark, gimcodec as G
a = sys.argv[1:]
def opt(k, dv):
    if k in a: i = a.index(k); v = a[i + 1]; del a[i:i + 2]; return int(v)
    return dv
sc = opt('--scale', 2); W = opt('--w', 480); H = opt('--h', 272)
box = '--box' in a
final = '--final' in a
if final: a.remove('--final')
if box: a.remove('--box')
arkp, root, out, dirs = a[0], a[1], a[2], a[3:]
d = open(arkp, 'rb').read(); A = ark.parse(d); spr = {s['i']: s for s in A['sprites']}
allnodes = list(ark.layo_nodes(d)); layers = []
for n in allnodes:
    if n['layer'] not in layers: layers.append(n['layer'])
cache = {}
def tex(name):
    if name not in cache:
        cache[name] = None
        for dd in dirs:
            p = os.path.join(dd, name)
            if os.path.exists(p): cache[name] = G.decode(open(p, 'rb').read())[0]['img'].convert('RGBA'); break
    return cache[name]
im = Image.new('RGBA', (W, H), (60, 64, 80, 255)); dr = ImageDraw.Draw(im); cnt = [0]
def draw(layer, ox, oy, depth=0):
    if depth > 8: return
    for n in allnodes:
        if n['layer'] != layer or not n['keys']: continue
        x = n['keys'][0][1][5] + ox; y = n['keys'][0][1][6] + oy
        if n['type'] == 4 and 0 <= n['spr'] < len(layers) and layers[n['spr']] != layer:
            draw(layers[n['spr']], x, y, depth + 1); continue
        if n['type'] != 5 or n['spr'] not in spr: continue
        s = spr[n['spr']]; t = tex(A['textures'][s['tex']])
        if t is None: continue
        c = t.crop((s['u'], s['v'], s['u'] + s['w'], s['v'] + s['h'])).resize((max(1, n['w'][0]), max(1, n['w'][1])), Image.BILINEAR)
        col = n['keys'][0][1][7] & 0xffffffff
        if final:   # colour of the last key (fade-ins start at alpha 0); short keys carry only the colour at [5]
            k = n['keys'][-1][1]; col = (k[7] if len(k) >= 13 else k[5]) & 0xffffffff
        if col != 0xffffffff:
            import numpy as np
            arr = np.array(c).astype(np.float32); mul = [(col >> sh & 255) / 255 for sh in (0, 8, 16, 24)]
            for i in range(4): arr[..., i] *= mul[i]
            c = Image.fromarray(arr.astype(np.uint8), 'RGBA')
        if 0 <= x < W and 0 <= y < H or True:
            tmp = Image.new('RGBA', (W, H), (0, 0, 0, 0)); tmp.paste(c, (x, y)); im.alpha_composite(tmp); cnt[0] += 1
            if box: dr.rectangle([x, y, x + n['w'][0] - 1, y + n['w'][1] - 1], outline=(255, 0, 255, 255))
draw(root, 0, 0)
im.resize((W * sc, H * sc), Image.NEAREST).convert('RGB').save(out); print(out, cnt[0], 'sprites')
