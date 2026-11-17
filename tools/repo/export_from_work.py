"""Maintainer tool: export the public, English-only data of the repo from the private work/ tree.
usage: GAS_TL=<private project dir> python3 tools/repo/export_from_work.py REPO_DIR
Reads  $GAS_TL/work/... (inventories hold the Japanese; they are NOT exported) and $GAS_TL/orig/EBOOT_dec.BIN
Writes REPO_DIR/translations/*.json|tsv|csv (English keyed by record id + sha1 of the original cp932 bytes)
       REPO_DIR/patches/eboot_en.json (hash-checked byte runs, no original bytes)
       REPO_DIR/patches/images_expected.json (sha1 of every rebuilt image/ARK, no pixels)
Every Japanese string is replaced by sha1(cp932 bytes) ('h'); nothing else of the game is copied."""
import os, sys, json, csv, hashlib, re
T = os.path.expanduser(os.environ.get('GAS_TL', '.')); R = sys.argv[1]; W = os.path.join(T, 'work')
CJK = re.compile('[\u3000-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uff00-\uffef]')
def sha1(b): return hashlib.sha1(b).hexdigest()
def hj(s): return sha1(s.encode('cp932'))
def J(p): return json.load(open(os.path.join(W, p), encoding='utf-8'))
def dump(obj, p, sort=True):
    p = os.path.join(R, p); os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(obj, open(p, 'w', encoding='utf-8'), ensure_ascii=True, indent=0, sort_keys=sort); print('wrote', p, len(obj))
def noj(s): return '' if s is None or CJK.search(str(s)) else s
# ---- CSV/FES text (exactly what tools/build_version.sh step 1 inserts) ----
inv = {r['id']: r for r in J('tl/strings_v0.json')}
inv.update({r['id']: r for r in J('tl/strings_extra.json')})
w = J('eboot/wrapped_csvfes.json')
rp = os.path.join(W, 'tl/merge/refit_csvfes_wrapped.json')
if os.path.exists(rp): w.update(json.load(open(rp, encoding='utf-8')))
out = {}
for rid, en in w.items():
    if rid not in inv or not en: continue
    r = inv[rid]; assert not CJK.search(en), rid
    out[rid] = {'en': en, 'h': hj(r['jp'])}
extra_ids = sorted(r['id'] for r in J('tl/strings_extra.json'))
dump({k: v for k, v in out.items() if k.startswith('csv:')}, 'translations/text_csv.json', sort=False); dump({k: v for k, v in out.items() if not k.startswith('csv:')}, 'translations/text_fes.json', sort=False); dump({i: hj(inv[i]['jp']) for i in extra_ids}, 'translations/text_extra_ids.json')
# ---- gundam.dat-only text (event.csv crawls; build step 1b, --quote-csv) ----
gi = {r['id']: r for r in J('tl/strings_gd.json')}
dump({rid: {'en': en, 'h': hj(gi[rid]['jp'])} for rid, en in J('tl/tr_gd_wrapped.json').items() if rid in gi and en},
     'translations/text_gd.json', sort=False)
# ---- EBOOT strings (informational: the EBOOT is built from patches/eboot_en.json) ----
ebi = {r['id']: r for r in J('tl/eboot_strings.json')}; ebi.update({r['id']: r for r in J('tl/eboot_strings_extra.json')})
rep = J('eboot/EBOOT_en.BIN.report.json')
src = {'tr_eboot.json': J('tl/merge/tr_eboot.json'), 'tr_eboot_records.json': J('tl/merge/tr_eboot_records.json'),
       'overrides': json.load(open(os.path.join(T, 'tools/eboot/eboot_overrides.json'), encoding='utf-8'))}
eb = {}
for it in rep['items']:
    if it['how'] == 'FAIL': continue
    en = src[it['src']][it['id']]; jp = ebi[it['id']]['jp']
    eb[it['id']] = {'h': hj(jp), 'en': en.encode('ascii', 'backslashreplace').decode() if CJK.search(en) else en, 'how': it['how']}
