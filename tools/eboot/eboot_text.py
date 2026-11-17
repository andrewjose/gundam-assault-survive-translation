"""Insert translated EBOOT strings, relocating the ones that don't fit their slot.
usage: eboot_text.py IN_EBOOT OUT_EBOOT translations.json [--inv eboot_strings.json] [--log out.json] [--no-segment]
translations.json: {"eb:3963fc": "Pilot", ...}  (ids from eboot_strings.json; text is cp932-encodable; '\n' allowed)

Method (all steps assert the original bytes/values):
 1. In place if len(en)+1 <= slot_bytes and the string has no inner (suffix) refs: write en + NUL, zero the rest of the slot.
 2. Otherwise relocate: allocate (a) in slots freed by strings already relocated in this run (only 'ref' strings with no
    inner refs and whose every reference was rewritten), within the 64 KB hi16 window when a code ref's lui is shared, or
    (b) in a NEW PT_LOAD segment appended to the ELF (vaddr = 0x16C2000, after .bss; program header table moved to EOF,
    e_phoff/e_phnum updated). References are rewritten in place:
      R_MIPS_32 word: stored = new_va - segbase[addrbase]   (relocation entries themselves are unchanged)
      HI16/LO16 pair: lui imm and addiu/lw lo rewritten (only when the lui feeds no other target)
 3. Verification: refs() of the output resolve each rewritten reference to the new text.
Strings of kind 'array'/'record'/'orphan' have no pointer to rewrite: they are in-place only (fixed-size fields)."""
import os,sys,json,struct,argparse,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from eb import *
GAS_TL=os.path.expanduser(os.environ.get('GAS_TL',os.path.join(os.path.dirname(os.path.abspath(__file__)),*(['..']*2))))
NEWSEG_VA=0x16c2000
def enc(s): return s.encode('cp932')
def run(d,inv,tl,use_segment=True):
    d0=bytes(d); d=bytearray(d); log=[]; byid={x['id']:x for x in inv}
    F=refs(d)
    # lui (HI16 word) -> set of targets fed (for sharing checks)
    hiuse=collections.defaultdict(set)
    for f in F:
        if f['kind']=='lo16': hiuse[f['hi_where']].add(f['target'])
    free=[]          # (va, size) freed slots in seg0/seg1
    seg=bytearray()  # appended segment payload
    def write_at(va,b,slot):
        o=v2o(va); assert len(b)+1<=slot; d[o:o+slot]=b+bytes(slot-len(b))
    placed={}        # english bytes -> [va] (identical texts share one copy)
    def alloc(n,window=None,b=None):
        for va in placed.get(b,[]):
            if window is None or window(va): return va
        if window is None and use_segment:      # pointer-only refs: use the new segment, keep freed slots for shared-lui strings
            va=NEWSEG_VA+len(seg); seg.extend(bytes(n)); return va
        for i,(va,sz) in enumerate(free):
            if sz>=n and (window is None or window(va)):
                free[i]=(va+n,sz-n); return va
        return None
    order=sorted(tl.items(), key=lambda kv: -len(enc(kv[1])))
    pending=[]
    for sid,en in order:
        x=byid[sid]; b=enc(en)
        if len(b)+1<=x['slot_bytes'] and not x['inner_refs']:
            o=x['file_off']; assert bytes(d[o:o+x['len']])==enc(x['jp']),sid
            write_at(x['va'],b,x['slot_bytes']); log.append(dict(id=sid,how='inplace',va=x['va'])); continue
        if x['kind']!='ref' or not x['refs']:
            why=('fixed-size field (kind %s, no pointer): max %d bytes'%(x['kind'],x['slot_bytes']-1)) if len(b)+1>x['slot_bytes'] else \
                ('other code points into the middle of this %s string (suffix-merged) and it has no pointer of its own'%x['kind'])
            log.append(dict(id=sid,how='FAIL',why=why)); continue
        pending.append((sid,x,b))
    def _shared(x): return any(r['kind']=='lo16' and len(hiuse[r['hi_where']]-{x['va']})>0 for r in x['refs'])
    pending.sort(key=lambda t: _shared(t[1]))          # shared-lui strings last: they can only use slots freed nearby
    for sid,x,b in pending:
        shared=[r for r in x['refs'] if r['kind']=='lo16' and len(hiuse[r['hi_where']]-{x['va']})>0]
        n=(len(b)+1+3)&~3
        if shared:
            his=[ (u32(d,r['hi_where'])&0xffff, 0x39d940 if r['addrbase'] else 0) for r in shared]
            def win(va,his=his): return all((((va-base)+0x8000)>>16)&0xffff==h for h,base in his)
            nva=alloc(n,win,b)
            if nva is None: log.append(dict(id=sid,how='FAIL',why='lui shared with other targets and no free slot in its 64KB window')); continue
        else:
            nva=alloc(n,None,b)
            if nva is None: log.append(dict(id=sid,how='FAIL',why='no space')); continue
        if nva in placed.get(b,[]): pass
        elif nva>=NEWSEG_VA: seg[nva-NEWSEG_VA:nva-NEWSEG_VA+len(b)]=b
        else: o=v2o(nva); assert not any(d[o:o+n]); d[o:o+len(b)]=b
        placed.setdefault(b,[]).append(nva) if nva not in placed.get(b,[]) else None
        for r in x['refs']:
            base=0x39d940 if r['addrbase'] else 0; wo=r['word_off']
            if r['kind']=='w32':
                old=struct.unpack_from('<I',d0,wo)[0]; assert old+base==x['va'],(sid,hex(old))
                struct.pack_into('<I',d,wo,(nva-base)&0xffffffff)
            else:
                ho=v2o(r['hi_where']); hw=struct.unpack_from('<I',d0,ho)[0]; lw=struct.unpack_from('<I',d0,wo)[0]
                lo=lw&0xffff; lo=lo-0x10000 if lo&0x8000 else lo
                assert ((((hw&0xffff)<<16)+lo+base)&0xffffffff)==x['va'],sid
                t=(nva-base)&0xffffffff
                struct.pack_into('<I',d,ho,(hw&0xffff0000)|(((t+0x8000)>>16)&0xffff))
                struct.pack_into('<I',d,wo,(lw&0xffff0000)|(t&0xffff))
        # old slot becomes free (only if no inner refs pointing into it)
        if not x['inner_refs']:
            o=x['file_off']; d[o:o+x['slot_bytes']]=bytes(x['slot_bytes']); free.append((x['va'],x['slot_bytes']))
        log.append(dict(id=sid,how='relocated',va=x['va'],new_va=nva,refs=len(x['refs'])))
    if seg: d=add_segment(d,bytes(seg))
    return d,log
