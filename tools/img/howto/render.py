"""HOW TO page typesetter (Gundam Assault Survive, gundam.dat data/ark/option/tips_gim/*.gim).

Per page spec (see pages_*.py): list of regions
  erase:  [x0,y0,x1,y1]  (inclusive-exclusive) area whose text is removed (or a list of such rects)
  box:    [x0,y0,x1,y1]  layout area for the English (defaults to erase rect)
  en:     English text; "\\n" = line break, "\\n\\n" = paragraph gap, [[name]] = inline image cut
          from the ORIGINAL page (page 'imgs': {name: [x,y,w,h]}), {k}...{/} = keyword ink (region 'ink2')
  style:  title | tab | name | body | small | label | big   (sizes in STYLES)
  align:  left | center | right ; valign: top | center
  ink:    [r,g,b] or omitted (auto: sampled from the erased text)
  mode:   phase (default; periodic per-row background fill) | inpaint | none (no erase)
  keep:   list of rects inside erase that must not be touched
  shadow: [r,g,b] 1px drop shadow colour (optional)
Erase: text mask = pixels deviating from the per-(row, x mod period) median of the rect; masked pixels
(dilated by 1) are replaced with that median, so panel gradients and the 10px background grid survive.
Then English is drawn at 1x with FreeType hinting and the page is mapped back to its own palette.
"""
import os, sys, re, json, hashlib
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import gimcodec  # noqa

FONT = os.path.join(os.path.dirname(HERE), 'fonts', 'RobotoCondensed-VF.ttf')
FONT_I = os.path.join(os.path.dirname(HERE), 'fonts', 'RobotoCondensed-Italic-VF.ttf')
# style: (px size, weight name, line height, paragraph gap, letter spacing)
STYLES = {
    'title': (21, 'Bold', 22, 0, 0),
    'tab':   (11, 'Bold', 12, 0, 0.3),
    'name':  (11, 'SemiBold', 12, 0, 0.2),
    'body':  (12, "Medium", 13, 4, 0),
    'small': (11, 'Medium', 13, 3, 0),
    'label': (10, 'SemiBold', 11, 2, 0),
    'tiny':  (9, 'SemiBold', 10, 1, 0),
    'big':   (14, 'Bold', 16, 4, 0),
    'head':  (12, 'Bold', 14, 4, 0),
}
_fc = {}
def font(size, weight, italic=False):
    k = (size, weight, italic)
    if k not in _fc:
        f = ImageFont.truetype(FONT_I if italic else FONT, size)
        f.set_variation_by_name(weight)
        _fc[k] = f
    return _fc[k]

# ---------------------------------------------------------------- erase
def lum(a):
    return a[..., :3].astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32)

def find_period(L, mask):
    best, bc = 1, None
    for p in [p for p in range(1, 21) if L.shape[1] // p >= 12]:
        c = 0.0; n = 0
        for ph in range(p):
            v = L[:, ph::p]; m = ~mask[:, ph::p]
            if v.shape[1] < 2: continue
            med = np.array([np.median(r[mm]) if mm.any() else np.nan for r, mm in zip(v, m)])
            d = np.abs(v - med[:, None])[m & ~np.isnan(med)[:, None]]
            c += d.sum(); n += d.size
        c = c / max(n, 1)
        if bc is None or c < bc * 0.75: best, bc = p, c
    return best

def phase_bg(a, mask, p, src=None):
    """per-row, per-phase median of unmasked pixels (RGBA float)."""
    H, W = mask.shape; bg = np.zeros(a.shape, np.float32); ok = np.ones((H, W), bool)
    srcm = ~mask if src is None else (src & ~mask)
    for ph in range(p):
        cols = slice(ph, W, p)
        v = a[:, cols].astype(np.float32); m = srcm[:, cols]
        for y in range(H):
            mm = m[y]
            if mm.sum() >= 1:
                bg[y, cols] = np.median(v[y][mm], 0)
            else:
                ok[y, cols] = False
    # rows with no clean pixel in a phase: take from the nearest row that has one
    for x in range(W):
        bad = np.where(~ok[:, x])[0]
        good = np.where(ok[:, x])[0]
        for y in bad:
            if len(good):
                g = good[np.argmin(np.abs(good - y))]; bg[y, x] = bg[g, x]
    return bg

def text_mask(L, thr, pol='auto', k=9, lines_ok=True):
    Lu = np.clip(L, 0, 255).astype(np.uint8)
    ker = cv2.getStructuringElement(cv2.MORPH_RECT, (k, k))
    bh = cv2.morphologyEx(Lu, cv2.MORPH_CLOSE, ker).astype(np.float32) - L   # dark text
    th = L - cv2.morphologyEx(Lu, cv2.MORPH_OPEN, ker).astype(np.float32)    # light text
    if pol == 'auto':
        med = np.median(L)
        pol = 'dark' if (L < med - 40).sum() >= (L > med + 40).sum() else 'light'
    d = bh if pol == 'dark' else th
    if pol == 'both': d = np.maximum(bh, th)
    if lines_ok:
        m = (d > thr).astype(np.uint8)
        hl = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (28, 1)))
        vl = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (1, 22)))
        d = d.copy(); d[(hl | vl) > 0] = 0
    return d, pol

