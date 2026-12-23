"""fileset.md5: 16 bytes per fileset.dat set, in set-table order. Each is the MD5 of that set's
RAI blocks joined together (no FSTS header, names or padding). The game checks installed data
against it, so a build that changes fileset.dat must update it or the install is rejected.

usage: fsmd5.py ISO        verify every hash (exit 1 on any mismatch)
"""
import hashlib, os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import fileset_rebuild as FR

def digests(fsbuf):
    fs = FR.Fileset(fsbuf)
    return b''.join(hashlib.md5(b''.join(fs.parse_set(i).blocks)).digest() for i in range(fs.tab.n))

def mismatches(fsbuf, md5):
    d = digests(fsbuf)
    assert len(d) == len(md5), (len(d), len(md5))
    return [i // 16 for i in range(0, len(d), 16) if d[i:i + 16] != md5[i:i + 16]]

if __name__ == '__main__':
    import build
    iso = sys.argv[1]; U = '/PSP_GAME/USRDIR/'; nf = build.iso_files(iso)
    bad = mismatches(build.iso_read(iso, U + 'fileset.dat', nf), build.iso_read(iso, U + 'fileset.md5', nf))
    print(iso, 'fileset.md5 mismatches:', len(bad), bad[:8])
    sys.exit(1 if bad else 0)
