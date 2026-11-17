"""Translations for the record-table strings (playtest v0.3 #17) -> work/tl/merge/tr_eboot_records.json
Inputs: work/tl/eboot_strings_extra.json (strings_inv_extra.py), work/tl/glossary.csv.
Rule: one JP = one EN. Mission-table names take the glossary English (mission_title row first, else any row for the same
JP, e.g. event/map/unit); 'X EX' = glossary(X) + ' EX'. Names with no glossary row are in MANUAL_H below.
Also enforces glossary consistency for mission-table entries already in eboot_strings.json (FIX)."""
import os,sys,json,csv,re,collections,hashlib
GAS_TL=os.path.expanduser(os.environ.get('GAS_TL',os.path.join(os.path.dirname(os.path.abspath(__file__)),*(['..']*2))))
B=GAS_TL
# keys: sha1 of the Japanese name's cp932 bytes (the public repo carries no Japanese text)
MANUAL_H={
 '0da5a191cf69c096509d573adbeed32c31bdc457': "Egami's Test Mission",
 '5d82215d7ac0cd5d10c20b7ef0553774afecd59f': "Kitazume's Test Mission",
 '0b2e3e70517dc275ec38ad38db3549f38e6f1a44': 'Zaku II (Ground)',
 '66fb929878a452cf0e622c717ccddd9939a101e4': 'Zaku II (Space)',
 'd5e442ad30e23196e0fd9ba58bc51ae2afbcdb3e': 'Argama (Ground)',
 '68a479882aa71f8ec3de6326bbf4978b089a8d69': 'Argama (Space)',
 'cd4f4a31080bfb6d26352c02dc4d6e4f04858b7f': 'TEST1 (Tanaka)',
 'b5084a10693e9e7ed7da7761da2cca98cc9de42a': 'Rookie Soldier',
 '91f7505a1717e62889d49b007317f7a6b3c19967': 'Veteran Soldier',
 'eefccdc7c875bdabda6dd0e62131fd6b440fc1e2': 'Ace Marksman',
 'e39c84912a0df7c11ae2f773af74d268bf8f44c8': 'Melee Master',
 'f45f0f3c764f9f0d59b3a600ab8c6bb6b9dc821a': 'Escape Artist',
 '5fa4a6be2d5cc1e82b31c0b22de5db2e0edd45ef': 'Ironclad Defender',
 'e613d545509487736891dbbf977274929c5a07f2': 'Custom Pilot Male Voice',
 '6a921ca0473792a082538673591ca63c16d89519': 'Custom Pilot Female Voice',
 'f7f4d6a6f118d69d7d8da48477308d3f4b3601a1': 'Arms Grunt (No Attack)',
}
ARMS={'\u6c4e\u7528':'General','\u5c04\u6483\u5c02\u9580':'Pure Ranged','\u683c\u95d8\u5c02\u9580':'Pure Melee','\u5c04\u6483\u50be\u5411':'Ranged-lean','\u683c\u95d8\u50be\u5411':'Melee-lean'}
FIX={'eb:2f0564':'\u30ac\u30f3\u30c0\u30e0\u9e75\u7372\u4f5c\u6226 EX'}   # existing 'Gundam Capture Operation EX' -> same EN as its base mission
def main():
    ex=json.load(open(B+'/work/tl/eboot_strings_extra.json'))
    inv={x['id']:x for x in json.load(open(B+'/work/tl/eboot_strings.json'))}
    G=collections.defaultdict(list)
    for r in csv.DictReader(open(B+'/work/tl/glossary.csv',encoding='utf-8')):
        if r['jp'] and r['en']: G[r['jp']].append(r)
    def gl(jp):
        rs=G.get(jp)
        if not rs: return None
        mt=[r for r in rs if r['category']=='mission_title']
        return (mt or rs)[0]['en']
    def tr(jp,table):
        h=hashlib.sha1(jp.encode('cp932')).hexdigest()
        if h in MANUAL_H: return MANUAL_H[h],'manual'
        m=re.fullmatch('Arms\u96d1\u9b5a\u7528_(\\w+?)Lv(\\d)_\u653bLv(\\d)',jp)
        if m: return 'Arms Grunt %s L%s A%s'%(ARMS[m.group(1)],m.group(2),m.group(3)),'manual'
        e=gl(jp)
        if e: return e,'glossary'
        if jp.endswith(' EX') and gl(jp[:-3]): return gl(jp[:-3])+' EX','glossary+EX'
        return None,None
    out={}; how=collections.Counter(); todo=[]
    for x in ex:
        if x['displayed']=='no': continue
        e,h=tr(x['jp'],x['extra']['table'])
        if e is None: todo.append(x); continue
        b=len(e.encode('cp932'))
        assert b+1<=x['slot_bytes'],(x['id'],e,b,x['slot_bytes'])
        out[x['id']]=e; how[h]+=1
    for k,jp in FIX.items():
        assert inv[k]['jp']==jp; out[k],_=tr(jp,'mission')
    json.dump(out,open(B+'/work/tl/merge/tr_eboot_records.json','w'),ensure_ascii=False,indent=0)
    print(len(out),dict(how),'untranslated',[(x['id'],x['jp']) for x in todo])
if __name__=='__main__': main()