def erase(rgba, rect, mode='phase', keep=(), thr=16, period=None, grow=1, pol='auto', k=9, clear=(), lines_ok=True):
    x0, y0, x1, y1 = rect
    a = rgba[y0:y1, x0:x1].astype(np.float32)
    L = lum(a)
    d, pol = text_mask(L, thr, pol, k, lines_ok)
    mask = d > thr
    if grow:
        mask = cv2.dilate(mask.astype(np.uint8), np.ones((2 * grow + 1, 2 * grow + 1), np.uint8)) > 0
    for kx0, ky0, kx1, ky1 in clear:
        mask[max(ky0 - y0, 0):max(ky1 - y0, 0), max(kx0 - x0, 0):max(kx1 - x0, 0)] = True
    kmask = np.zeros_like(mask)
    for kx0, ky0, kx1, ky1 in keep:
        mask[max(ky0 - y0, 0):max(ky1 - y0, 0), max(kx0 - x0, 0):max(kx1 - x0, 0)] = False
        kmask[max(ky0 - y0, 0):max(ky1 - y0, 0), max(kx0 - x0, 0):max(kx1 - x0, 0)] = True
    ink_px = a[d > thr]
    ink = None
    if len(ink_px) > 10:
        Lp = lum(ink_px.astype(np.float32))
        sel = Lp <= np.percentile(Lp, 12) if pol == 'dark' else Lp >= np.percentile(Lp, 88)
        ink = np.median(ink_px[sel][:, :3], 0)
    p = 1
    if mode == 'rows':       # flat strip: every pixel becomes its row's most common colour
        for y in range(a.shape[0]):
            Lr = lum(a[y:y + 1])[0]
            sel = Lr >= np.percentile(Lr, 55) if pol == 'dark' else Lr <= np.percentile(Lr, 45)
            a[y] = np.median(a[y][sel], 0)
    elif mode == 'inpaint':
        rgb = np.clip(a[..., :3], 0, 255).astype(np.uint8)
        out = cv2.inpaint(rgb, mask.astype(np.uint8), 3, cv2.INPAINT_TELEA).astype(np.float32)
        a[..., :3][mask] = out[mask]
    elif mode == 'vert':   # column-wise interpolation between clean rows
        for x in range(a.shape[1]):
            col = mask[:, x]
            if not col.any(): continue
            good = np.where(~col)[0]
            if len(good) == 0: continue
            for c in range(4):
                a[col, x, c] = np.interp(np.where(col)[0], good, a[good, x, c])
    else:
        p = period or find_period(L, mask)
        bg = phase_bg(a, mask, p, src=~kmask)
        a[mask] = bg[mask]
    rgba[y0:y1, x0:x1] = a
    return ink, p, float(mask.mean())

# ---------------------------------------------------------------- layout
TOK = re.compile(r'(\[\[[A-Za-z0-9_]+\]\]|\{k\}|\{/\}|\n| )')

def tokens(text):
    out = []
    for t in TOK.split(text):
        if t == '' : continue
        out.append(t)
    return out

