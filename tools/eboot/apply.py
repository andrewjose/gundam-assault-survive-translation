"""Apply one or more patch JSON files to a file, asserting original bytes.
usage: apply.py IN OUT patches1.json [patches2.json ...]
JSON: list of {file_off, orig_hex, new_hex, note}  or  {"patches":[...], ...}"""
import sys, json, hashlib
def apply(data, plist, check_overlap=True):
    seen=[]
    for p in plist:
        o=p['file_off']; a=bytes.fromhex(p['orig_hex']); b=bytes.fromhex(p['new_hex'])
        assert len(a)==len(b), p.get('note')
        cur=bytes(data[o:o+len(a)])
        if cur==b: continue                      # already applied (idempotent)
        assert cur==a, 'orig mismatch at 0x%x (%s): have %s want %s'%(o,p.get('note'),cur.hex(),a.hex())
        if check_overlap:
            for s,e in seen: assert not (o<e and s<o+len(b)), 'overlap at 0x%x'%o
        seen.append((o,o+len(b))); data[o:o+len(b)]=b
    return data
if __name__=='__main__':
    src,dst=sys.argv[1],sys.argv[2]
    d=bytearray(open(src,'rb').read()); n=len(d)
    for f in sys.argv[3:]:
        j=json.load(open(f)); pl=j['patches'] if isinstance(j,dict) else j
        apply(d,pl); print('applied',f,len(pl))
    assert len(d)==n
    open(dst,'wb').write(d); print(dst,'sha1',hashlib.sha1(d).hexdigest())
