#!/usr/bin/env python3
"""Find EBOOT strings that the game uses as LOOKUP KEYS into data and must stay Japanese.
The CSV loader looks sections up by the 'CsvCategory,<name>' line and columns by the field-name row
(both are never translated in the CSVs). If the EBOOT copy of such a name is translated, the lookup fails:
empty HOW TO topic lists (tips_data.csv categories), aptitude-test scoring columns / hometown categories
(charamake_data.csv '79\u9023\u90a6'...), the mission loader's generator/locate column names (\u8868\u793a\u540d, \u642d\u4e57\u8005, \u521d\u671f\u914d\u7f6e ...),
and (v0.4 #19) the first-sortie PROLOGUE crawl: data/menu/mission/event/event.csv lives in gundam.dat only
(~/w/gdall, NOT ~/w/fs), so v0.4's scan missed its columns \u30b9\u30af\u30ed\u30fc\u30eb\u65b9\u5411/<JP>/\u30c6\u30ad\u30b9\u30c81/\u30c6\u30ad\u30b9\u30c82 and the
direction values \u4e0a/\u4e0b/\u5de6 (loader 0x9CE10..0x9D1DC: column index lookup 0x478EC fails -> cell getters 0x48160/0x481E8 read
from a bad column; speed 0x1C(s1) -> crawl length 0x2C = speed*10 = 0/garbage and the text copies 0x2A619C get no text =
starfield with no text that never ends).
usage: find_eboot_keys.py [--write PATH | --append PATH] [--suspects TSV]
  --write   regenerate the whole keep list (rules 1+2)       --append  add only ids not yet in PATH (keeps others' lines)
  --suspects TSV  general report: every EBOOT string the build translates (EBOOT_en.BIN.report.json items) whose
            ORIGINAL JP is an exact token anywhere in the FINAL game data (staged translated files ~/w/stage_<ver>/any
            over the originals in ~/w/fs + ~/w/gdall): CSV category/header/value cells, and NUL/control-delimited
            cp932 strings in FES/ARK/GMO/other binaries and file paths. 'value'/'bin' hits need review (often display
            text shared with data that is simply still Japanese there).
Rules for the keep list: (1) every extracted EBOOT id (work/tl/eboot_strings.json) whose original string equals a
CsvCategory name or a field-name cell of any original CSV (fs + gundam.dat), minus DISPLAY; (2) whole key tables BLOCKS."""
import json,os,re,sys,glob
GAS_TL=os.path.expanduser(os.environ.get('GAS_TL',os.path.join(os.path.dirname(os.path.abspath(__file__)),*(['..']*2))))
T=GAS_TL; W=os.path.expanduser('~/w')
DATA=[W+'/fs',W+'/gdall']          # fileset.dat + gundam.dat decoded originals
DISPLAY={'eb:397a1c'}          # \u4e3b\u5175\u88c5 in the Controls menu label list (display)
BLOCKS=[(0x392e88,0x393040,'generator/locate CSV field names (mission loader)'),
        (0x39603c,0x3960f8,'charamake_data.csv category + aptitude column names'),
        (0x397e58,0x397eb8,'tips_data.csv (HOW TO) category names'),
        (0x38a5d0,0x38a6a0,'event.csv (prologue/epilogue crawl) columns + scroll direction values (loader 0x9CE10)')]
SKIPEXT=('.gim','.at3','.vad','.png','.fnt','.pbd','.phd','.complete')
def csv_cells(b):
    """yield (kind, cell) for a CSV byte blob; kind = category|field|value. Quote-aware split."""
    hdr=False
    for l in re.split(rb'\r?\n',b):
        if not l or l.startswith(b'//') or l.startswith(b'#'): continue
        cells=[]; cur=bytearray(); q=False; i=0
        while i<len(l):
            c=l[i]
            if c==0x22: q=not q
            elif c==0x2c and not q: cells.append(bytes(cur)); cur=bytearray()
            else:
                cur.append(c)
                if c>=0x81 and (c<=0x9f or c>=0xe0) and i+1<len(l): i+=1; cur.append(l[i])
            i+=1
        cells.append(bytes(cur))
        if cells[0]==b'CsvCategory' and len(cells)>1: yield 'category',cells[1]; hdr=True; continue
        k='field' if hdr else 'value'; hdr=False
        for x in cells:
            if x: yield k,x
TOK=re.compile(rb'(?:[\x81-\x9f\xe0-\xfc][\x40-\x7e\x80-\xfc]|[\x20-\x7e])+')
def bin_tokens(b):
    for m in TOK.finditer(b):
        s=m.group()
        if any(c>=0x81 for c in s): yield s
def orig_keys():
    keys={}
    for D in DATA:
        for p in glob.glob(D+'/**/*.csv',recursive=True):
            rel=os.path.relpath(p,D)
            for k,x in csv_cells(open(p,'rb').read()):
                if k!='value': keys.setdefault(x,set()).add('%s (%s)'%(rel,k))
    return keys
