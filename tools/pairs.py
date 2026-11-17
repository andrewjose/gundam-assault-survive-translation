import os,json,re,difflib,sys
sys.path.insert(0,'.')
from jpcount import jp
def toks(b,csv):
    if csv: 
        out=[]
        for line in b.split(b'\r\n'): out+= line.split(b',')
        return out
    return re.split(rb'\x00+',b)
pairs=[]
chg=json.load(open('v11_changed_fs.json'))
for nm in chg:
    e=os.path.splitext(nm)[1]
    if e not in ('.csv','.fes','.ark'): continue
    a=open('fs/'+nm,'rb').read();b=open('fs11/'+nm,'rb').read()
    ta=toks(a,e=='.csv');tb=toks(b,e=='.csv')
    sm=difflib.SequenceMatcher(None,ta,tb,autojunk=False)
    for op,i1,i2,j1,j2 in sm.get_opcodes():
        if op=='equal':continue
        A=b' | '.join(ta[i1:i2]);B=b' | '.join(tb[j1:j2])
        if not jp(A): continue
        pairs.append((nm,A.decode('cp932','replace'),B.decode('cp932','replace')))
json.dump(pairs,open('v11_pairs.json','w'),ensure_ascii=False,indent=0)
print(len(pairs))
