"""ISO9660 writer for PSP UMD images: base ISO + replaced/grown files -> new ISO.
The base ISO is only read. Output is written to OUT.part and renamed when verified.

spec per ISO path: {'size': new_size, 'base': True|False, 'runs': [(file_offset, bytes)], 'src': path?}
  base=True: start from the file's original content (truncated/zero-extended to size), then runs.
  src: take the whole content from a local file instead (size = its size).
Placement: a file keeps its extent if the new size fits its old sector span. Otherwise, if
everything in the way is a file (moved files' old spans count as free) and those files are
smaller in total than this one, they are moved to the end of the image and this file grows in
place; else this file moves to the end. Directory records get new extent/size (both-endian),
the PVD volume space size is updated. Directories and path tables never move.
"""
import hashlib, os, struct, shutil, time
SEC = 2048; CH = 32 << 20
def nsec(n): return max(1, -(-n // SEC))

def descriptors(f):
    out = []; s = 16
    while True:
        f.seek(s * SEC); d = f.read(SEC)
        if d[1:6] != b'CD001': raise ValueError('not ISO9660 at sector %d' % s)
        out.append((s, d[0], d))
        if d[0] == 255: return out
        s += 1

def walk(f, root):
    ext = struct.unpack_from('<I', root, 2)[0]; size = struct.unpack_from('<I', root, 10)[0]
    stack = [('', ext, size)]; seen = set()
    while stack:
        pre, ext, size = stack.pop()
        if ext in seen: continue
        seen.add(ext); f.seek(ext * SEC); data = f.read(size); o = 0
        while o < len(data):
            L = data[o]
            if L == 0: o = (o // SEC + 1) * SEC; continue
            nl = data[o + 32]; raw = data[o + 33:o + 33 + nl]
            e = struct.unpack_from('<I', data, o + 2)[0]; sz = struct.unpack_from('<I', data, o + 10)[0]
            assert struct.unpack_from('>I', data, o + 6)[0] == e and struct.unpack_from('>I', data, o + 14)[0] == sz
            if raw not in (b'\0', b'\1'):
                path = pre + '/' + raw.decode('latin-1').split(';')[0]; isdir = bool(data[o + 25] & 2)
                yield path, ext * SEC + o, e, sz, isdir
                if isdir: stack.append((path, e, sz))
            o += L

def tree(path):
    with open(path, 'rb') as f:
        ds = descriptors(f); recs = []; vols = []; fixed = []
        for s, t, d in ds:
            fixed.append((s, 1))
            if t in (1, 2):
                vols.append(s * SEC); recs += list(walk(f, d[156:190]))
                pts = nsec(struct.unpack_from('<I', d, 132)[0])
                for off in (140, 144): fixed.append((struct.unpack_from('<I', d, off)[0], pts))
                for off in (148, 152): fixed.append((struct.unpack_from('>I', d, off)[0], pts))
        pvd = [d for s, t, d in ds if t == 1][0]
        volsize = struct.unpack_from('<I', pvd, 80)[0]
    return recs, vols, volsize, [x for x in fixed if x[0] > 0]

def _content(src_f, spec, old_ext, old_size):
    """yield (offset, chunk) of the file's new content, in order."""
    n = spec['size']
    if spec.get('src'):
        with open(spec['src'], 'rb') as g:
            o = 0
            while True:
                c = g.read(CH)
                if not c: return
                yield o, c; o += len(c)
    runs = sorted(spec.get('runs', []), key=lambda r: r[0])
    for o in range(0, n, CH):
        m = min(CH, n - o); buf = bytearray(m)
        if spec.get('base', True) and o < old_size:
            src_f.seek(old_ext * SEC + o); b = src_f.read(min(m, old_size - o)); buf[:len(b)] = b
        for ro, rb in runs:
            if ro < o + m and ro + len(rb) > o:
                a = max(ro, o); z = min(ro + len(rb), o + m); buf[a - o:z - o] = rb[a - ro:z - ro]
        yield o, bytes(buf)

def write_iso(base, out, specs, base_md5=None, log=print, verify=True):
    t0 = time.time()
    if base_md5:
        h = hashlib.md5()
        with open(base, 'rb') as f:
            for c in iter(lambda: f.read(CH), b''): h.update(c)
        assert h.hexdigest() == base_md5, ('base ISO MD5', h.hexdigest())
    recs, vols, volsize, fixed = tree(base)
    files = {p: (ro, e, sz) for p, ro, e, sz, d in recs if not d}
    for p, sp in specs.items():
        assert p in files, p
        if sp.get('src'): sp['size'] = os.path.getsize(sp['src'])
        if sp.get('runs'): assert max(o + len(b) for o, b in sp['runs']) <= sp['size'], p
    src_size = os.path.getsize(base)
    end = max(volsize, -(-src_size // SEC))
    occ = [(e, nsec(sz), p) for p, (ro, e, sz) in files.items()] + \
          [(e, nsec(sz), '<dir>') for p, ro, e, sz, d in recs if d] + [(s, n, '<fixed>') for s, n in fixed]
    for e, n, p in occ: end = max(end, e + n)
    specs = {p: dict(s) for p, s in specs.items()}
    move = set(); place = {}
    for p in sorted(specs, key=lambda p: files[p][1]):
        if p in move: continue
        ro, e, sz = files[p]; need = nsec(specs[p]['size'])
        if need <= nsec(sz): continue
        a0, a1 = e + nsec(sz), e + need
        block = [(be, bn, bp) for be, bn, bp in occ if bp != p and be < a1 and be + bn > a0 and bp not in move]
        if any(bp.startswith('<') for _, _, bp in block): move.add(p); continue
        cost = sum(files[bp][2] for _, _, bp in block)
        if cost < specs[p]['size']:
            for _, _, bp in block:
                move.add(bp); specs.setdefault(bp, {'size': files[bp][2], 'base': True, 'runs': []})
        else: move.add(p)
    for p, sp in specs.items():
        if p not in move: end = max(end, files[p][1] + nsec(sp['size']))
    for p in sorted(move, key=lambda p: files[p][1]):
        place[p] = end; end += nsec(specs[p]['size'])
    for p in specs:
        place.setdefault(p, files[p][1])
    part = out + '.part'
    with open(base, 'rb') as fi, open(part, 'wb') as fo:
        for c in iter(lambda: fi.read(CH), b''): fo.write(c)
        fo.truncate(max(end * SEC, src_size))
    sha = {}
    with open(base, 'rb') as fi, open(part, 'r+b') as fo:
        for p in sorted(specs, key=lambda p: p not in move):
            ro, e, sz = files[p]; sp = specs[p]; dst = place[p] * SEC; h = hashlib.sha1(); n = 0
            for o, c in _content(fi, sp, e, sz):
                fo.seek(dst + o); fo.write(c); h.update(c); n += len(c)
            assert n == sp['size'], (p, n, sp['size'])
            zend = (nsec(sz) if place[p] == e else 0) * SEC
            zend = max(zend, nsec(n) * SEC)
            if zend > n: fo.seek(dst + n); fo.write(bytes(zend - n))
            sha[p] = h.hexdigest()
            log('  %-34s ext %6d -> %6d  size %10d -> %10d%s' % (p, e, place[p], sz, n, '  (moved)' if p in move else ''))
        for p in specs:
            ro = files[p][0]; fo.seek(ro + 2)
            fo.write(struct.pack('<I', place[p]) + struct.pack('>I', place[p]) +
                     struct.pack('<I', specs[p]['size']) + struct.pack('>I', specs[p]['size']))
        vs = max(end, -(-src_size // SEC))
        for vo in vols:
            fo.seek(vo + 80); fo.write(struct.pack('<I', vs) + struct.pack('>I', vs))
    if verify: verify_iso(part, sha, log)
    os.replace(part, out)
    log('wrote %s (%d bytes, %.1fs)' % (out, os.path.getsize(out), time.time() - t0))
    return sha, place

def verify_iso(path, sha, log=print):
    """Re-read the image through its own directory records: sizes, extents in range, no overlaps,
    SHA-1 of every written file; plus a pycdlib open if available."""
    recs, vols, volsize, fixed = tree(path)
    assert volsize * SEC == os.path.getsize(path), (volsize, os.path.getsize(path))
    spans = sorted((e, nsec(sz), p) for p, ro, e, sz, d in recs if sz)
    for (e1, n1, p1), (e2, n2, p2) in zip(spans, spans[1:]):
        assert e1 + n1 <= e2, ('overlap', p1, p2)
    assert spans[-1][0] + spans[-1][1] <= volsize
    files = {p: (e, sz) for p, ro, e, sz, d in recs if not d}
    with open(path, 'rb') as f:
        for p, want in sha.items():
            e, sz = files[p]; f.seek(e * SEC); h = hashlib.sha1(); n = sz
            while n:
                c = f.read(min(n, CH)); h.update(c); n -= len(c)
            assert h.hexdigest() == want, ('sha1', p)
    try:
        import pycdlib
        iso = pycdlib.PyCdlib(); iso.open(path)
        for p in sha:
            r = iso.get_record(iso_path=p)
            assert (r.extent_location(), r.get_data_length()) == files[p], p
        iso.close(); log('  pycdlib: opened, records agree')
    except ImportError:
        log('  pycdlib not installed; skipped')
    log('  verified %d files (sha1), %d records, no overlaps, volume %d sectors' % (len(sha), len(recs), volsize))
