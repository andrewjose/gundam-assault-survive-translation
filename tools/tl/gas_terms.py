"""Collect GAS proper-noun candidates from name columns: inst_*.csv, locate \u8868\u793a\u540d, mission titles.
usage: python3 gas_terms.py fs_dir out.json -> {jp: {"cat":..,"src":[file:id,...]}}"""
import sys,os,csv,io,json,glob,re
JP=re.compile('[\u3040-\u30ff\u4e00-\u9fff\uff01-\uff5e]')
fs=sys.argv[1]; T={}
def rd(p): return list(csv.reader(io.StringIO(open(p,'rb').read().decode('cp932','replace'))))
def add(jp,cat,src):
    jp=jp.strip()
    if not jp or not JP.search(jp): return
    e=T.setdefault(jp,{'cat':cat,'src':[]}); 
    if len(e['src'])<6: e['src'].append(src)
t=fs+'/data/menu/text/'
for f,cat,idc,nc in [('inst_ms.csv','ms',0,1),('inst_pilot.csv','pilot',0,1),('inst_operator.csv','operator',0,1),
                     ('inst_sfs.csv','sfs',0,1),('inst_parts.csv','part',1,0),('inst_skill.csv','skill',0,0),('inst_mission.csv','mission',1,0)]:
    for r in rd(t+f)[1:]:
        if len(r)>nc: add(r[nc],cat,f+':'+r[idc])
for p in sorted(glob.glob(fs+'/data/locate/*.csv')):
    rows=rd(p); hdr=None
    for r in rows:
        if 'NAME' in r and '\u8868\u793a\u540d' in r: hdr=r; continue
        if hdr and len(r)>hdr.index('\u8868\u793a\u540d'):
            add(r[hdr.index('\u8868\u793a\u540d')],'locate',os.path.basename(p)+':'+r[hdr.index('ID')])
json.dump(T,open(sys.argv[2],'w'),ensure_ascii=False,indent=0)
import collections; print(len(T),collections.Counter(v['cat'] for v in T.values()))
