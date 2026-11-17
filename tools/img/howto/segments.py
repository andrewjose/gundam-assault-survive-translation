"""List flat-colour regions (flood fill, floating range) of a page: helper to find exact panel/tag boxes.
usage: python3 -I segments.py PAGE.png [minarea=150] [diff=7] [y0 y1]"""
import sys
import numpy as np, cv2
from PIL import Image
a = np.array(Image.open(sys.argv[1]).convert('RGB'))
mina = int(sys.argv[2]) if len(sys.argv) > 2 else 150
diff = int(sys.argv[3]) if len(sys.argv) > 3 else 7
yr = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (0, a.shape[0])
H, W = a.shape[:2]
done = np.zeros((H, W), bool)
out = []
for y in range(yr[0], yr[1], 2):
    for x in range(0, W, 2):
        if done[y, x]: continue
        m = np.zeros((H + 2, W + 2), np.uint8)
        cv2.floodFill(a.copy(), m, (x, y), (0, 0, 0), (diff,) * 3, (diff,) * 3, 4 | cv2.FLOODFILL_MASK_ONLY | (255 << 8))
        f = m[1:-1, 1:-1] > 0
        done |= f
        n = int(f.sum())
        if n >= mina:
            ys, xs = np.nonzero(f)
            c = a[f].mean(0).astype(int)
            out.append((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1, n, tuple(c), (x, y)))
for o in sorted(out, key=lambda o: (o[1], o[0])):
    print('bbox=[%d,%d,%d,%d] area=%d rgb=%s seed=[%d,%d]' % (o[:5] + (o[5],) + o[6]))
