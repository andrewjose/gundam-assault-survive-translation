#!/usr/bin/env python3
"""Gundam Assault Survive (ULJS-00281) rebuild pipeline: replacement files -> new ISO (-> CHD).

  build.py iso  --base base.iso --out OUT.iso [--fs-dir D] [--gd-dir D] [--any-dir D]
                [--eboot ELF] [--mode fit|append] [--policy auto|keep] [--full-check] [--manifest M.json]
  build.py chd  IN.iso OUT.chd [--budget S]          (resumable; rerun until DONE)
  build.py chdverify IN.chd [--against IN.iso]
  build.py read --iso X.iso PATH [--out FILE]        (read a game path back through fileset/idx)
  build.py selftest-noop --base base.iso             (re-encode + rebuild all 1502 sets in memory; must be identical)

--fs-dir: files under it (data/...) replace that path in every fileset.dat set holding it.
--gd-dir: files replace gundam.dat entries (idx node + gundam.md5 updated).
--any-dir: each file goes to whichever archive(s) hold its path (both if both).
Base ISO is only read; output is written as OUT.part and renamed after verification.
"""
import argparse, hashlib, json, os, struct, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import fsmd5
import rai_enc, fileset_rebuild as FR, gdat, iso_write

BASE_MD5 = '7406e7f7b8ad4136583431bd94da759b'
RETAIL = {'/PSP_GAME/USRDIR/fileset.dat': '3d71b730ffb04ed0c2fec82eb7e590d9',
          '/PSP_GAME/USRDIR/gundam.idx': '3d4071f48be48620601733e8ecdfbb22',
          '/PSP_GAME/USRDIR/gundam.md5': 'ef7d9e51dac1422e6c4d30b1160296ab'}
U = '/PSP_GAME/USRDIR/'

def iso_files(iso):
    recs, vols, vs, fx = iso_write.tree(iso)
    return {p: (e, sz) for p, ro, e, sz, d in recs if not d}

def iso_read(iso, path, files=None, off=0, n=None):
    files = files or iso_files(iso); e, sz = files[path]
    n = sz - off if n is None else n; assert off + n <= sz
    with open(iso, 'rb') as f:
        f.seek(e * 2048 + off); return f.read(n)

def tree_files(d):
    out = {}
    if not d: return out
    for root, ds, fs in os.walk(d):
        for f in fs:
            full = os.path.join(root, f); rel = os.path.relpath(full, d).replace(os.sep, '/')
            out[rel] = open(full, 'rb').read()
    return out

def sfo_set_title(d, title):
    """same file size: rewrite the TITLE value inside its existing field."""
    d = bytearray(d); assert d[:4] == b'\0PSF'
    kt, dt, n = struct.unpack_from('<III', d, 8)
    for i in range(n):
        o = 20 + 16 * i; ko, fmt, ln, mx, do = struct.unpack_from('<HHIII', d, o)
        if bytes(d[kt + ko:d.index(b'\0', kt + ko)]) == b'TITLE':
            b = title.encode('utf-8') + b'\0'; assert len(b) <= mx
            d[dt + do:dt + do + mx] = b.ljust(mx, b'\0'); struct.pack_into('<I', d, o + 4, len(b))
            return bytes(d)
    raise SystemExit('PARAM.SFO has no TITLE')

