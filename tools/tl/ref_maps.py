"""Build reference JP->EN maps for the GAS glossary from prior projects.
usage: python3 ref_maps.py gbu_terms.json gseed_dir v11_pairs.json out.json
  gbu_terms.json : from csv_align.py on GBU orig vs our GBU English v0.1.11 (short cells only)
  gseed_dir      : <Rengou project dir> (glossary.md, tl_out/*.json, tl_eboot/*)
  v11_pairs.json : third-party GAS v1.1 token diff pairs (reference only)"""
import sys,json,re,os
gbu,gs,v11,out=sys.argv[1:5]
R={'gbu':{k:v[0][0] for k,v in json.load(open(gbu)).items()},'rengou':{},'v11':{}}
for line in open(gs+'/glossary.md',encoding='utf-8'):
    if line.startswith('#') or '|' not in line and not re.search('[\u30a0-\u30ff]',line): continue
    for part in line.split('|'):
        m=re.match(r'\s*([^\sA-Za-z"][^A-Za-z"]*?)\s+([A-Za-z"].*?)\s*$',part.strip())
        if m:
            for j in m.group(1).split(' / '): R['rengou'].setdefault(j.strip(),m.group(2))
for f in os.listdir(gs+'/tl_out'):
    for r in json.load(open(gs+'/tl_out/'+f)): R['rengou'].setdefault(r['jp'],r['en'])
it=json.load(open(gs+'/tl_eboot/eboot_tl_items.json')); en=json.load(open(gs+'/tl_eboot/eboot_tl_merged.json'))
for r in it:
    if str(r['id']) in en: R['rengou'].setdefault(r['jp'],en[str(r['id'])])
for f,a,b in json.load(open(v11)):
    if ' | ' in a:
        A=a.split(' | ');B=b.split(' | ')
        if len(A)==len(B):
            for x,y in zip(A,B): R['v11'].setdefault(x.strip(),y.strip())
        continue
    R['v11'].setdefault(a.strip(),b.strip())
json.dump(R,open(out,'w'),ensure_ascii=False,indent=0)
print({k:len(v) for k,v in R.items()})
