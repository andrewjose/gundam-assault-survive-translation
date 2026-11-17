"""v0.6.1 #6: emulate the two full-width digit builders and print what they produce.
  0x1FF5B4 int -> full-width decimal (message expander %NN, e.g. 'durability at %08%'); table eb:393484
  0x1C1BF8 squad name sprintf("%s%s%s", eb:3919b0, 2 table digits, eb:3919a8); table eb:391990
libc calls are done in Python (sprintf %d/%s, strlen, strncat, strcpy, memset); the table indexing is the game's code.
usage: numfmt_check.py EBOOT [EBOOT ...]   (exit 1 if a number does not round-trip)"""
import sys,os,struct
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from emu import Emu
from eb import phdrs
from unicorn.mips_const import *
R=lambda u,r:u.reg_read(r)
def cstr(u,a):
    b=b''
    while True:
        c=bytes(u.mem_read(a+len(b),1))
        if c==b'\0': return b
        b+=c
def sprintf(u):
    a0,a1=R(u,UC_MIPS_REG_A0),R(u,UC_MIPS_REG_A1); fmt=cstr(u,a1)
    args=[R(u,x) for x in (UC_MIPS_REG_A2,UC_MIPS_REG_A3,UC_MIPS_REG_T0,UC_MIPS_REG_T1)]; out=b''; i=0; k=0
    while i<len(fmt):
        if fmt[i:i+2]==b'%d': v=args[k]; v=v-(1<<32) if v&0x80000000 else v; out+=str(v).encode(); k+=1; i+=2
        elif fmt[i:i+2]==b'%s': out+=cstr(u,args[k]); k+=1; i+=2
        else: out+=fmt[i:i+1]; i+=1
    u.mem_write(a0,out+b'\0'); return a0
def run(e,fn,args):
    u=e.u
    def libc(u,addr,size,ud):
        a0,a1,a2=R(u,UC_MIPS_REG_A0),R(u,UC_MIPS_REG_A1),R(u,UC_MIPS_REG_A2)
        if addr==0x2a5bfc: v=sprintf(u)
        elif addr==0x27d6dc: v=len(cstr(u,a0))
        elif addr==0x2a6224: s=cstr(u,a0); t=cstr(u,a1)[:a2]; u.mem_write(a0+len(s),t+b'\0'); v=a0
        elif addr==0x2a619c: u.mem_write(a0,cstr(u,a1)+b'\0'); v=a0
        elif addr==0x2a46e8: u.mem_write(a0,bytes([a1&0xff])*a2); v=a0
        else: return
        u.reg_write(UC_MIPS_REG_V0,v); u.reg_write(UC_MIPS_REG_PC,R(u,UC_MIPS_REG_RA))
    h=[u.hook_add(1<<2,libc,begin=a,end=a) for a in (0x2a5bfc,0x27d6dc,0x2a6224,0x2a619c,0x2a46e8)]
    buf=0x1f080000; u.mem_write(buf,b'\0'*64)
    regs=[UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2]
    for r,v in zip(regs,[buf if x=='BUF' else x for x in args]): u.reg_write(r,v&0xffffffff)
    u.reg_write(UC_MIPS_REG_SP,0x1f0f0000); u.reg_write(UC_MIPS_REG_RA,e.END)
    u.emu_start(fn,e.END,count=200000)
    for x in h: u.hook_del(x)
    return cstr(u,buf).decode('cp932','replace')
def main():
    bad=0
    for p in sys.argv[1:]:
        e=Emu(p); print('==',p)
        for ph in phdrs(e.d)[2:]:      # appended PT_LOAD (relocated strings) is not loaded by Emu
            if ph[0]==1 and ph[4]: e.u.mem_write(ph[2],bytes(e.d[ph[1]:ph[1]+ph[4]]))
        for v in (0,1,5,9,10,50,75,100,-1):
            s=run(e,0x1ff5b4,['BUF',v]); ok=s.translate({0xff10+i:0x30+i for i in range(10)})==str(v) or v<0
            bad+=not ok; print('  %%NN value %4d -> %-14r %s'%(v,s,'ok' if ok else 'BAD'))
        for n in (1,2,9,10,12):
            s=run(e,0x1c1bf8,[0,'BUF',n]); print('  squad %2d -> %r'%(n,s))
    sys.exit(1 if bad else 0)
if __name__=='__main__': main()
