#!/usr/bin/env python3
"""Reader for Artdink 'ARK ARKF' UI layout containers (Gundam Assault Survive).
ARKs hold NO pixel data and NO text; they reference external .gim files by name.
Blocks: 8-byte tag 'ARK xxxx', u32 size; next block = off + 0x10 + size.
  ARKF  file header
  TEXS  texture name table: u32 count, u32 entry_size(32), u32 data_off -> names
  TXOS  sprite table (texture sub-rectangles): count, entry_size(0x30), data_off
  LAYO  layout/animation nodes (one per screen element), named, not decoded here
TXOS entry (12 x u32), field meaning partly guessed:
  [0]=flags(0x80000000) [1]=0 [2]=texture index (into TEXS) [3]=u [4]=v [5]=w [6]=h
  [7..8]=0x00010001 [9..10]=0 [11]=sprite id (verified against charamake.ark / dialog.ark atlases)
Usage: ark.py file.ark   (prints textures and sprite rects)"""
import struct, sys

def blocks(d):
    o = 0
    while o + 16 <= len(d):
        tag = d[o:o + 8]
        if not tag.startswith(b'ARK '): break
        size = struct.unpack_from('<I', d, o + 8)[0]
        yield tag[4:].decode(), o, size
        o += 0x10 + size

def parse(d):
    out = {'textures': [], 'sprites': [], 'layo': []}
    for tag, o, size in blocks(d):
        if tag in ('TEXS', 'TXOS'):
            n, es, doff = struct.unpack_from('<3I', d, o + 0x10)
            base = o + 0x10 + doff
            if tag == 'TEXS':
                out['textures'] = [d[base + i * es: base + (i + 1) * es].split(b'\0')[0].decode('latin1') for i in range(n)]
            else:
                for i in range(n):
                    e = struct.unpack_from('<12I', d, base + i * es)
                    out['sprites'].append(dict(i=e[11], tex=e[2], u=e[3], v=e[4], w=e[5], h=e[6], raw=e))
        elif tag == 'LAYO':
            out['layo'].append((o, d[o + 0x10:o + 0x30].split(b'\0')[0].decode('latin1')))
    return out

# ---- LAYO (decoded 2026-11-16, round 3; verified on charamake/p_menu/shop/taisen_0/option arks)
# LAYO block payload: char name[32]; u32 h[9] at 0x20 = (?, ?, ?, ?, node_count, w, h, node_size(0x50), keys_off)
# node (node_size bytes, from 0x50): u32 size, u32 type (5 = sprite, 4 = sprite variant, 1/2 = rect/group), u32 0, u32 0,
#   char name[32] at +0x10, i32 w, h, ax, ay at +0x30 (on-screen size in px and pivot; the sprite is SCALED to w x h,
#   so a wider TXOS rect needs a wider node w or it is squeezed), i32 sprite id at +0x40.
# keys area (keys_off): per node in node order: u32 a, u32 nkeys, then nkeys keys; key = u16 size(0x34), u16 0x14,
#   then i32: [1]=flags(31) [2..4]=0 [5]=x [6]=y (top-left of the node in the layer) [7]=colour/alpha (-1)
#   [8..10] [11]=scale x % [12]=scale y %.
def parse_layo(d, base, size):
    """base = payload offset of a LAYO block. Returns (name, header, nodes); node dicts carry file offsets."""
    b = d[base:base + size]; hdr = struct.unpack_from('<9I', b, 0x20); n, ns, ko = hdr[4], hdr[7], hdr[8]
    nodes = []; p = 0x50
    for k in range(n):
        s, t = struct.unpack_from('<2I', b, p)
        nodes.append(dict(off=base + p, type=t, name=b[p + 0x10:p + 0x30].split(b'\0')[0].decode('latin1'),
                          w=struct.unpack_from('<4i', b, p + 0x30), spr=struct.unpack_from('<i', b, p + 0x40)[0], keys=[]))
        p += s
    p = ko
    for nd in nodes:
        if p + 8 > len(b): break
        a, nk = struct.unpack_from('<2I', b, p); p += 8
        for j in range(nk):
            ks = struct.unpack_from('<H', b, p)[0]
            nd['keys'].append((base + p, struct.unpack_from('<%di' % (ks // 4), b, p))); p += ks
    return b[:32].split(b'\0')[0].decode('latin1'), hdr, nodes

def layo_nodes(d):
    for tag, o, size in blocks(d):
        if tag == 'LAYO':
            nm, hdr, nodes = parse_layo(d, o + 0x10, size)
            for nd in nodes: nd['layer'] = nm; yield nd

if __name__ == '__main__':
    d = open(sys.argv[1], 'rb').read()
    a = parse(d)
    for i, t in enumerate(a['textures']): print('tex', i, t)
    for s in a['sprites']:
        t = a['textures'][s['tex']] if s['tex'] < len(a['textures']) else '?'
        print('spr %3d %-24s u=%3d v=%3d w=%3d h=%3d' % (s['i'], t, s['u'], s['v'], s['w'], s['h']))
    for nd in layo_nodes(d):
        print('layo %-20s %-24s type %d whxy=%s spr %3d pos %s' % (nd['layer'], nd['name'], nd['type'], nd['w'], nd['spr'],
              [k[5:7] for _, k in nd['keys'] if len(k) > 6][:3]))
