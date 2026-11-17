"""Extract translatable strings from decoded GAS files.
usage: extract.py <fs_dir> [<fs11_dir>] <out.json>
CSV: cells with Japanese in displayed columns. Rule: a (dir, category, field) column is displayed if
the reference patch v1.1 changed any of its cells, except developer comment columns (\u30b3\u30e1\u30f3\u30c8) and
known internal tables. FES: every Japanese string in the pool (all are referenced by opcode 0x58/0x2D)."""
import os,sys,json,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from csvparse import parse
import fes
from jpcount import jp_text as jp
SKIP_DIRS=('data/generator','data/path','data/common')
SKIP_FIELDS={'\u30b3\u30e1\u30f3\u30c8'}
def colkey(p,cat,field): return (p.rsplit('/',1)[0],cat,field)
def main(FS,FS11,OUT):
    csvs=[];fesf=[]
    for root,ds,fs_ in os.walk(FS):
        for f in fs_:
            p=os.path.relpath(os.path.join(root,f),FS).replace(os.sep,'/')
            if f.endswith('.csv') and not p.startswith(SKIP_DIRS): csvs.append(p)
            elif f.endswith('.fes'): fesf.append(p)
    # pass 1: displayed columns from v1.1 changes
    disp=set()
    for p in csvs:
        q=os.path.join(FS11,p)
        if not FS11 or not os.path.exists(q): continue
        e=open(q,'rb').read().split(b'\r\n')
        for li,cat,fields,cells in parse(open(os.path.join(FS,p),'rb').read()):
            ec=e[li].split(b',') if li<len(e) else []
            for ci,c in enumerate(cells):
                if jp(c) and ci<len(ec) and ec[ci]!=c:
                    disp.add(colkey(p,cat,fields[ci] if fields and ci<len(fields) else '?'))
    recs=[]
    for p in sorted(csvs):
        b=open(os.path.join(FS,p),'rb').read()
        q=os.path.join(FS11,p) if FS11 else None
        e=open(q,'rb').read().split(b'\r\n') if q and os.path.exists(q) else None
        for li,cat,fields,cells in parse(b):
            if cells[0].startswith(b'//'): continue
            for ci,c in enumerate(cells):
                if c.startswith(b'//'): break
                if not jp(c): continue
                fld=fields[ci] if fields and ci<len(fields) else '?'
                if fld in SKIP_FIELDS or colkey(p,cat,fld) not in disp: continue
                key=next((x.decode('cp932','replace') for x in cells if x and not jp(x)),'')
                v=None
                if e and li<len(e):
                    ec=e[li].split(b','); v=ec[ci].decode('cp932','replace') if ci<len(ec) else None
                recs.append({'id':f'csv:{p}:{li}:{ci}','kind':'csv','file':p,'line':li,'col':ci,'cat':cat,
                    'field':fld,'key':key,'jp':c.decode('cp932'),'jp_bytes':len(c),'v11':v})
    for p in sorted(fesf):
        d=open(os.path.join(FS,p),'rb').read(); P,ss=fes.strings(d)
        q=os.path.join(FS11,p) if FS11 else None
        e=open(q,'rb').read() if q and os.path.exists(q) else None
        js=[(s,b) for s,b in ss if jp(b)]
        for i,(s,b) in enumerate(js):
            r=fes.refs(d,s); v=None
            if e and r:
                o=int.from_bytes(e[r[0]:r[0]+2],'little'); P2=fes.pool_off(e)
                v=e[P2+o:e.index(b'\0',P2+o)].decode('cp932','replace')
            recs.append({'id':f'fes:{p}:{s}','kind':'fes','file':p,'off':s,'nrefs':len(r),
                'jp':b.decode('cp932'),'jp_bytes':len(b),'v11':v,
                'prev':js[i-1][1].decode('cp932') if i else None,
                'next':js[i+1][1].decode('cp932') if i+1<len(js) else None})
    json.dump(recs,open(OUT,'w',encoding='utf-8'),ensure_ascii=False,indent=0)
    c=collections.Counter(r['kind'] for r in recs); u=len(set(r['jp'] for r in recs))
    print('records',len(recs),dict(c),'unique jp',u)
if __name__=='__main__':
    a=sys.argv[1:]
    main(a[0],a[1] if len(a)>2 else None,a[-1])
