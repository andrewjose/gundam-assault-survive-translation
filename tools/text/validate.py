"""Validate a translator output file against its input batch.
usage: validate.py in_X.json out_X.json   -> prints errors, exit 1 if any"""
import json,sys,re,collections
CODE=re.compile(r'\{[A-Z]+(?:=[^}]*)?\}|%[0-9]*[sdx]|%0?\d+|\$\d+')
def codes(s): return collections.Counter(CODE.findall(s))
def main(fi,fo):
    I=json.load(open(fi,encoding='utf-8')); O=json.load(open(fo,encoding='utf-8')); err=[]
    if len(I)!=len(O): err.append(f'count {len(O)} != {len(I)}')
    for a,b in zip(I,O):
        k=a['key']
        if b.get('key')!=k: err.append(f'{k}: key mismatch {b.get("key")}'); continue
        if b.get('jp')!=a['jp']: err.append(f'{k}: jp changed')
        en=b.get('en') or ''
        if not en.strip(): err.append(f'{k}: empty'); continue
        try: en.encode('ascii')
        except UnicodeEncodeError: err.append(f'{k}: non-ASCII {[c for c in en if ord(c)>127][:5]}')
        ja=a['jp'].replace('\uff05','%')
        if codes(en)!=codes(ja): err.append(f'{k}: codes {dict(codes(ja))} -> {dict(codes(en))}')
        if '\\n\\n' in en or en.startswith(('\\n',' ')) or en.endswith(('\\n',' ')): err.append(f'{k}: stray break/space')
        if a['region']=='script' and en.count('\\n')+en.count('\n')>2: err.append(f'{k}: >3 lines')
        for bad in ('’','“','—','…'):
            if bad in en: err.append(f'{k}: typographic char')
    print('\n'.join(err[:200])); print('errors',len(err)); return 1 if err else 0
if __name__=='__main__': sys.exit(main(*sys.argv[1:]))
