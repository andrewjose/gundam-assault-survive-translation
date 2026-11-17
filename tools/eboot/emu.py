"""Unicorn harness for the GAS EBOOT text routines (load at base 0, relocations applied for seg1).
Runs measure 0x925c8 and draw 0x90fe0 on test strings; glyph draws (0x8ff80) are recorded, GU calls stubbed.
usage: emu.py EBOOT [--orig]"""
import os,sys,struct
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from eb import *
from unicorn import *
from unicorn.mips_const import *
STUB_RET0={0x28f4bc,0x28f514,0x27d6dc}
class Emu:
    def __init__(s,path):
        d=load(path); s.d=d
        img=bytearray(0x1800000)
        img[0:0x39d930]=d[0xa0:0xa0+0x39d930]
        img[0x39d940:0x39d940+0x21d48]=d[0x39da00:0x39da00+0x21d48]
        # relocations for addrbase 1 (stored relative to seg1)
        hi=None
        for r in relocs(d):
            if r['type']==2 and r['addrbase']==1:
                w=struct.unpack_from('<I',img,r['where'])[0]; struct.pack_into('<I',img,r['where'],(w+0x39d940)&0xffffffff)
            elif r['type']==5: hi=r
            elif r['type']==6 and r['addrbase']==1 and hi:
                hw=struct.unpack_from('<I',img,hi['where'])[0]; lw=struct.unpack_from('<I',img,r['where'])[0]
                lo=lw&0xffff; lo=lo-0x10000 if lo&0x8000 else lo
                t=(((hw&0xffff)<<16)+lo+0x39d940)&0xffffffff
                struct.pack_into('<I',img,hi['where'],(hw&0xffff0000)|(((t+0x8000)>>16)&0xffff))
                struct.pack_into('<I',img,r['where'],(lw&0xffff0000)|(t&0xffff))
        u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32+UC_MODE_LITTLE_ENDIAN); s.u=u
        u.mem_map(0,0x1800000); u.mem_write(0,bytes(img))
        u.mem_map(0x1f000000,0x100000)   # stack/scratch
        s.draws=[]
        u.hook_add(UC_HOOK_CODE,s._hook)
        s.END=0x1f0fff00
    def _ret(s,v=0):
        s.u.reg_write(UC_MIPS_REG_V0,v); s.u.reg_write(UC_MIPS_REG_PC,s.u.reg_read(UC_MIPS_REG_RA))
    def _cstr(s,a):
        b=b''
        while True:
            c=s.u.mem_read(a+len(b),1)
            if c==b'\0': return b
            b+=bytes(c)
    def _hook(s,u,addr,size,ud):
        if addr==0x8ff80:
            a2=u.reg_read(UC_MIPS_REG_A2); m=u.mem_read(a2,16)
            idx=struct.unpack_from('<i',m,0)[0]; x,y,w=struct.unpack_from('<hhh',m,4)
            s.draws.append((idx,x,w)); s._ret()
        elif addr in STUB_RET0: s._ret(0)
        elif addr==0x2a601c:   # strchr
            a0=u.reg_read(UC_MIPS_REG_A0); ch=u.reg_read(UC_MIPS_REG_A1)&0xff; k=0
            while True:
                c=u.mem_read(a0+k,1)[0]
                if c==ch: s._ret(a0+k); return
                if c==0: s._ret(0); return
                k+=1
        elif addr==0x2a5c8c:   # sscanf "%02X%02X%02X" -> 3 ints
            a0=u.reg_read(UC_MIPS_REG_A0); txt=s._cstr(a0)[:6]
            try: vals=[int(txt[i:i+2],16) for i in (0,2,4)]
            except Exception: vals=[0,0,0]
            ptrs=[u.reg_read(UC_MIPS_REG_A2),u.reg_read(UC_MIPS_REG_A3),u.reg_read(UC_MIPS_REG_T0)]
            for p,v in zip(ptrs,vals): u.mem_write(p,struct.pack('<i',v))
            s._ret(3)
    def call(s,fn,args,stack=()):
        u=s.u; sp=0x1f0f0000
        for i,v in enumerate(stack): u.mem_write(sp+0x60+4*i if False else sp+4*i,struct.pack('<i',v))
        regs=[UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3,UC_MIPS_REG_T0,UC_MIPS_REG_T1,UC_MIPS_REG_T2,UC_MIPS_REG_T3]
        for r,v in zip(regs,args): u.reg_write(r,v&0xffffffff)
        u.reg_write(UC_MIPS_REG_SP,sp); u.reg_write(UC_MIPS_REG_RA,s.END)
        u.emu_start(fn,s.END,count=2000000)
        v=u.reg_read(UC_MIPS_REG_V0); return v-(1<<32) if v&0x80000000 else v
    def put(s,addr,b): s.u.mem_write(addr,b+b'\0')
STR=0x1f080000; CTX=0x1f081000
def measure(e,b,size=14,font=0):
    e.put(STR,b); return e.call(0x925c8,[CTX,STR,size,font,0])
def draw(e,b,x=100,size=14,font=0,align=2):
    e.put(STR,b); e.u.mem_write(CTX,bytes(0x40)); e.draws=[]
    # stack args seen by 0x90fe0 at 0x60.. of its frame == caller sp+0x0..: font, align, linesp, maxch, s4, maxw
    e.call(0x90fe0,[CTX,STR,x,50,0,size,size,0xffffffff],stack=[font,align,16,-1,0,-1])
    return e.draws
if __name__=='__main__':
    e=Emu(sys.argv[1] if len(sys.argv)>1 else None)
    tests=[b'Memory remove: Gundam Mk-II, 100%`ready.', '\uff21\uff22\uff23\uff11\uff12\uff13\uff58\uff59\uff5a\uff0c\uff0e'.encode('cp932'), 'Amuro \uff32\uff21\uff39 79 \u6a5f\u4f53'.encode('cp932'),
           b'{C=FF0000}Red{CE} text', b'fly, try. ivy']
    for t in tests:
        w=measure(e,t); dr=draw(e,t)
        print(t.decode('cp932'),'| measure',w,'| draws',[(i,x) for i,x,_ in dr][:12])
