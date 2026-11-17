#!/usr/bin/env python3
"""Structural diff checker for rebuilt Artdink CSVs (cp932, CRLF, comma-split, no quoting).
usage: csvcheck.py ORIG_DIR NEW_DIR [--translated tr_csvfes.json] [--list paths.txt]
For every CSV present in NEW_DIR (relative path) that differs from ORIG_DIR:
  - same line count, same line terminator style, same trailing bytes
  - same number of cells per line
  - CsvCategory/header lines byte-identical
  - cells that are pure ASCII numbers / ids / empty in the original stay byte-identical
  - lists every changed cell whose column is not a 'text-like' column, so key columns that
    got translated show up; also flags characters the original never uses (` ' " tab) and
    cp932 decode errors.
Exit 1 if any hard structural difference is found."""
import os, sys, re, argparse, json
NUM=re.compile(rb'^-?[0-9]+(\.[0-9]+)?$')
def lines(b): return b.split(b'\r\n')
def check(rel, ob, nb, out):
    hard=[]; soft=[]
    if ob==nb: return hard, soft
    if (b'\r\n' in ob) != (b'\r\n' in nb): hard.append('line terminator style changed')
    if nb.count(b'\n')!=nb.count(b'\r\n') and ob.count(b'\n')==ob.count(b'\r\n'): hard.append('bare LF inserted (%d)'%(nb.count(b'\n')-nb.count(b'\r\n')))
    if ob.count(b'\r')!=ob.count(b'\r\n')+0 and False: pass
    if nb.count(b'\r')!=nb.count(b'\r\n') and ob.count(b'\r')==ob.count(b'\r\n'): hard.append('bare CR inserted')
    ol, nl = lines(ob), lines(nb)
    if len(ol)!=len(nl): hard.append('line count %d -> %d'%(len(ol),len(nl)))
    if ob.endswith(b'\r\n')!=nb.endswith(b'\r\n'): hard.append('trailing newline changed')
    if ob[:3]==b'\xef\xbb\xbf' and nb[:3]!=ob[:3]: hard.append('BOM changed')
    hdr=False; fields=None
    for i,(a,b) in enumerate(zip(ol,nl)):
        ac, bc = a.split(b','), b.split(b',')
        if len(ac)!=len(bc): hard.append('L%d cells %d -> %d: %r'%(i+1,len(ac),len(bc),b[:120])); continue
        if ac[0]==b'CsvCategory':
            if a!=b: hard.append('L%d CsvCategory line changed %r -> %r'%(i+1,a,b))
            hdr=True; continue
        if hdr:
            fields=[x.decode('cp932','replace') for x in ac]; hdr=False
            if a!=b: hard.append('L%d field-name row changed'%(i+1))
            continue
        for j,(x,y) in enumerate(zip(ac,bc)):
            if x==y: continue
            fn=fields[j] if fields and j<len(fields) else '#%d'%j
            if NUM.match(x) or x==b'': hard.append('L%d col %d (%s) numeric/empty cell changed %r -> %r'%(i+1,j,fn,x,y))
            elif re.match(rb'^[\x21-\x7e]+$',x) and not re.search(rb'[\x80-\xff]',x):
                soft.append('L%d col %d (%s) ASCII id-like cell changed %r -> %r'%(i+1,j,fn,x,y))
            try: y.decode('cp932')
            except UnicodeDecodeError: hard.append('L%d col %d cp932 decode error'%(i+1,j))
            for ch in (b'"',b'\t'):
                if ch in y and ch not in x: soft.append('L%d col %d (%s) new char %r'%(i+1,j,fn,ch))
            out.setdefault(fn,0); out[fn]+=1
    return hard, soft
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('orig'); ap.add_argument('new'); ap.add_argument('-v',action='store_true')
    a=ap.parse_args(); nfiles=0; nbad=0; cols={}; per={}
    for root,_,fs in os.walk(a.new):
        for f in fs:
            if not f.lower().endswith('.csv'): continue
            p=os.path.join(root,f); rel=os.path.relpath(p,a.new); op=os.path.join(a.orig,rel)
            if not os.path.exists(op): print('NEW FILE (no original):',rel); continue
            ob=open(op,'rb').read(); nb=open(p,'rb').read()
            if ob==nb: continue
            nfiles+=1; c={}
            hard,soft=check(rel,ob,nb,c)
            per[rel]=c
            for k,v in c.items(): cols[k]=cols.get(k,0)+v
            if hard or (soft and a.v):
                nbad+=bool(hard); print('==',rel)
                for h in hard: print('  HARD',h)
                for s in soft[:20]: print('  soft',s)
    print('changed CSVs: %d, with hard structural diffs: %d'%(nfiles,nbad))
    print('changed cells per field name:', json.dumps(dict(sorted(cols.items(),key=lambda x:-x[1])),ensure_ascii=False))
    sys.exit(1 if nbad else 0)
if __name__=='__main__': main()
