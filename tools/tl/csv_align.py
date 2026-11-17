"""Align two trees of cp932 CSVs (original JP vs translated) by file+row+column and emit JP->EN cell pairs.
usage: python3 csv_align.py orig_dir en_dir out.json   -> [[relpath,row,col,jp,en],...] (only cells with Japanese that changed)"""
import sys,os,csv,io,json,re
JP=re.compile('[\u3040-\u30ff\u4e00-\u9fff\uff01-\uff5e]')
def rd(p):
    b=open(p,'rb').read()
    for enc in ('cp932','utf-8'):
        try: t=b.decode(enc); break
        except UnicodeDecodeError: pass
    else: t=b.decode('cp932','replace')
    return list(csv.reader(io.StringIO(t)))
A,B,out=sys.argv[1:4]; res=[];mis=0
for d,_,fs in os.walk(A):
    for f in fs:
        if not f.endswith('.csv'): continue
        pa=os.path.join(d,f); rel=os.path.relpath(pa,A); pb=os.path.join(B,rel)
        if not os.path.exists(pb): continue
        ra,rb=rd(pa),rd(pb)
        if len(ra)!=len(rb): mis+=1
        for i,(x,y) in enumerate(zip(ra,rb)):
            for j,(c,e) in enumerate(zip(x,y)):
                if c!=e and JP.search(c): res.append([rel,i,j,c,e])
json.dump(res,open(out,'w'),ensure_ascii=False,indent=0)
print('pairs',len(res),'row-count mismatches',mis)
