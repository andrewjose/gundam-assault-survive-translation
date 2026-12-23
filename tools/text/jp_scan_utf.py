#!/usr/bin/env python3
"""Find Japanese UTF-8 and UTF-16LE strings (cp932-only scans missed the 13 save messages before v0.6.5).
usage: jp_scan_utf.py FILE...   (exit 1 if any are found)"""
import re, sys
JP = re.compile('[\u3041-\u30ff\u4e00-\u9fff]')
U8 = re.compile(rb'(?:[\x20-\x7e\n]|[\xc2-\xdf][\x80-\xbf]|[\xe0-\xef][\x80-\xbf]{2}){4,}(?=\x00)')
total = 0
for path in sys.argv[1:]:
    d = open(path, 'rb').read(); hits = []
    for m in U8.finditer(d):
        try: s = m.group().decode('utf-8')
        except UnicodeDecodeError: continue
        if len(JP.findall(s)) >= 3: hits.append(('utf-8', m.start(), s))
    for start in (0, 1):
        s = d[start:len(d) - (len(d) - start) % 2].decode('utf-16le', 'replace')
        for m in re.finditer('[\u3000-\u30ff\u4e00-\u9fff\uff00-\uff5e]{4,}(?=\x00)', s):
            if len(re.findall('[\u3041-\u30ff]', m.group())) >= 3: hits.append(('utf-16', m.start() * 2 + start, m.group()))
    for h in hits: print(path, h[0], hex(h[1]), h[2][:60].replace('\n', ' '))
    total += len(hits)
print('%d Japanese UTF-8/UTF-16 strings' % total); sys.exit(1 if total else 0)
