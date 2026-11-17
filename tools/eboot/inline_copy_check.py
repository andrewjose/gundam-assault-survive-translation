"""Find compiler-inlined fixed-length copies of EBOOT strings (lwl/lwr/lbu/lhu/lb/lh at constant offsets from a
string address, as in 0x22660c 'eb:3951b8' or the default pilot name eb:3963fc) and check the English fits:
copied length L = highest byte read + 1 (in the JP the last copied byte is the NUL), so English needs len+1 <= L.
usage: inline_copy_check.py [EBOOT_en.BIN] [--tsv work/eboot/inline_copy_check.tsv]   exit 1 on a problem."""
import sys, os, json, capstone
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import eb
B = os.path.abspath(os.path.join(HERE, '../..'))
def main():
    args = sys.argv[1:]; tsv = B + '/work/eboot/inline_copy_check.tsv'
    if '--tsv' in args: i = args.index('--tsv'); tsv = args[i + 1]; del args[i:i + 2]
    enp = args[0] if args else B + '/work/eboot/EBOOT_en.BIN'
    d = eb.load(eb.ORIG); e = eb.load(enp)
    md = capstone.Cs(capstone.CS_ARCH_MIPS, capstone.CS_MODE_MIPS32 + capstone.CS_MODE_LITTLE_ENDIAN); md.skipdata = True
    ins = {a: (m, [o.strip().lstrip('$') for o in s.split(',')] if s else []) for a, _, m, s in md.disasm_lite(bytes(d[eb.v2o(0):eb.v2o(0x2d0000)]), 0)}
    R = eb.refs(d); lo = [r for r in R if r['kind'] == 'lo16']
    rep = json.load(open(enp + '.report.json')); how = {x['id']: x.get('how') for x in rep['items']}
    TR = {}
    for f in (B + '/work/tl/merge/tr_eboot.json', B + '/work/tl/merge/tr_eboot_records.json', HERE + '/eboot_overrides.json'):
        if os.path.exists(f): TR.update(json.load(open(f)))
    inv = {int(x['id'][3:], 16): x for x in json.load(open(B + '/work/tl/eboot_strings.json'))}
    def off(s): s = s.split('(')[0]; return 0 if not s else int(s, 16) if s.lstrip('-').startswith('0x') else int(s)
    LD = {'lwl': (-3, 0), 'lwr': (0, 3), 'lbu': (0, 0), 'lb': (0, 0), 'lhu': (0, 1), 'lh': (0, 1), 'lw': (0, 3)}
    rows = []; bad = 0
    byref = {}
    for r in lo:
        t = r['target']
        if t not in inv: continue
        w = r['where']; m, o = ins.get(w, ('?', []))
        reads = []; loops = []
        if m in LD: reads.append(off(o[1]) - off(o[1]))     # the instruction itself reads at the string start
        if m == 'addiu' or m in LD:
            base = o[0] if m == 'addiu' else None
            if m in LD:   # lwr a0, %lo(s)(v0): find the companion register that holds s (addiu v1, v0, %lo(s) nearby)
                pass
            for k in range(1, 64):
                q = w + 4 * k; mm, oo = ins.get(q, ('?', []))
                if mm in ('jal', 'jalr', 'jr'): break
                if base and mm == 'addiu' and len(oo) == 3 and oo[1] == base and oo[0] != base:
                    loops.append(int(oo[2], 16) if oo[2].lstrip('-').startswith('0x') else int(oo[2]))   # end pointer of a block-copy loop
                if oo and base and oo[0] == base and mm not in ('sw', 'sh', 'sb', 'swl', 'swr'): break   # base redefined / advanced
                if q == w or mm not in LD or len(oo) < 2 or '(' not in oo[1]: continue
                b = oo[1].split('(')[1].rstrip(')').lstrip('$')
                if base and b == base and k > 0:
                    lo_, hi_ = LD[mm]; reads.append(off(oo[1]) + hi_)
        if m in LD: reads.append(LD[m][1])
        if not reads or (m == 'lw'): continue
        byref.setdefault(t, []).append((w, max(reads + [x - 1 for x in loops]) + 1, bool(loops)))
    for t, lst in sorted(byref.items()):
        L = max(x[1] for x in lst); x = inv[t]; lp = any(x_[2] for x_ in lst)
        if L < 2: continue
        # English as stored now: follow the patched lo16 of the first ref
        i = 'eb:%x' % t
        en = eb.cstr(e, t) if how.get(i) == 'inplace' else (TR[i].encode('cp932') if how.get(i) == 'relocated' else x['jp'].encode('cp932'))
        jp = x['jp']; jl = len(jp.encode('cp932'))
        if en == jp.encode('cp932'): continue          # untranslated / kept JP: nothing to check
        if lp: st = 'LOOP-OK' if len(en) + 1 <= jl + 1 else 'LOOP-BAD'   # block copy of a char[] initializer: copies sizeof(JP) bytes (verified 0x24b8a0: 0x60+7 = 103)
        elif L >= jl + 1: st = 'OK' if len(en) + 1 <= L else 'BAD'      # JP copy includes the NUL
        else: st = 'REVIEW'                                            # JP copies a fixed prefix (no NUL): any change is truncated
        ok = st == 'OK'
        rows.append((st, 'eb:%x' % t, ','.join('%x' % a for a, *_ in lst), L, jl + 1, len(en) + 1, jp, en.decode('cp932', 'replace')))
        bad += st in ('BAD', 'LOOP-BAD')
    with open(tsv, 'w', encoding='utf-8') as f:
        f.write('status\tid\tcode\tcopy_len\tjp_len+1\ten_len+1\tjp\ten\n')
        for r in rows: f.write('\t'.join(map(str, r)) + '\n')
    for r in rows: print(*r, sep=' | ')
    print('%d inline copies, %d BAD' % (len(rows), bad)); sys.exit(1 if bad else 0)
if __name__ == '__main__': main()
