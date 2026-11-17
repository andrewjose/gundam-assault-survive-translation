#!/usr/bin/env python3
"""PSP GIM codec (Gundam Assault Survive / Artdink).
Decode GIM -> PNG and re-encode PNG -> GIM using the original GIM as a template.

Supported: image formats 0 RGBA5650, 1 RGBA5551, 2 RGBA4444, 3 RGBA8888,
4 INDEX4, 5 INDEX8 (+palettes in 0-3); linear or PSP-swizzled (order 1);
multiple pictures / levels / frames (each becomes its own PNG).
Indexed images are written as palette-mode PNG (exact palette incl. duplicates and
alpha in tRNS), so decode->encode is byte-identical. Padding bytes outside the
visible WxH area are kept from the template.

CLI:
  gimcodec.py info  file.gim
  gimcodec.py dec   file.gim out.png        (extra pictures/levels/frames -> out_p1.png, out_f1.png ...)
  gimcodec.py enc   template.gim in.png out.gim   [--quant]  (RGBA PNG: colors must exist in palette unless --quant)
  gimcodec.py rt    file.gim  [...]          (round-trip self-test, prints OK/FAIL)
"""
import struct, sys, io
import numpy as np
from PIL import Image

BPP = {0: 16, 1: 16, 2: 16, 3: 32, 4: 4, 5: 8}

class Block:
    pass

def _walk(d, o, end, out, pic):
    while o + 16 <= end:
        cid, _, size, _nxt, doff = struct.unpack_from('<HHIII', d, o)
        if size == 0: break
        if cid in (2, 3):
            _walk(d, o + doff, o + size, out, (o if cid == 3 else pic))
        elif cid in (4, 5):
            b = Block(); b.cid = cid; b.pic = pic; b.off = o; b.h = o + doff
            v = struct.unpack_from('<6H6H4I4H', d, b.h)
            (b.hsize, b.ref, b.fmt, b.order, b.w, b.hgt, b.bpp, b.palign, b.halign,
             b.dim, _, _, b.idx_start, b.pix_start, b.pix_end, b.plane,
             b.ltype, b.lcount, b.ftype, b.fcount) = v
            n = max(1, b.lcount) * max(1, b.fcount)
            b.frames = list(struct.unpack_from('<%dI' % n, d, b.h + 0x30))
            out.append(b)
        o += size

def parse(d):
    assert d[:11] == b'MIG.00.1PSP', 'not a GIM'
    out = []
    _walk(d, 16, len(d), out, None)
    pics = []  # list of (image_block, palette_block or None)
    for b in out:
        if b.cid == 4:
            pal = next((p for p in out if p.cid == 5 and p.pic == b.pic), None)
            pics.append((b, pal))
    return pics

def _geom(b, level):
    w = max(1, b.w >> level); h = max(1, b.hgt >> level)
    bpp = BPP[b.fmt]
    wb = (w * bpp + 7) // 8
    pa = max(1, b.palign); ha = max(1, b.halign)
    stride = (wb + pa - 1) // pa * pa
    rows = (h + ha - 1) // ha * ha
    if b.order:
        stride = (stride + 15) // 16 * 16; rows = (rows + 7) // 8 * 8
    return w, h, wb, stride, rows

