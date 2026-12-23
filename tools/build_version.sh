#!/bin/bash
# Build a GAS English test version from the current work/ state.
# usage: build_version.sh <version> ; builds on the VM local disk (~/w), output ~/w/out/GAS_en_<version>.iso
set -euo pipefail
V=$1; T=${GAS_TL:-$(cd "$(dirname "$0")/.." && pwd)}; W=$HOME/w; S=$W/stage_$V
test -f $W/base.iso || { echo "need ~/w/base.iso (copy of _gas_tl/orig/GAS.iso)"; exit 1; }
test -d $W/fs || { echo "need ~/w/fs (decoded fileset; tools/decall-style extraction)"; exit 1; }
rm -rf $S; mkdir -p $S/any
# 1. text: refits (if any) override wrapped translations; insert into decoded files (CSV commas -> backtick alias)
python3 - <<PY
import json,os
T='$T'; w=json.load(open(f'{T}/work/eboot/wrapped_csvfes.json',encoding='utf-8'))
p=f'{T}/work/tl/merge/refit_csvfes_wrapped.json'
if os.path.exists(p): w.update(json.load(open(p,encoding='utf-8')))
json.dump(w,open('$S/tr.json','w',encoding='utf-8'),ensure_ascii=False)
print('text records',len(w))
PY
python3 $T/tools/text/insert.py $W/fs $T/work/tl/strings_v0.json $S/tr.json $S/any --comma-alias 0x60
# 1b. gundam.dat-only text (event.csv prologue/epilogue crawls; ~/w/gdall, see tools/text/gd_text.py). build.py --any-dir
#     routes these paths into gundam.dat. Rewrap first: python3 tools/text/gd_text.py wrap
test -d $W/gdall || { echo "need ~/w/gdall (decoded gundam.dat)"; exit 1; }
python3 $T/tools/text/insert.py $W/gdall $T/work/tl/strings_gd.json $T/work/tl/tr_gd_wrapped.json $S/any --comma-alias 0x60 --quote-csv
# 2. font
mkdir -p $S/any/data/extra; cp $T/work/eboot/font_data_j14x14.fnt $S/any/data/extra/
# 3. images (rounds 2/3 + HOW TO), all under work/img/out/<game path>
( cd $T/work/img/out && find data -type f \( -name '*.gim' -o -name '*.ark' \) -print0 | xargs -0 cp --parents --no-preserve=mode -t $S/any/ )
echo "files staged: $(find $S/any -type f | wc -l)"
# 3b. EBOOT safety checks (fixed-length inline copies, digit tables)
if [ -f $T/work/tl/eboot_strings.json ] && [ -f $T/work/eboot/EBOOT_en.BIN.report.json ]; then if [ -f $T/work/tl/eboot_strings.json ] && [ -f $T/work/eboot/EBOOT_en.BIN.report.json ]; then python3 $T/tools/eboot/inline_copy_check.py $T/work/eboot/EBOOT_en.BIN | tail -1
else echo "inline_copy_check skipped (needs the private EBOOT string inventory; repo builds check the EBOOT sha1 instead)"; fi
else echo "inline_copy_check skipped (needs the private EBOOT string inventory; repo builds check the EBOOT sha1 instead)"; fi
# 4. ISO with the translated EBOOT
python3 $T/tools/build/build.py iso --base $W/base.iso --out $W/out/GAS_en_$V.iso --any-dir $S/any --eboot $T/work/eboot/EBOOT_en.BIN --sfo-title "Gundam Assault Survive"
# 4b. gate (v0.6.5): GIM sizes, staged == source, every staged file re-read from the ISO; no UTF-8/16 Japanese in EBOOT
python3 $T/tools/build/gate.py $T/tools $W/out/GAS_en_$V.iso $S/any $T/work/img/out
python3 $T/tools/text/jp_scan_utf.py $T/work/eboot/EBOOT_en.BIN
# 5. CHD (resumable; rerun the chd step if it did not print DONE), verified against the ISO
for i in 1 2 3 4; do r=$(python3 $T/tools/build/build.py chd $W/out/GAS_en_$V.iso $W/out/GAS_en_$V.chd --budget 150 | tail -1); echo "$r"; case "$r" in DONE*) break;; esac; done
python3 $T/tools/build/build.py chdverify $W/out/GAS_en_$V.chd --against $W/out/GAS_en_$V.iso
