#!/usr/bin/env python3
"""Where a GIM's sprites are placed on screen: every LAYO node (all arks under the roots) whose TXOS sprite cuts from NAME.gim.
Usage: layo_use.py ROOT [ROOT2] NAME.gim   -> layer, node, sprite id, atlas rect, node w/h/pivot, key positions"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ark
roots, name = sys.argv[1:-1], sys.argv[-1]
for root in roots:
    for r, ds, fs in os.walk(root):
        for f in sorted(fs):
            if not f.endswith('.ark'): continue
            p = os.path.join(r, f); d = open(p, 'rb').read(); a = ark.parse(d)
            spr = {s['i']: s for s in a['sprites'] if s['tex'] < len(a['textures']) and a['textures'][s['tex']].lower() == name.lower()}
            if not spr: continue
            print('##', os.path.relpath(p, root))
            for nd in ark.layo_nodes(d):
                if nd['spr'] in spr and nd['type'] in (4, 5):
                    s = spr[nd['spr']]
                    print('  %-20s %-22s spr %3d rect %-18s node whxy %-18s pos %s' % (nd['layer'], nd['name'], nd['spr'],
                          (s['u'], s['v'], s['w'], s['h']), nd['w'], [k[5:7] for _, k in nd['keys'] if len(k) > 6][:3]))
