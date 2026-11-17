"""Merge GAS term candidates with reference maps and curated TSVs into glossary.csv / glossary.md.
usage: python3 build_glossary.py gas_terms.json refmaps.json work_tl_dir
  reads  work_tl_dir/glossary_src_*.tsv, title_words.txt, mission_titles.txt
  writes work_tl_dir/glossary.csv (jp,en,short_en,category,era,source,confidence,v11_en,notes), glossary.md, build_report.txt"""
import sys,os,json,csv,re,glob,collections
T=json.load(open(sys.argv[1])); R=json.load(open(sys.argv[2])); W=sys.argv[3]
G,RG,V=R['gbu'],R['rengou'],R['v11']
OV={}
for p in sorted(glob.glob(W+'/glossary_src_*.tsv')):
    for ln in open(p,encoding='utf-8'):
        if ln.startswith('#') or not ln.strip(): continue
        f=(ln.rstrip('\n').split('\t')+['']*7)[:7]
        jp=f[0]
        if 'notes' in p: f=[jp,'','','','',f[3],f[4]]
        o=OV.setdefault(jp,{}); 
        for k,v in zip(['en','short','cat','era','conf','notes'],f[1:]):
            if v: o[k]=(o.get(k,'')+'; '+v) if k=='notes' and o.get(k) else v
ADD=collections.OrderedDict()
for fn,cat,era in [('title_words.txt','title_word','Game'),('mission_titles.txt','mission_title','')]:
    for ln in open(W+'/'+fn,encoding='utf-8'):
        if ln.strip(): jp,en=ln.rstrip('\n').split('\t'); ADD[jp]={'en':en,'cat':cat,'era':era,'conf':'medium' if cat=='mission_title' else 'high',
            'notes':'EBOOT title-word list (\u79f0\u53f7 parts; two words combine into a title)' if cat=='title_word' else 'mission title; many are anime episode titles - check official English episode titles'}
# era helpers
MS_ERA=[('ms_gnd','UC0079'),('ms_zk2','UC0079'),('ms_gp1','UC0083'),('ms_mka','UC0087'),('ms_zzg','UC0088'),('ms_ngd','UC0093'),('ms_f91','UC0123'),('ms_sga','CE71'),('ms_gxa','AD2307'),('ms_zpl','Sentinel'),('ms_v2g','UC0153'),('ms_gnl','UC0079')]
msids=[v['src'][0].split(':')[1] for k,v in T.items() if v['cat']=='ms']
def ms_era(i):
    pos=msids.index(i); era='?'
    for mid,e in MS_ERA:
        if mid in msids and msids.index(mid)<=pos: era=e
    return era
PE={'pe':'UC0079','pz':'UC0079','pf':'UC0083','pd':'UC0083','pa':'UC0087','pt':'UC0087','pg':'UC0088','px':'UC0088','ph':'UC0088','pr':'UC0093','ps':'UC0093','pn':'UC0123','pb':'UC0123','pk':'CE71','pi':'CE71','pj':'CE71','pm':'AD2307','pq':'AD2307','pl':'UC0153','pp':'UC0153'}
ME={'me':'UC0079','mz':'UC0079','mf':'UC0083','md':'UC0083','ma':'UC0087','mt':'UC0087','mg':'UC0088','mh':'UC0088','mr':'UC0093','ms':'UC0093','mn':'UC0123','mb':'UC0123','mj':'CE71','mk':'CE71','mi':'CE71','mm':'AD2307','mq':'AD2307','mo':'Other','mc':'Other','mv':'VS'}
def era_of(cat,src):
    s=src[0]; f,i=s.split(':',1)
    if cat=='ms': return ms_era(i)
    if cat=='pilot': return PE.get(i[:2].lower(),'?')
    if cat=='mission': return ME.get(i[:2].lower(),'?')
    if cat=='locate': return ME.get(f[:2],'?')
    return 'Game' if cat in('part','skill','operator') else 'UC'
