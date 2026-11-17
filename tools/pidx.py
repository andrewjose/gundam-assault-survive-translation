"""PIDX0 index reader (Gundam Assault Survive / Battle Universe, Artdink)."""
import struct
class Pidx:
    def __init__(s, path):
        d = s.d = open(path,'rb').read()
        assert d[:5] == b'PIDX0'
        s.hdr = struct.unpack_from('<9I', d, 8)
        s.nodes_off = s.hdr[1]; s.st = s.hdr[6]
        end = s.hdr[4]
        s.nodes = [struct.unpack_from('<6I', d, o) for o in range(s.nodes_off, end, 24)]
    def name(s, o):
        e = s.d.index(b'\0', s.st+o); return s.d[s.st+o:e].decode('latin1')
    def walk(s, i=0, pre=''):
        n = s.nodes[i]; nm = pre + '/' + s.name(n[1])
        if n[0] == 1:
            for c in range(n[3], n[3]+n[2]):
                yield from s.walk(c, nm)
        else:
            yield i, nm, n
