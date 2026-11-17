"""Joint JP/EN lookup over all translated records (polish v0.6).
usage: python3 tools/text/jpen_table.py 'JP-regex' ['EN-regex'] [--max N]
Loads work/tl/strings_v0.json + strings_extra.json (CSV/FES jp), eboot_strings(.extra).json (EBOOT jp), strings_gd.json,
and the current merged/wrapped English (merge/tr_csvfes.json, merge/tr_eboot.json, merge/tr_eboot_records.json, merge/tr_gd.json).
As a module: rows() -> list of (id, jp, en)."""
import json, os, re, sys
T = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
def L(p):
    p = os.path.join(T, p)
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else None
def rows():
    jp = {}
    for f in ('work/tl/strings_v0.json', 'work/tl/strings_extra.json', 'work/tl/strings_gd.json'):
        d = L(f) or []
        for e in (d if isinstance(d, list) else d.values()):
            if isinstance(e, dict) and 'id' in e: jp[e['id']] = e.get('jp', '')
    for f in ('work/tl/eboot_strings.json', 'work/tl/eboot_strings_extra.json'):
        for e in L(f) or []: jp[e['id']] = e.get('jp', '')
    en = {}
    for f in ('work/tl/merge/tr_csvfes.json', 'work/tl/merge/tr_eboot.json', 'work/tl/merge/tr_eboot_records.json', 'work/tl/merge/tr_gd.json'):
        d = L(f) or {}
        if isinstance(d, list): d = {x['id']: x.get('en') for x in d}
        for k, v in d.items():
            en[k] = v if isinstance(v, str) else (v or {}).get('en', '')
    return [(k, jp.get(k, ''), v) for k, v in en.items()]
if __name__ == '__main__':
    a = sys.argv[1:]; mx = 40
    if '--max' in a: i = a.index('--max'); mx = int(a[i + 1]); del a[i:i + 2]
    pj = re.compile(a[0]) if a and a[0] else None; pe = re.compile(a[1]) if len(a) > 1 else None
    n = 0
    for k, j, e in rows():
        if (pj is None or pj.search(j or '')) and (pe is None or pe.search(e or '')):
            n += 1
            if n <= mx: print(k, '|', (j or '').replace('\n', '/')[:90], '|', (e or '').replace('\n', ' / ')[:160])
    print('#', n, 'rows')
