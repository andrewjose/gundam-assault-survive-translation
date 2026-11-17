"""Supplementary EBOOT string inventory (playtest v0.3 #17) -> work/tl/eboot_strings_extra.json
GAS_TL=os.path.expanduser(os.environ.get('GAS_TL',os.path.join(os.path.dirname(os.path.abspath(__file__)),*(['..']*2))))
Why: strings_inv.py's noise filter for unreferenced strings rejects any string with a byte 0xA1-0xDF *anywhere*
(meant for half-width kana, but SJIS trail bytes are in that range too, e.g. 8D A2), and needs >=3 kanji when there is no
kana, so about half of the mission titles (and some pilot names) in the fixed-stride tables were never inventoried.
This adds, without touching eboot_strings.json (existing ids/results stay byte-identical):
  1. strings_inv.scan() rerun with the filter fixed (half-width kana judged per character), VAs not yet inventoried;
  2. a structural walk of the two record tables (every non-empty name field), which also catches 2-kanji titles:
     MISSION table VA 0x2ec1ec, stride 0x88, 253 records (182 missions idx<0xB6, then stage names 'mv_*', test
       missions 'm__*'); code addresses it as 0x2ec1ec + idx*0x88 (lui 0x2f / addiu -0x3e14, sll 7 + sll 3):
       +0x00 title char[0x30] (max 47 bytes), +0x30 id u32, +0x34 code char[8] ('me_0400'), +0x78 s16 ...
     PILOT table VA 0x364fc4, stride 0x54, 316 records: +0x00 name char[0x20] (max 31 bytes), +0x20 ptr, stats...
slot_bytes is capped at the field end. All entries: kind 'record', no refs (in place only, max slot_bytes-1),
extra={'table','index','field_size'}."""
import os,sys,json,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from eb import *
import strings_inv as S
TABLES=[dict(name='mission',base=0x2ec1ec,stride=0x88,count=253,field=0x30),
        dict(name='pilot',base=0x364fc4,stride=0x54,count=316,field=0x20)]
def plausible2(raw,txt):
    if len(raw)<4: return False
    if any('\uff61'<=ch<='\uff9f' for ch in txt): return False
    kana=sum(1 for ch in txt if '\u3040'<=ch<='\u30ff')
    kanji=sum(1 for ch in txt if '\u4e00'<=ch<='\u9fff')
    asc=sum(1 for ch in txt if ord(ch)<0x80)
    if kana==0 and kanji<3: return False
    if asc>len(txt)//2: return False
    return True
def table_of(va):
    for t in TABLES:
        if t['base']<=va<t['base']+t['stride']*t['count']:
            i,off=divmod(va-t['base'],t['stride'])
            if off<t['field']: return t,i,off
    return None,None,None
def build(d,inv):
    have={x['va'] for x in inv}; F=refs(d)
    S.plausible=plausible2
    new={x['va']:x for x in S.scan(d,F) if x['va'] not in have}
    for t in TABLES:
        for i in range(t['count']):
            va=t['base']+i*t['stride']
            if va in have or va in new: continue
            raw=cstr(d,va)
            if not raw: continue
            o=v2o(va); e=len(raw)+1
            while e<t['field'] and d[o+e]==0: e+=1
            new[va]=dict(file_off=o,va=va,seg=0 if va<0x39d940 else 1,len=len(raw),slot_bytes=e,jp=raw.decode('cp932'),
                         ascii=all(b<0x80 for b in raw),refs=[],inner_refs=[],kind='record',near_ref=None)
    out=[]
    for va in sorted(new):
        x=new[va]; t,i,off=table_of(va)
        if t is None: print('WARN outside tables',hex(va),x['jp']); continue
        assert not x['refs'] and not x['inner_refs'],hex(va)
        x['slot_bytes']=min(x['slot_bytes'],t['field']-off); x['kind']='record'
        x['id']='eb:%06x'%va; x['v11_en']=None; x['v11_how']=None; x['array']=None; x['near_ref']=None
        x['displayed']='likely' if S.is_jp(x['jp']) else 'no'
        x['extra']=dict(table=t['name'],index=i,field_off=off,field_size=t['field'])
        out.append(x)
    return out
if __name__=='__main__':
    B=GAS_TL
    inv=json.load(open(B+'/work/tl/eboot_strings.json'))
    d=load(ORIG); out=build(d,inv)
    p=sys.argv[1] if len(sys.argv)>1 else B+'/work/tl/eboot_strings_extra.json'
    json.dump(out,open(p,'w'),ensure_ascii=False,indent=0)
    print(len(out),collections.Counter((x['extra']['table'],x['displayed']) for x in out),'->',p)
