#!/usr/bin/env python3
"""v0.4 low-severity fix check (emu): NEWADV/SPX space-after-f/r/t rule and the e-font space width.
usage: emu_pair_check.py EBOOT_en.BIN   -> prints per-string emu measure vs measure.py model, pen gaps; exit 1 on mismatch."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from emu import Emu, measure, draw
import measure as M
e = Emu(sys.argv[1]); bad = 0
S = ['Wipe out enemy forces', 'out enemy', 'ou enemy', 'for all', 'Fire at will', 'T R F 2 4 & x', 'out{CE} enemy',
     'Recon Unit Sweep', 'Space Fortress: A Baoa Qu', 'The Shuddering Mountain', 'cut  two', ' lead']
for s in S:
    b = s.encode('cp932')
    for sz in (14, 12, 10):
        em = measure(e, b, size=sz); mo = M.en_width(s, sz)
        ok = em == mo or (s.startswith(' '))   # leading space: engine reads the byte before the string (unknown to the model)
        bad += not ok
        if sz == 14:
            dr = draw(e, b, size=14); xs = [x for _, x, _ in dr]
            print('%-28s measure14=%3d model=%3d %s pens=%s' % (s, em, mo, 'OK' if ok else 'MISMATCH', xs[:12]))
        elif not ok: print('   size %d emu %d model %d MISMATCH' % (sz, em, mo))
# e-fonts (1..5): space = size>>1 now
for f in range(1, 6):
    r = {sz: (measure(e, b'BEAM RIFLE', size=sz, font=f) - measure(e, b'BEAMRIFLE', size=sz, font=f)) for sz in (10, 12)}
    print('e-font %d space px @10/@12:' % f, r[10], r[12]); bad += (r[10] != 5 or r[12] != 6)
print('ALL OK' if not bad else 'FAIL %d' % bad); sys.exit(1 if bad else 0)
