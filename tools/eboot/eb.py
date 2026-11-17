"""Common helpers for the GAS decrypted EBOOT (relocatable PRX, e_type 0xFFA0, base VA 0).
Segment 0 (.text..rodata.0012): file = VA + 0xA0.  Segment 1 (.data, .data.0001): file = VA + 0xC0."""
import struct, os, capstone
GAS_TL=os.path.expanduser(os.environ.get('GAS_TL',os.path.join(os.path.dirname(os.path.abspath(__file__)),*(['..']*2))))
HERE=os.path.dirname(os.path.abspath(__file__))
ORIG=os.path.join(GAS_TL,'orig/EBOOT_dec.BIN')
ORIG_SHA1='9a3421424c3b020b2284ffd22a165a30dd066417'
SEG=[(0x0,0x39d930,0xa0),(0x39d940,0x39d940+0x21d48,0x39da00)]  # (va_lo, va_hi(file part), file_off)
def load(p=None):
    p=p or os.path.expanduser('~/w/b_EBOOT_dec.BIN')
    return bytearray(open(p,'rb').read())
def v2o(va):
    for lo,hi,fo in SEG:
        if lo<=va<hi: return va-lo+fo
    raise ValueError(hex(va))
def o2v(off):
    for lo,hi,fo in SEG:
        if fo<=off<fo+(hi-lo): return off-fo+lo
    raise ValueError(hex(off))
def sections(d):
    shoff,=struct.unpack_from('<I',d,0x20); n,=struct.unpack_from('<H',d,0x30); si,=struct.unpack_from('<H',d,0x32)
    sh=[struct.unpack_from('<10I',d,shoff+40*i) for i in range(n)]; st=sh[si][4]
    out=[]
    for s in sh:
        nm=bytes(d[st+s[0]:d.index(b'\0',st+s[0])]).decode()
        out.append(dict(name=nm,type=s[1],addr=s[3],off=s[4],size=s[5],info=s[7]))
    return out
def phdrs(d):
    phoff,=struct.unpack_from('<I',d,0x1c); pn,=struct.unpack_from('<H',d,0x2c)
    return [struct.unpack_from('<8I',d,phoff+32*i) for i in range(pn)]
def relocs(d):
    """yield dict(entry_off, r_offset, type, ofsbase, addrbase, target_va) for every PSP REL entry.
    target_va = VA of the patched word (segment[ofsbase].vaddr + r_offset)."""
    ph=phdrs(d); segv=[p[2] for p in ph if p[0]==1]
    for s in sections(d):
        if s['type']!=0x700000a0: continue
        for k in range(s['size']//8):
            eo=s['off']+8*k; ro,ri=struct.unpack_from('<II',d,eo)
            t=ri&0xff; ob=(ri>>8)&0xff; ab=(ri>>16)&0xff
            yield dict(sec=s['name'],entry_off=eo,r_offset=ro,type=t,ofsbase=ob,addrbase=ab,where=segv[ob]+ro)
_md=None
def md():
    global _md
    if _md is None:
        _md=capstone.Cs(capstone.CS_ARCH_MIPS,capstone.CS_MODE_MIPS32+capstone.CS_MODE_LITTLE_ENDIAN)
    return _md
def dis(d,va,n=40):
    out=[]; o=v2o(va)
    for k in range(n):
        w=d[o+4*k:o+4*k+4]
        ins=list(md().disasm(bytes(w),va+4*k))
        out.append('%08x: %s %s'%(va+4*k,ins[0].mnemonic,ins[0].op_str) if ins else '%08x: .word 0x%08x'%(va+4*k,struct.unpack('<I',w)[0]))
    return '\n'.join(out)
def u32(d,va): return struct.unpack_from('<I',d,v2o(va))[0]
def cstr(d,va):
    o=v2o(va); e=d.index(b'\0',o); return bytes(d[o:e])
SEG_BASE=[0x0,0x39d940]
def refs(d):
    """List of references with resolved target VA:
    kind 'w32' (data word; stored value relative to segment[addrbase]) or 'lo16' (code; paired with
    preceding HI16 in relocation order). Each: dict(kind, where(VA of word), target, entry_off, hi_where)."""
    out=[]; hi=None
    for r in relocs(d):
        w=struct.unpack_from('<I',d,v2o(r['where']))[0] if r['type'] in (2,5,6) else None
        base=SEG_BASE[r['addrbase']]
        if r['type']==2:
            out.append(dict(kind='w32',where=r['where'],target=w+base,stored=w,base=base,entry_off=r['entry_off'],sec=r['sec']))
        elif r['type']==5:
            hi=(r,w)
        elif r['type']==6 and hi:
            hr,hw=hi; lo=w&0xffff; lo=lo-0x10000 if lo&0x8000 else lo
            t=((hw&0xffff)<<16)+lo+base
            out.append(dict(kind='lo16',where=r['where'],hi_where=hr['where'],target=t&0xffffffff,base=base,entry_off=r['entry_off'],hi_entry_off=hr['entry_off'],sec=r['sec']))
    return out
