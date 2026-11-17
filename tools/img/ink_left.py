#!/usr/bin/env python3
"""Left ink edge of each LAYO row (v0.6.1 #11): for every layer given, groups type-5 nodes by y and prints the x of the first
drawn pixel of the leftmost node (node x + first column with alpha > 40 in its sprite, scaled to the node width).
usage: ink_left.py file.ark LAYER[,LAYER] TEXDIR [TEXDIR2 ...]"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ark, gimcodec as G
arkp, layers, dirs = sys.argv[1], sys.argv[2].split(','), sys.argv[3:]
d = open(arkp, 'rb').read(); A = ark.parse(d); spr = {s['i']: s for s in A['sprites']}
cache = {}
def tex(n):
    if n not in cache:
        for dd in dirs:
            p = os.path.join(dd, n)
            if os.path.exists(p): cache[n] = np.array(G.decode(open(p, 'rb').read())[0]['img'].convert('RGBA'))[..., 3]; break
    return cache[n]
for L in layers:
    rows = {}
    for n in ark.layo_nodes(d):
        if n['layer'] != L or n['type'] != 5 or not n['keys']: continue
        s = spr[n['spr']]; a = tex(A['textures'][s['tex']])[s['v']:s['v'] + s['h'], s['u']:s['u'] + s['w']]
        cols = np.nonzero((a > 40).any(0))[0]; x = n['keys'][0][1][5]; y = n['keys'][0][1][6]
        il = x + (cols.min() * n['w'][0] / s['w'] if len(cols) else 0)
        rows.setdefault(y, []).append((il, x, n['name']))
    for y in sorted(rows):
        r = sorted(rows[y]); print('%-16s y=%3d ink_left=%5.1f node x=%3d %s' % (L, y, r[0][0], r[0][1], ' '.join(t[2] for t in r)))
