"""Detect text-line boxes on HOW TO pages (helper for writing the layout spec).
usage: python3 -I detect.py SRC_PNG_DIR OUT_DIR [page ...]
writes OUT_DIR/<page>.txt (boxes) and OUT_DIR/<page>.png (2x overlay with box numbers)."""
import sys, os, glob
import numpy as np, cv2
from PIL import Image, ImageDraw

def boxes(rgba):
    a = rgba[..., 3]
    L = (rgba[..., :3].astype(np.float32) @ [0.299, 0.587, 0.114]).astype(np.uint8)
    L[a < 128] = 0
    bg = cv2.medianBlur(L, 15)
    m = (np.abs(L.astype(int) - bg.astype(int)) > 45).astype(np.uint8)
    hl = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (25, 1)))
    vl = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (1, 16)))
    m = m & ~(cv2.dilate(hl | vl, np.ones((3, 3), np.uint8)))
    k = cv2.getStructuringElement(cv2.MORPH_RECT, (7, 1))
    d = cv2.dilate(m, k)
    n, lab, st, _ = cv2.connectedComponentsWithStats(d, 8)
    out = []
    for i in range(1, n):
        x, y, w, h, area = st[i]
        if h < 6 or w < 6: continue
        out.append((int(y), int(x), int(w), int(h)))
    out.sort()
    return out

def main():
    src, dst = sys.argv[1], sys.argv[2]
    os.makedirs(dst, exist_ok=True)
    pages = sys.argv[3:] or [os.path.basename(p)[:-4] for p in sorted(glob.glob(src + '/*.png'))]
    for pg in pages:
        im = Image.open(os.path.join(src, pg + '.png')).convert('RGBA')
        bx = boxes(np.array(im))
        with open(os.path.join(dst, pg + '.txt'), 'w') as f:
            for i, (y, x, w, h) in enumerate(bx):
                f.write('%d\tx=%d y=%d w=%d h=%d\n' % (i, x, y, w, h))
        big = im.resize((im.width * 2, im.height * 2), Image.NEAREST).convert('RGB')
        dr = ImageDraw.Draw(big)
        for i, (y, x, w, h) in enumerate(bx):
            dr.rectangle([x * 2, y * 2, (x + w) * 2 - 1, (y + h) * 2 - 1], outline=(255, 0, 0))
            dr.text((x * 2 + 1, y * 2 - 9), str(i), fill=(0, 0, 255))
        big.save(os.path.join(dst, pg + '.png'))

if __name__ == '__main__':
    main()
