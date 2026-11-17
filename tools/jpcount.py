import re
# real text: runs of >=2 SJIS full-width chars (kana/kanji/punct), strict lead/trail ranges
R=re.compile(rb'(?:(?:\x81[\x40-\x7e\x80-\xac]|\x82[\x4f-\xf1]|\x83[\x40-\x96]|[\x88-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc])){2,}')
def runs(b): return [m.group().decode('cp932','replace') for m in R.finditer(b)]
def jp(b): return sum(len(r) for r in runs(b) if any('\u3040'<=c<='\u30ff' or '\u4e00'<=c<='\u9fff' for c in r))
