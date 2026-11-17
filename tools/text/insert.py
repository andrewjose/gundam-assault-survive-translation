"""Insert translations into decoded GAS files.
usage: insert.py <fs_dir> <strings.json> <translations.json> <out_dir> [--comma-alias 0x60]
translations.json: {record_id: english}. Writes only changed files to out_dir (same relative paths).
CSV: replaces the cell (commas in English are written as the alias byte; the EBOOT draws it as ',').
FES: English strings are appended to the end of the pool (original string left in place, like v1.1)
and every operand referencing the old pool offset is repointed (asserting it held the old offset).
Identical English strings in one file share one appended copy.
--quote-csv: CSV cells containing '"' are written quoted with '""' escapes. ONLY for files read by the unescaping
reader 0x48B34 (event.csv). Most CSVs (inst_mission, charamake...) are read raw: quoting them shows the quotes (v0.5 bug #2)."""
import os,sys,json,struct,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from csvparse import rebuild
import fes
QUOTE='--quote-csv' in sys.argv
def enc(s,alias=None,csv=False):
    if csv and alias is not None: s=s.replace(',',chr(alias))
    b=s.encode('cp932')
    if csv: assert b',' not in b and b'\r' not in b and b'\n' not in b.replace(b'\\n',b''), s
    assert b'\0' not in b
    if csv and QUOTE and b'"' in b:
        # game CSV cell unescape (0x48B34): a bare '"' toggles quote mode and is dropped; inside quotes '""' = literal '"'.
        # Quote the whole cell and double the quotes, like the original data (event.csv g0087: "...""\u30a8\u30a5\u30fc\u30b4""...").
        b=b'"'+b.replace(b'"',b'""')+b'"'
    return b
def main(FS,SJ,TJ,OUT,alias=None):
    recs={r['id']:r for r in json.load(open(SJ,encoding='utf-8'))}
    ex=os.path.join(os.path.dirname(os.path.abspath(SJ)),'strings_extra.json')   # records added after extraction
    if os.path.exists(ex): recs.update({r['id']:r for r in json.load(open(ex,encoding='utf-8'))})
    tr=json.load(open(TJ,encoding='utf-8'))
    byfile=collections.defaultdict(list)
    for rid,en in tr.items():
        if rid in recs and en: byfile[recs[rid]['file']].append((recs[rid],en))
    n=0
    for f,items in sorted(byfile.items()):
        d=open(os.path.join(FS,f),'rb').read()
        if f.endswith('.csv'):
            ed={}
            for r,en in items:
                lines=d.split(b'\r\n'); cell=lines[r['line']].split(b',')[r['col']]
                assert cell==r['jp'].encode('cp932'),(r['id'],cell)
                ed[(r['line'],r['col'])]=enc(en,alias,csv=True)
            nd=rebuild(d,ed)
        else:
            P=fes.pool_off(d); nd=bytearray(d); cache={}
            for r,en in items:
                s=r['off']; assert d[P+s:d.index(b'\0',P+s)]==r['jp'].encode('cp932'),r['id']
                b=enc(en)
                if b not in cache:
                    cache[b]=len(nd)-P; nd+=b+b'\0'
                no=cache[b]; assert no<0x10000,'pool overflow '+f
                for k in fes.refs(d,s):
                    assert struct.unpack_from('<H',nd,k)[0]==s; struct.pack_into('<H',nd,k,no)
            nd=bytes(nd)
        o=os.path.join(OUT,f); os.makedirs(os.path.dirname(o),exist_ok=True)
        tmp=o+'.part'; open(tmp,'wb').write(nd); os.replace(tmp,o); n+=1
    print('files written',n)
if __name__=='__main__':
    a=[x for x in sys.argv[1:] if x!='--quote-csv']; al=None
    if '--comma-alias' in a: i=a.index('--comma-alias'); al=int(a[i+1],0); del a[i:i+2]
    main(*a,alias=al)
