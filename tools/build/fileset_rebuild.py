"""fileset.dat (PIDX0 + FSTS sets of RAI blocks) reader and rebuilder, plus the gundam.idx
set-table mirror. Gundam Assault Survive (ULJS-00281).

fileset.dat layout (verified on the retail file, 2026-11-16):
  0x00 'PIDX0..' header, u32s at 0x08: [1, 0x50, 0, 0, 0x50 set table, 0x8cd4 size, 0x8d24 names, 0x34ef]
  0x50 set table: u32 n=1502, u32 rel_off[n] (from 0x50), n x 20-byte records
       (name_off, 0, byte_offset, size, file_count), sorted by name
  sets: sector-aligned, contiguous from 0xC800, zero gap to next sector; size = align16(last data end)
  FSTS: 'FSTS', u32 count, u32 0x20 (entries), u32 names_off (=0x20+16*count), u32 names_size,
        12 zero bytes, entries (name_off, data_off, usize, csize), names, zero pad to 16,
        then RAI blocks each at a 16-aligned offset, zero padding between.
gundam.idx mirror at hdr[4] (0x667f0): same layout, records (name_off_in_idx_strings, 11, off, size, count).
"""
import struct, os
SEC = 2048
def a16(x): return (x + 15) & ~15
def asec(x): return (x + SEC - 1) // SEC * SEC

class SetTable:
    def __init__(s, buf, base):
        s.base = base
        s.n = struct.unpack_from('<I', buf, base)[0]
        s.rel = struct.unpack_from('<%dI' % s.n, buf, base + 4)
        s.recs = [list(struct.unpack_from('<5I', buf, base + o)) for o in s.rel]
    def rec_off(s, i): return s.base + s.rel[i]
    def patch(s, buf, i, off, size, orig=None):
        o = s.rec_off(i)
        if orig is not None:
            assert list(struct.unpack_from('<5I', buf, o)) == list(orig), ('set table mismatch', i)
        struct.pack_into('<II', buf, o + 8, off, size)

class FSTS:
    """One parsed set: header bytes kept verbatim, entries + raw RAI blocks."""
    def __init__(s, blk):
        assert blk[:4] == b'FSTS', blk[:4]
        s.count, s.ht, s.no, s.ns = struct.unpack_from('<4I', blk, 4)
        assert s.ht == 0x20 and s.no == 0x20 + 16 * s.count
        s.head = bytes(blk[:s.no + s.ns])           # header + entry table + names (entries patched on build)
        s.ents = [list(struct.unpack_from('<4I', blk, s.ht + 16 * k)) for k in range(s.count)]
        s.names = []
        for e in s.ents:
            a = s.no + e[0]; s.names.append(bytes(blk[a:blk.index(b'\0', a)]).decode('latin1'))
        s.blocks = [bytes(blk[e[1]:e[1] + e[3]]) for e in s.ents]
    def build(s):
        out = bytearray(s.head)
        pos = a16(len(out)) if s.count else len(out)
        for k, b in enumerate(s.blocks):
            e = s.ents[k]
            struct.pack_into('<4I', out, s.ht + 16 * k, e[0], pos, e[2], len(b))
            out += bytes(pos - len(out)); out += b; pos = a16(len(out))
        out += bytes(a16(len(out)) - len(out))
        return bytes(out)

class Fileset:
    def __init__(s, buf):
        s.buf = buf
        assert buf[:5] == b'PIDX0'
        s.hdr = struct.unpack_from('<8I', buf, 8)
        s.tab = SetTable(buf, s.hdr[4])
        st = s.hdr[6]
        s.setnames = [bytes(buf[st + r[0]:buf.index(b'\0', st + r[0])]).decode('latin1') for r in s.tab.recs]
        s.by_off = sorted(range(s.tab.n), key=lambda i: s.tab.recs[i][2])
        # span available to each set = up to the next set (or EOF)
        s.span = {}
        for j, i in enumerate(s.by_off):
            nxt = s.tab.recs[s.by_off[j + 1]][2] if j + 1 < len(s.by_off) else asec(len(buf))
            s.span[i] = nxt - s.tab.recs[i][2]
        s._paths = None
    def set_block(s, i):
        r = s.tab.recs[i]; return s.buf[r[2]:r[2] + r[3]]
    def parse_set(s, i): return FSTS(s.set_block(i))
    def paths(s):
        """path -> [(set_index, entry_index)] (all copies)."""
        if s._paths is None:
            s._paths = {}
            for i in range(s.tab.n):
                f = s.parse_set(i)
                for k, nm in enumerate(f.names):
                    s._paths.setdefault(nm, []).append((i, k))
        return s._paths

