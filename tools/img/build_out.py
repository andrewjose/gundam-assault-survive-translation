#!/usr/bin/env python3
"""Build of all replacement files (rounds 2 + 3): relabel every image in the spec, apply the ARK edits (TXOS sprite
rects + LAYO node size/position), copy every replacement to each path that held a byte-identical original
(fileset and gundam.dat), and write out_manifest.json next to OUTDIR.
Usage (in the VM work dir that has fs/ and gdall/):
  build_out.py SPEC.json OUTDIR      e.g. build_out.py work/img/relabel_spec.json work/img/out
Only files listed in the spec are written; other files under OUTDIR (e.g. the HOW TO pages) are left alone."""
import hashlib, json, os, shutil, sys, collections
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import relabel, ark_patch, ark, gimcodec as G
spec_p, out = sys.argv[1:3]; spec = json.load(open(spec_p))
tmp = '_relout'; reports = relabel.run(spec, 'fs', tmp)
md5 = lambda b: hashlib.md5(b).hexdigest()
H = collections.defaultdict(list)
for arc, root in (('fileset', 'fs'), ('gundam.dat', 'gdall')):
    for r, ds, fs in os.walk(root):
        for f in fs:
            if f.endswith('.gim') or f.endswith('.ark'):
                p = os.path.join(r, f); H[md5(open(p, 'rb').read())].append((arc, os.path.relpath(p, root)))
def copies(src):
    paths = collections.defaultdict(list)
    for arc, p in H[md5(open('fs/' + src, 'rb').read())]: paths[p].append(arc)
    return sorted(paths.items())
man = []
for im in spec['images']:
    src = im['src']
    for p, arcs in copies(src):
        dst = os.path.join(out, p); os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copyfile(os.path.join(tmp, src), dst)
        pp = os.path.join(out, '_png', p[:-4] + '.png'); os.makedirs(os.path.dirname(pp), exist_ok=True)
        shutil.copyfile(os.path.join(tmp, src[:-4] + '.png'), pp)
        man.append(dict(path=p, archives=sorted(arcs), sha1=hashlib.sha1(open(dst, 'rb').read()).hexdigest(),
                        source_png='work/img/out/_png/' + p[:-4] + '.png', kind='gim', round=im.get('round', 2),
                        english=[o['text'].replace('\n', ' / ') for o in im['ops'] if o.get('text')],
                        notes=im['notes'] + ('' if p == src else ' (byte-identical copy of %s; same replacement)' % src)))

def ink_right(d, node):
    """x just past the drawn text of a LAYO node: node x + rightmost non-transparent column of its sprite (new GIM)."""
    a = ark.parse(d); s = [s for s in a['sprites'] if s['i'] == node['spr']][0]
    tex = a['textures'][s['tex']]; base = os.path.dirname(cur_ark)
    gp = os.path.join(tmp, base, tex) if os.path.exists(os.path.join(tmp, base, tex)) else os.path.join('fs', base, tex)
    img = np.array(G.decode(open(gp, 'rb').read())[0]['img'].convert('RGBA'))
    cols = np.nonzero((img[s['v']:s['v'] + s['h'], s['u']:s['u'] + s['w'], 3] > 40).any(0))[0]
    return node['keys'][0][1][5] + (int(cols.max()) + 1 if len(cols) else 0)

for a in spec.get('arks', []):
    cur_ark = a['path']; d = open('fs/' + cur_ark, 'rb').read(); log = []
    if a.get('txos'):
        d, l = ark_patch.patch(d, [(i, kv) for i, kv in a['txos']], 'fs/' + a['tex']); log += l   # sizes only
    for name, kv in a.get('layo', []):
        kv = dict(kv)
        if isinstance(kv.get('x'), str) and kv['x'].startswith('after:'):
            ref = kv['x'][6:].split(':'); gap = int(ref[1]) if len(ref) > 1 else 4   # 'after:NODE[:GAP]'
            prev = [n for n in ark.layo_nodes(d) if n['name'] == ref[0]][0]
            kv['x'] = ink_right(d, prev) + gap
        d, l = ark_patch.patch_layo(d, [(name, kv)]); log += l
    for p, arcs in copies(cur_ark):
        dst = os.path.join(out, p); os.makedirs(os.path.dirname(dst), exist_ok=True); open(dst, 'wb').write(d)
        man.append(dict(path=p, archives=sorted(arcs), sha1=hashlib.sha1(d).hexdigest(), source_png=None, kind='ark',
                        round=a.get('round', 2), notes=a.get('notes', '') + ': ' + '; '.join(log)))
json.dump(man, open(os.path.join(os.path.dirname(out.rstrip('/')), 'out_manifest.json'), 'w'), ensure_ascii=False, indent=1)
print(len(man), 'files'); print('\n'.join(reports))
