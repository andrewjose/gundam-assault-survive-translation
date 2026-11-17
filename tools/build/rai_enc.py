"""RAI block codec (Artdink: Gundam Assault Survive / Battle Universe).
Block = magic(4) ^ 0x72 ('RAIB' stored | 'RAIC' LZSS), u32 usize (plain), payload ^ 0x72.
RAIC payload = Okumura LZSS, N=4096 F=18 THRESHOLD=2, ring zero-filled, r=N-F.
Fast path: rai_lzss.c compiled on first use (gcc) into ~/.cache/gas_rai/; pure-Python fallback.
  encode_block(data, mode='C'|'B') -> block bytes
  decode_block(blk) -> (data, consumed_payload_bytes)
"""
import ctypes, hashlib, os, struct, subprocess, sys
X = 0x72
N, F, TH = 4096, 18, 2
HERE = os.path.dirname(os.path.abspath(__file__))
_lib = None

def _load():
    global _lib
    if _lib is not None:
        return _lib or None
    src = os.path.join(HERE, 'rai_lzss.c')
    try:
        h = hashlib.md5(open(src, 'rb').read()).hexdigest()[:12]
        d = os.path.join(os.path.expanduser('~'), '.cache', 'gas_rai'); os.makedirs(d, exist_ok=True)
        so = os.path.join(d, 'rai_lzss_%s.so' % h)
        if not os.path.exists(so):
            tmp = so + '.%d.tmp' % os.getpid()
            subprocess.check_call(['gcc', '-O2', '-shared', '-fPIC', '-o', tmp, src])
            os.replace(tmp, so)
        L = ctypes.CDLL(so)
        L.lzss_encode.restype = ctypes.c_long
        L.lzss_encode.argtypes = [ctypes.c_char_p, ctypes.c_long, ctypes.c_char_p, ctypes.c_int]
        L.lzss_decode.restype = ctypes.c_long
        L.lzss_decode.argtypes = [ctypes.c_char_p, ctypes.c_long, ctypes.c_char_p, ctypes.c_long, ctypes.c_int]
        L.xor72.restype = None
        L.xor72.argtypes = [ctypes.c_char_p, ctypes.c_long]
        _lib = L
    except Exception as e:
        print('rai_enc: C codec unavailable (%s); using pure Python' % e, file=sys.stderr)
        _lib = False
    return _lib or None

_XT = bytes(i ^ X for i in range(256))
def xor(b):
    return bytes(b).translate(_XT)

# ---------------------------------------------------------------- pure Python (reference)
def py_decode(body, size, fill=0):
    ring = bytearray([fill]) * N; r = N - F; out = bytearray(); i = 0; flags = 0
    while len(out) < size:
        flags >>= 1
        if not flags & 0x100:
            flags = body[i] | 0xff00; i += 1
        if flags & 1:
            c = body[i]; i += 1; out.append(c); ring[r] = c; r = (r + 1) & (N - 1)
        else:
            lo, hi = body[i], body[i + 1]; i += 2
            pos = lo | ((hi & 0xf0) << 4); ln = (hi & 0x0f) + 3
            for k in range(ln):
                if len(out) >= size: break
                c = ring[(pos + k) & (N - 1)]; out.append(c); ring[r] = c; r = (r + 1) & (N - 1)
    return bytes(out), i

