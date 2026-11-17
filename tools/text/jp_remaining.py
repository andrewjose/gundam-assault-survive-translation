"""Remaining-Japanese report over the final text inputs (polish v0.6).
usage: python3 tools/text/jp_remaining.py [OUT.tsv]
CSV/FES records (strings_v0 + strings_extra + strings_gd) vs work/eboot/wrapped_csvfes.json (+refit_csvfes_wrapped,
tr_gd_wrapped): untranslated = no English; partial = English still holds kana/kanji/full-width chars.
EBOOT: displayed non-ASCII inventory strings (eboot_strings + extra) without English in tr_eboot/records/overrides.
Excluded and counted separately: keep_jp.tsv / keep_jp_csv.tsv ids (lookup keys that must stay Japanese)."""
import json, os, sys, re, collections
T = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
def L(p, d=None):
    p = os.path.join(T, p); return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else d
def tsv_ids(p):
    p = os.path.join(T, p)
    return {l.split('\t')[0] for l in open(p, encoding='utf-8') if l.strip() and not l.startswith('#')} if os.path.exists(p) else set()
JP = re.compile(r'[\u3040-\u30ff\u4e00-\u9fff\uff01-\uff5e\uff61-\uff9f]')
keep = tsv_ids('work/tl/merge/keep_jp.tsv') | tsv_ids('work/tl/merge/keep_jp_csv.tsv')
en = dict(L('work/eboot/wrapped_csvfes.json', {})); en.update(L('work/tl/merge/refit_csvfes_wrapped.json', {}) or {})
gd = L('work/tl/tr_gd_wrapped.json', {}) or {}
en.update(gd if isinstance(gd, dict) else {x['id']: x['en'] for x in gd})
recs = []
for f in ('work/tl/strings_v0.json', 'work/tl/strings_extra.json', 'work/tl/strings_gd.json'):
    d = L(f, []) or []
    recs += [x for x in (d if isinstance(d, list) else d.values()) if isinstance(x, dict) and 'id' in x]
out = []; cnt = collections.Counter()
for r in recs:
    k = r['id']; j = r.get('jp', '') or ''
    if not JP.search(j): continue
    if k in keep: cnt['keep_jp'] += 1; continue
    e = en.get(k)
    if e is None: out.append(('untranslated', k, r.get('field') or '', j, '')); cnt['untranslated'] += 1
    elif JP.search(e): out.append(('partial', k, r.get('field') or '', j, e)); cnt['partial'] += 1
    else: cnt['ok'] += 1
inv = (L('work/tl/eboot_strings.json', []) or []) + (L('work/tl/eboot_strings_extra.json', []) or [])
etr = dict(L('work/tl/merge/tr_eboot.json', {})); etr.update(L('work/tl/merge/tr_eboot_records.json', {}) or {})
etr.update(L('tools/eboot/eboot_overrides.json', {}) or {})
for e in inv:
    if e.get('displayed') == 'no' or not JP.search(e.get('jp') or ''): continue
    k = e['id']
    if k in keep: cnt['eb_keep_jp'] += 1; continue
    v = etr.get(k)
    if v is None or v == '#NOTEXT#': out.append(('eb_untranslated', k, e.get('kind', ''), e['jp'], '')); cnt['eb_untranslated'] += 1
    elif JP.search(v): out.append(('eb_partial', k, e.get('kind', ''), e['jp'], v)); cnt['eb_partial'] += 1
    else: cnt['eb_ok'] += 1
o = open(sys.argv[1], 'w', encoding='utf-8') if len(sys.argv) > 1 else sys.stdout
for row in out: o.write('\t'.join(x.replace('\n', '\\n').replace('\t', ' ') for x in row) + '\n')
print(dict(cnt), file=sys.stderr)
