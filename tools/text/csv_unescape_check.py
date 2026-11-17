#!/usr/bin/env python3
"""Round-trip check: game CSV cell unescape (EBOOT 0x48B34, read from the disassembly) applied to every cell of the
inserted CSVs must give back the English text (with real quotes) for each translated record.
Game rules: '"' outside quotes enters quote mode (dropped); inside quotes '""' -> '"', single '"' leaves quote mode;
backslash+'n' -> newline (both modes); other bytes copied (backtick 0x60 is just a byte, drawn as ',').
usage: csv_unescape_check.py <inserted_dir> <strings.json> <translations.json> [--alias 0x60]"""
import os,sys,json
def unescape(b):
    out=bytearray(); q=False; i=0
    while i<len(b):
        c=b[i]
        if c==0x22:
            if q and i+1<len(b) and b[i+1]==0x22: out.append(0x22); i+=2; continue
            q=not q; i+=1; continue
        if c==0x5c and i+1<len(b) and b[i+1]==0x6e: out.append(0x0a); i+=2; continue
        out.append(c); i+=1
    return bytes(out)
def split_cells(line):        # game splits at ',' outside quotes
    cells=[]; cur=bytearray(); q=False; i=0
    while i<len(line):
        c=line[i]
        if c==0x22: q=not q
        if c==0x2c and not q: cells.append(bytes(cur)); cur=bytearray()
        else: cur.append(c)
        i+=1
    cells.append(bytes(cur)); return cells
def main(D,SJ,TJ,alias=0x60):
    recs={r['id']:r for r in json.load(open(SJ,encoding='utf-8'))}
    ex=os.path.join(os.path.dirname(os.path.abspath(SJ)),'strings_extra.json')
    if os.path.exists(ex): recs.update({r['id']:r for r in json.load(open(ex,encoding='utf-8'))})
    tr=json.load(open(TJ,encoding='utf-8')); n=bad=nq=0; cache={}
    for rid,en in tr.items():
        r=recs.get(rid)
        if not r or not en or not r['file'].endswith('.csv'): continue
        p=os.path.join(D,r['file'])
        if not os.path.exists(p): continue
        if p not in cache: cache[p]=open(p,'rb').read().split(b'\r\n')
        cells=split_cells(cache[p][r['line']]); got=unescape(cells[r['col']])
        want=en.replace(',',chr(alias)).encode('cp932').replace(b'\\n',b'\n')
        n+=1; nq+=b'"' in want
        if got!=want: bad+=1; print('MISMATCH',rid,got[:80],want[:80])
    print('cells checked',n,'with quotes',nq,'mismatches',bad); return bad
if __name__=='__main__':
    a=sys.argv[1:]; sys.exit(1 if main(*a[:3]) else 0)
