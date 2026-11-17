"""Split strings.json into translator batches of unique Japanese strings.
usage: make_batches.py <strings.json> <out_dir> [--size 250]
Each batch item: {key, jp, region, ctx, prev, next, v11, n_uses}. key = 'b:<region>:<n>' and
batch_map.json maps key -> all record ids with that jp in that region."""
import json,sys,os,collections
def region(r):
    f=r['file']
    if r['kind']=='fes': return 'script'
    if 'menu/text/inst_' in f: return 'desc_'+f.split('inst_')[1][:-4]
    for k in ('locate','guide_bar','main_menu'):
        if k in f: return k
    if 'data/mission' in f: return 'mission_'+(r['cat'] or '')
    if 'custom_pilot' in f: return 'charamake_'+(r['cat'] or '')
    if 'option' in f: return 'tips'
    return 'misc'
def main(SJ,OUT,size=250):
    R=json.load(open(SJ,encoding='utf-8')); os.makedirs(OUT,exist_ok=True)
    groups=collections.OrderedDict()
    for r in sorted(R,key=lambda r:(region(r),r['file'],r.get('line',0),r.get('off',0))):
        g=region(r); k=(g,r['jp'])
        if k not in groups:
            ctx={x:r.get(x) for x in ('file','cat','field','key') if r.get(x)}
            groups[k]={'jp':r['jp'],'region':g,'ctx':ctx,'prev':r.get('prev'),'next':r.get('next'),'v11':r.get('v11'),'ids':[]}
        groups[k]['ids'].append(r['id'])
    byreg=collections.OrderedDict()
    for (g,_),it in groups.items(): byreg.setdefault(g,[]).append(it)
    bmap={};batches=[]
    small=[]
    for g,items in byreg.items():
        if len(items)<40: small+=items; continue
        for i in range(0,len(items),size): batches.append((f'{g}_{i//size+1:02d}',items[i:i+size]))
    for i in range(0,len(small),size): batches.append((f'misc_{i//size+1:02d}',small[i:i+size]))
    for name,items in batches:
        out=[]
        for n,it in enumerate(items):
            key=f'b:{name}:{n}'; bmap[key]=it['ids']
            out.append({'key':key,'jp':it['jp'],'region':it['region'],'ctx':it['ctx'],'prev':it['prev'],'next':it['next'],'v11':it['v11'],'n_uses':len(it['ids'])})
        json.dump(out,open(os.path.join(OUT,f'in_{name}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
        print(name,len(out))
    json.dump(bmap,open(os.path.join(OUT,'batch_map.json'),'w',encoding='utf-8'),ensure_ascii=False)
if __name__=='__main__':
    a=sys.argv[1:]; s=250
    if '--size' in a: i=a.index('--size'); s=int(a[i+1]); del a[i:i+2]
    main(*a,size=s)
