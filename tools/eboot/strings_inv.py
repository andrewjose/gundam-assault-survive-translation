"""EBOOT string inventory -> work/tl/eboot_strings.json
Each entry: {id, file_off, va, seg, len, slot_bytes, jp (cp932 text), ascii(bool), refs:[{kind,where,word_off,entry_off,hi_where?,hi_shared?}],
             inner_refs:[{target_va,...}] (refs into the middle = suffix-merged strings), displayed:'yes'|'likely'|'no',
             v11_en (v1.1 text at same or repointed location), v11_how:'inplace'|'repointed'|None}"""
import os,sys,re,json,struct,collections,bisect
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from eb import *
GAS_TL=os.path.expanduser(os.environ.get('GAS_TL',os.path.join(os.path.dirname(os.path.abspath(__file__)),*(['..']*2))))
RANGES=[(0x2d2a10,0x39d930),(0x39d940,0x3bf688)]   # .rodata(+.rodata.000x) ; .data+.data.0001
PAT=re.compile(rb'(?:[\x81-\x9f\xe0-\xef][\x40-\x7e\x80-\xfc]|[\x09\x0a\x20-\x7e]|[\xa1-\xdf])+\x00')
def is_jp(t): return any('\u3040'<=ch<='\u30ff' or '\u4e00'<=ch<='\u9fff' or '\uff01'<=ch<='\uff5e' or ch in '\u30fb\u30fc\u300c\u300d\u3001\u3002' for ch in t)
def plausible(raw,txt):
    """noise filter for strings without a direct reference"""
    if len(raw)<4: return False
    if any(0xa1<=b<=0xdf for b in raw): return False          # half-width kana: almost always binary noise here
    kana=sum(1 for ch in txt if '\u3040'<=ch<='\u30ff')
    kanji=sum(1 for ch in txt if '\u4e00'<=ch<='\u9fff')
    asc=sum(1 for ch in txt if ord(ch)<0x80)
    if kana==0 and kanji<3: return False
    if asc>len(txt)//2: return False
    # level-2 kanji (lead >= 0x98 9f..) in a short string with no kana = noise
    return True
EXCLUDE=[(0x3330a8,0x333298+0x3b*4,'ASCII->SJIS table + jump tables (VWF patch area)'),
         (0x3aac64,0x3aac64+2*6976,'j14 font code list'),(0x3ae2b0,0x3ae4a0,'font descriptors')]
def excluded(va,n): return any(a<va+n and va<b for a,b,_ in EXCLUDE)
def scan(d,F):
    targets=collections.defaultdict(list)
    for f in F: targets[f['target']].append(f)
    tset=sorted(targets)
    # hi16 sharing: group LO16 refs by their HI word
    byhi=collections.defaultdict(set)
    for f in F:
        if f['kind']=='lo16': byhi[f['hi_where']].add(f['target'])
    relw=set()
    for f in F:
        if f['kind']=='w32': relw.update(range(f['where'],f['where']+4))
    out=[]
    for lo,hi in RANGES:
        o0=v2o(lo); blob=bytes(d[o0:o0+(hi-lo)])
        for m in PAT.finditer(blob):
            s=m.start(); raw=m.group()[:-1]
            va=lo+s
            # split runs at every referenced address inside (merged/adjacent strings without NUL can't happen, but refs can point inside)
            try: txt=raw.decode('cp932')
            except UnicodeDecodeError: continue
            if len(raw)<1 or excluded(va,len(raw)+1): continue
            if any(a in relw for a in range(va,va+len(raw))): continue     # overlaps a relocated pointer word: data
            refs=targets.get(va,[])
            i0=bisect.bisect_right(tset,va); inner=[]
            while i0<len(tset) and tset[i0]<va+len(raw): inner.append(tset[i0]); i0+=1
            jp=is_jp(txt)
            if not refs and not jp: continue
            if not refs and not inner and not plausible(raw,txt): continue
            k=bisect.bisect_left(tset,va)-1
            near=(tset[k],va-tset[k]) if k>=0 else None
            # slot: string + NUL + following NULs up to next non-zero byte / next ref target
            e=s+len(raw)+1
            while e<len(blob) and blob[e]==0 and (lo+e) not in targets: e+=1
            R=[]
            for f in refs:
                r=dict(kind=f['kind'],where=f['where'],word_off=v2o(f['where']),entry_off=f['entry_off'])
                if f['kind']=='lo16':
                    r['hi_where']=f['hi_where']; r['hi_shared']=len(byhi[f['hi_where']])>1
                out_seg='seg1' if f['base'] else 'seg0'; r['addrbase']=1 if f['base'] else 0
                R.append(r)
            out.append(dict(file_off=o0+s,va=va,seg=0 if lo<0x39d940 else 1,len=len(raw),slot_bytes=e-s,jp=txt,ascii=all(b<0x80 for b in raw),
                            refs=R,inner_refs=[dict(target_va=t,refs=len(targets[t])) for t in inner],
                            kind='ref' if refs else ('record' if near and near[1]<=0x200 else 'orphan'),
                            near_ref=dict(target_va=near[0],delta=near[1]) if (near and not refs) else None))
    return out