def _unswz(a, stride, rows):
    return a.reshape(rows // 8, stride // 16, 8, 16).transpose(0, 2, 1, 3).reshape(rows, stride)

def _swz(a, stride, rows):
    return a.reshape(rows // 8, 8, stride // 16, 16).transpose(0, 2, 1, 3).reshape(rows, stride)

def _read_plane(d, b, k):
    """k = index into frames list. returns (2D uint8 array rows x stride, geom, offset)"""
    level = k % max(1, b.lcount)
    w, h, wb, stride, rows = _geom(b, level)
    off = b.h + b.frames[k]
    a = np.frombuffer(d[off:off + stride * rows], np.uint8)
    if a.size < stride * rows:  # truncated padding; pad with zeros
        a = np.concatenate([a, np.zeros(stride * rows - a.size, np.uint8)])
    a = a.reshape(rows, stride)
    if b.order: a = _unswz(a, stride, rows)
    return a, (w, h, wb, stride, rows), off

def _to_rgba(px, fmt):
    px = px.astype(np.uint32)
    if fmt == 3: return np.stack([(px >> s) & 255 for s in (0, 8, 16, 24)], -1).astype(np.uint8)
    if fmt == 0:
        r = px & 31; g = (px >> 5) & 63; b = (px >> 11) & 31
        return np.stack([(r << 3) | (r >> 2), (g << 2) | (g >> 4), (b << 3) | (b >> 2), np.full_like(r, 255)], -1).astype(np.uint8)
    if fmt == 1:
        r = px & 31; g = (px >> 5) & 31; b = (px >> 10) & 31
        return np.stack([(r << 3) | (r >> 2), (g << 3) | (g >> 2), (b << 3) | (b >> 2), ((px >> 15) & 1) * 255], -1).astype(np.uint8)
    if fmt == 2: return np.stack([((px >> s) & 15) * 17 for s in (0, 4, 8, 12)], -1).astype(np.uint8)
    raise ValueError(fmt)

def _from_rgba(rgba, fmt):
    c = rgba.astype(np.uint32); r, g, b, a = c[..., 0], c[..., 1], c[..., 2], c[..., 3]
    if fmt == 3: return (r | g << 8 | b << 16 | a << 24).astype(np.uint32)
    if fmt == 0: return ((r >> 3) | (g >> 2) << 5 | (b >> 3) << 11).astype(np.uint16)
    if fmt == 1: return ((r >> 3) | (g >> 3) << 5 | (b >> 3) << 10 | (a >> 7) << 15).astype(np.uint16)
    if fmt == 2: return ((r >> 4) | (g >> 4) << 4 | (b >> 4) << 8 | (a >> 4) << 12).astype(np.uint16)
    raise ValueError(fmt)

def _palette(d, pal):
    if pal is None: return None
    n = pal.w * pal.hgt; pb = BPP[pal.fmt] // 8
    off = pal.h + pal.frames[0]
    dt = {2: '<u2', 4: '<u4'}[pb]
    raw = np.frombuffer(d[off:off + n * pb], dt)
    return _to_rgba(raw, pal.fmt), off, n, pb

def decode(d):
    """Returns list of dicts: {img: PIL.Image, name_suffix, fmt, w, h, pic, k}.
    Indexed -> mode 'P' with RGBA palette; direct -> 'RGBA'."""
    res = []
    for pi, (b, pal) in enumerate(parse(d)):
        P = _palette(d, pal) if b.fmt in (4, 5) else None
        for k in range(len(b.frames)):
            a, (w, h, wb, stride, rows), _ = _read_plane(d, b, k)
            a = a[:h, :wb]
            if b.fmt in (4, 5):
                idx = np.stack([a & 15, a >> 4], -1).reshape(h, -1)[:, :w] if b.fmt == 4 else a[:, :w]
                im = Image.fromarray(np.ascontiguousarray(idx), 'P')
                pr = P[0]
                im.putpalette(pr.tobytes(), 'RGBA')
            else:
                dt = '<u2' if BPP[b.fmt] == 16 else '<u4'
                px = np.ascontiguousarray(a).view(dt)[:, :w]
                im = Image.fromarray(_to_rgba(px, b.fmt), 'RGBA')
            suf = ('' if pi == 0 else '_p%d' % pi) + ('' if k == 0 else '_f%d' % k)
            res.append(dict(img=im, suffix=suf, fmt=b.fmt, w=w, h=h, pic=pi, k=k, order=b.order,
                            pal_fmt=(pal.fmt if pal else None), pal_n=(P[2] if P else 0)))
    return res

def to_rgba(im):
    return im.convert('RGBA')

def _png_palette(im):
    """RGBA palette of a P image as Nx4 uint8 (full length as stored)."""
    mode, data = im.palette.getdata()
    pal = np.frombuffer(data, np.uint8)
    if mode == 'RGBA':
        return pal.reshape(-1, 4).copy()
    pal = pal.reshape(-1, 3)
    al = np.full(len(pal), 255, np.uint8)
    t = im.info.get('transparency')
    if isinstance(t, (bytes, bytearray)):
        al[:len(t)] = np.frombuffer(t, np.uint8)[:len(pal)]
    elif isinstance(t, int):
        al[t] = 0
    return np.concatenate([pal, al[:, None]], 1)

def encode(template, images, quant=False):
    """template: original GIM bytes; images: list of PIL images in the order decode() returns.
    Returns new GIM bytes (same size/layout as template)."""
    out = bytearray(template)
    items = [(pi, b, pal, k) for pi, (b, pal) in enumerate(parse(template)) for k in range(len(b.frames))]
    assert len(images) == len(items), 'need %d images' % len(items)
    for (pi, b, pal, k), im in zip(items, images):
        a, (w, h, wb, stride, rows), off = _read_plane(template, b, k)
        assert im.size == (w, h), 'size %s != %s' % (im.size, (w, h))
        a = a.copy()
        if b.fmt in (4, 5):
            Pinfo = _palette(template, pal); P0, poff, n, pb = Pinfo
            if im.mode == 'P':
                idx = np.array(im, np.uint8)
                newpal = _png_palette(im)
                if k == 0:
                    full = P0.copy(); m = min(len(newpal), n); full[:m] = newpal[:m]
                    raw = _from_rgba(full, pal.fmt).astype('<u4' if pb == 4 else '<u2').tobytes()
                    out[poff:poff + n * pb] = raw
            else:
                rgba = np.array(im.convert('RGBA'), np.uint8)
                key = lambda c: (c[..., 0].astype(np.uint32) | c[..., 1].astype(np.uint32) << 8 |
                                 c[..., 2].astype(np.uint32) << 16 | c[..., 3].astype(np.uint32) << 24)
                pk = key(P0); ik = key(rgba)
                lut = {}
                for i in range(len(pk) - 1, -1, -1): lut[int(pk[i])] = i  # first occurrence wins
                flat = ik.ravel(); idx = np.zeros(flat.shape, np.uint8)
                miss = 0
                for u in np.unique(flat):
                    if int(u) in lut: idx[flat == u] = lut[int(u)]
                    elif quant:
                        c = np.array([(u >> s) & 255 for s in (0, 8, 16, 24)], np.int32)
                        dd = ((P0.astype(np.int32) - c) ** 2).sum(1); idx[flat == u] = int(dd.argmin())
                    else: miss += 1
                if miss: raise ValueError('%d colours not in palette (use --quant or a P-mode PNG)' % miss)
                idx = idx.reshape(h, w)
            if b.fmt == 4:
                assert idx.max() < 16
                ww = (w + 1) // 2 * 2
                full = np.zeros((h, ww), np.uint8); full[:, :w] = idx
                if w % 2:  # keep the template's high nibble of the last byte
                    full[:, w] = a[:h, wb - 1] >> 4
                packed = (full[:, 0::2] | (full[:, 1::2] << 4)).astype(np.uint8)
                a[:h, :wb] = packed
            else:
                a[:h, :w] = idx
        else:
            px = _from_rgba(np.array(im.convert('RGBA'), np.uint8), b.fmt)
            px = px.astype('<u2' if BPP[b.fmt] == 16 else '<u4')
            a[:h, :wb] = np.ascontiguousarray(px).view(np.uint8).reshape(h, wb)
        if b.order: a = _swz(a, stride, rows)
        raw = a.tobytes()
        end = min(len(out), off + len(raw))
        out[off:end] = raw[:end - off]
    return bytes(out)

def save_png(im, path):
    im.save(path, optimize=False)

def roundtrip(d):
    imgs = []
    for r in decode(d):
        bio = io.BytesIO(); r['img'].save(bio, 'PNG'); bio.seek(0)
        imgs.append(Image.open(bio))
    return encode(d, imgs) == d

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'info':
        d = open(sys.argv[2], 'rb').read()
        for pi, (b, pal) in enumerate(parse(d)):
            print('pic%d fmt=%d order=%d %dx%d levels=%d frames=%d pal=%s' % (
                pi, b.fmt, b.order, b.w, b.hgt, b.lcount, b.fcount,
                None if pal is None else '%d x fmt%d' % (pal.w * pal.hgt, pal.fmt)))
    elif cmd == 'dec':
        d = open(sys.argv[2], 'rb').read(); base = sys.argv[3][:-4]
        for r in decode(d): save_png(r['img'], base + r['suffix'] + '.png')
    elif cmd == 'enc':
        t = open(sys.argv[2], 'rb').read(); base = sys.argv[3][:-4]
        sufs = [r['suffix'] for r in decode(t)]
        ims = [Image.open(base + s + '.png') for s in sufs]
        open(sys.argv[4], 'wb').write(encode(t, ims, quant='--quant' in sys.argv))
    elif cmd == 'rt':
        for p in sys.argv[2:]:
            print('OK  ' if roundtrip(open(p, 'rb').read()) else 'FAIL', p)
