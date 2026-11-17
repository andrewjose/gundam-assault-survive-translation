"""gundam.dat / gundam.idx / gundam.md5 handling (Gundam Assault Survive, ULJS-00281).

gundam.idx (verified 2026-11-16): 'PIDX0' header, u32s at 0x08 = [2, 0x70 nodes, 17488 nodes, 1,
  0x667f0 fileset set-table mirror, 0x8cd4, 0x6f4c4 strings, 0x5dbd]. Nodes 24 B:
  dir (1, name_off, child_count, first_child, 0, 0) / file (0, name_off, 0, dat_offset, size, 0).
gundam.dat: plain (not RAI-wrapped) file bodies, sector-aligned, contiguous, zero-padded.
gundam.md5: 16-byte MD5 of each file body, in depth-first node-walk order (17,347 files; verified all).
"""
import hashlib, struct
SEC = 2048
def asec(x): return (x + SEC - 1) // SEC * SEC

class Gidx:
    def __init__(s, idx, md5):
        s.idx = bytearray(idx); s.md5 = bytearray(md5)
        assert s.idx[:5] == b'PIDX0'
        s.hdr = struct.unpack_from('<9I', s.idx, 8)
        s.no, s.nn, s.st = s.hdr[1], s.hdr[2], s.hdr[6]
        s.files = list(s._walk(0, ''))            # [(node_index, path)] in md5 order
        assert len(s.md5) == 16 * len(s.files), (len(s.md5), len(s.files))
        s.by_path = {p.lstrip('/'): k for k, (i, p) in enumerate(s.files)}
    def node(s, i): return list(struct.unpack_from('<6I', s.idx, s.no + 24 * i))
    def name(s, o): return s.idx[s.st + o:s.idx.index(b'\0', s.st + o)].decode('latin1')
    def _walk(s, i, pre):
        n = s.node(i); nm = pre + '/' + s.name(n[1])
        if n[0] == 1:
            for c in range(n[3], n[3] + n[2]): yield from s._walk(c, nm)
        else:
            yield i, nm
    def entry(s, path):
        k = s.by_path[path.lstrip('/')]; i = s.files[k][0]; return k, i, s.node(i)

def replace(idx, md5, dat_size, changes, mode='fit'):
    """changes {path: bytes}. Returns (new_idx, new_md5, runs[(dat_offset, bytes)], new_dat_size, report).
    'fit': stays in place if it fits the file's old sector span (and the span is not shared),
    else appended at the (sector-aligned) end of gundam.dat. 'append': always append."""
    g = Gidx(idx, md5)
    offs = sorted(set(g.node(i)[3] for i, p in g.files) | {asec(dat_size)})
    nxt = {o: offs[j + 1] for j, o in enumerate(offs[:-1])}
    share = {}
    for i, p in g.files:
        n = g.node(i)
        if n[4]: share[n[3]] = share.get(n[3], 0) + 1
    end = asec(dat_size); runs = []; report = []
    for path in sorted(changes):
        data = bytes(changes[path])
        k, i, n = g.entry(path)
        assert n[0] == 0 and n[2] == 0 and n[5] == 0, n
        span = nxt[n[3]] - n[3]
        if share.get(n[3], 0) - (1 if n[4] else 0) > 0: span = 0     # another live file starts here
        if mode == 'fit' and len(data) <= span and (n[4] or len(data) == 0):
            off = n[3]; runs.append((off, data + bytes(asec(max(len(data), n[4])) - len(data))))
            where = 'in place'
        else:
            off = end; runs.append((off, data + bytes(asec(len(data)) - len(data)))); end += asec(len(data))
            where = 'appended'
        o = g.no + 24 * i
        assert list(struct.unpack_from('<6I', g.idx, o)) == n
        struct.pack_into('<II', g.idx, o + 12, off, len(data))
        g.md5[16 * k:16 * k + 16] = hashlib.md5(data).digest()
        report.append((path, where, n[3], n[4], off, len(data)))
    new_size = max([dat_size] + [o + len(b) for o, b in runs])
    return bytes(g.idx), bytes(g.md5), runs, new_size, report

def read_file(dat_reader, idx, md5, path, check=True):
    """dat_reader(offset, n) -> bytes. Reads through idx, checks the md5 list."""
    g = Gidx(idx, md5); k, i, n = g.entry(path)
    d = dat_reader(n[3], n[4])
    if check: assert hashlib.md5(d).digest() == bytes(g.md5[16 * k:16 * k + 16]), ('md5 mismatch', path)
    return d
