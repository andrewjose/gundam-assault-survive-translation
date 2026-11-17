"""Build the English EBOOT: original -> VWF patches -> translated strings (in place / relocated).
usage: build_eboot.py [--tr merge/tr_eboot.json ...] [--batches work/tl/batches_v0] [--glossary work/tl/glossary.csv]
                      [--out work/eboot/EBOOT_en.BIN] [--no-glossary]
Translation sources, lowest to highest priority:
  1. glossary.csv exact matches (jp == glossary jp) for displayed EBOOT strings nobody translated
  2. batches: out_eboot_*.json [{key, en}] mapped through eboot_batch_map.json (key -> [eb ids])
  3. --tr files {eb_id: english}   (default work/tl/merge/tr_eboot.json, then tr_eboot_records.json from records_tr.py)
Inventory: eboot_strings.json + eboot_strings_extra.json (mission/pilot record-table names the first scan missed).
  4. tools/eboot/eboot_overrides.json (engineering fixes, e.g. default pilot name eb:3963fc "New Pilot")
Text: real newlines (a literal backslash-n is converted), real commas are fine (EBOOT strings are not CSV), '`' also
draws a comma. Writes OUT + OUT.report.json/.txt: in place / relocated / FAIL (fixed-slot overflow with max bytes,
lui-window failures, cp932 errors, unknown ids) and pixel overflows versus the original Japanese width."""
import os,sys,json,glob,csv,collections,argparse,hashlib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from eb import *
from apply import apply
import eboot_text
from measure import en_width,jp_width
GAS_TL=os.path.expanduser(os.environ.get('GAS_TL',os.path.join(os.path.dirname(os.path.abspath(__file__)),*(['..']*2))))
B=GAS_TL
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--tr',action='append'); ap.add_argument('--batches',default=B+'/work/tl/batches_v0')
    ap.add_argument('--glossary',default=B+'/work/tl/glossary.csv'); ap.add_argument('--no-glossary',action='store_true')
    ap.add_argument('--inv',default=B+'/work/tl/eboot_strings.json'); ap.add_argument('--out',default=B+'/work/eboot/EBOOT_en.BIN')
    ap.add_argument('--inv-extra',default=B+'/work/tl/eboot_strings_extra.json',help='record-table strings (strings_inv_extra.py); "" = none')
    ap.add_argument('--no-segment',action='store_true')
    a=ap.parse_args()
    inv=json.load(open(a.inv))
    if a.inv_extra and os.path.exists(a.inv_extra):      # playtest v0.3 #17: mission/pilot record names (in place only)
        have={x['id'] for x in inv}; inv+=[x for x in json.load(open(a.inv_extra)) if x['id'] not in have]
    byid={x['id']:x for x in inv}
    tl={}; src={}; issues=[]
    def put(k,v,s):
        if isinstance(v,str) and v.startswith('#') and v.endswith('#'):   # translator markers (#NOTEXT#): leave the bytes alone
            tl.pop(k,None); src.pop(k,None); return
        if k not in byid: issues.append(dict(id=k,how='FAIL',why='unknown id (not in eboot_strings.json)',src=s)); return
        v=v.replace('\\n','\n'); tl[k]=v; src[k]=s
    if not a.no_glossary and os.path.exists(a.glossary):
        g={}
        for r in csv.DictReader(open(a.glossary,encoding='utf-8')):
            if r.get('jp') and r.get('en'): g.setdefault(r['jp'],r['en'])
        for x in inv:
            if x['displayed']!='no' and x['jp'] in g: put(x['id'],g[x['jp']],'glossary')
    mp=os.path.join(a.batches,'eboot_batch_map.json')
    if os.path.exists(mp):
        m=json.load(open(mp))
        ex=os.path.join(B,'work/tl/merge/exclude.tsv')   # keys the merge excludes (binary data misread as text)
        excl={l.split('\t')[0] for l in open(ex,encoding='utf-8') if l.strip() and not l.startswith('#')} if os.path.exists(ex) else set()
        for f in sorted(glob.glob(os.path.join(a.batches,'out_eboot_*.json'))):
            for it in json.load(open(f)):
                if it.get('en') is None: continue
                if it['key'] in excl: continue
                for k in m.get(it['key'],[]): put(k,it['en'],os.path.basename(f))
    for f in (a.tr or [B+'/work/tl/merge/tr_eboot.json',B+'/work/tl/merge/tr_eboot_records.json']):
        if os.path.exists(f):
            for k,v in json.load(open(f)).items(): put(k,v,os.path.basename(f))
    for k,v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'eboot_overrides.json'))).items(): put(k,v,'overrides')
    kj=os.path.join(B,'work/tl/merge/keep_jp.tsv')   # CSV lookup keys (category/field names): never translate
    if os.path.exists(kj):
        for l in open(kj,encoding='utf-8'):
            if l.strip() and not l.startswith('#'): k=l.split('\t')[0]; tl.pop(k,None); src.pop(k,None)
    for k in list(tl):
        try: tl[k].encode('cp932')
        except UnicodeEncodeError as e:
            issues.append(dict(id=k,how='FAIL',why='not cp932-encodable: %r'%tl[k][e.start:e.end],src=src[k])); del tl[k]
    d=load(ORIG); assert hashlib.sha1(d).hexdigest()==ORIG_SHA1
    apply(d,json.load(open(B+'/work/eboot/patches/vwf_eboot.json')))
    uip=B+'/work/eboot/patches/ui_eboot.json'   # small UI code fixes (v0.6.2+: shop Limit column align, ...)
    if os.path.exists(uip): apply(d,json.load(open(uip)))
    out,log=eboot_text.run(d,inv,tl,not a.no_segment)
    bad=eboot_text.verify(out,log,tl,inv); assert bad==0
    for L in log:
        L['src']=src.get(L['id']); x=byid[L['id']]
        if L['how']=='FAIL':
            L['jp']=x['jp']; L['en']=tl[L['id']]; L['en_bytes']=len(tl[L['id']].encode('cp932')); L['max_bytes']=x['slot_bytes']-1
        else:
            jw=jp_width(x['jp']); ew=en_width(tl[L['id']])
            if ew>jw: L['px_over_jp']=ew-jw
    log+=issues
    open(a.out,'wb').write(out)
    c=collections.Counter(L['how'] for L in log)
    rep=dict(out=a.out,sha1=hashlib.sha1(out).hexdigest(),size=len(out),counts=c,sources=collections.Counter(src.values()),items=log)
    json.dump(rep,open(a.out+'.report.json','w'),ensure_ascii=False,indent=0)
    with open(a.out+'.report.txt','w',encoding='utf-8') as f:
        f.write('EBOOT %s sha1 %s size %d\n%s\nsources %s\n\nFAILURES\n'%(a.out,rep['sha1'],len(out),dict(c),dict(rep['sources'])))
        for L in log:
            if L['how']=='FAIL': f.write('%s\t%s\t%s\tmax=%s en=%s\t%s\n'%(L['id'],L.get('src'),L['why'],L.get('max_bytes'),L.get('en_bytes'),L.get('en','')))
        f.write('\nWIDER THAN THE JAPANESE (px @14; boxes may squeeze or clip)\n')
        for L in sorted([L for L in log if L.get('px_over_jp')],key=lambda L:-L['px_over_jp']):
            f.write('%s\t+%dpx\t%s\n'%(L['id'],L['px_over_jp'],tl[L['id']].replace('\n','\\n')))
    print(dict(c),'sources',dict(rep['sources']),'size',len(out),'sha1',rep['sha1'])
    print('report:',a.out+'.report.txt')
if __name__=='__main__': main()