def layout(text, f, wmax, ls, imgs, first=0):
    """returns lines: list of list of (kind, payload, width, key)"""
    sp = f.getlength(' ')
    lines = [[]]; widths = [0.0]; key = False
    para_breaks = []
    words = []  # build words (sequence of runs without spaces)
    cur = []
    def flush():
        nonlocal cur
        if cur: words.append(('w', cur)); cur = []
    toks = tokens(text)
    i = 0
    while i < len(toks):
        t = toks[i]
        if t == ' ': flush()
        elif t == '\n':
            flush(); words.append(('nl', None))
        elif t == '{k}': key = True
        elif t == '{/}': key = False
        elif t.startswith('[['):
            cur.append(('img', t[2:-2], imgs[t[2:-2]].width + 1, key))
        else:
            cur.append(('t', t, f.getlength(t) + ls * len(t), key))
        i += 1
    flush()
    gap = []  # line index after which paragraph gap
    prev_nl = False
    for kind, runs in words:
        if kind == 'nl':
            if prev_nl:
                gap.append(len(lines) - 2)
            else:
                lines.append([]); widths.append(0.0)
            prev_nl = True; continue
        prev_nl = False
        w = sum(r[2] for r in runs)
        lim = wmax - (first if len(lines) == 1 else 0)
        if lines[-1] and widths[-1] + sp + w > lim:
            lines.append([]); widths.append(0.0)
        if lines[-1]:
            lines[-1].append(('sp', ' ', sp, False)); widths[-1] += sp
        lines[-1].extend(runs); widths[-1] += w
    # gap list referencing an empty line created by double newline: lines appended on first nl only
    return lines, widths, gap

MINSIZE = {'title': 17, 'tab': 9, 'name': 9.5, 'body': 11, 'small': 10, 'label': 8.5, 'tiny': 8, 'big': 12, 'head': 10}

def draw_region(rgba, R, imgs, page_ink=None):
    st = STYLES[R.get('style', 'body')]
    size0, weight, lh0, pgap, ls = st
    size0 = R.get('size', size0); lh0 = R.get('lh', lh0); weight = R.get('weight', weight)
    x0, y0, x1, y1 = R['box']
    padx = R.get('padx', 0)
    wmax = x1 - x0 - 2 * padx
    first = R.get('first', 0)
    minsize = R.get('minsize', MINSIZE.get(R.get('style', 'body'), size0))
    size = size0
    while True:
        lh = int(round(lh0 * size / size0)) if size != size0 else lh0
        f = font(size, weight, R.get('italic', False))
        lines, widths, gap = layout(R['en'], f, wmax, ls, imgs, first)
        total = len(lines) * lh + len(gap) * pgap
        over = total - (y1 - y0) if total > (y1 - y0) + 1 else 0
        wide = max(w + (first if i == 0 else 0) for i, w in enumerate(widths)) - wmax
        wide = wide if wide > 0.5 else 0
        if (not over and not wide) or size - 0.5 < minsize or not R.get('fit', True): break
        size -= 0.5
    va = R.get('valign', 'center')
    yy = y0 + ((y1 - y0 - total) / 2.0 if va == 'center' else 0) + R.get('dy', 0)
    yy = int(round(yy))
    ink = np.array(R.get('ink') or page_ink or (80, 80, 80), np.float32)
    ink2 = np.array(R.get('ink2', (200, 60, 40)), np.float32)
    H, W = rgba.shape[:2]
    mask = Image.new('L', (W, H), 0); dm = ImageDraw.Draw(mask)
    mask2 = Image.new('L', (W, H), 0); dm2 = ImageDraw.Draw(mask2)
    asc, desc = f.getmetrics()
    # baseline offset so that cap height is centered in line height
    capt = f.getbbox('H')[1]; caph = f.getbbox('H')[3] - capt
    boff = (lh - caph) / 2.0 - capt
    placed = []
    al = R.get('align', 'left')
    for li, (ln, w) in enumerate(zip(lines, widths)):
        if al == 'center': xx = x0 + padx + (wmax - w) / 2.0
        elif al == 'right': xx = x1 - padx - w
        else: xx = x0 + padx + (first if li == 0 else 0)
        xx = round(xx)
        ty = yy + boff
        for kind, pay, rw, key in ln:
            if kind == 't':
                d = dm2 if key else dm
                if ls:
                    cx = xx
                    for ch in pay:
                        d.text((cx, ty), ch, font=f, fill=255); cx += f.getlength(ch) + ls
                else:
                    d.text((xx, ty), pay, font=f, fill=255)
            elif kind == 'img':
                im = imgs[pay]
                iy = int(round(yy + (lh - im.height) / 2.0 + R.get('img_dy', 0)))
                placed.append((im, int(xx), iy))
            xx += rw
        yy += lh + (pgap if li in gap else 0)
    a = rgba.astype(np.float32)
    sh = R.get('shadow')
    for m, col in ((mask, ink), (mask2, ink2)):
        mm = np.array(m, np.float32)[..., None] / 255.0
        if sh is not None:
            ms = np.zeros_like(mm); ms[1:, 1:] = mm[:-1, :-1]
            ms = ms * (1 - mm)
            a[..., :3] = a[..., :3] * (1 - ms) + np.array(sh, np.float32) * ms
        a[..., :3] = a[..., :3] * (1 - mm) + col * mm
    out = np.clip(a, 0, 255).astype(np.uint8)
    for im, ix, iy in placed:
        arr = np.array(im)
        h, w = arr.shape[:2]
        sub = out[iy:iy + h, ix:ix + w]
        al_ = arr[..., 3:4].astype(np.float32) / 255
        sub[..., :3] = (sub[..., :3] * (1 - al_) + arr[..., :3] * al_).astype(np.uint8)
    rgba[:] = out
    return dict(lines=len(lines), over=int(over), wide=float(wide), size=size)

