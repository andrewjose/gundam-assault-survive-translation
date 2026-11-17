#!/bin/bash
# Recreate the VM working copies (~/w) from F: after a session restart. Idempotent.
# usage: bash setup_vm.sh   (~2-3 min; run in 2 calls if the 178 s limit hits: it skips finished steps)
set -euo pipefail
T=${GAS_TL:-$(cd "$(dirname "$0")/.." && pwd)}; W=$HOME/w; mkdir -p $W/out
pip install --user -q pycdlib zstandard capstone py7zr Pillow 2>/dev/null || true
[ -f $W/base.iso ] || { cp $T/orig/GAS.iso $W/base.iso.part && mv $W/base.iso.part $W/base.iso; }
echo "7406e7f7b8ad4136583431bd94da759b  $W/base.iso" | md5sum -c -
cd $W
[ -f b_fileset.dat ] || python3 - <<PY
import sys; sys.path.insert(0,'$T/tools')
from isols import ls
a=ls('base.iso'); f=open('base.iso','rb')
for p,o in [('/PSP_GAME/USRDIR/fileset.dat','b_fileset.dat'),('/PSP_GAME/USRDIR/gundam.idx','b_gundam.idx'),('/PSP_GAME/USRDIR/gundam.md5','b_gundam.md5')]:
    e,n=a[p]; f.seek(e*2048); open(o,'wb').write(f.read(n))
PY
cp -n $T/orig/EBOOT_dec.BIN b_EBOOT_dec.BIN
if [ ! -f fs/.complete ]; then
python3 - <<PY
import sys,json,os; sys.path.insert(0,'$T/tools')
import rai,fsparse
fs=open('b_fileset.dat','rb').read(); done=set()
for s in fsparse.sets(fs):
    for nm,do,us,cs in fsparse.parse(fs,s):
        if nm in done: continue
        done.add(nm); p='fs/'+nm
        if os.path.exists(p): continue
        out=rai.decode(fs[s+do:s+do+cs]); out=out[0] if isinstance(out,tuple) else out
        os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'wb').write(out)
open('fs/.complete','w').write(str(len(done)))
print('decoded',len(done))
PY
fi
# gundam.dat decoded minus .at3 (~/w/gdall, 346 files: plain bodies via gundam.idx; event.csv, HOW TO tips_gim, ... live only here)
if [ ! -f gdall/.complete ]; then
python3 - <<PY
import sys,os,struct; sys.path.insert(0,'$T/tools'); sys.path.insert(0,'$T/tools/build')
from isols import ls
import gdat
a=ls('base.iso'); e,n=a['/PSP_GAME/USRDIR/gundam.dat']; f=open('base.iso','rb')
g=gdat.Gidx(open('b_gundam.idx','rb').read(),open('b_gundam.md5','rb').read()); c=0
for i,path in g.files:
    nd=g.node(i); p='gdall'+path
    if path.endswith('.at3') or os.path.exists(p): continue   # 15,356 voice clips: audio only, not needed
    f.seek(e*2048+nd[3]); d=f.read(nd[4]); os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'wb').write(d); c+=1
open('gdall/.complete','w').write(str(len(g.files))); print('gdall files written',c,'of',len(g.files))
PY
fi
echo "VM ready: $(ls $W)"
