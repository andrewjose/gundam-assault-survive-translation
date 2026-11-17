"""RAI container (Artdink): 'RAIB'/'RAIC' magic, u32 size, payload; magic+payload XOR 0x72.
RAIB = stored. RAIC = Okumura LZSS (N=4096, F=18, THRESHOLD=2, ring prefilled with 0x00?, r=N-F)."""
import struct
X=0x72
def unxor(b): return bytes(c^X for c in b)
def decode(blk, fill=0x00):
    mag=unxor(blk[:4]); size=struct.unpack_from('<I',blk,4)[0]
    body=unxor(blk[8:])
    if mag==b'RAIB': return body[:size]
    assert mag==b'RAIC',mag
    N,F=4096,18; ring=bytearray([fill])*N; r=N-F
    out=bytearray(); i=0; flags=0
    while len(out)<size:
        flags>>=1
        if not flags&0x100:
            flags=body[i]|0xff00; i+=1
        if flags&1:
            c=body[i]; i+=1; out.append(c); ring[r]=c; r=(r+1)&(N-1)
        else:
            lo,hi=body[i],body[i+1]; i+=2
            pos=lo|((hi&0xf0)<<4); ln=(hi&0x0f)+3
            for k in range(ln):
                c=ring[(pos+k)&(N-1)]; out.append(c); ring[r]=c; r=(r+1)&(N-1)
    return bytes(out[:size]), i
