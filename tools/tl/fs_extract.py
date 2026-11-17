"""Extract text-bearing files (.csv/.ark/.fes by default) from an Artdink fileset.dat (FSTS sets, RAIB/RAIC).
usage: python3 fs_extract.py fileset.dat outdir [ext,ext...]   (later copies of a name overwrite earlier ones)"""
import sys,os,struct
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import rai,fsparse
fs=open(sys.argv[1],'rb').read(); out=sys.argv[2]
exts=tuple((sys.argv[3] if len(sys.argv)>3 else '.csv,.ark,.fes').split(','))
n=0;bad=0
for s in fsparse.sets(fs):
    try: ents=fsparse.parse(fs,s)
    except Exception: continue
    for nm,do,us,cs in ents:
        if not nm.endswith(exts): continue
        blk=fs[s+do:s+do+cs]
        try:
            r=rai.decode(blk); r=r[0] if isinstance(r,tuple) else r
        except Exception: bad+=1; continue
        p=os.path.join(out,nm); os.makedirs(os.path.dirname(p),exist_ok=True)
        open(p,'wb').write(r); n+=1
print('written',n,'bad',bad)
