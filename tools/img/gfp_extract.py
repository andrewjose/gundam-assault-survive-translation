#!/usr/bin/env python3
"""Extract the embedded GIM from Artdink .gfp cockpit face files ('.GFP1.00' header;
one 'MIG.00.1PSP' GIM at offset 0x80 + animation part table) and decode to PNG.
Usage: gfp_extract.py OUTDIR file.gfp [...]"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gimcodec as G
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
for p in sys.argv[2:]:
    d = open(p, 'rb').read(); i = d.find(b'MIG.00.1PSP')
    if i < 0: print('no GIM', p); continue
    sz = 16 + struct.unpack_from('<I', d, i + 20)[0]   # root block size
    g = d[i:i + sz]; b = os.path.join(out, os.path.basename(p)[:-4])
    open(b + '.gim', 'wb').write(g)
    for r in G.decode(g): r['img'].save(b + r['suffix'] + '.png')
    print('OK  ' if G.roundtrip(g) else 'FAIL', p, 'gim@0x%x size %d' % (i, sz))