# ---------------------------------------------------------------- palette
def to_palette(orig_p, rgba_new):
    """Map edited RGBA to the page's own palette; unchanged pixels keep their index."""
    pal = gimcodec._png_palette(orig_p).astype(np.int32)  # Nx4
    idx = np.array(orig_p, np.uint8).copy()
    old = np.array(orig_p.convert('RGBA'))
    ch = np.any(old != rgba_new, -1)
    pts = rgba_new[ch].astype(np.int32)
    usable = np.arange(len(pal))
    if len(pts):
        # perceptual-ish weights
        wts = np.array([3, 4, 2, 3], np.int32)
        uniq, inv = np.unique(pts, axis=0, return_inverse=True)
        d = (((uniq[:, None, :] - pal[None, :, :]) ** 2) * wts).sum(-1)
        best = d.argmin(1)
        idx[ch] = best[inv.ravel()]
    out = Image.fromarray(idx, 'P')
    out.putpalette(orig_p.palette.getdata()[1], orig_p.palette.mode)
    if 'transparency' in orig_p.info: out.info['transparency'] = orig_p.info['transparency']
    return out, int(ch.sum())

def mode_color(a):
    flat = a.reshape(-1, a.shape[-1])
    u, c = np.unique(flat, axis=0, return_counts=True)
    return u[c.argmax()]

def comp_bbox(a, px, py, tol=30, r=20):
    """bbox (x0,y0,x1,y1) of the connected non-background blob at/near (px,py)."""
    H, W = a.shape[:2]
    x0, y0, x1, y1 = max(px - 170, 0), max(py - r, 0), min(px + 170, W), min(py + r, H)
    win = a[y0:y1, x0:x1, :3].astype(np.int32)
    bgc = mode_color(win)
    m = (np.abs(win - bgc).max(-1) > tol).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    best = None
    ys, xs = np.nonzero(m)
    d = (xs - (px - x0)) ** 2 + (ys - (py - y0)) ** 2
    k = lab[ys[d.argmin()], xs[d.argmin()]]
    bx, by, bw, bh, _ = st[k]
    return x0 + bx, y0 + by, x0 + bx + bw, y0 + by + bh

