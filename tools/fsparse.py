import struct
def sets(fs):
    return [o for o in range(0,len(fs),0x800) if fs[o:o+4]==b'FSTS']
def parse(fs,o):
    cnt,hs,noff,nsz=struct.unpack_from('<4I',fs,o+4); ents=[]
    for k in range(cnt):
        no,do,us,cs=struct.unpack_from('<4I',fs,o+hs+16*k)
        nm=fs[o+noff+no:fs.index(b'\0',o+noff+no)].decode()
        ents.append((nm,do,us,cs))
    return ents