def rebuild(fs_buf, idx_buf, changes, encode, mode='fit', force_sets=(), reencode_all=False):
    """changes: {path: new plain bytes}. encode(data, old_block) -> new RAI block.
    mode 'fit': a rebuilt set stays in place if it fits its old span, else is appended;
    mode 'append': every rebuilt set is appended (v1.1 style for growth).
    Returns (new_fs bytes, new_idx bytes, report list). Inputs are not modified."""
    import rai_enc
    fs = Fileset(fs_buf)
    P = fs.paths()
    miss = [p for p in changes if p.lstrip('/') not in P]
    if miss: raise KeyError('paths not in fileset.dat: %r' % miss[:10])
    touched = {}
    for p, data in changes.items():
        for i, k in P[p.lstrip('/')]:
            touched.setdefault(i, {})[k] = data
    for i in force_sets: touched.setdefault(i, {})
    out = bytearray(fs_buf); idx = bytearray(idx_buf) if idx_buf is not None else None
    itab = SetTable(idx, struct.unpack_from('<I', idx, 8 + 16)[0]) if idx is not None else None
    if itab is not None: assert itab.n == fs.tab.n
    end = asec(len(out)); report = []
    for i in sorted(touched, key=lambda i: fs.tab.recs[i][2]):
        f = fs.parse_set(i)
        for k in range(f.count):
            if k in touched[i] or reencode_all:
                d = touched[i][k] if k in touched[i] else rai_enc.decode_block(f.blocks[k])[0]
                f.blocks[k] = encode(bytes(d), f.blocks[k]); f.ents[k][2] = len(d)
        blk = f.build()
        old = list(fs.tab.recs[i])
        if mode == 'fit' and len(blk) <= fs.span[i]:
            off = old[2]
            out[off:off + fs.span[i]] = blk + bytes(fs.span[i] - len(blk)) if off + fs.span[i] <= len(out) else blk + bytes(min(fs.span[i], len(out) - off) - len(blk))
            where = 'in place'
        else:
            if len(out) < end: out += bytes(end - len(out))
            off = end; out += blk; out += bytes(asec(len(out)) - len(out)); end = len(out)
            where = 'appended'
        fs.tab.patch(out, i, off, len(blk), orig=old)
        if itab is not None:
            io = itab.recs[i]; assert io[2:] == old[2:], ('idx mirror differs from fileset table', i)
            itab.patch(idx, i, off, len(blk), orig=io)
        report.append((fs.setnames[i], where, old[2], old[3], off, len(blk), sorted(touched[i])))
    return bytes(out), (bytes(idx) if idx is not None else None), report

def default_encoder(policy='auto'):
    """policy 'auto' = retail rule (RAIC iff LZSS output < plain size; verified on all 44,136 entries);
    'keep' = same magic as the old block."""
    import rai_enc
    def enc(data, old):
        if policy == 'keep': return rai_enc.encode_block(data, 'C' if rai_enc.block_magic(old) == 'RAIC' else 'B')
        return rai_enc.encode_block(data, 'auto')
    return enc

def read_file(fs_buf, path, which=None):
    """Read a path through the set tables (all copies, or copy `which`) -> list of plain bytes."""
    import rai_enc
    fs = Fileset(fs_buf); out = []
    for i, k in fs.paths()[path.lstrip('/')]:
        f = fs.parse_set(i)
        d, _ = rai_enc.decode_block(f.blocks[k]); assert len(d) == f.ents[k][2]
        out.append(d)
    return out if which is None else out[which]
