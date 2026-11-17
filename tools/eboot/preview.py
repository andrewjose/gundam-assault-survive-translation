"""Render sample text the way the patched engine does (glyph cell drawn at pen x, advance from NEWADV widths).
usage: preview.py font.fnt widths.json out.png ["line1" "line2" ...]"""
import os,sys,json,struct
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from eb import *; from fnt import glyph
from PIL import Image
GAS_TL=os.path.expanduser(os.environ.get('GAS_TL',os.path.join(os.path.dirname(os.path.abspath(__file__)),*(['..']*2))))
SAMPLES=["Memory remove: Gundam Mk-II (RX-178), 100% ready.","The quick brown fox jumps over the lazy dog!","Sortie? Yes, sir. Custom Pilot: Amuro Ray, Lv 12",
         "0123456789 +-=/ [Zeon] \"Char's\" @ & $ < > ^ _","Wolfgang, Kyrios, Wilhelm - fly, try, every army, ivy","HP 1,250/3,000  EN 85%  Time 12:34"]
def render(fontb,widths,lines,scale=3,eboot=None):
    d=eboot or load()
    codes=[struct.unpack_from('<H',d,v2o(0x3aac64)+2*i)[0] for i in range(6953)]
    gidx={c:i for i,c in enumerate(codes)}
    tab={c:struct.unpack_from('<H',d,v2o(0x3330e8)+2*(c-0x20))[0] for c in range(0x20,0x7b)}
    W=max(sum(widths.get(ch,11) for ch in l) for l in lines)+8
    im=Image.new('RGB',(W,len(lines)*18+6),(20,30,60))
    for li,l in enumerate(lines):
        x=4; y=3+li*18
        for ch in l:
            c=ord(ch); g=glyph(fontb,14,14,32,gidx[tab[c]]) if 0x20<=c<0x7b else None
            if g:
                for yy in range(14):
                    for xx in range(14):
                        v=g[yy][xx]
                        if v:
                            a=v/3; r,gg,b=im.getpixel((x+xx,y+yy)) if x+xx<W else (0,0,0)
                            if x+xx<W: im.putpixel((x+xx,y+yy),(int(r*(1-a)+255*a),int(gg*(1-a)+255*a),int(b*(1-a)+255*a)))
            x+=widths.get(ch,11)
    return im.resize((im.width*scale,im.height*scale),Image.NEAREST)
if __name__=='__main__':
    fb=open(sys.argv[1],'rb').read(); w=json.load(open(sys.argv[2])); lines=sys.argv[4:] or SAMPLES
    # tables: use patched EBOOT if present (TABLE_FIX), else original + fix
    p=os.path.join(GAS_TL,'work/eboot/EBOOT_test.BIN')
    d=load(p) if os.path.exists(p) else None
    if d is None:
        from vwf_build import TABLE_FIX,sj
        d=load()
        for c,code in TABLE_FIX.items(): o=v2o(0x3330e8+2*(c-0x20)); d[o:o+2]=sj(code)
    render(fb,w,lines,eboot=d).save(sys.argv[3])
