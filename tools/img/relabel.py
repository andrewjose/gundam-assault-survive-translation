#!/usr/bin/env python3
"""Redraw text in GIM images (English relabel) without changing format, size or palette.

Usage: relabel.py SPEC.json SRCROOT OUTDIR [--only name]
SPEC: {"fonts": {key: [ttf, variation-name-or-null]}, "styles": {name: {...}}, "images": [ ... ]}
image: {"src": "data/...gim", "ops": [op, ...], "notes": "..."}
op:   {"rect": [u,v,w,h], "clear": "transparent"|"none"|"sample:x,y"|"rowmode"|"rgba:r,g,b,a",
       "text": "WORD" | "", "style": name, + any style key to override}
style keys: font, size (max px), min (min px), fill [r,g,b] or fill2 [top],[bottom] gradient,
       outline [r,g,b], ow (outline px), oa (outline alpha 0..1, round 3), shadow [dx,dy,[r,g,b]], glow (blur px, glow drawn under text),
       align left|center|right, valign top|middle|bottom, pad (px), lines (max lines, default 1),
       track (letter spacing px), seams [x, ...] (v0.6.4: keep ink off columns x-1..x, see seam_mask), group (round 3: same size for all ops of the group), stack (1 = one letter per line), alpha (0..1 text opacity), inset (clear inset px)
Pixels outside op rects keep their original palette indices; changed pixels are mapped to the
nearest existing palette entry. Output: OUTDIR/<src>.gim + .png, and report of squeezed text."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gimcodec as G

HERE = os.path.dirname(os.path.abspath(__file__))
_fc = {}
def font(spec_fonts, key, px):
    path, var = spec_fonts[key]
    if not os.path.isabs(path): path = os.path.join(HERE, path)
    k = (path, var, px)
    if k not in _fc:
        f = ImageFont.truetype(path, px)
        if var:
            names = [n.decode() if isinstance(n, bytes) else n for n in f.get_variation_names()]
            f.set_variation_by_name(var if var in names else var + ' Italic')
        _fc[k] = f
    return _fc[k]

S = 4  # supersampling

def seam_mask(spec_fonts, st, text, w, h):
    """One line of text laid out glyph by glyph so that no ink (fill or outline) touches columns s-1 and s of any
    seam s in st['seams'] (op-local x); only the fill is kept off s-1..s. Used for banner tiles the game draws as several 48 px sprites at ~0.8 scale
    with nearest sampling: a glyph across a sprite boundary loses or doubles a column there (v0.6.3: RETRE|ATED).
    Glyphs right of a seam are pushed right as needed; the start offset and size are searched so the word fits and is
    with the least added space, then as centred as possible. Returns (mask, report, px) like text_mask."""
    seams = sorted(st['seams']); pad = st.get('pad', 0)
    ow = st.get('ow', 0) if st.get('outline') else 0
    size = st.get('size', h); mn = st.get('min', 6)
    for px in range(size, mn - 1, -1):
        f = font(spec_fonts, st.get('font', 'cond'), px * S)
        cap = (f.getbbox('HXg')[3] - f.getbbox('H')[1]) / S
        if cap > h - 2 * pad - 2 * ow: continue
        # pen x and ink extent of each glyph at 1x, relative to the start of the line (kerning kept via prefix length)
        g = []
        for i, ch in enumerate(text):
            x = f.getlength(text[:i]) / S; bb = f.getbbox(ch)
            if ch == ' ' or bb[2] <= bb[0]: g.append((x, None, None)); continue
            g.append((x, x + bb[0] / S, x + bb[2] / S))
        best = None
        for x0 in range(pad + ow, w):
            off = [0.0] * len(g); ok = True
            for s in seams:
                lo, hi = s - 1, s                # white fill stays off s-1..s (the dark outline may cross: a lost or doubled outline column is invisible)
                for j in range(len(g)):
                    if g[j][1] is None: continue
                    l = x0 + g[j][1] + off[j]; r = x0 + g[j][2] + off[j]
                    if r <= lo or l >= hi + 1: continue
                    push = hi + 1 - l           # glyph j overlaps the band: move it and everything after it right
                    for k in range(j, len(g)): off[k] += push
            inks = [(x0 + a + o, x0 + b + o) for (_, a, b), o in zip(g, off) if a is not None]
            if not inks: ok = False
            else:
                left, right = min(i[0] for i in inks), max(i[1] for i in inks)
                if left < pad + ow or right > w - pad - ow: ok = False
            if ok:
                cost = off[-1] * 4 + abs(left - (w - right))   # least added space first, then most centred
                if best is None or cost < best[0]: best = (cost, x0, list(off))
        if best is None: continue
        _, x0, off = best
        W = w * S; big = Image.new('L', (W, h * S * 2), 0); d = ImageDraw.Draw(big)
        for (x, a, b), o, ch in zip(g, off, text):
            if a is None: continue
            d.text(((x0 + x + o) * S, h * S // 2), ch, font=f, fill=255)
        bb = big.getbbox() or (0, 0, 1, 1)
        strip = big.crop((0, bb[1], W, bb[3]))
        th = max(1, round(strip.height / S))
        m = strip.resize((w, th), Image.LANCZOS)
        out = Image.new('L', (w, h), 0)
        va = st.get('valign', 'middle')
        y = pad + ow if va == 'top' else (h - pad - ow - th if va == 'bottom' else (h - th) // 2)
        out.paste(m, (0, y + st.get('dy', 0)))
        return out, None, px
    raise SystemExit('seams: %r does not fit %dx%d at %dpx' % (text, w, h, mn))

def text_mask(spec_fonts, st, text, w, h):
    """Return (L mask at 1x of size w,h, report) with text fitted inside."""
    if st.get('seams') and '\n' not in text: return seam_mask(spec_fonts, st, text, w, h)
    lines_max = st.get('lines', 1); track = st.get('track', 0); pad = st.get('pad', 0)
    ow = st.get('ow', 0) if st.get('outline') else 0
    aw, ah = w - 2 * pad - 2 * ow, h - 2 * pad - 2 * ow
    words = text.split('\n') if '\n' in text else [text]
    if st.get('stack'): words = list(text.replace(' ', ''))
    best = None
    size = st.get('size', h); mn = st.get('min', 6)
    candidates = [words]
    if not st.get('stack') and lines_max > 1 and len(words) == 1 and ' ' in text:
        ws = text.split(' ')
        for cut in range(1, len(ws)):
            candidates.append([' '.join(ws[:cut]), ' '.join(ws[cut:])])
    squeezed = 1.0
    for px in range(size, mn - 1, -1):
        for lines in candidates:
            f = font(spec_fonts, st.get('font', 'cond'), px * S)
            asc, desc = f.getmetrics()
            lh = int((st.get('lh', 1.0)) * (asc + desc) / S) if len(lines) > 1 else None
            widths = [ (f.getlength(l) + track * S * max(0, len(l) - 1)) / S for l in lines]
            cap = (f.getbbox('HXg')[3] - f.getbbox('H')[1]) / S
            totalh = (cap if len(lines) == 1 else lh * (len(lines) - 1) + cap)
            if max(widths) <= aw and totalh <= ah:
                best = (px, lines); break
        if best: break
    if not best:
        best = (mn, candidates[0]); 
    px, lines = best
    f = font(spec_fonts, st.get('font', 'cond'), px * S)
    # render each line at S, tight bbox
    imgs = []
    for l in lines:
        if track:
            parts = []; x = 0
            W = int(f.getlength(l) + track * S * len(l)) + 8 * S
            im = Image.new('L', (W, px * S * 2), 0); d = ImageDraw.Draw(im)
            for ch in l:
                d.text((x + 2 * S, px * S // 2), ch, font=f, fill=255); x += f.getlength(ch) + track * S
        else:
            W = int(f.getlength(l)) + 8 * S
            im = Image.new('L', (W, px * S * 2), 0)
            ImageDraw.Draw(im).text((2 * S, px * S // 2), l, font=f, fill=255)
        imgs.append(im)
    # common vertical box from cap line of 'H' to baseline of the line (use bbox of all)
    bbs = [im.getbbox() or (0, 0, 1, 1) for im in imgs]
    top = min(b[1] for b in bbs); bot = max(b[3] for b in bbs)
    lineh = (bot - top)
    gap = int(lineh * 0.25)
    if st.get('stack'):
        gap = int(lineh * 0.1)
    totw = max(b[2] - b[0] for b in bbs); toth = lineh * len(imgs) + gap * (len(imgs) - 1)
    big = Image.new('L', (totw, toth), 0); y = 0
    for im, b in zip(imgs, bbs):
        cw = b[2] - b[0]
        al = st.get('align', 'center')
        x = 0 if al == 'left' else (totw - cw if al == 'right' else (totw - cw) // 2)
        big.paste(im.crop((b[0], top, b[2], bot)), (x, y)); y += lineh + gap
    tw, th = max(1, round(big.width / S)), max(1, round(big.height / S))
    rep = None
    if tw > aw or th > ah:
        sx = min(1.0, aw / tw); sy = min(1.0, ah / th)
        rep = 'squeezed %s to %d%% x %d%% at %dpx' % (text, sx * 100, sy * 100, px)
        tw, th = max(1, int(tw * sx)), max(1, int(th * sy))
    m = big.resize((tw, th), Image.LANCZOS)
    out = Image.new('L', (w, h), 0)
    al = st.get('align', 'center'); va = st.get('valign', 'middle')
    x = pad + ow if al == 'left' else (w - pad - ow - tw if al == 'right' else (w - tw) // 2)
    y = pad + ow if va == 'top' else (h - pad - ow - th if va == 'bottom' else (h - th) // 2)
    x += st.get('dx', 0); y += st.get('dy', 0)
    out.paste(m, (x, y))
    return out, rep, px

def compose(spec_fonts, st, text, w, h):
    m, rep, px = text_mask(spec_fonts, st, text, w, h)
    layer = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    a_mul = st.get('alpha', 1.0)
    if st.get('glow'):
        g = m.filter(ImageFilter.GaussianBlur(st['glow']))
        g = g.point(lambda v: min(255, int(v * st.get('glow_gain', 2.0))))
        gl = Image.new('RGBA', (w, h), tuple(st.get('glow_color', st.get('fill', [255, 255, 255]))) + (0,)); gl.putalpha(g)
        layer.alpha_composite(gl)
    if st.get('shadow'):
        dx, dy, col = st['shadow']
        sh = Image.new('L', (w, h), 0); sh.paste(m, (dx, dy))
        if st.get('outline'): sh = sh.filter(ImageFilter.MaxFilter(2 * st.get('ow', 1) + 1))
        sl = Image.new('RGBA', (w, h), tuple(col) + (0,)); sl.putalpha(sh); layer.alpha_composite(sl)
    if st.get('outline'):
        ow = st.get('ow', 1)
        o = m.filter(ImageFilter.MaxFilter(2 * ow + 1))
        if 'oa' in st: o = o.point(lambda v: int(v * st['oa']))   # round 3: soft halo (outline alpha)
        ol = Image.new('RGBA', (w, h), tuple(st['outline']) + (0,)); ol.putalpha(o); layer.alpha_composite(ol)
    if st.get('fill2'):
        top, bot = st['fill2']
        grad = np.zeros((h, w, 4), np.uint8)
        bb = m.getbbox() or (0, 0, w, h)
        for yy in range(h):
            t = min(1, max(0, (yy - bb[1]) / max(1, bb[3] - bb[1] - 1)))
            grad[yy, :, :3] = [int(top[i] + (bot[i] - top[i]) * t) for i in range(3)]
        grad[..., 3] = np.array(m)
        layer.alpha_composite(Image.fromarray(grad, 'RGBA'))
    else:
        fl = Image.new('RGBA', (w, h), tuple(st.get('fill', [255, 255, 255])) + (0,)); fl.putalpha(m); layer.alpha_composite(fl)
    if a_mul < 1:
        a = np.array(layer); a[..., 3] = (a[..., 3] * a_mul).astype(np.uint8); layer = Image.fromarray(a, 'RGBA')
    return layer, rep

def run(spec, src_root, out_dir, only=None):
    fonts = spec['fonts']; styles = spec['styles']; reports = []
    for img in spec['images']:
        if only and only not in img['src']: continue
        # round 3: ops sharing a 'group' key are drawn at one common size (the smallest size any of them needs)
        gsize = {}
        for op in img['ops']:
            if op.get('group') and op.get('text'):
                st = dict(styles.get(op.get('style', 'default'), {})); st.update({k: op[k] for k in op if k not in ('rect', 'text', 'clear', 'style')})
                px = text_mask(fonts, st, op['text'], op['rect'][2], op['rect'][3])[2]
                gsize[op['group']] = min(gsize.get(op['group'], 99), px)
        d = open(os.path.join(src_root, img['src']), 'rb').read()
        dec = G.decode(d); assert len(dec) == 1
        src = dec[0]['img']; pal = G._png_palette(src)
        idx0 = np.array(src); rgba = np.array(src.convert('RGBA'))
        changed = np.zeros(idx0.shape, bool)
        for op in img['ops']:
            u, v, w, h = op['rect']
            st = dict(styles.get(op.get('style', 'default'), {})); st.update({k: op[k] for k in op if k not in ('rect', 'text', 'clear', 'style')})
            if op.get('group') in gsize: st['size'] = gsize[op['group']]
            inset = st.get('inset', 0)
            cu, cv, cw, ch = u + inset, v + inset, w - 2 * inset, h - 2 * inset
            clear = op.get('clear', 'transparent')
            reg = rgba[cv:cv + ch, cu:cu + cw]
            if clear == 'transparent': reg[:] = 0
            elif clear.startswith('rgba:'): reg[:] = [int(x) for x in clear[5:].split(',')]
            elif clear.startswith('sample:'):
                x, y = [int(t) for t in clear[7:].split(',')]; reg[:] = rgba[y, x]
            elif clear == 'rowmode':
                for r in range(reg.shape[0]):
                    row = reg[r].reshape(-1, 4); vals, cnt = np.unique(row, axis=0, return_counts=True)
                    reg[r] = vals[cnt.argmax()]
            elif clear == 'inpaint':
                # remove saturated or very bright text (and a 2px halo) over a neutral-grey background
                r = reg.astype(np.int32)
                sat = r[..., :3].max(2) - r[..., :3].min(2)
                m = (sat > st.get('sat', 24)) | (r[..., :3].min(2) > st.get('bright', 200))
                mi = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))
                m = np.array(mi) > 0
                f = r.astype(np.float64); known = ~m
                for _ in range(200):
                    if known.all(): break
                    acc = np.zeros_like(f); cnt = np.zeros(m.shape)
                    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                        sk = np.roll(known, (dy, dx), (0, 1)); sf = np.roll(f, (dy, dx), (0, 1))
                        acc += sf * sk[..., None]; cnt += sk
                    new = (~known) & (cnt > 0)
                    f[new] = acc[new] / cnt[new][:, None]; known = known | new
                reg[:] = np.clip(f, 0, 255).astype(np.uint8)
            elif clear.startswith('colcopy:'):
                x = int(clear[8:]); reg[:] = rgba[cv:cv + ch, x:x + 1]
            changed[cv:cv + ch, cu:cu + cw] = True
            if op.get('text'):
                layer, rep = compose(fonts, st, op['text'], w, h)
                base = Image.fromarray(rgba[v:v + h, u:u + w].copy(), 'RGBA'); base.alpha_composite(layer)
                rgba[v:v + h, u:u + w] = np.array(base); changed[v:v + h, u:u + w] = True
                if rep: reports.append('%s: %s' % (img['src'], rep))
        # quantize changed pixels to palette
        P = pal.astype(np.int32); idx = idx0.copy()
        ys, xs = np.nonzero(changed)
        A = rgba[ys, xs].astype(np.int32)
        # transparent pixels -> palette entry with alpha 0 (prefer index used originally for transparency)
        dd = ((A[:, None, :] - P[None, :, :]) ** 2 * np.array([1, 1, 1, 2])).sum(2)
        # treat fully transparent specially: any colour with alpha 0 is equal
        tr = A[:, 3] == 0
        if tr.any():
            zero = np.nonzero(P[:, 3] == 0)[0]
            pick = zero[0] if len(zero) else int(P[:, 3].argmin())
            # prefer the most common original transparent index
            cand = idx0[(rgba[..., 3] == 0) & ~changed]
            if len(cand): pick = np.bincount(cand.ravel()).argmax() if P[np.bincount(cand.ravel()).argmax(), 3] == 0 else pick
        best = dd.argmin(1)
        if tr.any(): best[tr] = pick
        idx[ys, xs] = best
        pim = Image.fromarray(idx.astype(np.uint8), 'P'); pim.putpalette(pal.astype(np.uint8).tobytes(), 'RGBA')
        new = G.encode(d, [pim])
        assert (np.array(G.decode(new)[0]['img']) == idx).all()
        op_ = os.path.join(out_dir, img['src']); os.makedirs(os.path.dirname(op_), exist_ok=True)
        open(op_, 'wb').write(new); pim.save(op_[:-4] + '.png')
    return reports

if __name__ == '__main__':
    a = sys.argv[1:]; only = None
    if '--only' in a: i = a.index('--only'); only = a[i + 1]; del a[i:i + 2]
    spec = json.load(open(a[0]))
    for r in run(spec, a[1], a[2], only): print(r)
