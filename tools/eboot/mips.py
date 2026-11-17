"""Tiny two-pass MIPS32 (Allegrex subset) assembler for EBOOT patches. No relocations are produced:
use only PC-relative branches (b/bal/beq/bne...) and PC-relative data access (bal + constant offset)."""
import struct, re
R={n:i for i,n in enumerate('zero at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 s0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra'.split())}
def _r(x): return R[x.strip().lstrip('$')]
def _i(x,labels,pc=None):
    x=x.strip()
    m=re.fullmatch(r'%(hi|lo)\((\w+)\s*-\s*(\w+)\)',x)
    if m:
        v=(labels[m.group(2)]-labels[m.group(3)])&0xffffffff
        lo=v&0xffff
        if m.group(1)=='lo': return lo-0x10000 if lo&0x8000 else lo
        return ((v+0x8000)>>16)&0xffff
    m=re.fullmatch(r'(\w+)\s*-\s*(\w+)',x)
    if m and m.group(1) in labels: return labels[m.group(1)]-labels[m.group(2)]
    if x in labels: return labels[x]
    return int(x,0)
RT={'addu':0x21,'subu':0x23,'or':0x25,'and':0x24,'xor':0x26,'slt':0x2a,'sltu':0x2b}
IT={'addiu':9,'slti':10,'sltiu':11,'andi':12,'ori':13,'xori':14}
MEM={'lb':0x20,'lh':0x21,'lw':0x23,'lbu':0x24,'lhu':0x25,'sb':0x28,'sh':0x29,'sw':0x2b}
def enc(line,pc,labels):
    line=line.split('#')[0].strip()
    if not line: return None
    op,_,args=line.partition(' '); a=[x.strip() for x in args.split(',')] if args.strip() else []
    def br(o,rs,rt,tgt):
        off=(_i(tgt,labels)-(pc+4))
        assert off%4==0 and -0x20000<=off<0x20000, (line,hex(off))
        return (o<<26)|(rs<<21)|(rt<<16)|((off>>2)&0xffff)
    if op=='nop': return 0
    if op=='move': return (_r(a[1])<<21)|(_r(a[0])<<11)|0x21
    if op in RT: return (_r(a[1])<<21)|(_r(a[2])<<16)|(_r(a[0])<<11)|RT[op]
    if op in ('sll','srl','sra'): return (_r(a[1])<<16)|(_r(a[0])<<11)|((_i(a[2],labels)&31)<<6)|{'sll':0,'srl':2,'sra':3}[op]
    if op in ('sllv','srlv'): return (_r(a[2])<<21)|(_r(a[1])<<16)|(_r(a[0])<<11)|{'sllv':4,'srlv':6}[op]
    if op=='jr': return (_r(a[0])<<21)|8
    if op in ('mult','multu','div','divu'):
        rs,rt=(a[1],a[2]) if len(a)==3 else (a[0],a[1])
        return (_r(rs)<<21)|(_r(rt)<<16)|{'mult':0x18,'multu':0x19,'div':0x1a,'divu':0x1b}[op]
    if op in ('mflo','mfhi'): return (_r(a[0])<<11)|{'mflo':0x12,'mfhi':0x10}[op]
    if op in IT: return (IT[op]<<26)|(_r(a[1])<<21)|(_r(a[0])<<16)|(_i(a[2],labels)&0xffff)
    if op=='li':
        v=_i(a[1],labels); assert -0x8000<=v<0x8000; return (9<<26)|(_r(a[0])<<16)|(v&0xffff)
    if op=='lui': return (15<<26)|(_r(a[0])<<16)|(_i(a[1],labels)&0xffff)
    if op in MEM:
        m=re.fullmatch(r'(.*)\((\$?\w+)\)',a[1]); off=_i(m.group(1) or '0',labels)
        assert -0x8000<=off<0x8000,(line,off)
        return (MEM[op]<<26)|(_r(m.group(2))<<21)|(_r(a[0])<<16)|(off&0xffff)
    if op=='b': return br(4,0,0,a[0])
    if op=='bal': return (1<<26)|(0x11<<16)|((((_i(a[0],labels)-(pc+4))>>2))&0xffff)
    if op=='beq': return br(4,_r(a[0]),_r(a[1]),a[2])
    if op=='bne': return br(5,_r(a[0]),_r(a[1]),a[2])
    if op=='beqz': return br(4,_r(a[0]),0,a[1])
    if op=='bnez': return br(5,_r(a[0]),0,a[1])
    if op=='jal':   # absolute; ONLY for patching an existing relocated jal word (R_MIPS_26 stays valid)
        return (3<<26)|((_i(a[0],labels)>>2)&0x3ffffff)
    if op=='.word': return _i(a[0],labels)&0xffffffff
    raise ValueError(line)
def assemble(src,org,ext_labels=None):
    """src: text with 'label:' lines. Returns (bytes, labels)."""
    lines=[l for l in src.split('\n')]
    labels=dict(ext_labels or {}); pc=org; items=[]
    for l in lines:
        s=l.split('#')[0].strip()
        if not s: continue
        while ':' in s and re.match(r'^\w+:',s):
            nm,s=s.split(':',1); labels[nm.strip()]=pc; s=s.strip()
        if not s: continue
        if s.startswith('.bytes '):
            bb=bytes(int(x,0) for x in s[7:].split(',')); items.append((pc,bb)); pc+=len(bb); continue
        items.append((pc,s)); pc+=4
    out=bytearray()
    for p,s in items:
        if isinstance(s,bytes): out+=s; continue
        out+=struct.pack('<I',enc(s,p,labels))
    return bytes(out),labels
