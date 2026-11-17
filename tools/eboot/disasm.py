"""Annotated full .text disassembly (relocation-resolved lui/addiu targets and string previews).
usage: disasm.py [EBOOT] > text.asm"""
import os,sys,struct
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from eb import *
d=load(sys.argv[1] if len(sys.argv)>1 else None); F=refs(d)
lo={f['where']:f['target'] for f in F if f['kind']=='lo16'}; hi={f['hi_where']:f['target'] for f in F if f['kind']=='lo16'}
m=md(); o=v2o(0x30); n=0x2ced5c//4; code=bytes(d[o:o+4*n]); w=sys.stdout.write
for k in range(n):
    a=0x30+4*k; ins=list(m.disasm(code[4*k:4*k+4],a))
    s='%s %s'%(ins[0].mnemonic,ins[0].op_str) if ins else '.word 0x%08x'%struct.unpack_from('<I',code,4*k)[0]
    ann=''
    if a in lo:
        ann=' ; ->%x'%lo[a]
        try:
            c=cstr(d,lo[a])
            if 2<len(c)<60 and all(0x20<=x<0x7f or x>=0x81 for x in c): ann+=' "%s"'%c.decode('cp932','replace')
        except Exception: pass
    if a in hi: ann+=' ; hi->%x'%hi[a]
    w('%08x: %s%s\n'%(a,s,ann))
