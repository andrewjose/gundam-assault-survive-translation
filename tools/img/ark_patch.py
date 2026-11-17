#!/usr/bin/env python3
"""Patch TXOS sprite rects in an Artdink ARK. Refuses rects that leave the texture or overlap
another sprite of the same texture (unless that overlap already existed).
Usage: ark_patch.py in.ark out.ark sprite_id:field=value[,field=value] ...   fields: u v w h
       LAYO node edits: patch_layo() (node name -> w h ax ay x y spr), used by build_out.py
Texture size check needs --tex DIR (dir holding the referenced .gim files)."""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ark, gimcodec as G
FIELD = {'tex': 2, 'u': 3, 'v': 4, 'w': 5, 'h': 6}   # tex = TEXS index (move a sprite to another atlas of the same ark)
def entries(d):
    for tag, o, size in ark.blocks(d):
        if tag == 'TXOS':
            n, es, doff = struct.unpack_from('<3I', d, o + 0x10); base = o + 0x10 + doff
            for i in range(n):
                yield base + i * es, list(struct.unpack_from('<12I', d, base + i * es))
def ov(a, b):
    return a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]
def patch(d, changes, texdir=None):
    d = bytearray(d); a = ark.parse(bytes(d)); log = []
    ents = list(entries(bytes(d)))
    for sid, kv in changes:
        for off, e in ents:
            if e[11] != sid: continue
            old = e[3:7]; new = list(old); otex = e[2]
            for k, v in kv.items():
                if k == 'tex': e[2] = a['textures'].index(v) if isinstance(v, str) else v
                else: new[FIELD[k] - 3] = v
            tex = a['textures'][e[2]]
            if e[2] != otex: old = [0, 0, 0, 0]   # new atlas: every overlap there is new
            if texdir:
                g = G.parse(open(os.path.join(texdir, tex), 'rb').read())[0][0]
                assert new[0] + new[2] <= g.w and new[1] + new[3] <= g.hgt, 'sprite %d leaves %s (%dx%d)' % (sid, tex, g.w, g.hgt)
            for off2, e2 in ents:
                if e2[11] == sid or e2[2] != e[2]: continue
                if ov(new, e2[3:7]) and not ov(old, e2[3:7]):
                    raise SystemExit('sprite %d new rect %s overlaps sprite %d %s' % (sid, new, e2[11], e2[3:7]))
            struct.pack_into('<5I', d, off + 8, e[2], *new); e[3:7] = new
            log.append('sprite %d (%s): %s -> %s' % (sid, tex, old, new))
    return bytes(d), log
LF = {'w': 0, 'h': 1, 'ax': 2, 'ay': 3}
def patch_layo(d, changes):
    """changes: [(node_name or 'layer/node', {w,h,ax,ay,x,y}), ...]; x/y are set in every key of the node.
    The node must exist exactly once (else error). Returns (bytes, log)."""
    d = bytearray(d); log = []
    nodes = list(ark.layo_nodes(bytes(d)))
    for name, kv in changes:
        m = [n for n in nodes if n['name'] == name or '%s/%s' % (n['layer'], n['name']) == name]
        assert len(m) == 1, 'LAYO node %s found %d times' % (name, len(m))
        nd = m[0]; old = list(nd['w']); new = list(old)
        for k, v in kv.items():
            if k in LF: new[LF[k]] = v
        struct.pack_into('<4i', d, nd['off'] + 0x30, *new)
        msg = 'LAYO %s/%s: whxy %s -> %s' % (nd['layer'], nd['name'], old, new)
        if 'spr' in kv:   # sprite id (TXOS [11]) shown by the node
            osp = struct.unpack_from('<i', d, nd['off'] + 0x40)[0]; struct.pack_into('<i', d, nd['off'] + 0x40, kv['spr'])
            msg += '; sprite %d -> %d' % (osp, kv['spr'])
        for off, k in nd['keys']:
            if ('x' in kv or 'y' in kv) and len(k) >= 13:   # short keys (size < 0x34) carry only colour/scale, no position
                ox, oy = k[5], k[6]; struct.pack_into('<2i', d, off + 20, kv.get('x', ox), kv.get('y', oy))
                msg += '; pos (%d,%d) -> (%d,%d)' % (ox, oy, kv.get('x', ox), kv.get('y', oy))
        log.append(msg)
    return bytes(d), log

if __name__ == '__main__':
    args = sys.argv[1:]; texdir = None
    if '--tex' in args: i = args.index('--tex'); texdir = args[i + 1]; del args[i:i + 2]
    src, dst = args[:2]; ch = []
    for s in args[2:]:
        sid, rest = s.split(':'); ch.append((int(sid), {k: int(v) for k, v in (x.split('=') for x in rest.split(','))}))
    out, log = patch(open(src, 'rb').read(), ch, texdir)
    open(dst, 'wb').write(out); print('\n'.join(log))