def panel(a, sx, sy, diff=5):
    """flood the panel background from a seed; returns (flood mask, holes mask, bbox)."""
    H, W = a.shape[:2]
    rgb = np.ascontiguousarray(a[..., :3])
    def flood(x, y):
        mk = np.zeros((H + 2, W + 2), np.uint8)
        cv2.floodFill(rgb.copy(), mk, (x, y), (0, 0, 0), (diff,) * 3, (diff,) * 3,
                      4 | cv2.FLOODFILL_MASK_ONLY | (255 << 8))
        return mk
    if flood(sx, sy).sum() < 40 * 255:
        # exact seed is not on a flat area: move it to a locally uniform pixel
        L = lum(a.astype(np.float32))
        best = None
        for r in range(1, 8):
            for dy in range(-r, r + 1):
                for dx in range(-r, r + 1):
                    x, y = sx + dx, sy + dy
                    if 2 <= x < W - 2 and 2 <= y < H - 2 and np.ptp(L[y - 2:y + 3, x - 2:x + 3]) < 8:
                        best = (x, y); break
                if best: break
            if best: break
        sx, sy = best or (sx, sy)
    mask = np.zeros((H + 2, W + 2), np.uint8)
    cv2.floodFill(rgb.copy(), mask, (sx, sy), (0, 0, 0), (diff,) * 3, (diff,) * 3,
                  4 | cv2.FLOODFILL_MASK_ONLY | (255 << 8))
    fl = mask[1:-1, 1:-1] > 0
    ys, xs = np.nonzero(fl)
    x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    sub = (~fl[y0:y1, x0:x1]).astype(np.uint8)
    # holes = non-flooded pixels not connected to the bbox border
    h, w = sub.shape
    m2 = np.zeros((h + 2, w + 2), np.uint8)
    outside = sub.copy()
    for (x, y) in [(x, 0) for x in range(w)] + [(x, h - 1) for x in range(w)] + [(0, y) for y in range(h)] + [(w - 1, y) for y in range(h)]:
        if outside[y, x] == 1 and m2[y + 1, x + 1] == 0:
            cv2.floodFill(outside, m2, (x, y), 2, 0, 0, 4)
    holes = np.zeros((H, W), bool)
    holes[y0:y1, x0:x1] = (outside == 1)
    return fl, holes, (int(x0), int(y0), int(x1), int(y1))

def erase_panel(rgba, seed, keep=(), grow=1, period=None, diff=7, only_text=False, thr=16, clear=(), allow_top=False):
    a0 = rgba.copy()
    fl, holes, (x0, y0, x1, y1) = panel(a0, seed[0], seed[1], diff)
    assert fl.sum() > 60 and (x1 - x0) * (y1 - y0) < 0.8 * fl.size and (y0 >= 44 or allow_top), 'bad panel flood at %s: %s' % (seed, (x0, y0, x1, y1))
    m = holes.copy()
    L0 = lum(a0[y0:y1, x0:x1].astype(np.float32))
    d0, pol0 = text_mask(L0, thr)
    tm = np.zeros_like(m); tm[y0:y1, x0:x1] = d0 > thr
    region = np.zeros_like(fl); region[y0:y1, x0:x1] = True
    tm &= region
    if not only_text:
        m |= tm
    if only_text:
        L = lum(a0[y0:y1, x0:x1].astype(np.float32))
        d, _ = text_mask(L, thr)
        t = np.zeros_like(m); t[y0:y1, x0:x1] = (d > thr)
        m = t
    if grow:
        m = cv2.dilate(m.astype(np.uint8), np.ones((2 * grow + 1, 2 * grow + 1), np.uint8)) > 0
        m &= region
    km = np.zeros_like(m)
    for kx0, ky0, kx1, ky1 in keep: m[ky0:ky1, kx0:kx1] = False; km[ky0:ky1, kx0:kx1] = True
    for kx0, ky0, kx1, ky1 in clear: m[ky0:ky1, kx0:kx1] = True
    ink_px = a0[tm]
    ink = None
    if len(ink_px) > 10:
        Lp = lum(ink_px.astype(np.float32))
        sel = Lp <= np.percentile(Lp, 12) if pol0 == 'dark' else Lp >= np.percentile(Lp, 88)
        ink = np.median(ink_px[sel][:, :3], 0)
    a = a0[y0:y1, x0:x1].astype(np.float32)
    mm = m[y0:y1, x0:x1]
    L = lum(a)
    p = period or find_period(L, mm)
    bg = phase_bg(a, mm, p, src=~km[y0:y1, x0:x1])
    a[mm] = bg[mm]
    rgba[y0:y1, x0:x1] = a
    return ink, (x0, y0, x1, y1)

