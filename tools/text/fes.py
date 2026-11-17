"""FES 4.21x event script (Gundam Assault Survive). Header u16s at 0x0A..; pool offset = u16 @0x12.
String pool = NUL-terminated cp932 strings from P to EOF. Bytecode refers to strings by u16 pool offset
in the word following an instruction word whose low u16 is an opcode in STR_OPS (0x0058 msg/obj label,
0x002D object/name)."""
import struct
STR_OPS=(0x58,0x2d)
def pool_off(d): return struct.unpack_from('<H',d,0x12)[0]
def strings(d):
    P=pool_off(d); pool=d[P:]; out=[]; s=0
    while s<len(pool):
        e=pool.index(b'\0',s); out.append((s,pool[s:e])); s=e+1
    return P,out
def refs(d,s):
    """positions (file offsets) of u16 operands that reference pool offset s"""
    P=pool_off(d); r=[]
    for k in range(4,P-1,2):
        if struct.unpack_from('<H',d,k)[0]==s and struct.unpack_from('<H',d,k-4)[0] in STR_OPS: r.append(k)
    return r
