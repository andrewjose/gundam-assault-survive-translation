# Gundam Assault Survive (ULJS-00281) rebuild pipeline

Python 3.10+, gcc (optional; pure-Python LZSS fallback is ~40x slower), pycdlib (optional, extra ISO check).
The base ISO is only read (retail MD5 7406e7f7b8ad4136583431bd94da759b is checked).

| file | what |
|---|---|
| rai_lzss.c / rai_enc.py | RAI block codec. Encoder = Okumura lzss.c binary-tree matcher with a zero ring; reproduces every retail RAIC block byte-for-byte. `encode_block(data,'auto')` = retail RAIB/RAIC choice. |
| fileset_rebuild.py | fileset.dat reader/rebuilder (PIDX0 set table, FSTS sets) + gundam.idx set-table mirror |
| fsmd5.py | regenerate / verify fileset.md5 (checked by the Data Install feature) |
| gate.py | build gate: GIM sizes, staged files re-read from the ISO |
| gdat.py | gundam.dat file replacement (in place if it fits its sector span, else appended) + idx node + gundam.md5 |
| iso_write.py | base ISO + replaced/grown files -> new ISO (in-place, grow-in-place by moving small blockers, or relocate to end); records + PVD volume size; SHA-1 read-back, overlap check, pycdlib |
| build.py | CLI (below) |
| chd/iso2chd.py, chd/chdverify.py | GBU CHD tools (chdman createdvd-equivalent, 2048-byte hunks) |
| rcopy.py | resumable chunked copy to the slow F: mount, renames after MD5 match |

## Usage
```
B=$GAS_TL/tools/build
# build: replacement trees hold game paths (data/menu/...), plain (decoded) bytes
python3 $B/build.py iso --base base.iso --out out/X.iso \
    [--any-dir DIR] [--fs-dir DIR] [--gd-dir DIR] [--eboot DECRYPTED_ELF] \
    [--mode fit|append] [--policy auto|keep] [--full-check] [--manifest X.json]
python3 $B/build.py chd out/X.iso out/X.chd --budget 150      # rerun until DONE
python3 $B/build.py chdverify out/X.chd --against out/X.iso
python3 $B/build.py read --iso out/X.iso data/menu/guide_bar/btn.csv --out btn.csv
python3 $B/build.py selftest-noop --base base.iso               # proof: full re-encode == retail
python3 $B/rcopy.py out/X.iso $GAS_TL/work/build/X.iso --budget 150   # rerun until DONE
```
- `--any-dir`: each file is put wherever its path exists (every fileset.dat set copy and/or gundam.dat).
- `--mode fit` (default): a rebuilt set / gundam.dat file stays in place when it fits its old sector span, else
  it is appended (v1.1 does the same). `append`: always append rebuilt sets.
- The ISO is built in `OUT.part` (+ `OUT.work/` for the new fileset.dat/idx/md5) and renamed after verification.
- Build on the VM's local disk (~/w), then rcopy finals to F:. Typical build 5-10 s, CHD ~25 s, verify ~5 s.
