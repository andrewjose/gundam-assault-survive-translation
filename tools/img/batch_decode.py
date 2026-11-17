#!/usr/bin/env python3
"""Decode every .gim under SRC to PNGs under DST (same relative paths) and run the
byte-identical round-trip test via PNG files on disk. Resumable; writes results to
DST/_rt.tsv (path, status, fmt, w, h, npics).  Usage: batch_decode.py SRC DST [shard N]"""
import os, sys, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gimcodec as G
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
shard, nsh = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, 1)
files = sorted(os.path.join(r, f) for r, ds, fs in os.walk(src) for f in fs if f.lower().endswith('.gim'))
files = files[shard::nsh]
log = os.path.join(dst, '_rt.%d.tsv' % shard)
done = set()
if os.path.exists(log):
    done = {l.split('\t')[0] for l in open(log)}
os.makedirs(dst, exist_ok=True)
L = open(log, 'a')
for p in files:
    rel = os.path.relpath(p, src)
    if rel in done: continue
    try:
        d = open(p, 'rb').read()
        res = G.decode(d)
        base = os.path.join(dst, rel)[:-4]
        os.makedirs(os.path.dirname(base), exist_ok=True)
        for r in res: r['img'].save(base + r['suffix'] + '.png')
        ims = [Image.open(base + r['suffix'] + '.png') for r in res]
        ok = G.encode(d, ims) == d
        r0 = res[0]
        L.write('%s\t%s\t%d\t%d\t%d\t%d\n' % (rel, 'OK' if ok else 'FAIL', r0['fmt'], r0['w'], r0['h'], len(res)))
    except Exception as e:
        L.write('%s\tERR %s\t0\t0\t0\t0\n' % (rel, repr(e)[:100]))
    L.flush()
