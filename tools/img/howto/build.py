"""Rebuild every English HOW TO page.
usage: python3 -I build.py [--only tip00_00_00,...] [--mods pages_00,pages_01] [--nosheets]
Reads   work/img/howto/src_gim/*.gim  (originals copied from gundam.dat data/ark/option/tips_gim; if missing,
        extract them from the base ISO first, see README.md)
Writes  work/img/out/data/ark/option/tips_gim/<page>.gim   (replacement GIMs, same format/size/palette/swizzle)
        work/img/howto/png/<page>.png                       (P-mode source of each GIM)
        work/img/howto/orig_png/<page>.png                  (decoded originals)
        work/img/howto/howto_text.json, howto_manifest.json, build_report.tsv
        work/img/sheets/howto/<mod>_NN.png                  (before | after contact sheets)
"""
import os, sys, json, hashlib, importlib, glob, io
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import gimcodec, render, fixes

ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))      # _gas_tl
W = os.path.join(ROOT, 'work', 'img')
SRC = os.path.join(W, 'howto', 'src_gim')
ORIG = os.path.join(W, 'howto', 'orig_png')
PNG = os.path.join(W, 'howto', 'png')
OUT = os.path.join(W, 'out', 'data', 'ark', 'option', 'tips_gim')
SHEETS = os.path.join(W, 'sheets', 'howto')
ARCPATH = 'data/ark/option/tips_gim/%s.gim'
MODS = sorted(os.path.basename(p)[:-3] for p in glob.glob(os.path.join(HERE, 'pages_*.py')))

def rel(p): return os.path.relpath(p, ROOT).replace(os.sep, '/')

def decode_orig(page):
    os.makedirs(ORIG, exist_ok=True)
    p = os.path.join(ORIG, page + '.png')
    if not os.path.exists(p):
        r = gimcodec.decode(open(os.path.join(SRC, page + '.gim'), 'rb').read())
        assert len(r) == 1
        gimcodec.save_png(r[0]['img'], p)
    return p

def check_gim(tmpl, new, png):
    assert len(new) == len(tmpl)
    a = gimcodec.parse(tmpl); b = gimcodec.parse(new)
    (ba, pa), = a; (bb, pb), = b
    assert (ba.fmt, ba.w, ba.hgt, ba.order) == (bb.fmt, bb.w, bb.hgt, bb.order)
    pa_ = gimcodec._palette(tmpl, pa); pb_ = gimcodec._palette(new, pb)
    assert (pa_[0] == pb_[0]).all(), 'palette changed'
    dec = gimcodec.decode(new)[0]['img']
    assert (np.array(dec) == np.array(Image.open(png))).all(), 'decode mismatch'
    return True

def sheet(pairs, out, scale=1.5):
    W1 = int(371 * scale); H1 = int(220 * scale)
    c = Image.new('RGB', (W1 * 2 + 12, (H1 + 14) * len(pairs)), (255, 255, 255))
    d = ImageDraw.Draw(c)
    for i, (name, a, b) in enumerate(pairs):
        for j, p in enumerate((a, b)):
            im = Image.open(p).convert('RGBA')
            bg = Image.new('RGBA', im.size, (40, 40, 40, 255))
            im = Image.alpha_composite(bg, im).resize((W1, H1), Image.LANCZOS)
            c.paste(im.convert('RGB'), (j * (W1 + 12), i * (H1 + 14) + 14))
        d.text((2, i * (H1 + 14) + 1), name + '   (left: original, right: English)', fill=(0, 0, 0))
    c.save(out)

def main():
    args = sys.argv[1:]
    only = None; mods = MODS; sheets = '--nosheets' not in args
    if '--only' in args: only = set(args[args.index('--only') + 1].split(','))
    if '--mods' in args: mods = args[args.index('--mods') + 1].split(',')
    for d in (PNG, OUT, SHEETS): os.makedirs(d, exist_ok=True)
    tj = os.path.join(W, 'howto', 'howto_text.json'); mj = os.path.join(W, 'howto', 'howto_manifest.json')
    texts = {(t['page'], t['region']): t for t in (json.load(open(tj)) if os.path.exists(tj) else [])}
    man = {m['path']: m for m in (json.load(open(mj)) if os.path.exists(mj) else [])}
    rep_lines = []
    for mod in mods:
        M = importlib.import_module(mod)
        pairs = []
        for spec in M.PAGES:
            pg = spec['page']
            if only and pg not in only: continue
            src_png = decode_orig(pg)
            for pp in spec.get('pre_patch', []): decode_orig(pp[0])   # source page of a borrowed patch
            spec = fixes.apply(spec, np.array(Image.open(src_png).convert('RGBA')))
            try:
                out, rep, nch = render.render_page(spec, src_png)
            except Exception as e:
                print(pg, 'FAILED', repr(e)); continue
            png = os.path.join(PNG, pg + '.png'); gimcodec.save_png(out, png)
            tmpl = open(os.path.join(SRC, pg + '.gim'), 'rb').read()
            new = gimcodec.encode(tmpl, [Image.open(png)])
            check_gim(tmpl, new, png)
            gp = os.path.join(OUT, pg + '.gim'); open(gp, 'wb').write(new)
            probs = [r for r in rep if r['over'] or r['wide']]
            for r in rep:
                rep_lines.append('%s\t%s\tlines=%d\tover=%d\twide=%.1f\tsize=%s' % (pg, r['id'], r['lines'], r['over'], r['wide'], r['size']))
            for R in spec['regions']:
                if R.get('en') is None: continue
                texts[(pg, R['id'])] = dict(page=pg, region=R['id'], jp=R.get('jp', ''), en=R['en'])
            man[ARCPATH % pg] = dict(path=ARCPATH % pg, archives=['gundam.dat'], sha1=hashlib.sha1(new).hexdigest(),
                                     source_png=rel(png), notes=spec.get('notes', ''),
                                     changed_px=nch, fit_problems=[r['id'] for r in probs])
            pairs.append((pg, src_png, png))
            small = ['%s@%s' % (r['id'], r['size']) for r in rep if r['size'] != render.STYLES[next(R for R in spec['regions'] if R.get('id') == r['id']).get('style', 'body')][0]]
            print(pg, 'ok', nch, ('shrunk: ' + ' '.join(small)) if small else '', 'PROBLEMS: ' + ', '.join('%s over=%d wide=%.0f' % (r['id'], r['over'], r['wide']) for r in probs) if probs else '')
        if sheets and pairs:
            if not only:
                pairs_all = pairs
            for i in range(0, len(pairs), 2):
                sheet(pairs[i:i + 2], os.path.join(SHEETS, 'howto_%s.png' % pairs[i][0]))
    order = lambda k: k
    json.dump([texts[k] for k in sorted(texts)], open(tj, 'w'), ensure_ascii=False, indent=1)
    json.dump([man[k] for k in sorted(man)], open(mj, 'w'), ensure_ascii=False, indent=1)
    with open(os.path.join(W, 'howto', 'build_report.tsv'), 'a') as f:
        f.write('\n'.join(rep_lines) + '\n')

if __name__ == '__main__':
    main()