def cmd_iso(a):
    t0 = time.time(); log = print
    files = iso_files(a.base)
    fs0 = iso_read(a.base, U + 'fileset.dat', files); idx0 = iso_read(a.base, U + 'gundam.idx', files)
    md50 = iso_read(a.base, U + 'gundam.md5', files)
    for p, b in ((U + 'fileset.dat', fs0), (U + 'gundam.idx', idx0), (U + 'gundam.md5', md50)):
        h = hashlib.md5(b).hexdigest()
        if h != RETAIL[p] and not a.any_base: sys.exit('%s MD5 %s is not retail (use --any-base to allow)' % (p, h))
    fsch = tree_files(a.fs_dir); gdch = tree_files(a.gd_dir)
    fs = FR.Fileset(fs0); fpaths = fs.paths(); g = gdat.Gidx(idx0, md50)
    for p, b in tree_files(a.any_dir).items():
        hit = False
        if p in fpaths: fsch[p] = b; hit = True
        if p in g.by_path: gdch[p] = b; hit = True
        if not hit: sys.exit('not in fileset.dat or gundam.idx: ' + p)
    log('changes: %d fileset paths, %d gundam.dat paths, eboot=%s' % (len(fsch), len(gdch), bool(a.eboot)))
    t = time.time()
    fs1, idx1, frep = FR.rebuild(fs0, idx0, fsch, FR.default_encoder(a.policy), mode=a.mode)
    log('fileset: %d sets rebuilt (%d in place, %d appended), %d -> %d bytes (%.1fs)' % (
        len(frep), sum(r[1] == 'in place' for r in frep), sum(r[1] == 'appended' for r in frep), len(fs0), len(fs1), time.time() - t))
    dat_e, dat_sz = files[U + 'gundam.dat']
    idx2, md52, runs, dat_sz2, grep = gdat.replace(idx1, md50, dat_sz, gdch, mode=a.mode)
    log('gundam.dat: %d files (%d in place, %d appended), size %d -> %d' % (
        len(grep), sum(r[1] == 'in place' for r in grep), sum(r[1] == 'appended' for r in grep), dat_sz, dat_sz2))
    wd = a.out + '.work'; os.makedirs(wd, exist_ok=True)
    specs = {}
    def put(name, data):
        p = os.path.join(wd, name); open(p + '.tmp', 'wb').write(data); os.replace(p + '.tmp', p); return p
    if fs1 != fs0:
        specs[U + 'fileset.dat'] = {'src': put('fileset.dat', fs1)}
        # per-set hash list the game checks installed data against (see fsmd5.py)
        specs[U + 'fileset.md5'] = {'src': put('fileset.md5', fsmd5.digests(fs1))}
    if idx2 != idx0: specs[U + 'gundam.idx'] = {'src': put('gundam.idx', idx2)}
    if md52 != md50: specs[U + 'gundam.md5'] = {'src': put('gundam.md5', md52)}
    if runs: specs[U + 'gundam.dat'] = {'size': dat_sz2, 'base': True, 'runs': runs}
    if a.eboot: specs['/PSP_GAME/SYSDIR/EBOOT.BIN'] = {'src': a.eboot}
    if a.sfo_title:
        specs['/PSP_GAME/PARAM.SFO'] = {'src': put('PARAM.SFO', sfo_set_title(iso_read(a.base, '/PSP_GAME/PARAM.SFO', files), a.sfo_title))}
    sha, place = iso_write.write_iso(a.base, a.out, specs, base_md5=None if a.skip_base_md5 else BASE_MD5, log=log)
    # ---- read-back through the new image
    nf = iso_files(a.out)
    fsN = iso_read(a.out, U + 'fileset.dat', nf); idxN = iso_read(a.out, U + 'gundam.idx', nf); md5N = iso_read(a.out, U + 'gundam.md5', nf)
    assert fsN == fs1 and idxN == idx2 and md5N == md52
    assert not fsmd5.mismatches(fsN, iso_read(a.out, U + 'fileset.md5', nf)), 'fileset.md5 stale'
    FN = FR.Fileset(fsN); PN = FN.paths(); nchk = 0
    for p, b in fsch.items():
        for i, k in PN[p]:
            d, _ = rai_enc.decode_block(FN.parse_set(i).blocks[k]); assert d == b, ('fileset readback', p); nchk += 1
    # mirror table in idx == fileset table
    it = FR.SetTable(idxN, struct.unpack_from('<I', idxN, 24)[0])
    assert all(x[2:] == y[2:] for x, y in zip(it.recs, FN.tab.recs)), 'idx mirror != fileset table'
    de, ds = nf[U + 'gundam.dat']; f = open(a.out, 'rb')
    def rd(o, n): assert o + n <= ds; f.seek(de * 2048 + o); return f.read(n)
    for p, b in gdch.items():
        assert gdat.read_file(rd, idxN, md5N, p) == b, ('gundam readback', p); nchk += 1
    if a.full_check:
        G = gdat.Gidx(idxN, md5N); bad = 0
        for k, (i, p) in enumerate(G.files):
            n = G.node(i)
            if hashlib.md5(rd(n[3], n[4])).digest() != bytes(G.md5[16 * k:16 * k + 16]): bad += 1
        assert bad == 0, '%d gundam.md5 mismatches' % bad
        nent = 0
        for i in range(FN.tab.n):
            s = FN.parse_set(i)
            for k in range(s.count):
                d, _ = rai_enc.decode_block(s.blocks[k]); assert len(d) == s.ents[k][2]; nent += 1
        log('full check: all %d gundam.md5 entries match, all %d fileset entries decode' % (len(G.files), nent))
    log('read-back OK: %d changed entries (all copies) through the new ISO' % nchk)
    man = {'base_md5': BASE_MD5, 'out': os.path.abspath(a.out), 'out_size': os.path.getsize(a.out),
           'files_sha1': sha, 'extents': place, 'fileset_sets': frep, 'gundam_dat': grep,
           'md5': {p: hashlib.md5(open(s['src'], 'rb').read()).hexdigest() for p, s in specs.items() if s.get('src')},
           'seconds': round(time.time() - t0, 1)}
    if a.manifest: json.dump(man, open(a.manifest, 'w'), indent=1)
    log('done in %.1fs' % (time.time() - t0))

