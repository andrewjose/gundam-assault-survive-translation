#!/bin/bash
# Build Gundam Assault Survive (English) from your own copy of the game + this repository.
# usage: tools/repo/build_public.sh <retail ULJS-00281 ISO> <decrypted EBOOT dump> <version label>
#   ISO MD5 must be 7406e7f7b8ad4136583431bd94da759b; the EBOOT dump (PPSSPP "Dump decrypted EBOOT.BIN on game boot")
#   SHA-1 9a3421424c3b020b2284ffd22a165a30dd066417.
# Work dirs: this repo (orig/ and work/ are git-ignored) and ~/w (decoded game files, ~1.5 GB).
# Output: ~/w/out/GAS_en_<version>.iso and .chd
set -euo pipefail
ISO=$(readlink -f "$1"); EB=$(readlink -f "$2"); V=$3
R=$(cd "$(dirname "$0")/../.." && pwd); export GAS_TL=$R; T=$R; W=$HOME/w   # the image tools resolve work/ relative to the repo; W=$HOME/w
mkdir -p "$T/orig" "$W/out"
echo "7406e7f7b8ad4136583431bd94da759b  $ISO" | md5sum -c - >/dev/null || { echo "ISO is not the retail ULJS-00281 image"; exit 1; }
echo "9a3421424c3b020b2284ffd22a165a30dd066417  $EB" | sha1sum -c - >/dev/null || { echo "EBOOT dump is not the decrypted retail EBOOT"; exit 1; }
ln -sf "$ISO" "$T/orig/GAS.iso"; ln -sf "$EB" "$T/orig/EBOOT_dec.BIN"
# 1. decode the game files to ~/w (fs/ = fileset.dat, gdall/ = gundam.dat without voice clips); rerun-safe
bash "$R/tools/setup_vm.sh"
# 2. inventories (hash-checked against your files), EBOOT_en.BIN (patch runs), VWF font, image inputs
python3 "$R/tools/repo/restore_work.py"
# 3. images: our English drawn onto your own game textures, then sha1-checked
python3 -I "$R/tools/img/gen_spec.py" "$T/work/img/relabel_spec.json"
( cd "$W" && python3 -I "$R/tools/img/build_out.py" "$T/work/img/relabel_spec.json" "$T/work/img/out" )
python3 -I "$R/tools/img/howto/build.py" --nosheets
python3 "$R/tools/repo/verify_images.py"
# 4. ISO + CHD
bash "$R/tools/build_version.sh" "$V"
echo "done: $W/out/GAS_en_$V.iso / .chd"
