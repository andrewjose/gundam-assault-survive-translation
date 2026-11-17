"""Merge translator outputs into per-record translation tables.
usage: merge.py <work/tl dir> <out_csvfes.json> <out_eboot.json>
- CSV/FES: batches_v1/out_*.json override batches_v0/out_*.json (editor pass); keys mapped to record ids via
  batches_v0/batch_map.json. merge/exclude.tsv keys are skipped. merge/canon_fixes.tsv applied as phrase
  replacements (whole-phrase, case-sensitive).
- EBOOT: batches_v0/out_eboot_*.json via eboot_batch_map.json, plus exact glossary matches for every displayed
  Japanese EBOOT string (glossary.csv jp -> en).
Prints counts and any record id translated twice with different text."""
import json,os,sys,csv,glob,re
def load_tsv(p,ncol):
    out=[]
    if os.path.exists(p):
        for l in open(p,encoding='utf-8'):
            if l.startswith('#') or not l.strip(): continue
            out.append(l.rstrip('\n').split('\t')[:ncol])
    return out
def main(W,OUT1,OUT2):
    bmap=json.load(open(f'{W}/batches_v0/batch_map.json',encoding='utf-8'))
    excl={r[0] for r in load_tsv(f'{W}/merge/exclude.tsv',1)}
    canon=[(a,b) for a,b in load_tsv(f'{W}/merge/canon_fixes.tsv',2)]
    ovr={k:v.replace('\\s',' ').replace('\\n','\n') for k,v in load_tsv(f'{W}/merge/overrides.tsv',2)}
    def fix(s):
        for a,b in canon: s=s.replace(a,b)
        return s
    files={}
    for p in sorted(glob.glob(f'{W}/batches_v0/out_*.json')): files[os.path.basename(p)]=p
    for p in sorted(glob.glob(f'{W}/batches_v1/out_*.json')): files[os.path.basename(p)]=p
    tr={};conf=[];nk=0
    emap=json.load(open(f'{W}/batches_v0/eboot_batch_map.json',encoding='utf-8')) if os.path.exists(f'{W}/batches_v0/eboot_batch_map.json') else {}
    etr={}
    for name,p in sorted(files.items()):
        for it in json.load(open(p,encoding='utf-8')):
            k=it['key']; en=ovr.get(k,fix(it['en']))
            if k in excl: continue
            if k.startswith('b:eboot_'):
                for rid in emap.get(k,[]): etr[rid]=en
                continue
            if k not in bmap: print('unknown key',k); continue
            nk+=1
            for rid in bmap[k]:
                if rid in tr and tr[rid]!=en: conf.append((rid,tr[rid],en))
                tr[rid]=en
    # glossary fill for EBOOT
    G={r['jp']:r['en'] for r in csv.DictReader(open(f'{W}/glossary.csv',encoding='utf-8'))}
    E=json.load(open(f'{W}/eboot_strings.json',encoding='utf-8')); gf=0
    for e in E:
        if e['displayed']!='no' and not e['ascii'] and e['id'] not in etr and e['jp'] in G:
            etr[e['id']]=fix(G[e['jp']]); gf+=1
    # refit agent rewrites (fit measured widths) override translator text
    for name,tgt in (('refit_csvfes.json',tr),('refit_eboot.json',etr)):
        p=f'{W}/merge/{name}'
        if os.path.exists(p):
            r=json.load(open(p,encoding='utf-8')); tgt.update({k:fix(v) for k,v in r.items()}); print('applied',name,len(r))
    # anime-reference overrides: whole-value replacements (titles are whole cells); rows whose note says
    # "scope id A, B only" apply to those record ids only
    p=f'{W}/merge/anime_overrides.tsv'; na=0
    if os.path.exists(p):
        for row in load_tsv(p,3):
            if len(row)<2 or row[0]=='current_en': continue
            cur,new=row[0],row[1]; note=row[2] if len(row)>2 else ''
            m=re.search(r'scope ids? (.*?) only',note)
            scope={x.strip() for x in m.group(1).split(',')} if m else None
            for tgt in (tr,etr):
                for k,v in tgt.items():
                    if v==cur and (scope is None or k in scope): tgt[k]=new; na+=1
        print('anime overrides applied',na)
    # playtest UI fixes keyed by record id (merge/ui_fixes.tsv): applied last
    nu=0
    for row in load_tsv(f'{W}/merge/ui_fixes.tsv',2):
        if len(row)<2: continue
        v=row[1].replace('\\s',' ').replace('\\n','\n'); (etr if row[0].startswith('eb:') else tr)[row[0]]=v; nu+=1
    print('ui_fixes applied',nu)
    # EBOOT strings that are CSV lookup keys (category / field names) must stay Japanese: merge/keep_jp.tsv
    keep={r[0] for r in load_tsv(f'{W}/merge/keep_jp.tsv',1)}
    nk2=sum(1 for k in keep if etr.pop(k,None) is not None); print('keep_jp (lookup keys left Japanese)',nk2)
    keepc={r[0] for r in load_tsv(f'{W}/merge/keep_jp_csv.tsv',1)}
    nk3=sum(1 for k in keepc if tr.pop(k,None) is not None); print('keep_jp_csv (key cells left Japanese)',nk3)
    json.dump(tr,open(OUT1,'w',encoding='utf-8'),ensure_ascii=False,indent=0)
    json.dump(etr,open(OUT2,'w',encoding='utf-8'),ensure_ascii=False,indent=0)
    print('batch files',len(files),'keys',nk,'csv/fes records',len(tr),'eboot strings',len(etr),'(glossary-filled',gf,')','conflicts',len(conf))
    for c in conf[:10]: print(' conflict',c)
if __name__=='__main__': main(*sys.argv[1:])
