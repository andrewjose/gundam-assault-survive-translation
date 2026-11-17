"""Audit: translated EBOOT strings that the code COMPARES or INDEXES (bug class of issues #15/#23/#21/#6).
usage: key_audit.py [--report work/eboot/EBOOT_en.BIN.report.json] [--tsv work/eboot/key_audit.tsv]
Static, on the ORIGINAL EBOOT (orig VAs = eb ids):
 A) compare sites: every call to strcmp 0x2a6130 / strncmp 0x2a62e8 / memcmp 0x2a4274 and the CSV lookups
    0x4949c (category) / 0x478ec (column index) / 0x481e8 (cell str) / 0x48160 (cell int) (+ wrappers found
    automatically: functions that pass their own a0..a3 into one of these). Each string argument is back-sliced
    (straight-line, from the enclosing function start) to a constant string, a pointer-table entry, or an indexed
    pointer table (base + i*4) -> all strings the table points at.
 B) char-indexed reads: code refs (lo16) to a string followed within 16 instructions by address arithmetic on that
    register and a lbu/lhu/lb/lh through it (per-character table access, like the full-width digit tables).
Output rows: kind, call/where, func, eb id, status (translated / keep_jp / jp), jp, en."""
import sys, os, json, struct, collections, argparse
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import eb
B = os.path.abspath(os.path.join(HERE, '../..'))
CMP = {0x2a6130: ('strcmp', ('a0', 'a1')), 0x2a62e8: ('strncmp', ('a0', 'a1')), 0x2a4274: ('memcmp', ('a0', 'a1')),
       0x4949c: ('csv_category', ('a1',)), 0x478ec: ('csv_column', ('a1',)), 0x481e8: ('csv_cell_str', ('a1',)),
       0x48160: ('csv_cell_int', ('a1',))}
