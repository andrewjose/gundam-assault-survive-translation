import sys,json,hashlib,struct,collections;sys.path.insert(0,'.')
import rai
from pidx import Pidx
fs=open('b_fileset.dat','rb').read()
E=json.load(open('fs_entries.json'))
p=Pidx('b_gundam.idx'); md5=open('b_gundam.md5','rb').read()
# md5 order: assume node-walk order of files
files=list(p.walk())
byname={nm.lstrip('/'):(k,n) for k,(i,nm,n) in enumerate(files)}
bad=0;sz=0;both=0;match=0;uniq=set();diffcopies=0
seen={}
for s,nm,do,us,cs,mag in E:
    out=rai.decode(fs[s+do:s+do+cs])
    out=out[0] if isinstance(out,tuple) else out
    if len(out)!=us: bad+=1
    h=hashlib.md5(out).digest()
    if nm in seen and seen[nm]!=h: diffcopies+=1
    seen[nm]=h
    if nm in byname:
        both+=1;k,n=byname[nm]
        if md5[16*k:16*k+16]==h: match+=1
print('entries',len(E),'bad',bad,'unique names',len(seen),'dup copies differing',diffcopies,'in idx',both,'md5 match',match)
