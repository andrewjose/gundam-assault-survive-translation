"""Reverse check for key_audit.tsv: EBOOT strings the code compares that we kept Japanese (status jp / keep_jp) must
still match the data they are compared with. For every such constant, find original CSV cells (~/w/fs + ~/w/gdall)
equal to it and report cells whose text differs in the built files (~/w/stage_<ver>/any or a given dir).
usage: key_audit_csv.py [--stage ~/w/stage_v0.6.1/any] [--tsv work/eboot/key_audit_csv.tsv]"""
import os, sys, glob, csv, argparse
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.abspath(os.path.join(HERE, '../..'))
ap = argparse.ArgumentParser(); ap.add_argument('--stage', default=os.path.expanduser('~/w/stage_v0.6.1/any'))
ap.add_argument('--tsv', default=B + '/work/eboot/key_audit_csv.tsv'); a = ap.parse_args()
keys = {}
for r in csv.DictReader(open(B + '/work/eboot/key_audit.tsv', encoding='utf-8'), delimiter='\t'):
    if r['kind'].startswith('cmp') and r['status'] in ('jp', 'keep_jp') and r['jp'] and len(r['jp']) > 0:
        keys.setdefault(r['jp'].replace('\\n', '\n'), set()).add(r['id'])
kb = {k.encode('cp932', 'replace'): v for k, v in keys.items()}
out = []; n = 0
for root in (os.path.expanduser('~/w/fs'), os.path.expanduser('~/w/gdall')):
    for f in glob.glob(root + '/**/*.csv', recursive=True):
        rel = os.path.relpath(f, root); g = os.path.join(a.stage, rel)
        if not os.path.exists(g): continue
        A = open(f, 'rb').read().split(b'\n'); Bn = open(g, 'rb').read().split(b'\n')
        for i, line in enumerate(A):
            cells = line.rstrip(b'\r').split(b',')
            for j, c in enumerate(cells):
                if c in kb:
                    n += 1
                    bc = Bn[i].rstrip(b'\r').split(b',') if i < len(Bn) else []
                    nb = bc[j] if j < len(bc) else None
                    if nb != c:
                        out.append((rel, i + 1, j, c.decode('cp932', 'replace'), (nb or b'').decode('cp932', 'replace'), ','.join(sorted(kb[c]))))
with open(a.tsv, 'w', encoding='utf-8') as fo:
    fo.write('file\tline\tcol\tjp_cell\tbuilt_cell\teb_ids\n')
    for r in out: fo.write('\t'.join(map(str, r)) + '\n')
print('%d compare constants, %d matching original CSV cells, %d differ in the build' % (len(keys), n, len(out)))
for r in out[:40]: print(*r, sep=' | ')
