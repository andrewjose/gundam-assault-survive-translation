"""Same JP -> different EN audit over short (name-like) records (polish v0.6).
usage: python3 tools/text/name_audit.py [OUT.tsv]  -> groups with >1 distinct English (control codes stripped,
\\n joined, case kept). Short = JP <= 24 chars without sentence punctuation."""
import sys, os, re, collections, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jpen_table
CC = re.compile(r'\{[^}]*\}')
def norm(s): return unicodedata.normalize('NFKC', CC.sub('', (s or '').replace('\\n', '').replace('\n', ''))).strip()
g = collections.defaultdict(lambda: collections.defaultdict(list))
for k, j, e in jpen_table.rows():
    jn = norm(j)
    if not jn or len(jn) > 24 or re.search('[\u3002\uff01\uff1f\u3001]', jn) or not re.search('[\u3040-\u30ff\u4e00-\u9fff]', jn): continue
    if e is None or e == '': continue
    g[jn][norm(e)].append(k)
rows = [(j, d) for j, d in g.items() if len(d) > 1]
rows.sort(key=lambda x: -sum(len(v) for v in x[1].values()))
out = open(sys.argv[1], 'w', encoding='utf-8') if len(sys.argv) > 1 else sys.stdout
for j, d in rows:
    out.write(j + '\t' + ' || '.join('%s [%d: %s]' % (e, len(v), ','.join(v[:3])) for e, v in sorted(d.items(), key=lambda x: -len(x[1]))) + '\n')
print(len(rows), 'JP groups with >1 English', file=sys.stderr)