def add_segment(d,payload):
    """Append payload as a new PT_LOAD (R) at NEWSEG_VA; move the program header table to EOF."""
    ph=phdrs(d); n=len(ph)
    off=(len(d)+0x3f)&~0x3f
    out=bytearray(d)+bytes(off-len(d))+payload
    # new PT_LOAD: type, offset, vaddr, paddr, filesz, memsz, flags(R=4), align
    newph=(1,off,NEWSEG_VA,0,len(payload),len(payload),4,0x40)   # p_paddr 0 like seg1 (seg0 paddr = module-info offset)
    # keep PT_LOADs first (loader assumes segment index == addrbase index for 0 and 1)
    allph=ph[:2]+[newph]+ph[2:]
    phoff=(len(out)+0xf)&~0xf; out+=bytes(phoff-len(out))
    for p in allph: out+=struct.pack('<8I',*p)
    struct.pack_into('<I',out,0x1c,phoff); struct.pack_into('<H',out,0x2c,len(allph))
    return out
def verify(d,log,tl,inv):
    byid={x['id']:x for x in inv}; F=refs(d); bad=0
    tgt=collections.defaultdict(list)
    for f in F: tgt[f['where']].append(f)
    def readva(va):
        if va>=NEWSEG_VA:
            ph=[p for p in phdrs(d) if p[0]==1 and p[2]==NEWSEG_VA][0]; o=ph[1]+va-NEWSEG_VA
        else: o=v2o(va)
        return bytes(d[o:d.index(b'\0',o)])
    for L in log:
        if L['how']=='relocated':
            x=byid[L['id']]
            for r in x['refs']:
                f=[f for f in tgt[r['where']]]; assert f, L
                if f[0]['target']!=L['new_va'] or readva(f[0]['target'])!=enc(tl[L['id']]):
                    bad+=1; print('BAD reloc',L['id'],hex(f[0]['target']),hex(L['new_va']),readva(f[0]['target'])[:30])
        elif L['how']=='inplace':
            if readva(L['va'])!=enc(tl[L['id']]): bad+=1; print('BAD inplace',L['id'],readva(L['va'])[:30])
    return bad
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('dst'); ap.add_argument('tl')
    ap.add_argument('--inv',default=os.path.join(GAS_TL,'work/tl/eboot_strings.json'))
    ap.add_argument('--log'); ap.add_argument('--no-segment',action='store_true')
    a=ap.parse_args()
    d=load(a.src); inv=json.load(open(a.inv)); tl=json.load(open(a.tl))
    out,log=run(d,inv,tl,not a.no_segment)
    bad=verify(out,log,tl,inv)
    c=collections.Counter(L['how'] for L in log)
    print(dict(c),'verify_bad',bad,'size',len(d),'->',len(out))
    assert bad==0
    open(a.dst,'wb').write(out)
    if a.log: json.dump(log,open(a.log,'w'),indent=0,ensure_ascii=False)