def final_files(stage):
    files={}
    for D in DATA:
        for p in glob.glob(D+'/**/*',recursive=True):
            if os.path.isfile(p): files.setdefault(os.path.relpath(p,D),p)
    if stage and os.path.isdir(stage):
        for p in glob.glob(stage+'/**/*',recursive=True):
            if os.path.isfile(p): files[os.path.relpath(p,stage)]=p
    return files
def suspects(path,stage):
    rep=json.load(open(f'{T}/work/eboot/EBOOT_en.BIN.report.json'))
    o=open(f'{T}/orig/EBOOT_dec.BIN','rb').read()
    ch={}
    for it in rep['items']:
        if it.get('how') in ('inplace','relocated'):
            a=it['va']; off=a+0xa0; s=o[off:o.index(b'\0',off)]
            if any(c>=0x81 for c in s): ch.setdefault(s,[]).append(it['id'])
    hits={}
    def add(s,where):
        if s in ch: hits.setdefault(s,set()).add(where)
    for rel,p in final_files(stage).items():
        add(rel.encode('cp932','replace'),'path:'+rel)
        for part in rel.replace('\\','/').split('/'): add(part.encode('cp932','replace'),'path:'+rel)
        if rel.lower().endswith(SKIPEXT): continue
        b=open(p,'rb').read()
        if rel.lower().endswith('.csv'):
            for k,x in csv_cells(b): add(x,'%s:%s'%(k,rel))
        else:
            for x in bin_tokens(b):
                if len(x)>=4: add(x,'bin:'+rel)   # single SJIS chars in binaries = byte noise
    rows=[]
    for s,w in hits.items():
        kinds=sorted({x.split(':')[0] for x in w})
        pri=0 if ('category' in kinds or 'field' in kinds) else 1 if 'path' in kinds else 2 if 'value' in kinds else 3
        ws=sorted(w)
        for i in ch[s]: rows.append((pri,i,s.decode('cp932','replace'),','.join(kinds),len(ws),'; '.join(ws[:4])))
    rows.sort()
    with open(path,'w',encoding='utf-8') as f:
        f.write('# priority(0=category/field 1=path 2=csv value 3=binary token)\teb id\toriginal jp\tkinds\tn files\twhere (first 4)\n')
        for r in rows: f.write('\t'.join(map(str,r))+'\n')
    print('suspects:',len(rows),'ids ->',path,'| by priority',{p:sum(1 for r in rows if r[0]==p) for p in range(4)})
def main():
    o=open(f'{T}/orig/EBOOT_dec.BIN','rb').read()
    tr=[e['id'] for e in json.load(open(f'{T}/work/tl/eboot_strings.json',encoding='utf-8'))]
    keys=orig_keys(); out={}
    for k in tr:
        if not k.startswith('eb:'): continue
        a=int(k[3:],16); off=a+0xa0; s=o[off:o.index(b'\0',off)]
        blk=[b for b in BLOCKS if b[0]<=a<b[1]]
        if blk: out[k]=(s,blk[0][2])
        elif s in keys and k not in DISPLAY and any(ch>=0x80 for ch in s):
            fl=sorted(keys[s]); out[k]=(s,'%s%s'%(fl[0],' +%d'%(len(fl)-1) if len(fl)>1 else ''))
    hdr='# eb id\tjp\treason (EBOOT strings used as CSV lookup keys: never translate; generated by tools/text/find_eboot_keys.py)'
    lines=[hdr]+['%s\t%s\t%s'%(k,out[k][0].decode('cp932'),out[k][1]) for k in sorted(out)]
    if '--write' in sys.argv: open(sys.argv[sys.argv.index('--write')+1],'w',encoding='utf-8').write('\n'.join(lines)+'\n')
    if '--append' in sys.argv:
        p=sys.argv[sys.argv.index('--append')+1]
        have={l.split('\t')[0] for l in open(p,encoding='utf-8') if l.strip() and not l.startswith('#')}
        new=[l for l in lines[1:] if l.split('\t')[0] not in have]
        txt=open(p,encoding='utf-8').read()
        with open(p,'a',encoding='utf-8') as f:
            if txt and not txt.endswith('\n'): f.write('\n')
            for l in new: f.write(l+'\n')
        print('appended',len(new),'ids to',p); [print(' ',l) for l in new]
    if '--suspects' in sys.argv:
        st=sorted(glob.glob(W+'/stage_v*/any'))
        suspects(sys.argv[sys.argv.index('--suspects')+1], st[-1] if st else None)
    if not any(a in sys.argv for a in ('--write','--append','--suspects')): print('\n'.join(lines))
    print(len(out),'ids')
if __name__=='__main__': main()
