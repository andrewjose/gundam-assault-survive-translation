#!/bin/bash
# Bisect/test build with a given EBOOT: v<ver> staging (data unchanged) + EBOOT. usage: bisect_eboot.sh <ver> <EBOOT.BIN> <name>
# Needs ~/w/stage_<ver>/any (build_version.sh <ver>). Output ~/w/out/<name>.iso (+ .md5), then copy with tools/build/rcopy.py.
set -euo pipefail
V=$1; EB=$(readlink -f "$2"); N=$3; T=${GAS_TL:-$(cd "$(dirname "$0")/../.." && pwd)}; W=$HOME/w; S=$W/stage_$V/any
test -d $S || { echo "need $S (run build_version.sh $V)"; exit 1; }
test -f "$EB" || { echo "no EBOOT $EB"; exit 1; }
echo "EBOOT $EB sha1 $(sha1sum "$EB" | cut -d' ' -f1)"
python3 $T/tools/build/build.py iso --base $W/base.iso --out $W/out/$N.iso --any-dir $S --eboot "$EB"
( cd $W/out && md5sum $N.iso > $N.iso.md5 && cat $N.iso.md5 )