ARGS = ('a0', 'a1', 'a2', 'a3')
CLOB = {'v0', 'v1', 'a0', 'a1', 'a2', 'a3', 't0', 't1', 't2', 't3', 't4', 't5', 't6', 't7', 't8', 't9', 'at', 'ra'}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--report', default=B + '/work/eboot/EBOOT_en.BIN.report.json')
    ap.add_argument('--tsv', default=B + '/work/eboot/key_audit.tsv'); a = ap.parse_args()
    d = eb.load(eb.ORIG)
    import capstone
    md = capstone.Cs(capstone.CS_ARCH_MIPS, capstone.CS_MODE_MIPS32 + capstone.CS_MODE_LITTLE_ENDIAN); md.skipdata = True
    text_hi = 0x2d0000
    ins = {}
    raw = bytes(d[eb.v2o(0):eb.v2o(text_hi)])
    for i in md.disasm_lite(raw, 0):
        ins[i[0]] = (i[2], [o.strip().lstrip('$') for o in i[3].split(',')] if i[3] else [])
    R = eb.refs(d); lo = {r['where']: r['target'] for r in R if r['kind'] == 'lo16'}
    w32 = {r['where']: r['target'] for r in R if r['kind'] == 'w32'}
    # function starts = jal targets
    starts = set()
    for va, (m, o) in ins.items():
        if m == 'jal': starts.add(int(o[0], 16))
    st_sorted = sorted(starts)
    import bisect
    def fstart(va):
        k = bisect.bisect_right(st_sorted, va) - 1; return st_sorted[k] if k >= 0 else 0
    def resolve(va, reg, stop, depth=0, skip=None):
        """value of reg just before executing va (backwards straight-line until stop)"""
        if depth > 12: return None
        p = va - 4
        while p >= stop and va - p < 1600:
            m, o = ins.get(p, ('?', []))
            if p == skip: p -= 4; continue
            if m in ('jal', 'jalr') and reg in CLOB:
                return ('ret', o[0] if o else '?') if reg == 'v0' else None
            if o and o[0] == reg and m not in ('sw', 'sh', 'sb', 'swc1', 'beq', 'bne', 'beql', 'bnel', 'bnez', 'beqz', 'jr', 'j', 'jal', 'blez', 'bgtz', 'bltz', 'bgez', 'bnezl', 'beqzl', 'mtc1'):
                if p in lo:
                    if m == 'lw': return ('ptr', lo[p])          # lw r, %lo(x)(base) -> pointer read from x
                    if m == 'addiu':
                        b = resolve(p, o[1], stop, depth + 1)
                        return ('idx', lo[p]) if b and b[0] in ('idxreg',) else ('const', lo[p])
                    return ('const', lo[p])
                if m == 'lui': return ('lui', int(o[1], 16))
                if m == 'move' or (m in ('addu', 'or') and len(o) == 3 and 'zero' in o[1:]):
                    s = o[1] if m == 'move' else [x for x in o[1:] if x != 'zero'][0]
                    return resolve(p, s, stop, depth + 1)
                if m == 'addiu':
                    b = resolve(p, o[1], stop, depth + 1); imm = int(o[2], 16) if o[2].lstrip('-').startswith('0x') else int(o[2])
                    if b and b[0] in ('const', 'tbl'): return (b[0], b[1] + imm)
                    return None
                if m == 'addu':
                    for x, y in ((o[1], o[2]), (o[2], o[1])):
                        b = resolve(p, x, stop, depth + 1)
                        if b and b[0] in ('const',): return ('tbl', b[1])
                        if b and b[0] == 'idx': return ('tbl', b[1])
                    return ('idxreg', None)
                if m == 'lw':
                    off_s, base = o[1].split('(')
                    off = 0 if not off_s else (int(off_s, 16) if off_s.lstrip('-').startswith('0x') else int(off_s))
                    b = resolve(p, base.rstrip(')').lstrip('$'), stop, depth + 1)
                    if b and b[0] == 'const': return ('ptr', b[1] + off)
                    if b and b[0] == 'tbl': return ('tblptr', b[1] + off)
                    return None
                return None
            p -= 4
        if reg in ARGS: return ('arg', reg)
        return None
    # wrappers (fixpoint)
    cmpf = dict(CMP)
    for it in range(4):
        new = {}
        for va, (m, o) in ins.items():
            if m != 'jal': continue
            t = int(o[0], 16)
            if t not in cmpf: continue
            fs = fstart(va)
            for reg in cmpf[t][1]:
                r = resolve(va + 8, reg, fs, skip=va)   # include delay slot
                if r and r[0] == 'arg' and fs not in cmpf and fs not in CMP:
                    new.setdefault(fs, ('wrap(%s)' % cmpf[t][0], set()))[1].add(r[1])
        added = {k: (v[0], tuple(sorted(v[1]))) for k, v in new.items() if k not in cmpf}
        if not added: break
        cmpf.update(added)
    # translated set
    rep = json.load(open(a.report)); tr = {}
    for x in rep['items']:
        if x.get('how') in ('inplace', 'relocated'): tr[int(x['id'][3:], 16)] = x['id']
    inv = {int(x['id'][3:], 16): x for x in json.load(open(B + '/work/tl/eboot_strings.json'))}
    if os.path.exists(B + '/work/tl/eboot_strings_extra.json'):
        for x in json.load(open(B + '/work/tl/eboot_strings_extra.json')): inv.setdefault(int(x['id'][3:], 16), x)
    keep = {l.split('\t')[0] for l in open(B + '/work/tl/merge/keep_jp.tsv', encoding='utf-8') if l.strip() and not l.startswith('#')}
    en = {}
    for f in (B + '/work/tl/merge/tr_eboot.json', B + '/work/tl/merge/tr_eboot_records.json', HERE + '/eboot_overrides.json'):
        if os.path.exists(f): en.update(json.load(open(f)))
    def table_strings(base, n=256):
        out = []; p = base
        while p in w32 and len(out) < n: out.append(w32[p]); p += 4
        return out
    def status(va):
        i = 'eb:%x' % va
        return 'keep_jp' if i in keep else ('TRANSLATED' if va in tr else ('jp' if va in inv else 'not-in-inv'))
    rows = []
    def add(kind, where, fn, va, how):
        x = inv.get(va); i = 'eb:%x' % va
        rows.append([kind, '%x' % where, fn, i, status(va), how, (x or {}).get('jp', eb.cstr(d, va).decode('cp932', 'replace') if 0 < va < 0x39d930 else ''), en.get(i, '')])
    for va, (m, o) in sorted(ins.items()):
        if m != 'jal': continue
        t = int(o[0], 16)
        if t not in cmpf: continue
        fs = fstart(va); name = cmpf[t][0]
        for reg in cmpf[t][1]:
            r = resolve(va + 8, reg, fs, skip=va)
            if not r: continue
            if r[0] == 'const': add('cmp:' + name, va, '%x' % fs, r[1], 'const ' + reg)
            elif r[0] == 'ptr':
                p = r[1]; tgt = w32.get(p)
                if tgt is not None: add('cmp:' + name, va, '%x' % fs, tgt, 'ptr@%x %s' % (p, reg))
            elif r[0] == 'tblptr':
                for k, s in enumerate(table_strings(r[1])): add('cmp:' + name, va, '%x' % fs, s, 'table %x[%d] %s' % (r[1], k, reg))
    # B) char-indexed reads of strings
    for where, tgt in lo.items():
        if tgt not in inv or where not in ins: continue
        m, o = ins[where]
        if m != 'addiu': continue
        r = o[0]; regs = {r}; arith = False
        for k in range(1, 17):
            q = where + 4 * k; mm, oo = ins.get(q, ('?', []))
            if not oo: continue
            if mm in ('jal', 'jalr', 'jr', 'j'): break
            if mm in ('addu', 'subu') and any(x in regs for x in oo[1:]): regs.add(oo[0]); arith = True; continue
            if mm in ('lbu', 'lhu', 'lb', 'lh') and '(' in oo[1]:
                base = oo[1].split('(')[1].rstrip(')').lstrip('$')
                if base in regs and (arith or base == r):
                    add('index:' + mm, where, '%x' % fstart(where), tgt, ('computed' if arith else 'fixed') + ' ' + oo[1]); break
            if oo[0] in regs and mm not in ('sw', 'sh', 'sb') and not (mm in ('addu', 'subu')): regs.discard(oo[0])
    seen = set(); out = []
    for r in rows:
        k = (r[0], r[1], r[3])
        if k in seen: continue
        seen.add(k); out.append(r)
    with open(a.tsv, 'w', encoding='utf-8') as f:
        f.write('kind\twhere\tfunc\tid\tstatus\thow\tjp\ten\n')
        for r in out: f.write('\t'.join(str(x).replace('\t', ' ').replace('\n', '\\n') for x in r) + '\n')
    c = collections.Counter((r[0].split(':')[0], r[4]) for r in out)
    print('compare functions:', len(cmpf), '(%d wrappers)' % (len(cmpf) - len(CMP)))
    for k, v in sorted(c.items()): print(k, v)
    print('TRANSLATED hits:')
    for r in out:
        if r[4] == 'TRANSLATED': print('  ' + ' | '.join(r))
if __name__ == '__main__': main()
