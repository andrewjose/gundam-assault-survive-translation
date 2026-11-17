#!/usr/bin/env bash
# Pre-publish check for this PUBLIC repository. Exits non-zero on any finding.
#  1 Japanese text: CJK/kana/full-width code points in any file; raw (non-UTF-8) bytes such as Shift-JIS;
#    long runs of \uXXXX-escaped Japanese (short escaped lookup keys in code are allowed, sentences are not)
#  2 game data: game-file extensions, game-file magic bytes (GIM, ARK, RAI, FSTS, PIDX, ELF, PNG, ISO), files > 1 MB,
#    'orig_hex' fields (original bytes) in data files
#  3 identities: private paths, e-mail addresses other than the GitHub no-reply / tool addresses, gmail, git
#    author/committer identities other than "GAS English <9953619+andrewjose@users.noreply.github.com>"
set -u
export LC_ALL=C.UTF-8 LANG=C.UTF-8
cd "$(dirname "$0")/.."
fail=0; say() { printf '%s\n' "$*"; }; hit() { say "FAIL: $1"; fail=1; }
mapfile -t FILES < <(git ls-files --cached --others --exclude-standard | grep -v '^scripts/scrub_check.sh$')
[ ${#FILES[@]} -gt 0 ] || { say "no files?"; exit 2; }
FONTS='\.(ttf|otf)$'
TEXT=(); for f in "${FILES[@]}"; do [[ "$f" =~ $FONTS ]] || TEXT+=("$f"); done

# 1a. CJK code points
out=$(printf '%s\0' "${TEXT[@]}" | xargs -0 grep -nIP '[\x{3000}-\x{30FF}\x{3400}-\x{4DBF}\x{4E00}-\x{9FFF}\x{F900}-\x{FAFF}\x{FF00}-\x{FFEF}]' 2>/dev/null)
[ -z "$out" ] && say "ok   no CJK characters" || { hit "CJK characters:"; say "$out" | head -20; }
# 1b. bytes that are not valid UTF-8 (Shift-JIS text, binary game data)
out=$(python3 - "${TEXT[@]}" <<'PY'
import sys
for f in sys.argv[1:]:
    try: open(f, 'rb').read().decode('utf-8')
    except UnicodeDecodeError as e: print(f, e)
PY
)
[ -z "$out" ] && say "ok   all files are valid UTF-8 (no Shift-JIS / binary)" || { hit "non-UTF-8 bytes:"; say "$out" | head; }
# 1c. escaped Japanese sentences: 9+ consecutive \uXXXX kana/kanji escapes
out=$(printf '%s\0' "${TEXT[@]}" | xargs -0 grep -nIiP '(\\u(30[4-9a-f][0-9a-f]|4[e-f][0-9a-f]{2}|[5-9][0-9a-f]{3})){9,}' 2>/dev/null | cut -c1-160)
[ -z "$out" ] && say "ok   no escaped Japanese sentences" || { hit "escaped Japanese (>8 chars):"; say "$out" | head -20; }

# 2a. extensions
ext=$(printf '%s\n' "${FILES[@]}" | grep -iE '\.(iso|chd|cso|bin|elf|prx|pbp|gim|ark|fnt|dat|idx|md5|at3|gfp|gmo|pmf|png|bmp|tga|dds|sfo|npy|pkl|zip|tgz|tar)$')
[ -z "$ext" ] && say "ok   no game-file extensions" || { hit "game-file extensions:"; say "$ext"; }
# 2b. magic bytes
out=$(python3 - "${FILES[@]}" <<'PY'
import sys
M = [b'MIG.00.1PSP', b'ARK ', b'FSTS', b'PIDX', b'\x7fELF', b'\x89PNG', b'GFP1', b'RAIB', b'RAIC', b'CD001', b'MComprHD', b'\x00PSF']
for f in sys.argv[1:]:
    d = open(f, 'rb').read()
    if f.endswith(('.ttf', '.otf')): continue
    for m in M:
        if d.startswith(m) or (m == b'CD001' and d[0x8001:0x8006] == m): print(f, m)
PY
)
[ -z "$out" ] && say "ok   no game-file magic" || { hit "game-file magic:"; say "$out"; }
# 2c. size
big=$(for f in "${FILES[@]}"; do [ -f "$f" ] && [ "$(stat -c %s "$f")" -gt 1048576 ] && echo "$f"; done)
[ -z "$big" ] && say "ok   no files > 1 MB" || { hit "files > 1 MB:"; say "$big"; }
# 2d. original bytes stored in data
out=$(printf '%s\n' "${TEXT[@]}" | grep -vE '\.(py|sh|md|txt)$' | tr '\n' '\0' | xargs -0 grep -lI 'orig_hex' 2>/dev/null)
[ -z "$out" ] && say "ok   no orig_hex fields in data" || { hit "orig_hex in data:"; say "$out"; }

# 3a. private paths
pat='[A-Za-z]:[\\/](Users|Projects|Downloads|Curated|[^W ]*ROMS?)|/home/[a-z]|/Users/[A-Za-z]|/mnt/|/sessions/|/root/|rcw-'
out=$(printf '%s\0' "${TEXT[@]}" | xargs -0 grep -nIiE "$pat" 2>/dev/null)
if [ -f scripts/scrub_private.txt ]; then
  priv=$(grep -v '^\s*$' scripts/scrub_private.txt | paste -sd'|' -)
  [ -n "$priv" ] && out="$out${out:+
}$(printf '%s\0' "${TEXT[@]}" | xargs -0 grep -nIiE "$priv" 2>/dev/null)"
fi
[ -z "$out" ] && say "ok   no private paths" || { hit "private paths:"; say "$out" | head -20; }
# 3b. e-mail addresses
out=$(printf '%s\0' "${TEXT[@]}" | xargs -0 grep -nIoE '[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}' 2>/dev/null \
      | grep -vE '@users\.noreply\.github\.com$|noreply@anthropic\.com$')
[ -z "$out" ] && say "ok   no e-mail addresses" || { hit "e-mail addresses:"; say "$out" | head -20; }
out=$(printf '%s\0' "${TEXT[@]}" | xargs -0 grep -nIi 'gmail' 2>/dev/null)
[ -z "$out" ] || { hit "gmail found"; say "$out" | head; }
# 3c. git identities (also the configured identity for the next commit)
want='GAS English <9953619+andrewjose@users.noreply.github.com>'
cfg="$(git config user.name) <$(git config user.email)>"
[ "$cfg" = "$want" ] && say "ok   configured git identity" || hit "configured git identity is '$cfg'"
if git rev-parse --verify -q HEAD >/dev/null; then
  ids=$(git log --format='%an <%ae>%n%cn <%ce>' | sort -u | grep -vxF "$want")
  [ -z "$ids" ] && say "ok   git author/committer identities" || { hit "unexpected git identities:"; say "$ids"; }
fi
[ $fail -eq 0 ] && say "scrub check PASSED" || say "scrub check FAILED"
exit $fail
