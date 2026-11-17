"""Check every rebuilt image/ARK under work/img/out against patches/images_expected.json (sha1 only).
usage: python3 tools/repo/verify_images.py   (GAS_TL defaults to the repo root)"""
import os, sys, json, hashlib
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
T = os.path.expanduser(os.environ.get('GAS_TL', REPO)); OUT = os.path.join(T, 'work', 'img', 'out')
exp = json.load(open(os.path.join(REPO, 'patches', 'images_expected.json')))
bad = []; missing = []
for e in exp:
    p = os.path.join(OUT, e['path'])
    if not os.path.exists(p): missing.append(e['path']); continue
    if hashlib.sha1(open(p, 'rb').read()).hexdigest() != e['sha1']: bad.append(e['path'])
print('images', len(exp), 'ok', len(exp) - len(bad) - len(missing), 'mismatch', len(bad), 'missing', len(missing))
for p in (bad + missing)[:20]: print('  ', p)
sys.exit(1 if bad or missing else 0)
