#!/usr/bin/env python3
"""Build gate (v0.6.5): the truncated title card of v0.6.4 must never ship again.
usage: gate.py TOOLS_DIR OUT.iso STAGE_DIR IMG_OUT_DIR [--expected images_expected.json]
Checks: (1) every GIM in IMG_OUT_DIR/data and STAGE_DIR has header size == file length;
(2) every staged picture/ARK is byte-identical to its source in IMG_OUT_DIR, and none is missing;
(3) every staged file, re-read from the finished ISO (every fileset.dat copy and gundam.dat), has the same SHA-1."""
import hashlib, os, struct, sys
tools, iso, stage, img = sys.argv[1:5]
sys.path.insert(0, tools); sys.path.insert(0, os.path.join(tools, 'build'))
import build, fileset_rebuild as FR, gdat, rai_enc
bad = []
def files(d):
    return {os.path.relpath(os.path.join(r, f), d).replace(os.sep, '/'): os.path.join(r, f)
            for r, _, fs in os.walk(d) for f in fs}
def gim_ok(b):
    return b[:11] == b'MIG.00.1PSP' and struct.unpack_from('<I', b, 0x14)[0] + 16 == len(b)
src = {p: f for p, f in files(img).items() if p.startswith('data/') and p.endswith(('.gim', '.ark'))}
st = files(stage)
for label, d in (('source', src), ('staged', st)):
    for p, f in d.items():
        if p.endswith('.gim') and not gim_ok(open(f, 'rb').read()): bad.append('%s GIM size/header wrong: %s' % (label, p))
for p, f in src.items():
    if p not in st: bad.append('not staged: ' + p)
    elif open(f, 'rb').read() != open(st[p], 'rb').read(): bad.append('staged copy differs from source: ' + p)
U = '/PSP_GAME/USRDIR/'
F = FR.Fileset(build.iso_read(iso, U + 'fileset.dat')); P = F.paths()
idx = build.iso_read(iso, U + 'gundam.idx'); md5 = build.iso_read(iso, U + 'gundam.md5')
nf = build.iso_files(iso); de, ds = nf[U + 'gundam.dat']; fh = open(iso, 'rb')
G = gdat.Gidx(idx, md5)
def rd(o, n): fh.seek(de * 2048 + o); return fh.read(n)
n = 0
for p, f in st.items():
    want = hashlib.sha1(open(f, 'rb').read()).hexdigest(); got = []
    for i, k in P.get(p, []): got.append(rai_enc.decode_block(F.parse_set(i).blocks[k])[0])
    if p in G.by_path: got.append(gdat.read_file(rd, idx, md5, p))
    if not got: bad.append('not found in ISO: ' + p)
    for d in got:
        n += 1
        if hashlib.sha1(d).hexdigest() != want: bad.append('ISO copy differs: ' + p)
for b in bad[:40]: print('GATE', b)
print('gate: %d staged files, %d ISO copies compared, %d source pictures; %s' % (len(st), n, len(src), 'FAIL (%d)' % len(bad) if bad else 'OK'))
sys.exit(1 if bad else 0)
