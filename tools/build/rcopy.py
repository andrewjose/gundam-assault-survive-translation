#!/usr/bin/env python3
"""Resumable chunked copy for slow mounts: rcopy.py SRC DST [--budget S]. Writes DST.part, renames
to DST once the size and MD5 match. Rerun until it prints DONE (exit 0; 1 = paused)."""
import hashlib, os, sys, time
src, dst = sys.argv[1], sys.argv[2]; budget = float(sys.argv[sys.argv.index('--budget') + 1]) if '--budget' in sys.argv else 150
CH = 16 << 20; part = dst + '.part'; t0 = time.time(); n = os.path.getsize(src)
if os.path.exists(dst) and os.path.getsize(dst) == n: print('DONE (exists)', dst); sys.exit(0)
done = os.path.getsize(part) // CH * CH if os.path.exists(part) else 0
with open(src, 'rb') as fi, open(part, 'r+b' if os.path.exists(part) else 'wb') as fo:
    fi.seek(done); fo.seek(done)
    while done < n:
        if time.time() - t0 > budget:
            fo.truncate(done); print('paused at %d/%d MB' % (done >> 20, n >> 20)); sys.exit(1)
        c = fi.read(CH); fo.write(c); done += len(c)
    fo.truncate(n)
def md5(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(CH), b''): h.update(c)
    return h.hexdigest()
a, b = md5(src), md5(part)
if a != b: print('MD5 MISMATCH', a, b); sys.exit(2)
os.replace(part, dst); print('DONE', dst, a)
