"""Emu check for record-table names (playtest v0.3 #17): read each mission/pilot name from the emulated image of the
built EBOOT (at its table VA), measure (0x925C8) and draw (0x90FE0) it with the patched engine, and compare with the
widest original Japanese name of the same table drawn by the original EBOOT.
usage: records_check.py BUILT_EBOOT [--tsv out.tsv]"""
import os,sys,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from eb import *
import emu
from strings_inv_extra import TABLES
def names(e,t):
    for i in range(t['count']):
        va=t['base']+i*t['stride']; b=bytes(e.u.mem_read(va,t['field'])).split(b'\0')[0]
        if b: yield i,va,b
def main():
    out=sys.argv[1]; tsv=sys.argv[sys.argv.index('--tsv')+1] if '--tsv' in sys.argv else None
    eo=emu.Emu(ORIG); en=emu.Emu(out); rows=[]; bad=0
    for t in TABLES:
        jpw={i:emu.measure(eo,b) for i,va,b in names(eo,t)}
        mx=max(jpw.values())
        for i,va,b in names(en,t):
            if any(c>=0x80 for c in b): bad+=1; print('JP left',hex(va),b.decode('cp932'))
            w=emu.measure(en,b); dr=emu.draw(en,b)
            if not dr: bad+=1; print('no glyphs drawn',hex(va),b)
            rows.append((t['name'],i,'eb:%06x'%va,w,jpw.get(i,0),mx,b.decode('cp932')))
        over=[r for r in rows if r[0]==t['name'] and r[3]>mx]
        print(t['name'],'names',sum(1 for r in rows if r[0]==t['name']),'widest JP px',mx,'EN wider than that:',len(over))
        for r in sorted(over,key=lambda r:-r[3]): print('   %s idx %d %dpx (own JP %d) %s'%(r[2],r[1],r[3],r[4],r[6]))
    if tsv:
        with open(tsv,'w',encoding='utf-8') as f:
            f.write('table\tindex\tid\ten_px\tjp_px\ttable_max_jp_px\ten\n')
            for r in rows: f.write('\t'.join(map(str,r))+'\n')
    print('problems',bad); return bad
if __name__=='__main__': sys.exit(1 if main() else 0)
