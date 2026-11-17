#!/usr/bin/env python3
"""Texture-filter bleed check (v0.5.1 #10 stray bar): the PSP samples sprites bilinearly, so ink in the 1-px ring
just outside a TXOS rect shows as a faint line at the sprite edge. Lists every sprite (used by a LAYO node) whose
outer ring holds visible pixels.
usage: edge_bleed.py file.ark TEXDIR [TEXDIR2 ...] [--min-alpha 16] [--only tex.gim]"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ark, gimcodec as G
a = sys.argv[1:]
mina = 16; only = None
if '--min-alpha' in a: i = a.index('--min-alpha'); mina = int(a[i + 1]); del a[i:i + 2]
if '--only' in a: i = a.index('--only'); only = a[i + 1]; del a[i:i + 2]
arkp, dirs = a[0], a[1:]
d = open(arkp, 'rb').read(); A = ark.parse(d)
used = {}
for n in ark.layo_nodes(d):
    if n['type'] == 5: used.setdefault(n['spr'], []).append(n['name'])
cache = {}
def alpha(name):
    if name not in cache:
        cache[name] = None
        for dd in dirs:
            p = os.path.join(dd, name)
            if os.path.exists(p): cache[name] = np.array(G.decode(open(p, 'rb').read())[0]['img'].convert('RGBA'))[..., 3]; break
    return cache[name]
hits = 0
for s in A['sprites']:
    if s['i'] not in used: continue
    tn = A['textures'][s['tex']]
    if only and tn != only: continue
    al = alpha(tn)
    if al is None: continue
    H, W = al.shape; u, v, w, h = s['u'], s['v'], s['w'], s['h']
    sides = {'left': (slice(v, v + h), u - 1), 'right': (slice(v, v + h), u + w)}
    out = []
    for k, (rows, col) in sides.items():
        if 0 <= col < W:
            c = int((al[rows, col] >= mina).sum())
            if c: out.append('%s col %d: %d px' % (k, col, c))
    for k, row in (('top', v - 1), ('bottom', v + h)):
        if 0 <= row < H:
            c = int((al[row, u:u + w] >= mina).sum())
            if c: out.append('%s row %d: %d px' % (k, row, c))
    if out:
        hits += 1; print('spr %3d %-16s (%d,%d,%d,%d) %s  nodes %s' % (s['i'], tn, u, v, w, h, '; '.join(out), ','.join(used[s['i']][:4])))
print('sprites with ink next to their rect:', hits)
