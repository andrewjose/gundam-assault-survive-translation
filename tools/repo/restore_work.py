"""Recreate the build inputs under $GAS_TL/work/ from this repo + your own decoded game files.
usage: python3 tools/repo/restore_work.py [--w ~/w]
needs  ~/w/fs, ~/w/gdall (tools/setup_vm.sh) and $GAS_TL/orig/EBOOT_dec.BIN (your PPSSPP dump of the retail EBOOT)
writes work/tl/strings_v0.json, strings_extra.json, strings_gd.json, tr_gd_wrapped.json   (inventories: the Japanese is
       read from YOUR files and checked against the sha1 stored with each translation)
       work/eboot/wrapped_csvfes.json, EBOOT_en.BIN (patches/eboot_en.json), font_data_j14x14.fnt (tools/eboot/vwf_build.py)
       work/img/title_cards.tsv, work/img/howto/src_gim/*.gim
Fails loudly on any hash mismatch (wrong game version / region / already-patched files)."""
import os, sys, json, hashlib, shutil, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
T = os.path.expanduser(os.environ.get('GAS_TL', REPO))
W = os.path.expanduser(sys.argv[sys.argv.index('--w') + 1]) if '--w' in sys.argv else os.path.expanduser('~/w')
sys.path.insert(0, os.path.join(REPO, 'tools', 'text'))
import fes
def sha1(b): return hashlib.sha1(b).hexdigest()
def L(p): return json.load(open(os.path.join(REPO, p), encoding='ascii'))
def out(p, obj):
    p = os.path.join(T, 'work', p); os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(obj, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=0); print('wrote', p, len(obj))
cache = {}
def read(root, f):
    k = (root, f)
    if k not in cache: cache[k] = open(os.path.join(root, f), 'rb').read()
    return cache[k]
bad = []
def rec(rid, h, root):
    kind, rest = rid.split(':', 1)
    if kind == 'gd': kind, rest = rest.split(':', 1)
    if kind == 'csv':
        f, line, col = rest.rsplit(':', 2); line, col = int(line), int(col)
        cell = read(root, f).split(b'\r\n')[line].split(b',')[col]
        r = {'id': rid, 'kind': 'csv', 'file': f, 'line': line, 'col': col}
    else:
        f, off = rest.rsplit(':', 1); off = int(off); d = read(root, f); P = fes.pool_off(d)
        cell = d[P + off:d.index(b'\0', P + off)]; r = {'id': rid, 'kind': 'fes', 'file': f, 'off': off}
    if sha1(cell) != h: bad.append(rid)
    r['jp'] = cell.decode('cp932', 'replace'); return r
tx = L('translations/text_csv.json'); tx.update(L('translations/text_fes.json')); ex = L('translations/text_extra_ids.json'); gd = L('translations/text_gd.json')
inv = [rec(i, v['h'], W + '/fs') for i, v in sorted(tx.items()) if i not in ex]
extra = [rec(i, h, W + '/fs') for i, h in sorted(ex.items())]
gdi = [rec(i, v['h'], W + '/gdall') for i, v in sorted(gd.items())]
if bad: sys.exit('hash mismatch in %d records, e.g. %s - not the retail ULJS-00281 files?' % (len(bad), bad[:5]))
out('tl/strings_v0.json', inv); out('tl/strings_extra.json', extra); out('tl/strings_gd.json', gdi)
out('eboot/wrapped_csvfes.json', {i: v['en'] for i, v in tx.items()}); out('tl/tr_gd_wrapped.json', {i: v['en'] for i, v in gd.items()})
# EBOOT
pj = L('patches/eboot_en.json'); a = open(os.path.join(T, 'orig', 'EBOOT_dec.BIN'), 'rb').read()
if sha1(a) != pj['base_sha1']: sys.exit('orig/EBOOT_dec.BIN sha1 %s != %s (dump the decrypted retail EBOOT with PPSSPP)' % (sha1(a), pj['base_sha1']))
b = bytearray(a)
for r in pj['runs']:
    o = r['file_off']; nb = bytes.fromhex(r['new_hex'])
    assert sha1(b[o:o + len(nb)]) == r['orig_sha1'], hex(o)
    b[o:o + len(nb)] = nb
b += bytes.fromhex(pj['append_hex']); assert sha1(b) == pj['target_sha1'] and len(b) == pj['target_size']
p = os.path.join(T, 'work', 'eboot', 'EBOOT_en.BIN'); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(b)
print('EBOOT_en.BIN', pj['target_sha1'])
# font (VWF glyph recut from your own font file), checked against the expected sha1
fe = L('patches/font_expected.json')
tmp = os.path.join(T, 'work', 'eboot', '_vwf'); env = dict(os.environ, GAS_TL=T)
subprocess.run([sys.executable, os.path.join(REPO, 'tools', 'eboot', 'vwf_build.py'), '--out', tmp], check=True, env=env,
               cwd=os.path.join(REPO, 'tools', 'eboot'), stdout=subprocess.DEVNULL)
fb = open(os.path.join(tmp, 'font_data_j14x14.fnt'), 'rb').read(); assert sha1(fb) == fe['sha1'], 'font sha1 mismatch'
open(os.path.join(T, 'work', 'eboot', 'font_data_j14x14.fnt'), 'wb').write(fb); print('font', fe['sha1'])
# image inputs
os.makedirs(os.path.join(T, 'work', 'img', 'howto', 'src_gim'), exist_ok=True)
shutil.copy(os.path.join(REPO, 'translations', 'title_cards.tsv'), os.path.join(T, 'work', 'img', 'title_cards.tsv'))
src = os.path.join(W, 'gdall', 'data', 'ark', 'option', 'tips_gim'); n = 0
for f in sorted(os.listdir(src)):
    if f.endswith('.gim'): shutil.copy(os.path.join(src, f), os.path.join(T, 'work', 'img', 'howto', 'src_gim', f)); n += 1
print('howto src gims', n, '- all inputs restored')