def erase_tag(rgba, bb, fl, holes, extra=1):
    """repaint a tag/label body: every pixel of the tag (flood + text holes) gets the row median of the flood."""
    x0, y0, x1, y1 = bb
    m = (fl | holes)[y0:y1, x0:x1]
    m = cv2.dilate(m.astype(np.uint8), np.ones((1, 2 * extra + 1), np.uint8)) > 0
    f = fl[y0:y1, x0:x1]
    a = rgba[y0:y1, x0:x1].astype(np.float32)
    for y in range(y1 - y0):
        if f[y].any():
            xs = np.nonzero(f[y])[0]
            a[y, xs.min():xs.max() + 1] = np.median(a[y][f[y]], 0)
    rgba[y0:y1, x0:x1] = a

def cut(a, v):
    """[x,y,w,h] exact, or ['t', x0,y0,x1,y1]: trimmed to the pixels that differ from the rect's border colour."""
    if v[0] == 'c':      # ['c', px, py(, tol)] connected blob near a point
        x0, y0, x1, y1 = comp_bbox(a, v[1], v[2], *(v[3:4] or [30]))
        return a[y0:y1, x0:x1].copy()
    if v[0] == 't':
        x0, y0, x1, y1 = v[1:5]
        sub = a[y0:y1, x0:x1].astype(np.int32)
        border = np.concatenate([sub[0], sub[-1], sub[:, 0], sub[:, -1]])
        bgc = np.median(border, 0)
        diff = np.abs(sub - bgc).sum(-1) > 40
        ys, xs = np.where(diff)
        return a[y0 + ys.min():y0 + ys.max() + 1, x0 + xs.min():x0 + xs.max() + 1].copy()
    x, y, w, h = v
    return a[y:y + h, x:x + w].copy()

def stretch(rgba, src, xs, new_w):
    x0, y0, x1, y1 = src
    dw = new_w - (x1 - x0)
    if dw <= 0: return
    seg = rgba[y0:y1, xs:x1].copy()
    rgba[y0:y1, xs + dw:x1 + dw] = seg
    rgba[y0:y1, xs:xs + dw] = rgba[y0:y1, xs - 1:xs].copy()

