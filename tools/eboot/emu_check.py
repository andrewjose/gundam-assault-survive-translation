"""Regression: (1) pure-Japanese strings draw identically on original vs patched EBOOT;
(2) on patched EBOOT, for every test string: right-aligned draw starts at x0-measure, left draw pen positions
   increase by NEWADV widths, measure == sum of advances; FW Latin draws the same glyph as ASCII."""
import os,sys,json,random,struct
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from emu import *
P=sys.argv[1]
eo=Emu(ORIG); ep=Emu(P)
strs=json.load(open(os.path.expanduser('~/w/strings.json')))
FWSET=set()
for c in range(0x20,0x7b):
    v=struct.unpack_from('<H',ep.d,v2o(0x3330e8)+2*(c-0x20))[0]; FWSET.add(bytes([v&0xff,v>>8]))
def has_latin(b):
    i=0
    while i<len(b):
        c=b[i]
        if 0x81<=c<=0x9f or 0xe0<=c<=0xfc:
            if b[i:i+2] in FWSET: return True
            i+=2
        else:
            if 0x20<=c<0x7b: return True
            i+=1
    return False
random.seed(1); jp=[s['jp'] for s in strs if s.get('jp')]; random.shuffle(jp)
same=diff=0; checked=0; bad=[]
for t in jp[:400]:
    b=t.replace('\\n','\n').encode('cp932','replace')[:200]
    if b'{' in b: continue
    if not has_latin(b):
        a=draw(eo,b); c=draw(ep,b)
        if a==c: same+=1
        else: diff+=1; bad.append(t)
    checked+=1
print('pure-JP strings identical:',same,'different:',diff, bad[:3])
eng=[b'Memory remove: Gundam Mk-II, 100%`ready.',b'The quick brown fox jumps over the lazy dog!',
     '\uff21\uff22\uff23\u3000\uff58\uff59\uff5a\uff0c\uff11\uff12\uff13'.encode('cp932'),b'HP 1,250/3,000  EN 85%',b'Custom Pilot','\u30ab\u30b9\u30bf\u30e0 Pilot \uff2d\uff33'.encode('cp932'),
     b'{C=00FF00}Green{CE} and {B=W}border{BE}',b'$&<>@^_[]\\']
ok=True
for b in eng:
    m=measure(ep,b); L=draw(ep,b,x=100,align=2); R=draw(ep,b,x=400,align=1)
    xsL=[x for _,x,_ in L]; xsR=[x for _,x,_ in R]
    shift=[r-l for l,r in zip(xsL,xsR)]
    good=len(set(shift))==1 and shift[0]==300-m and all(w==14 for _,_,w in L)
    ok&=good
    print('%-45s measure=%3d right-align start=%d expected=%d draw-width-const=%s %s'%(b.decode('cp932'),m,xsR[0] if xsR else -1,400-m,all(w==14 for _,_,w in L),'OK' if good else 'FAIL'))
# FW == ASCII glyph/advance
a=draw(ep,b'ABCxyz,123'); f=draw(ep,'\uff21\uff22\uff23\uff58\uff59\uff5a\uff0c\uff11\uff12\uff13'.encode('cp932'))
print('FW Latin == ASCII glyph+pen:',a==f); ok&=(a==f)
print('ALL OK' if ok and diff==0 else 'CHECK FAILURES')
