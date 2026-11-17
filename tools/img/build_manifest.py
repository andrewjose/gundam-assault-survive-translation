#!/usr/bin/env python3
"""Build work/img/manifest.json from decoded GIM lists + hand classification.
Usage: build_manifest.py W CLASSIFY.json OUT.json
  W = work dir holding fs/, gdall/, fs11/, gd11/ and png/_rt.*.tsv, pnggd/_rt.0.tsv
Scope: every GIM in fileset.dat + gundam.dat. status:
  has_japanese_text | english_or_none | texture_skipped (model/map/effect/portrait dirs, sample-checked)"""
import json, os, sys, hashlib
W, CL, OUT = sys.argv[1:4]
cl = json.load(open(CL))
SKIP = ('data/ms/', 'data/arms', 'data/weapon', 'data/map/', 'data/effect', 'data/menu/face/ms_', 'data/menu/face/pilot_', 'data/menu/face/sfs/')
UI_TEXTURE_NOTE = 'texture dir; sample-checked, no JP'
def rows(tsv):
    for l in open(tsv):
        p, st, fmt, w, h, n = l.rstrip('\n').split('\t'); yield p, st, int(fmt), int(w), int(h), int(n)
FMT = {0: 'RGBA5650', 1: 'RGBA5551', 2: 'RGBA4444', 3: 'RGBA8888', 4: 'INDEX4', 5: 'INDEX8'}
items = []
for arc, root, rtdir, v11root in (('fileset', 'fs', 'png', 'fs11'), ('gundam.dat', 'gdall', 'pnggd', 'gd11')):
    for f in sorted(os.listdir(os.path.join(W, rtdir))):
        if not f.startswith('_rt.'): continue
        for p, st, fmt, w, h, n in rows(os.path.join(W, rtdir, f)):
            v11 = os.path.exists(os.path.join(W, v11root, p))
            it = dict(path=p, archive=arc, format=FMT.get(fmt, fmt), w=w, h=h, pictures=n, roundtrip=st,
                      status='english_or_none', v11_translated=None, jp_text='', suggested_en='', notes='', prio=None)
            name = p.rsplit('/', 1)[-1]; stem = name[:-4]
            if p.startswith(SKIP):
                it['status'] = 'texture_skipped'; it['notes'] = UI_TEXTURE_NOTE
            if p in cl['jp']:
                e = cl['jp'][p]; it.update(status='has_japanese_text', jp_text=e['jp'], suggested_en=e['en'], notes=e['notes'], prio=e['prio'])
            else:
                for r in cl['jp_rules']:
                    if p.startswith(r['prefix']) and name not in r.get('exclude', []) and not any(x in name for x in r.get('exclude_contains', [])):
                        it.update(status='has_japanese_text', jp_text=r['jp'], suggested_en=r['en'], notes=r['notes'], prio=r['prio'])
                        if stem in cl['rest']:
                            j, e2 = cl['rest'][stem].split('|'); it.update(jp_text=j, suggested_en=e2)
                        if stem.startswith('2d_fude_') and stem[8:] in cl['fude']:
                            it['jp_text'] = cl['fude'][stem[8:]]
                        if stem.startswith('demo_') and stem[5:] in cl['demo']:
                            it['jp_text'] = cl['demo'][stem[5:]]
                        if stem in cl['ope']:
                            j, e2 = cl['ope'][stem].split('|'); it.update(jp_text=j, suggested_en=e2)
                        break
            if v11:
                # every GIM v1.1 changed was viewed side by side: JP original -> English
                it['status'] = 'has_japanese_text'; it['v11_translated'] = True
                if not it['jp_text']:
                    if '/tips_gim/' in p: it.update(jp_text='HOW TO tutorial page (full JP page text; not transcribed)', notes='v1.1 has an English page')
                    elif '/fesark/intro_m' in p: it.update(jp_text='mission title card (JP title, 2 variants in one GIM)', notes='v1.1 English title present')
                    else: it.update(jp_text='JP UI text (see v1.1 side-by-side in sheets/all)', notes='v1.1 translated')
                if it['prio'] is None: it['prio'] = 1
            elif it['status'] == 'has_japanese_text':
                it['v11_translated'] = False
            items.append(it)
json.dump(items, open(OUT, 'w'), ensure_ascii=False, indent=1)
import collections
C = collections.Counter((i['archive'], i['status'], i['v11_translated']) for i in items)
for k, v in sorted(C.items(), key=str): print(v, k)
print('total', len(items))