# ---------------------------------------------------------------- page
def render_page(spec, src_png, header_cfg=None):
    orig = Image.open(src_png)
    assert orig.mode == 'P'
    rgba0 = np.array(orig.convert('RGBA'))
    for pp in spec.get('pre_patch', []):   # (other page orig png, x0,y0,x1,y1): copy pixels before anything else
        o = np.array(Image.open(os.path.join(os.path.dirname(src_png), pp[0] + '.png')).convert('RGBA'))
        x0, y0, x1, y1 = pp[1:5]
        rgba0[y0:y1, x0:x1] = o[y0:y1, x0:x1]
    rgba = rgba0.copy()
    imgs = {}
    for k, v in spec.get('imgs', {}).items():
        imgs[k] = Image.fromarray(cut(rgba0, v), 'RGBA')
    for k, v in spec.get('imgs_from', {}).items():   # (src page png path, x, y, w, h)
        p, r = v[0], v[1:]
        a = np.array(Image.open(p).convert('RGBA'))
        imgs[k] = Image.fromarray(cut(a, r), 'RGBA')
    report = []
    regions = list(spec['regions'])
    # erase all first (so overlapping boxes don't erase new text), then draw
    inks = []
    regions = [dict(R) for R in regions]
    byid = {}
    for R in regions:
        if R.get('id'): byid[R['id']] = R
        if 'tag' in R:     # tag label: blob near point; light text erased inside, optional stretch
            px, py = R['tag']
            tfl, thl, (x0, y0, x1, y1) = panel(rgba0, px, py, R.get('diff', 10))
            R['_tagbb'] = [x0, y0, x1, y1]
            R['_tagmask'] = (tfl, thl)
            tip = R.get('tip', 9)
            R['mode'] = 'none'
            nw = R.get('tag_w')
            dw = max(0, (nw or 0) - (x1 - x0))
            R['_dw'] = dw
            if dw:
                spec.setdefault('stretch', []).append(dict(src=[x0, y0, x1, y1], xs=x1 - tip - 3, w=nw))
            R.setdefault('box', [x0 + 2, y0, x1 - tip + dw, y1])
            R.setdefault('align', 'center'); R.setdefault('style', 'head')
        er = R.get('erase')
        if er and er[0] == 'c':
            x0, y0, x1, y1 = comp_bbox(rgba0, er[1], er[2], *(er[4:5] or [30])); i = er[3] if len(er) > 3 else 1
            R['erase'] = [x0 + i, y0 + i, x1 - i, y1 - i]
    for R in regions:
        if 'after' in R:
            T = byid[R['after']]
            R['_after_x'] = T['_tagbb'][2] + T['_dw'] + R.get('gap', 5)
            R['_after_y'] = (T['_tagbb'][1] + T['_tagbb'][3]) / 2.0
        if 'keep_tags' in R:
            R['keep'] = list(R.get('keep', [])) + [[b[0] - 1, b[1] - 1, b[2] + 1, b[3] + 1] for b in
                                                   (byid[t]['_tagbb'] for t in R['keep_tags'])]
    for R in regions:
        er = R.get('erase', R.get('box'))
        rects = er if (er and isinstance(er[0], (list, tuple))) else ([er] if er else [])
        ink = None
        if '_tagmask' in R:
            tfl, thl = R['_tagmask']
            hp = rgba0[thl]
            ink = np.array(R.get('ink', (250, 250, 250)), np.float32)
            erase_tag(rgba, R['_tagbb'], tfl, thl)
        if 'seed' in R:
            ink, bb = erase_panel(rgba, R['seed'], R.get('keep', ()), R.get('grow', 1), R.get('period'),
                                  R.get('diff', 7), R.get('only_text', False), R.get('thr', 16), R.get('clear', ()), R.get('allow_top', False))
            pad = R.get('pad', [6, 3, 6, 3])
            if 'box' not in R:
                R['box'] = [bb[0] + pad[0], bb[1] + pad[1], bb[2] - pad[2], bb[3] - pad[3]]
            R['_panel'] = list(bb)
            rects = []
        if R.get('mode', 'phase') != 'none':
            for rc in rects:
                i_, p, frac = erase(rgba, rc, R.get('mode', 'phase'), R.get('keep', ()), R.get('thr', 16),
                                    R.get('period'), R.get('grow', 1), R.get('pol', 'auto'), R.get('k', 9),
                                    R.get('clear', ()), R.get('lines_ok', True))
                if ink is None: ink = i_
        for rc in R.get('fill', []):   # explicit solid patch copy: [x0,y0,x1,y1, sx, sy]
            x0, y0, x1, y1, sx, sy = rc
            rgba[y0:y1, x0:x1] = rgba[sy:sy + (y1 - y0), sx:sx + (x1 - x0)].copy()
        inks.append(ink)
    if spec.get('hook'): spec['hook'](rgba, rgba0)
    for op in spec.get('stretch', []):
        stretch(rgba, op['src'], op['xs'], op['w'])
    for R, ink in zip(regions, inks):
        if not R.get('en'): continue
        if 'box' not in R: R = dict(R, box=R['erase'] if not isinstance(R['erase'][0], (list, tuple)) else R['erase'][0])
        if R.get('boxadj'): R = dict(R, box=[b + d for b, d in zip(R['box'], R['boxadj'])])
        if '_after_x' in R:
            lh_ = R.get('lh', STYLES[R.get('style', 'body')][2])
            R = dict(R, first=R['_after_x'] - R['box'][0], valign='top',
                     box=[R['box'][0], int(round(R['_after_y'] - lh_ / 2.0)), R['box'][2], R['box'][3]])
        r = draw_region(rgba, R, imgs, page_ink=(tuple(ink) if ink is not None else None))
        r['id'] = R.get('id'); r['panel'] = R.get('_panel'); r['box'] = R['box']; report.append(r)
    for R in spec.get('patches', []):  # paste cut from original/other location after drawing: [sx,sy,w,h,dx,dy]
        sx, sy, w, h, dx, dy = R
        rgba[dy:dy + h, dx:dx + w] = rgba0[sy:sy + h, sx:sx + w]
    out, nch = to_palette(orig, rgba)
    return out, report, nch
