"""Pixel widths exactly as the patched engine computes them (NEWADV) and as the original engine did.
  from measure import en_width, jp_width, lines
  en_width("Hello, world", size=14) -> px of the widest line   (text = what goes in the file; '`' = comma alias)
  jp_width(original_jp, size=14)    -> px the original Japanese took (box widths were designed for these)
CLI: measure.py "text" [size]   |   measure.py --budgets  (writes work/eboot/width_budgets.json from ~/w/strings.json)"""
import os,sys,json,re
GAS_TL=os.path.expanduser(os.environ.get('GAS_TL',os.path.join(os.path.dirname(os.path.abspath(__file__)),*(['..']*2))))
HERE=os.path.dirname(os.path.abspath(__file__))
WJ=os.path.join(GAS_TL,'work/eboot/vwf_widths.json')
W={ord(k):v for k,v in json.load(open(WJ)).items()}
# FW SJIS -> ASCII (same table the engine searches: ASCII 0x20..0x7A -> SJIS, first match wins)
FW2A={}
for c in range(0x20,0x7b):
    pass
def _fwmap():
    sys.path.insert(0,HERE)
    from eb import load,v2o; import struct
    from vwf_build import TABLE_FIX
    d=load(); m={}
    for c in range(0x20,0x7b):
        v=TABLE_FIX.get(c)
        if v is None:
            s=struct.unpack_from('<H',d,v2o(0x3330e8)+2*(c-0x20))[0]; v=((s&0xff)<<8)|(s>>8)
        m.setdefault(v,c)
    return m
_FW=None
CTRL=re.compile(rb'\{[^}]*\}')
def lines(b):
    if isinstance(b,str): b=b.replace('\\n','\n').encode('cp932')
    b=CTRL.sub(b'',b); return b.split(b'\n')
def _adv_new(w,size): return (w*size+7)//14
SPACE_AFTER=(6,18,20)   # NEWADV/SPX pair rule (v0.4): a space whose previous BYTE b has b&31 in these (f r t F R T 2 4 &) is 1 px wider @14
def raw_lines(b):
    if isinstance(b,str): b=b.replace('\\n','\n').encode('cp932')
    return b.split(b'\n')
def en_width(t,size=14):
    global _FW
    if _FW is None: _FW=_fwmap()
    best=0
    for L in raw_lines(t):
        x=0; i=0
        while i<len(L):
            c=L[i]
            if c==0x7b:                      # '{..}' control code: skipped by the engine (no width); prev byte becomes '}'
                e=L.find(b'}',i); i=len(L) if e<0 else e+1; continue
            if c==0x20 and i>0 and (L[i-1]&31) in SPACE_AFTER:
                x+=_adv_new(W[0x20]+1,size); i+=1; continue
            if 0x81<=c<=0x9f or 0xe0<=c<=0xfc:
                code=(c<<8)|L[i+1] if i+1<len(L) else 0
                a=_FW.get(code) if c in (0x81,0x82) else None
                x+=_adv_new(W[a],size) if a is not None else size; i+=2
            else:
                x+=_adv_new(W[c],size) if 0x20<=c<0x7b else int(0.8*size+0.5); i+=1
        best=max(best,x)
    return best
def jp_width(t,size=14):
    best=0
    for L in lines(t):
        x=0; i=0
        while i<len(L):
            c=L[i]
            if 0x81<=c<=0x9f or 0xe0<=c<=0xfc: x+=size; i+=2
            else:
                x+= size-(size>>1) if c in (0x28,0x5b) else int(0.8*size+0.5); i+=1
        best=max(best,x)
    return best
if __name__=='__main__':
    if sys.argv[1:]==['--budgets']:
        S=json.load(open(os.path.expanduser('~/w/strings.json')))
        G={}
        for s in S:
            key=s['file']+('::'+str(s.get('cat'))+'.'+str(s.get('field')) if s['kind']=='csv' else '')
            try: px=jp_width(s['jp']); nl=len(lines(s['jp']))
            except Exception: continue
            g=G.setdefault(key,dict(max_line_px14=0,max_lines=0,n=0,widest=''))
            g['n']+=1; g['max_lines']=max(g['max_lines'],nl)
            if px>g['max_line_px14']: g['max_line_px14']=px; g['widest']=s['jp'][:60]
        out=os.path.join(GAS_TL,'work/eboot/width_budgets.json')
        json.dump(G,open(out,'w'),ensure_ascii=False,indent=0); print(len(G),'groups ->',out)
    else:
        t=sys.argv[1]; size=int(sys.argv[2]) if len(sys.argv)>2 else 14
        print('en_width',en_width(t,size),'jp_width(if JP)',jp_width(t,size))