SUF={'\u30ad\u30e9':'Kira','\u30a2\u30b9\u30e9\u30f3':'Athrun','\u30e0\u30a5':'Mu','\u30af\u30eb\u30fc\u30bc':'Le Creuset','\u5239\u90a3':'Setsuna','\u30ed\u30c3\u30af\u30aa\u30f3':'Lockon','\u30c6\u30a3\u30a8\u30ea\u30a2':'Tieria','\u30c6\u30a3\u30a8':'Tieria','\u30a2\u30ec\u30eb\u30e4':'Allelujah','\u30d4\u30fc\u30ea\u30b9':'Peries','\u30b0\u30e9\u30cf\u30e0':'Graham','\u30b5\u30fc\u30b7\u30a7\u30b9':'Saachez'}
CATMAP={'ms':'ms','pilot':'pilot','operator':'operator','sfs':'sfs','part':'part','skill':'skill','mission':'mission_title','locate':'character'}
rows=[];rep=collections.Counter();unres=[]
def mk(jp,cat,era,srcref):
    o=OV.get(jp,{}); a=ADD.get(jp,{})
    en=o.get('en') or ''; src=''
    if not en and jp in G: en=G[jp]; src='GBU v0.1.11'
    if not en: en=a.get('en','')
    if not en and jp in RG and len(RG[jp])<40: en=RG[jp]; src='Rengou'
    m=re.match('^\u9694\u58c1([SML])(\u4e0a|\u4e0b)?(\\d+)$',jp)
    if not en and m: en='Bulkhead %s%s%s'%(m.group(1),{'\u4e0a':' Upper ','\u4e0b':' Lower '}.get(m.group(2) or '',''),m.group(3)); src='derived'
    if cat=='mission_title' and not en:
        b=re.sub(r'_EX$','',jp); ex=jp.endswith('_EX'); who=''
        mm=re.match(r'^(.*) (%s)$'%'|'.join(SUF),b)
        if mm: b,who=mm.group(1),SUF[mm.group(2)]
        if b in ADD: en=ADD[b]['en']+(' (%s)'%who if who else '')+(' EX' if ex else ''); src='derived from mission title list'
    if not src:
        if en and jp in G and G[jp]==en: src='GBU v0.1.11'
        elif en and jp in G: src='researched; overrides GBU "%s"'%G[jp]
        elif en and RG.get(jp)==en: src='Rengou'
        elif a: src='EBOOT list; Claude translation'
        else: src='Claude (official-name knowledge)'
        n=o.get('notes','')
        if 'web:' in n or 'Bandai' in n or 'HGUC' in n: src+='; web-checked'
        if 'Rengou' in n and 'Rengou' not in src: src+='; Rengou glossary'
    if not en: unres.append(jp); en='?'
    cat=o.get('cat') or (cat if srcref else a.get('cat')) or cat
    if m: cat='object'
    era=o.get('era') or a.get('era') or era
    conf=o.get('conf') or a.get('conf') or ('high' if src.startswith('GBU') or src=='Rengou' else 'medium')
    v=V.get(jp,'')
    v11=v if v and v.lower().replace("'s","")!=en.lower().replace("'s","") else ''
    short=o.get('short','')
    notes=o.get('notes') or a.get('notes','')
    if srcref: notes=(notes+'; ' if notes else '')+'ref '+srcref
    if not short and len(en)>18 and cat in('ms','pilot','character','operator','sfs','part','ship','unit'): notes=(notes+'; ' if notes else '')+'long (%d chars) - may need a short form'%len(en)
    rows.append([jp,en,short,cat,era,src,conf,v11,notes]); rep[(cat,src.split(';')[0])]+=1
for jp,v in T.items():
    cat=CATMAP[v['cat']]; mk(jp,cat,era_of(v['cat'],v['src']),', '.join(v['src'][:2]))
done=set(r[0] for r in rows)
for jp in list(OV)+list(ADD):
    if jp in done: continue
    o=OV.get(jp,{}); a=ADD.get(jp,{})
    if not (o.get('cat') or a.get('cat')): print('WARN override for unknown term (typo?):',jp); continue
    mk(jp,o.get('cat') or a.get('cat'),'','' ); done.add(jp)
ORDER=['faction','unit','event','place','map','ms','sfs','vehicle','ship','weapon','pilot','character','operator','part','skill','rank','stat','term','object','title_word','mission_title']
rows.sort(key=lambda r:(ORDER.index(r[3]) if r[3] in ORDER else 99))
with open(W+'/glossary.csv','w',encoding='utf-8',newline='') as f:
    w=csv.writer(f); w.writerow(['jp','en','short_en','category','era','source','confidence','v11_en','notes']); w.writerows(rows)
with open(W+'/glossary.md','w',encoding='utf-8') as f:
    f.write('# Gundam Assault Survive - glossary (generated by tools/tl/build_glossary.py; edit the src TSVs, not this file)\n\n')
    f.write('Official Bandai/Sunrise English names. Sources: GBU v0.1.11 = our Gundam Battle Universe English build; Rengou = Gundam SEED Rengou vs ZAFT Portable translation; v1.1 = third-party GAS patch (reference only).\n\n')
    for c in ORDER:
        rs=[r for r in rows if r[3]==c]
        if not rs: continue
        f.write('## %s (%d)\n\n| JP | EN | short | era | conf | source | v1.1 | notes |\n|---|---|---|---|---|---|---|---|\n'%(c,len(rs)))
        for r in sorted(rs,key=lambda r:r[4]):
            f.write('| %s |\n'%' | '.join(x.replace('|','/') for x in [r[0],r[1],r[2],r[4],r[6],r[5],r[7],r[8]]))
        f.write('\n')
with open(W+'/build_report.txt','w',encoding='utf-8') as f:
    f.write('rows %d\nunresolved %s\n'%(len(rows),unres))
    for k,v in sorted(rep.items()): f.write('%s\t%s\t%d\n'%(k[0],k[1],v))
print('rows',len(rows),'unresolved',len(unres),unres[:40])
