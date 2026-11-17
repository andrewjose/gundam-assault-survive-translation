"""Make translator batches from work/tl/eboot_strings.json (EBOOT agent's inventory).
Displayed Japanese strings (displayed in yes/likely/unknown) whose jp is NOT an exact glossary entry.
usage: make_eboot_batches.py <eboot_strings.json> <glossary.csv> <out_dir> [--size 260]
Writes in_eboot_NN.json ({key,jp,region:'eboot',ctx,prev,next,v11,n_uses}) and eboot_batch_map.json."""
import json,csv,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from jpcount import jp_text
def main(SJ,GL,OUT,size=260):
    E=json.load(open(SJ,encoding='utf-8')); G={r['jp'] for r in csv.DictReader(open(GL,encoding='utf-8'))}
    E=sorted(E,key=lambda e:e['file_off'])
    sel=[e for e in E if e['displayed']!='no' and not e['ascii'] and jp_text(e['jp'].encode('cp932','replace'))]
    todo=[e for e in sel if e['jp'] not in G]
    groups={}
    for i,e in enumerate(todo):
        g=groups.setdefault(e['jp'],{'jp':e['jp'],'ids':[],'first':i})
        g['ids'].append(e['id'])
    items=sorted(groups.values(),key=lambda g:g['first'])
    bmap={}
    for b in range(0,len(items),size):
        out=[];name=f'eboot_{b//size+1:02d}'
        for n,g in enumerate(items[b:b+size]):
            e=todo[g['first']]; k=f'b:{name}:{n}'; bmap[k]=g['ids']
            i=g['first']
            out.append({'key':k,'jp':g['jp'],'region':'eboot','ctx':{'id':e['id'],'kind':e['kind'],'slot_bytes':e['slot_bytes'],'displayed':e['displayed'],'array':e.get('array')},
                'prev':todo[i-1]['jp'] if i else None,'next':todo[i+1]['jp'] if i+1<len(todo) else None,'v11':e.get('v11_en'),'n_uses':len(g['ids'])})
        json.dump(out,open(os.path.join(OUT,f'in_{name}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1); print(name,len(out))
    json.dump(bmap,open(os.path.join(OUT,'eboot_batch_map.json'),'w',encoding='utf-8'),ensure_ascii=False)
    print('displayed jp',len(sel),'glossary-filled',len(sel)-len(todo),'to translate',len(todo),'unique',len(items))
if __name__=='__main__':
    a=sys.argv[1:]; s=260
    if '--size' in a: i=a.index('--size'); s=int(a[i+1]); del a[i:i+2]
    main(*a,size=s)