def v11(d,e,F,ent):
    """v1.1 text: in place if bytes changed; or via repointed refs."""
    o=ent['file_off']; n=ent['len']
    for r in ent['refs']:
        wo=r['word_off']
        if d[wo:wo+4]!=e[wo:wo+4] or (r['kind']=='lo16' and d[v2o(r['hi_where']):v2o(r['hi_where'])+4]!=e[v2o(r['hi_where']):v2o(r['hi_where'])+4]):
            base=0x39d940 if r['addrbase'] else 0
            if r['kind']=='w32': t=struct.unpack_from('<I',e,wo)[0]+base
            else:
                hw=struct.unpack_from('<I',e,v2o(r['hi_where']))[0]; lw=struct.unpack_from('<I',e,wo)[0]
                lo=lw&0xffff; lo=lo-0x10000 if lo&0x8000 else lo; t=((hw&0xffff)<<16)+lo+base
            try:
                to=v2o(t); z=e.index(b'\0',to); return bytes(e[to:z]).decode('cp932','replace'),'repointed'
            except Exception: return None,'repointed?'
    if d[o:o+n+1]!=e[o:o+n+1]:
        z=e.index(b'\0',o)
        return bytes(e[o:z]).decode('cp932','replace'),('inplace' if ent['refs'] else 'overwritten')
    return None,None
if __name__=='__main__':
    import pickle
    d=load(); e=load(os.path.expanduser('~/w/e_EBOOT.BIN'))
    F=refs(d)
    inv=scan(d,F)
    for i,x in enumerate(inv):
        x['id']='eb:%06x'%x['va']
        x['v11_en'],x['v11_how']=v11(d,e,F,x)
        jp=is_jp(x['jp'])
        x['displayed']='yes' if jp and x['refs'] else ('likely' if jp and x['kind']!='orphan' else ('unknown' if jp else ('likely' if x['v11_how'] in ('inplace','repointed') else 'no')))
    # fixed-stride arrays (struct tables): runs of >=3 strings with equal spacing, mostly without direct refs
    i=0; inv.sort(key=lambda x:x['va'])
    while i<len(inv)-2:
        st=inv[i+1]['va']-inv[i]['va']; j=i+1
        while j+1<len(inv) and inv[j+1]['va']-inv[j]['va']==st: j+=1
        if j-i>=2 and 8<=st<=0x400 and sum(1 for x in inv[i:j+1] if not x['refs'])>=2 and not all(x['ascii'] for x in inv[i:j+1]):
            for x in inv[i:j+1]:
                x['array']=dict(first_va=inv[i]['va'],stride=st,count=j-i+1)
                if x['kind']!='ref': x['kind']='array'
                if x['displayed'] in ('unknown',) : x['displayed']='likely'
            i=j
        else: i+=1
    for x in inv: x.setdefault('array',None)
    keys=['id','file_off','va','seg','len','slot_bytes','kind','jp','ascii','displayed','refs','inner_refs','near_ref','array','v11_en','v11_how']
    inv=[{k:x[k] for k in keys} for x in inv]
    out=os.path.join(GAS_TL,'work/tl/eboot_strings.json')
    json.dump(inv,open(out,'w'),ensure_ascii=False,indent=0)
    c=collections.Counter((x['displayed'],x['ascii']) for x in inv)
    print(len(inv),c)
    jpx=[x for x in inv if x['displayed']!='no']
    print('displayed/likely',len(jpx),'bytes',sum(x['len'] for x in jpx),'no refs',sum(1 for x in jpx if not x['refs']),
          'w32 refs',sum(1 for x in jpx for r in x['refs'] if r['kind']=='w32'),'lo16 refs',sum(1 for x in jpx for r in x['refs'] if r['kind']=='lo16'),
          'hi_shared',sum(1 for x in jpx for r in x['refs'] if r.get('hi_shared')),'with inner refs',sum(1 for x in jpx if x['inner_refs']))
    print('kinds',collections.Counter((x['kind'],x['displayed']) for x in inv))
    print('v11',collections.Counter(x['v11_how'] for x in inv))
    v=[x for x in jpx if x['v11_en']]
    print('v11 en len > slot',sum(1 for x in v if len(x['v11_en'].encode('cp932','replace'))+1>x['slot_bytes']))