dump(eb, 'translations/eboot_strings.json')
keep = [l.split('\t')[0] for l in open(os.path.join(W, 'tl/merge/keep_jp.tsv'), encoding='utf-8') if l.startswith('eb:')]
dump({i: {'h': hj(ebi[i]['jp']), 'reason': 'CSV lookup key: must stay Japanese'} for i in keep if i in ebi}, 'translations/eboot_keep_jp.json')
# ---- glossary (Japanese term -> sha1 only) ----
rows = list(csv.DictReader(open(os.path.join(W, 'tl/glossary.csv'), encoding='utf-8')))
with open(os.path.join(R, 'translations/glossary.csv'), 'w', encoding='utf-8', newline='') as f:
    cw = csv.writer(f); cw.writerow(['jp_sha1', 'en', 'short_en', 'category', 'era', 'confidence'])
    for x in rows:
        if not x['en']: continue
        cw.writerow([hj(x['jp']), noj(x['en']), noj(x['short_en']), noj(x['category']), noj(x['era']), noj(x['confidence'])])
print('glossary rows', len(rows))
# ---- image text ----
with open(os.path.join(R, 'translations/title_cards.tsv'), 'w', encoding='utf-8') as f:
    f.write('# id\tcard JP (sha1 of UTF-8; display only)\tEnglish\tsource   (from work/img/title_cards.tsv)\n')
    for l in open(os.path.join(W, 'img/title_cards.tsv'), encoding='utf-8').read().splitlines():
        if l and not l.startswith('#'):
            c, jp, en, s = l.split('\t'); f.write('\t'.join([c, 'sha1:' + sha1(jp.encode('utf-8')), en, noj(s)]) + '\n')
dump([{'page': t['page'], 'region': t['region'], 'h': 'sha1:' + sha1(t['jp'].encode('utf-8')), 'en': t['en']}
      for t in J('img/howto/howto_text.json')], 'translations/howto_text.json')
man = [{'path': m['path'], 'archives': m['archives'], 'sha1': m['sha1'], 'round': m.get('round'), 'kind': m.get('kind')}
       for m in J('img/out_manifest.json')]
hm = {m['path']: m for m in J('img/howto/howto_manifest.json')}
for p, m in sorted(hm.items()):
    man.append({'path': m['path'], 'archives': m.get('archives', ['gundam.dat']), 'sha1': m['sha1'], 'round': 'howto', 'kind': 'gim'})
dump(man, 'patches/images_expected.json')
# ---- EBOOT patch runs ----
a = open(os.path.join(T, 'orig/EBOOT_dec.BIN'), 'rb').read(); b = open(os.path.join(W, 'eboot/EBOOT_en.BIN'), 'rb').read()
runs = []; i = 0; n = min(len(a), len(b))
while i < n:
    if a[i] == b[i]: i += 1; continue
    j = i
    while j < n and a[j] != b[j]: j += 1
    runs.append({'file_off': i, 'orig_sha1': sha1(a[i:j]), 'new_hex': b[i:j].hex()}); i = j
pj = {'base_sha1': sha1(a), 'base_size': len(a), 'target_sha1': sha1(b), 'target_size': len(b),
      'note': 'decrypted retail EBOOT (PPSSPP dump) -> GAS English EBOOT_en.BIN: VWF code, English strings, repointed '
              'pointers, appended PT_LOAD segment. orig_sha1 = sha1 of the original bytes replaced by each run.',
      'runs': runs, 'append_hex': b[len(a):].hex() if len(b) > len(a) else ''}
assert len(b) >= len(a)
dump(pj, 'patches/eboot_en.json')
print('eboot runs', len(runs), 'changed bytes', sum(len(r['new_hex']) // 2 for r in runs), 'appended', len(b) - len(a))