def py_encode(data, fill=0):
    """Literal port of Okumura's lzss.c Encode() (binary-tree matcher)."""
    NIL = N
    tb = bytearray(N + F - 1); lson = [NIL] * (N + 1); rson = [NIL] * (N + 257); dad = [NIL] * (N + 1)
    st = [0, 0]  # mpos, mlen
    def ins(r):
        cmp = 1; p = N + 1 + tb[r]; rson[r] = lson[r] = NIL; st[1] = 0
        while True:
            if cmp >= 0:
                if rson[p] != NIL: p = rson[p]
                else: rson[p] = r; dad[r] = p; return
            else:
                if lson[p] != NIL: p = lson[p]
                else: lson[p] = r; dad[r] = p; return
            i = 1
            while i < F:
                cmp = tb[r + i] - tb[p + i]
                if cmp: break
                i += 1
            if i > st[1]:
                st[0] = p; st[1] = i
                if i >= F: break
        dad[r] = dad[p]; lson[r] = lson[p]; rson[r] = rson[p]
        dad[lson[p]] = r; dad[rson[p]] = r
        if rson[dad[p]] == p: rson[dad[p]] = r
        else: lson[dad[p]] = r
        dad[p] = NIL
    def dele(p):
        if dad[p] == NIL: return
        if rson[p] == NIL: q = lson[p]
        elif lson[p] == NIL: q = rson[p]
        else:
            q = lson[p]
            if rson[q] != NIL:
                while rson[q] != NIL: q = rson[q]
                rson[dad[q]] = lson[q]; dad[lson[q]] = dad[q]
                lson[q] = lson[p]; dad[lson[p]] = q
            rson[q] = rson[p]; dad[rson[p]] = q
        dad[q] = dad[p]
        if rson[dad[p]] == p: rson[dad[p]] = q
        else: lson[dad[p]] = q
        dad[p] = NIL
    out = bytearray(); n = len(data); ip = 0
    cb = bytearray([0]); mask = 1; s = 0; r = N - F
    for i in range(r): tb[i] = fill
    ln = 0
    while ln < F and ip < n:
        tb[r + ln] = data[ip]; ip += 1; ln += 1
    if ln == 0: return b''
    for i in range(1, F + 1): ins(r - i)
    ins(r)
    while True:
        if st[1] > ln: st[1] = ln
        if st[1] <= TH:
            st[1] = 1; cb[0] |= mask; cb.append(tb[r])
        else:
            cb.append(st[0] & 0xff); cb.append(((st[0] >> 4) & 0xf0) | (st[1] - (TH + 1)))
        mask = (mask << 1) & 0xff
        if mask == 0:
            out += cb; cb = bytearray([0]); mask = 1
        lml = st[1]; i = 0
        while i < lml and ip < n:
            c = data[ip]; ip += 1
            dele(s); tb[s] = c
            if s < F - 1: tb[s + N] = c
            s = (s + 1) & (N - 1); r = (r + 1) & (N - 1); ins(r); i += 1
        while i < lml:
            i += 1
            dele(s); s = (s + 1) & (N - 1); r = (r + 1) & (N - 1); ln -= 1
            if ln: ins(r)
        if ln <= 0: break
    if len(cb) > 1: out += cb
    return bytes(out)

# ---------------------------------------------------------------- public API
def lzss_encode(data, fill=0):
    L = _load()
    if not L: return py_encode(data, fill)
    data = bytes(data); buf = ctypes.create_string_buffer(len(data) * 9 // 8 + 32)
    n = L.lzss_encode(data, len(data), buf, fill)
    assert n >= 0
    return buf.raw[:n]

def lzss_decode(body, size, fill=0):
    L = _load()
    if not L: return py_decode(body, size, fill)
    body = bytes(body); buf = ctypes.create_string_buffer(size + 1)
    n = L.lzss_decode(body, len(body), buf, size, fill)
    if n < 0: raise ValueError('RAIC payload overrun')
    return buf.raw[:size], n

def decode_block(blk):
    mag = xor(blk[:4]); size = struct.unpack_from('<I', blk, 4)[0]
    body = xor(blk[8:])
    if mag == b'RAIB':
        assert len(body) >= size
        return body[:size], size
    if mag != b'RAIC': raise ValueError('bad RAI magic %r' % mag)
    return lzss_decode(body, size)

def encode_block(data, mode='C'):
    """mode 'C' = RAIC (LZSS), 'B' = RAIB (stored), 'auto' = RAIC unless it is larger than stored."""
    data = bytes(data)
    if mode in ('C', 'auto'):
        p = lzss_encode(data)
        if mode == 'C' or len(p) < len(data):
            return xor(b'RAIC') + struct.pack('<I', len(data)) + xor(p)
    return xor(b'RAIB') + struct.pack('<I', len(data)) + xor(data)

def block_magic(blk):
    return xor(blk[:4]).decode('latin1')

if __name__ == '__main__':
    # self-test: rai_enc.py FILE...  (encode->decode round trip, C vs Python agreement on small files)
    for p in sys.argv[1:]:
        d = open(p, 'rb').read(); b = encode_block(d)
        assert decode_block(b)[0] == d
        if len(d) < 200000: assert lzss_encode(d) == py_encode(d)
        print(p, len(d), '->', len(b))
