#!/usr/bin/env python3
"""Approximate on-screen render of one LAYO layer: every type-5 sprite node drawn at its first key position,
scaled to the node w x h (this is how the game sizes sprites). Child layers / animation are ignored; the first key's colour (ABGR multiply) is applied.
Usage: layo_render.py file.ark LAYER OUT.png TEXDIR [TEXDIR2 ...] [--scale 3]   (first TEXDIR holding the .gim wins)"""
import os, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ark, gimcodec as G
a = sys.argv[1:]; sc = 3
if '--scale' in a: i = a.index('--scale'); sc = int(a[i + 1]); del a[i:i + 2]
arkp, layer, out, dirs = a[0], a[1], a[2], a[3:]
d = open(arkp, 'rb').read(); A = ark.parse(d); spr = {s['i']: s for s in A['sprites']}
nodes = [n for n in ark.layo_nodes(d) if n['layer'] == layer and n['type'] == 5 and n['spr'] in spr and n['keys']]
cache = {}
def tex(name):
    if name not in cache:
        for dd in dirs:
            p = os.path.join(dd, name)
            if os.path.exists(p): cache[name] = G.decode(open(p, 'rb').read())[0]['img'].convert('RGBA'); break
        else: cache[name] = None
    return cache[name]
ox = max(0, -min(n['keys'][0][1][5] for n in nodes)); oy = max(0, -min(n['keys'][0][1][6] for n in nodes))   # negative x/y (e.g. option Data Install at x=-17)
W = max(n['keys'][0][1][5] + n['w'][0] for n in nodes) + 4 + ox; H = max(n['keys'][0][1][6] + n['w'][1] for n in nodes) + 4 + oy
im = Image.new('RGBA', (W, H), (60, 64, 80, 255))
for n in nodes:
    s = spr[n['spr']]; t = tex(A['textures'][s['tex']])
    if t is None: continue
    c = t.crop((s['u'], s['v'], s['u'] + s['w'], s['v'] + s['h'])).resize((max(1, n['w'][0]), max(1, n['w'][1])), Image.BILINEAR)
    col = n['keys'][0][1][7] & 0xffffffff
    if col != 0xffffffff:   # colour key = ABGR multiply (e.g. shop menu labels 0xFF404040 = dark grey ink)
        import numpy as np
        a = np.array(c).astype(np.float32); mul = [(col >> sh & 255) / 255 for sh in (0, 8, 16, 24)]
        for i in range(4): a[..., i] *= mul[i]
        c = Image.fromarray(a.astype(np.uint8), 'RGBA')
    im.alpha_composite(c, (n['keys'][0][1][5] + ox, n['keys'][0][1][6] + oy))
im.resize((W * sc, H * sc), Image.NEAREST).convert('RGB').save(out); print(out, len(nodes), 'nodes')
