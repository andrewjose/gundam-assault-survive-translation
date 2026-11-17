#!/usr/bin/env python3
"""gundam.dat-only text (files in ~/w/gdall that are NOT in ~/w/fs, so extract.py/insert.py never saw them).
usage: gd_text.py inventory            -> work/tl/gd_only_inventory.tsv (every gd-only file; JP string counts)
       gd_text.py extract              -> work/tl/strings_gd.json (strings_v0.json record format, ids 'gd:csv:<file>:<line>:<col>')
       gd_text.py wrap                 -> work/tl/tr_gd_wrapped.json from work/tl/merge/tr_gd.json (+ work/eboot/gd_wrap.tsv report)
Only event.csv (prologue/epilogue crawls) holds text: the other gd-only files are images (HOW TO tips_gim = already in
work/img/out, event_*.gim illustrations, load screens, logos), env-effect models (no strings) and PNG icons.
Key cells stay Japanese (CsvCategory/header rows, ID/BG/BGM/direction/speed columns): only \u30c6\u30ad\u30b9\u30c81/\u30c6\u30ad\u30b9\u30c82 cells are
extracted. Crawl budget: widest Japanese line of the file at the same size (measure.jp_width) and the Japanese line count
of the cell (+2, max 14). Insert with insert.py <~/w/gdall> work/tl/strings_gd.json work/tl/tr_gd_wrapped.json <out> --comma-alias 0x60
(build.py --any-dir routes the file into gundam.dat because only gundam.dat holds that path)."""
import os,sys,re,json,glob
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); sys.path.insert(0,os.path.join(HERE,'..','eboot'))
from csvparse import parse
GAS_TL=os.path.expanduser(os.environ.get('GAS_TL',os.path.join(os.path.dirname(os.path.abspath(__file__)),*(['..']*2))))
T=GAS_TL; W=os.path.expanduser('~/w'); GD=W+'/gdall'; FS=W+'/fs'
TEXT_FIELDS={'\u30c6\u30ad\u30b9\u30c81','\u30c6\u30ad\u30b9\u30c82'}
TOK=re.compile(rb'(?:[\x81-\x9f\xe0-\xfc][\x40-\x7e\x80-\xfc])+')
def gd_only():
    for p in sorted(glob.glob(GD+'/**/*',recursive=True)):
        rel=os.path.relpath(p,GD)
        if os.path.isfile(p) and not os.path.exists(os.path.join(FS,rel)): yield rel,p
def inventory():
    rows=[]
    for rel,p in gd_only():
        d=open(p,'rb').read(); ext=os.path.splitext(rel)[1].lower()
        if ext=='.csv':
            n=sum(1 for li,cat,f,c in parse(d) for x in c if re.search(rb'[\x81-\x9f\xe0-\xfc]',x))
            tx=sum(1 for li,cat,f,c in parse(d) for j,x in enumerate(c) if f and j<len(f) and f[j] in TEXT_FIELDS and x)
            kind='text (CSV)'; note='%d translatable text cells (\u30c6\u30ad\u30b9\u30c81/2); other JP cells are keys/values (\u306a\u3057/\u4e0a/\u4e0b/\u5de6)'%tx
        elif ext in ('.gim','.png'):
            n=0; kind='image'; note='binary image; JP-looking byte runs are pixel noise'
            if os.path.exists(os.path.join(T,'work/img/out',rel)): note+='; translated image already in work/img/out'
            elif 'mission/event/' in rel: note+='; event illustration - check for baked text'
        else:
            n=len([m for m in TOK.findall(d) if len(m)>=4 and m+b'\0' in d]); kind='model/other'; note='no NUL-terminated JP strings' if not n else 'check'
        rows.append((rel,os.path.getsize(p),kind,n,note))
    out=T+'/work/tl/gd_only_inventory.tsv'
    with open(out,'w',encoding='utf-8') as f:
        f.write('# file (gundam.dat only)\tbytes\tkind\tJP strings\tnote\n')
        for r in rows: f.write('\t'.join(map(str,r))+'\n')
    print(len(rows),'gd-only files ->',out)
def extract():
    recs=[]
    for rel,p in gd_only():
        if not rel.endswith('.csv'): continue
        d=open(p,'rb').read(); rel=rel.replace(os.sep,'/')
        for li,cat,fields,cells in parse(d):
            for j,x in enumerate(cells):
                fn=fields[j] if fields and j<len(fields) else ''
                if fn in TEXT_FIELDS and x:
                    jp=x.decode('cp932')
                    recs.append(dict(id='gd:csv:%s:%d:%d'%(rel,li,j),kind='csv',file=rel,line=li,col=j,cat=cat,field=fn,
                                     key=cells[0].decode('cp932'),jp=jp,jp_bytes=len(x),archive='gundam.dat'))
    json.dump(recs,open(T+'/work/tl/strings_gd.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
    print(len(recs),'records -> work/tl/strings_gd.json')
def wrap():
    from measure import jp_width,en_width
    import wrap as WR
    recs={r['id']:r for r in json.load(open(T+'/work/tl/strings_gd.json',encoding='utf-8'))}
    tr=json.load(open(T+'/work/tl/merge/tr_gd.json',encoding='utf-8'))
    def jplines(r): return r['jp'].strip('"').replace('""','"').split('\\n')
    WMAX=max(jp_width(l) for r in recs.values() for l in jplines(r))
    out={}; rep=['id\tkey\tfield\tjp_lines\ten_lines\tmax_lines\twidest_px\tbudget_px\tstatus']
    bad=0
    for k,en in tr.items():
        r=recs[k]; assert '"' not in en and '\t' not in en, k
        en=en.replace('\r','')
        lead=len(en)-len(en.lstrip('\n')); trail=len(en)-len(en.rstrip('\n'))
        paras=en.strip('\n').split('\n\n'); lines=[]
        for i,pg in enumerate(paras):
            if i: lines.append('')
            for hard in pg.split('\n'): lines+=WR.wrap_para(hard,WMAX,99)
        lines=['']*lead+lines+['']*trail
        jl=len(jplines(r)); mx=min(14,jl+2); wd=max(en_width(l) for l in lines)
        st='OK' if len(lines)<=mx and wd<=WMAX else 'OVER'; bad+=st!='OK'
        rep.append('%s\t%s\t%s\t%d\t%d\t%d\t%d\t%d\t%s'%(k,r['key'],r['field'],jl,len(lines),mx,wd,WMAX,st))
        out[k]='\\n'.join(lines)
    json.dump(out,open(T+'/work/tl/tr_gd_wrapped.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
    open(T+'/work/eboot/gd_wrap.tsv','w',encoding='utf-8').write('\n'.join(rep)+'\n')
    print('wrapped',len(out),'over',bad,'budget px',WMAX,'-> work/tl/tr_gd_wrapped.json, work/eboot/gd_wrap.tsv')
if __name__=='__main__':
    {'inventory':inventory,'extract':extract,'wrap':wrap}[sys.argv[1]]()
