"""merge -> wrap pipeline. usage: prepare_text.py  (run from anywhere; paths fixed to _gas_tl)
1. merge.py (translator outputs + canon fixes + exclusions + overrides + refits)
2. wrap.py on all CSV/FES (balanced), then inst_skill records again with --keep-breaks
3. writes work/eboot/wrapped_csvfes.json (used by tools/build_version.sh) and work/eboot/wrap_overflow.tsv"""
import subprocess,json,os,sys
GAS_TL=os.path.expanduser(os.environ.get('GAS_TL',os.path.join(os.path.dirname(os.path.abspath(__file__)),*(['..']*2))))
T=GAS_TL; M=f'{T}/work/tl/merge'
def run(*a): print('+',' '.join(a)); subprocess.run(a,check=True)
run('python3',f'{T}/tools/text/merge.py',f'{T}/work/tl',f'{M}/tr_csvfes.json',f'{M}/tr_eboot.json')
run('python3',f'{T}/tools/eboot/wrap.py','--report',f'{M}/tr_csvfes.json','--tsv',f'{T}/work/eboot/wrap_overflow.tsv','--write',f'{T}/work/eboot/wrapped_csvfes.json')
tr=json.load(open(f'{M}/tr_csvfes.json',encoding='utf-8'))
sk={k:v for k,v in tr.items() if 'inst_skill' in k}
json.dump(sk,open(f'{M}/_skills.json','w',encoding='utf-8'),ensure_ascii=False)
run('python3',f'{T}/tools/eboot/wrap.py','--keep-breaks','--report',f'{M}/_skills.json','--tsv',f'{T}/work/eboot/wrap_overflow_skills.tsv','--write',f'{M}/_skills_wrapped.json')
w=json.load(open(f'{T}/work/eboot/wrapped_csvfes.json',encoding='utf-8')); w.update(json.load(open(f'{M}/_skills_wrapped.json',encoding='utf-8')))
json.dump(w,open(f'{T}/work/eboot/wrapped_csvfes.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
print('wrapped records',len(w))
