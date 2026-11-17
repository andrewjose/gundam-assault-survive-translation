#!/bin/bash
# Bisect build: v<ver> staging minus one category. usage: bisect.sh <ver> noFES|noCSV|noIMG|retailEB
# Needs ~/w/stage_<ver>/any from build_version.sh. Output ~/w/out/bis_<cat>.iso, then copy with rcopy.py.
set -euo pipefail
V=$1; C=$2; T=${GAS_TL:-$(cd "$(dirname "$0")/../.." && pwd)}; W=$HOME/w; S=$W/stage_$V/any; B=$W/bis_$C
test -d $S || { echo "need $S (run build_version.sh $V)"; exit 1; }
rm -rf $B; cp -a $S $B
EB=$T/work/eboot/EBOOT_en.BIN
case $C in
  noFES) find $B -iname '*.fes' -delete;;
  noCSV) find $B -iname '*.csv' -delete;;
  noIMG) find $B \( -iname '*.gim' -o -iname '*.ark' \) -delete;;
  retailEB) EB="";;
  *) echo bad category; exit 1;;
esac
echo "staged: $(find $B -type f | wc -l)"
python3 $T/tools/build/build.py iso --base $W/base.iso --out $W/out/bis_$C.iso --any-dir $B ${EB:+--eboot $EB}
rm -rf $B
