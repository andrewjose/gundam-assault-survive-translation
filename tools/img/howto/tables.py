"""Helpers for the red-key / white-value tables on the HOW TO pages."""
def cell(id, r, jp, en, **kw):          # flat table cell: exact rect from segments.py, repainted per row
    x0, y0, x1, y1 = r
    d = dict(id=id, erase=[x0 + 1, y0 + 1, x1 - 1, y1 - 1], mode='rows', box=[x0 + 5, y0, x1 - 3, y1], jp=jp, en=en,
             pol=kw.pop('pol', 'dark'))
    d.update(kw); return d
def lab(id, seed, jp, en, **kw):        # flat label cell / tag (repainted, white text)
    d = dict(id=id, tag=seed, tip=0, jp=jp, en=en); d.update(kw); return d
def table(rows, x_key=(10, 91), x_val=(91, 361), **kw):
    """rows: (y0, y1, key_jp, key_en, val_jp, val_en)"""
    out = []
    for i, (y0, y1, kj, ke, vj, ve) in enumerate(rows):
        out.append(lab('k%d' % i, [x_key[0], y0], kj, ke))
        out.append(cell('v%d' % i, [x_val[0], y0, x_val[1], y1], vj, ve, **kw))
    return out

def keyrow(i, kseed, kj, ke, cell, vj, ve, tag_w=None, **kw):
    """blue key tag followed by text that may wrap below it inside the white cell [x0,y0,x1,y1]."""
    x0, y0, x1, y1 = cell
    k = lab('k%d' % i, kseed, kj, ke, style=kw.pop('kstyle', 'head'))
    if tag_w: k['tag_w'] = tag_w
    v = dict(id='v%d' % i, erase=[x0 + 1, y0 + 1, x1 - 1, y1 - 1], keep_tags=['k%d' % i], pol='dark', period=1, lines_ok=False,
             after='k%d' % i, box=[kw.pop('bx0', kseed[0] + 1), 0, x1 - 2, y1], jp=vj, en=ve)
    v.update(kw)
    return [k, v]