def cmd_read(a):
    files = iso_files(a.iso); p = a.path.lstrip('/')
    fs = FR.Fileset(iso_read(a.iso, U + 'fileset.dat', files)); idx = iso_read(a.iso, U + 'gundam.idx', files)
    md5 = iso_read(a.iso, U + 'gundam.md5', files); out = []
    for i, k in fs.paths().get(p, []):
        out.append(('fileset set %s' % fs.setnames[i], rai_enc.decode_block(fs.parse_set(i).blocks[k])[0]))
    g = gdat.Gidx(idx, md5)
    if p in g.by_path:
        de, ds = files[U + 'gundam.dat']; f = open(a.iso, 'rb')
        out.append(('gundam.dat', gdat.read_file(lambda o, n: (f.seek(de * 2048 + o), f.read(n))[1], idx, md5, p)))
    for w, d in out: print('%-30s %8d bytes md5 %s' % (w, len(d), hashlib.md5(d).hexdigest()))
    if a.out and out: open(a.out, 'wb').write(out[0][1])

def cmd_selftest(a):
    files = iso_files(a.base); fs0 = iso_read(a.base, U + 'fileset.dat', files); idx0 = iso_read(a.base, U + 'gundam.idx', files)
    t = time.time()
    fs1, idx1, rep = FR.rebuild(fs0, idx0, {}, FR.default_encoder('auto'), force_sets=range(FR.Fileset(fs0).tab.n), reencode_all=True)
    print('re-encoded and rebuilt %d sets in %.1fs: fileset identical=%s idx identical=%s md5 %s' % (
        len(rep), time.time() - t, fs1 == fs0, idx1 == idx0, hashlib.md5(fs1).hexdigest()))
    sys.exit(0 if fs1 == fs0 and idx1 == idx0 else 1)

def main():
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest='cmd', required=True)
    p = sp.add_parser('iso'); p.add_argument('--base', required=True); p.add_argument('--out', required=True)
    p.add_argument('--fs-dir'); p.add_argument('--gd-dir'); p.add_argument('--any-dir'); p.add_argument('--eboot'); p.add_argument('--sfo-title', help='new PARAM.SFO TITLE (same field size)')
    p.add_argument('--mode', default='fit', choices=['fit', 'append']); p.add_argument('--policy', default='auto', choices=['auto', 'keep'])
    p.add_argument('--full-check', action='store_true'); p.add_argument('--manifest'); p.add_argument('--any-base', action='store_true')
    p.add_argument('--skip-base-md5', action='store_true')
    p = sp.add_parser('read'); p.add_argument('--iso', required=True); p.add_argument('path'); p.add_argument('--out')
    p = sp.add_parser('selftest-noop'); p.add_argument('--base', required=True)
    p = sp.add_parser('chd'); p.add_argument('iso'); p.add_argument('chd'); p.add_argument('--budget', default='150')
    p = sp.add_parser('chdverify'); p.add_argument('chd'); p.add_argument('--against')
    a = ap.parse_args()
    if a.cmd == 'iso': cmd_iso(a)
    elif a.cmd == 'read': cmd_read(a)
    elif a.cmd == 'selftest-noop': cmd_selftest(a)
    elif a.cmd == 'chd':
        sys.exit(subprocess.call([sys.executable, os.path.join(HERE, 'chd', 'iso2chd.py'), a.iso, a.chd, '--budget', a.budget]))
    elif a.cmd == 'chdverify':
        sys.exit(subprocess.call([sys.executable, os.path.join(HERE, 'chd', 'chdverify.py'), a.chd] + (['--against', a.against] if a.against else [])))

if __name__ == '__main__': main()
