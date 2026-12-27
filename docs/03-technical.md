# Gundam Assault Survive (ULJS-00281) English - technical reference

*For ROM hackers and reverse engineers. Other levels: [overview](01-overview.md) - [engineering](02-engineering.md).
Tags: [dis] read in disassembly, [emu] executed in Unicorn, [byte] verified on bytes, [game] seen in PPSSPP.*

## 0. Inputs and hashes
| item | value |
|---|---|
| retail ISO | MD5 `7406e7f7b8ad4136583431bd94da759b`, 854,491,136 B |
| decrypted EBOOT (PPSSPP dump) | SHA-1 `9a3421424c3b020b2284ffd22a165a30dd066417` |
| retail `fileset.dat` / `gundam.idx` / `gundam.md5` | MD5 `3d71b730...` / `3d4071f4...` / `ef7d9e51...` (no-change rebuild reproduces all three) |
| v0.6.3 EBOOT_en.BIN | SHA-1 `8b6e4167f1a297ea190b1559791e5c7d6d0634b9`, MD5 `8f2ca6bef9915f91408a62a5d42f65f3`, 5,153,568 B |
| v0.6.2 EBOOT_en.BIN | SHA-1 `6874e6d7dff79ef6ba0add789c1bb819f74edc78`, MD5 `08bad63ddf800ae0a2c05daee0a9c0b2`, 5,153,568 B |
| patched font `data/extra/font_data_j14x14.fnt` | SHA-1 `ac263cecefaf46302a382e33e7aac2f3f7d3a8f1` (341,824 B, same size as retail) |
| v0.6.2 ISO / CHD | ISO MD5 `8f5326d596d57389f9dbc778ec25ea01`, CHD MD5 `a724dc5dfe14737a197bb994c06b5304` (repo build reproduces the ISO) |

## 1. Archives
### fileset.dat (PIDX0 + FSTS) - `tools/build/fileset_rebuild.py`, `tools/fsparse.py`
- `0x00` `PIDX0`, u32s at `0x08`: `[1, 0x50, 0, 0, 0x50 set table, 0x8cd4 size, 0x8d24 names, 0x34ef]`.
- `0x50` set table: u32 n = 1502, u32 rel_off[n] (from 0x50), n x 20-byte records
  `(name_off, 0, byte_offset, size, file_count)`, sorted by name.
- Sets: sector aligned, contiguous from `0xC800`; size = align16(last data end); last set not sector padded
  (file ends `0xB2BDA80`). 25 sets have count 0.
- FSTS: `'FSTS', u32 count, u32 0x20, u32 names_off (=0x20+16*count), u32 names_size, 12 x 0`, entries
  `(name_off, data_off, usize, csize)`, names, pad to 16, RAI blocks each 16-aligned.
- `gundam.idx` carries a mirror of the set table at `hdr[4]` (`0x667f0`): same layout, records
  `(name_off_in_idx_strings, 11, off, size, count)`; must be updated with fileset.dat.
- `fileset.md5` (1502 x 16 B, set-table order): `md5(b''.join(RAI blocks of set i))`, no FSTS header, names or
  padding (`tools/build/fsmd5.py`). Read by the Data Install check; the build regenerates it since v0.6.5. Earlier
  notes saying the game does not check it were wrong.
### RAI blocks - `tools/rai.py`, `tools/build/rai_enc.py`, `rai_lzss.c`
- `magic[4] ^ 0x72`, u32 size, payload `^ 0x72`. `RAIB` stored, `RAIC` = Okumura LZSS N=4096 F=18 THRESHOLD=2,
  ring zero-filled, r = N-F; flag byte LSB-first, 1 = literal; match = `lo | (hi & 0xF0) << 4`, len `(hi & 0xF) + 3`.
- Encoder = Okumura binary-tree matcher with a zero ring: reproduces **all 44,136 retail blocks byte-for-byte**
  (183,608,827 B compressed of 312,864,051 B). Retail RAIB/RAIC choice: RAIC iff LZSS output < plain size.
  C ~12 MB/s; pure-Python fallback ~0.2 MB/s, identical output.
### gundam.dat / gundam.idx / gundam.md5 - `tools/build/gdat.py`
- idx: `PIDX0`, u32s at 0x08 = `[2, 0x70 nodes, 17488 nodes, 1, 0x667f0 set mirror, 0x8cd4, 0x6f4c4 strings, 0x5dbd]`.
  24-byte nodes: dir `(1, name_off, child_count, first_child, 0, 0)`, file `(0, name_off, 0, dat_offset, size, 0)`.
- dat: plain bodies, sector aligned, zero padded. md5: MD5 per body in depth-first node order (17,347 files).
  One zero-size node (`voice/o__kgk/518.at3`) shares its offset with `519.at3` (never rewritten in place).
- Files only in gundam.dat that we change: `data/menu/mission/event/event.csv` (crawls), `data/ark/option/tips_gim/*`
  (95 HOW TO pages); 187 gundam.dat GIMs are byte copies of fileset ones and get the same replacement.
### ISO - `tools/build/iso_write.py`, `build.py`
Single PVD, no Joliet. Changed files are written in place, grown in place by moving small blockers, or relocated to the
end; directory records and PVD volume size updated; SHA-1 read-back, overlap check, optional pycdlib open + extract.
`build.py selftest-noop` re-encodes everything and proves retail equality. CHD: `tools/build/chd/iso2chd.py`
(chdman createdvd equivalent, 2048-byte hunks) + `chdverify.py`.

## 2. Text
### CSV - `tools/text/csvparse.py`, `insert.py`
- cp932, CRLF, `,` split; `CsvCategory,<name>` sections, next line = field names; files with no CsvCategory use line 0.
- Loader [dis] `0x48558` (from `0x49728`; second scanner `0x49860`). Cell unescape `0x48B34`: `"` toggles quote mode and
  is dropped, `""` inside quotes = literal `"`, `\n` (backslash-n) = newline. **Only `event.csv` is read through the
  unescaping path in practice**; inst_mission/charamake/... print quotes literally (v0.5 bug #2). `insert.py
  --quote-csv` is used only for the gundam.dat step.
- Comma alias: English `,` is written as `0x60` (backtick, unused in all game CSVs); the patched table maps 0x60 to the full-width comma (SJIS 8143).
- Record id `csv:<path>:<line>:<col>`; `gd:csv:...` for gundam.dat-only files.
### FES 4.21x scripts - `tools/text/fes.py`
Pool offset = u16 at `0x12`; pool = NUL-terminated cp932 strings to EOF. String operands: the u16 after an instruction
word whose low u16 is `0x0058` (message/object label) or `0x002D` (object/name). Insertion appends English to the pool
(identical strings shared) and repoints every operand (asserting the old value); pool offsets must stay < 0x10000.
Record id `fes:<path>:<pool offset>`.
### Text engine - EBOOT [dis]
| VA | role |
|---|---|
| `0x90FE0` | main j14 string draw (loop `0x91110`): 0 end, `0x0D` skip, `0x0A` newline, `{` -> control parser `0x909AC`, SJIS pair -> code-list lookup, single byte -> table `0x3330E8` |
| `0x90C30` | advance(ctx, font, char, size); retail j14: lead 0x81-9F/E0-FC -> size, `(`/`[` -> size - size/2, others round(0.8*size) |
| `0x916C8` | fit-to-width wrapper (51 callers): measures (`0x92704`) and scales char width when wider than the box (squeeze, never clips) |
| `0x925C8` / `0x92704` / `0x927D0` | measure one line / max line width / clip (writes NUL at limit) |
| `0x909AC` | control codes `{C=RRGGBB}` `{CE}` `{B=..}` `{BE}` `{S=..}` `{SE}`; a missing `}` stops the draw |
| `0x8FF80` | draw one glyph (page = idx/2048, CLUT = idx&1) |
Fonts: descriptor pointers at `0x3AE2DC[id]`; j14x14 desc `0x3AE448`; 4bpp texture, two 2bpp glyphs per cell, 32 cols,
6,953 SJIS codes in the code list `0x3AAC64`, buckets by trail&0xF at `0x3AE2B8`. **No ASCII glyphs**: bytes
0x20-0x7A map through `0x3330E8` to full-width SJIS. e-fonts (e06x06/e06x08/e10x10/e10x12t/e10x12w) are ASCII
proportional via a (left,right) bearing table at desc+0x28 (HUD/number renderers).

## 3. EBOOT patches (all in `patches/eboot_en.json`)
Module: relocatable PRX (`e_type 0xFFA0`), base VA 0. Seg0 file = VA + 0xA0; seg1 (.data/.bss, VA `0x39D940`) file =
VA + 0xC0. R_MIPS_32 words store `target - segbase[addrbase]`; HI16/LO16 pairs likewise; R_MIPS_26 for j/jal.
New code uses PC-relative branches only (no j/jal/lui-of-address), so it needs no relocations.
### VWF (`tools/eboot/vwf_build.py`, `apply.py`)
- **NEWADV** at `0x8FE74` (dead code: no callers, no relocs in `0x8FE74-0x8FF4F`), 44 instructions + 48-byte 4-bit
  width table **WT** at `0x8FF20`: e-fonts -> original `0x90C30`; byte 0x20-0x7A -> `WT[c]`; lead 0x81/0x82 -> trail read
  via `t0`, code searched in `0x3330E8` -> same width; else original routine. Returns `(w*size+7)/14`.
- Call sites switched: draw `0x911D0`, measure `0x92688`, clip `0x92850`; the char pointer is passed in `t0` by
  replacing unused `move a0,..` at `0x911C8`, `0x92680`, `0x92824`, `0x92898`.
- Draw: `0x91488` -> `b 0x915D0` (single-byte glyphs drawn unscaled at pen x: removes the 0.8x squeeze and the `(`/`[`
  half-cell shift); `0x91408` (0x60 forced to a box glyph) disabled; `0x91560` jump table bypassed.
- Table `0x3330E8` entries fixed: `$ & < > @ ^` and `` ` `` -> full-width forms (backtick -> full-width comma, SJIS 8143).
- **SPX** at `0x8FF58-0x8FF7F` (dead words of the old 0x8FF20 helper; `0x8FF68/0x8FF6C` keep their relocated
  `lui v1,0x33 / addiu v1,v1,0x31ac`, executing them only clobbers v1): space after a byte with `(prev & 31) in {6,18,20}`
  (f r t, also F R T 2 4 &) -> width index `0x5F` (5 px @14), else `0x5E` (4 px).
- e-font space: `0x90D7C` `sra v1,a3,2` -> `sra v1,a3,1` (5 px @10, 6 px @12).
- Font: 91 full-width glyphs re-cut as left-aligned proportional glyphs from the game's own art (custom: hyphen,
  upright `!`, comma with tail, narrow `/`, 7-px `_`; `1` centred in 6 px; r/f/t at ink width; space 4 px).
  Widths @14: space 4, a8 b9 c8 d8 e9 f5 g8 h8 i3 j5 k8 l3 m12 n8 o9 p8 q9 r5 s8 t5 u8 v9 w13 x9 y9 z9.
  `vwf_build.py` regenerates the font from the retail font file; the repo checks its SHA-1.
- Off-limits for other patches: `0x8FE74-0x8FF7F`, `0x90D7C`, `0x91408`, `0x91488-0x9148F`, `0x91560`, `0x911C8`,
  `0x911D0`, `0x92680`, `0x92688`, `0x92824`, `0x92850`, `0x92898`, table `0x3330E8-0x3331A3`.
- Verified [emu] (`emu_check.py`, `emu_pair_check.py`): 152 pure-Japanese strings draw identically (glyph indices and
  pen x) on retail vs patched; English: measure == draw extent, right-aligned start == x - measure, no squeeze;
  full-width Latin == ASCII; control codes skipped by the measurer.
### Strings (`strings_inv.py`, `strings_inv_extra.py`, `eboot_text.py`, `build_eboot.py`)
- Inventory 10,561 entries; 1,855 referenced Japanese strings; refs = pointer words (w32) and lui/addiu pairs (lo16
  with hi16 location and "shared lui" flag); `inner_refs` = pointers into the middle (suffix-merged strings: never edit
  in place).
- Policy: in place when it fits `slot_bytes` and has no inner refs; else relocate to a freed slot or to a **new PT_LOAD
  segment** appended at VA `0x16C2000` (after .bss; program header table moved to EOF, `e_phoff/e_phnum` updated).
  Pointer words rewritten as `new - segbase[addrbase]`; HI16/LO16 rewritten when the lui feeds only this string;
  shared lui -> only a free slot in the same 64 KB window, else FAIL. Relocation entries are untouched.
  v0.6.2: 1,836 in place, 520 relocated, 1 FAIL (`eb:333008`, code points at +8/+12 and its lui is shared).
- Record tables (no per-string pointer, in place only): MISSION VA `0x2EC1EC` (file `0x2EC28C`), stride `0x88`, 253
  records (0-181 missions, 182-243 stage names `mv_*`, 244-252 dev/test): `+0x00` title char[0x30], `+0x30` u32 id,
  `+0x34` char[8] code (`me_0400`; `+0x35` series letter read at `0x881B8`). Code indexes it as
  `lui 0x2f / addiu -0x3e14` + `(idx<<7)+(idx<<3)` (e.g. `0x881A0`, `0x9ED90`, `0x2210F4`). PILOT VA `0x364FC4`, stride
  `0x54`, 316 records, `+0x00` name char[0x20], `+0x20` ptr. 289 names translated in place (longest 33 B).
- Overrides: `eb:3963fc` default pilot name "New Pilot" (copied by a fixed 17-byte inline memcpy at
  `0x239A58-0x239AD0`, OSK limit 10 chars), `eb:3966c4/c8` gender "M"/"F" (field ~1 full-width char wide),
  `eb:3961c0` "◆Question %d" (◆ = SJIS 819F, not in `0x3330E8`, so NEWADV falls back to the 14-px advance),
  `eb:3919b0` "Squad " / `eb:3919a8` "" (squad-name prefix/suffix, v0.6.1), `eb:3951b8` "Create Room" and `eb:39742c`
  shortened storage-full message (inline copies, v0.6.2). All in `tools/eboot/eboot_overrides.json`.
- Name entry limits [dis] (OSK setup `0x85B94`, limit -> OskData+0x30): pilot 10 (`0x23B3E0`), squad 10 (`0xA4828`),
  room 12 (`0x2273CC`), title 1 (`0xB3914/0xB3984`).

## 4. The lookup-key bugs (v0.3 #23 battle crash, #21/#19 prologue hang)
- Mechanism: CSV sections and columns are found by **name** using strings in the EBOOT; cell getters `0x48160` (int)
  and `0x481E8` (string), column index lookup `0x478EC` [dis]. A translated key misses silently: getters return
  0/empty, so the mission loader built broken objects (crash) and the crawl got no text and a zero/garbage length.
- Battle crash: data/generator + data/locate column names `eb:392e5c-393038` (keys such as display name,
  main weapon, durability, pilot, faction, spawn method, route, formation...). Also HOW TO categories
  `eb:397e58-397eb0` (tips_data.csv; symptom "page 1/0") and charamake categories/aptitude columns `eb:39603c-3960f0`.
- Prologue: loader `0x9CDF0-0x9D1DC` opens `eb:38a5ec` (event.csv path, `0x9CE0C`), category `eb:38a610` "prologue"
  (`0x9CE30`), row `g%s`/`ID`, then columns by name: scroll direction `eb:38a654` (value compared via strcmp `0x2A6130`
  with up/down/left `eb:38a664/668/66c` -> mode 3/2/1/0 at +0x38), scroll speed `eb:38a674` (+0x1C; crawl length +0x2C =
  speed*10), text 1/2 `eb:38a688/694` (copied by `0x2A619C` to +0x40/+0x440). event.csv lives only in gundam.dat, so
  the first key scan (fileset only) missed it.
- Found by: component bisect ISOs (`tools/build/bisect.sh <ver> noFES|noCSV|noIMG|retailEB`): prologue hung on v0.4,
  noFES, noCSV, noIMG; worked on retailEB -> EBOOT. The battle crash was fixed first (v0.4) after the HOW TO "1/0"
  symptom exposed the class of bug; the prologue loader was then located statically.
- Fix: `translations/eboot_keep_jp.json` (88 ids; maintainer file `work/tl/merge/keep_jp.tsv`), generated by
  `tools/text/find_eboot_keys.py` (rule: original string equals a CsvCategory name or header cell of any original CSV in
  fileset **and** gundam.dat, plus three whole key tables; `--suspects` lists EBOOT strings that appear as CSV values for
  review). Verified: all 88 byte-identical to retail in EBOOT_en.BIN; loader code `0x9CD00-0x9D1E0` unchanged.
- Related: `inst_skill.csv` column 0 (skill-name key) carries the same English as the EBOOT skill-name table
  `eb:390c7c..` (`translations/text_extra_ids.json`); `data/mission/*` numeric_battle id cells stay Japanese.

## 4b. Digit tables and inline copies (v0.6.1 / v0.6.2) [dis+emu]
- `0x201D90` expands message text: `$NN` string var, `%NN` int var (1-2 digits), `%%NN` var 100+NN, `%` + non-digit
  = literal. `0x1FF5B4` int -> text: `sprintf("%d")`, then 2 bytes per digit from **`eb:393484`** (full-width 0-9,
  20 B); negative -> `eb:393474` ("unknown(%d)").
- `0x1C1BF8` / `0x1C2180` squad name: `sprintf("%s%s%s", *0x3BD474, u16 digits from **eb:391990**, *0x3BD470)`
  (prefix "Squad ", suffix "").
- Both digit tables had been translated to ASCII -> garbage numbers; now in keep_jp (90 ids total).
  Check: `tools/eboot/numfmt_check.py EBOOT` emulates both paths, exit 1 on a wrong number.
- Inline copies: `tools/eboot/inline_copy_check.py [EBOOT_en.BIN]` finds lwl/lwr/lbu/lhu runs at constant offsets from a
  string address and block-copy loops (end pointer `addiu`), copy length L = highest byte read + 1; English must satisfy
  `len+1 <= L` (`LOOP` copies: `len+1 <= len(JP)+1`). v0.6.2 hits: `eb:3951b8` copied 15 B at `0x22660C` into
  `0x130DCA4` and `strcmp`ed at `0x227204`; `eb:39742c` copied as 103 B at `0x24B8A0` (0x60 loop + 7 tail). Others OK:
  New Pilot 10/19, Restore Defaults 17/17, Squad Battle msg 30/31, Container Battle msg 34/35, None 5/5.
  It needs the private string inventory; `build_version.sh` skips it in repo builds (the EBOOT is sha1-checked there).
- Audits: `key_audit.py` (strcmp-family compares, CSV lookups `0x4949C/0x478EC/0x481E8/0x48160` + 45 wrappers, args
  back-sliced to constant strings; char-indexed reads) and `key_audit_csv.py` (kept-JP compare constants vs built CSV
  cells). Finding: `eb:392e5c` "Glemy & Ple Two" is `strcmp`ed (`0x1F7540`) with the locate CSV display-name cell
  (`mo_3100_1_0`, `mg/mh_0500_1_5/6`): the two English strings must stay identical.
- HOW TO categories: cursor `0x253940` state 2 is plain +-1 mod 8; the v0.6.1 "skip" was the Shop/Network label sprites
  swapped in our tips.ark/tip_00 spec (fixed in v0.6.2).
- Shop Skills Limit column alignment: list +0x1404 field +2 (1 right, 2 left, 3 centre; `0x8CD54`), init `0x240244` = 3.
- `PROTECTED` (`eb:38e7a8`, table `0x3AFAD0`) is original English, drawn red by `0xB8CA0` for weapon id 0x476 (locked).

## 5. Images
### GIM - `tools/img/gimcodec.py`
`MIG.00.1PSP`; blocks 2 root / 3 picture / 4 image / 5 palette / 0xFF info (u16 id, u16 0, u32 size, u32 next,
u32 data_off). Present: INDEX4 and INDEX8 with RGBA8888 palettes (16/256), swizzled (16x8-byte blocks) or linear;
11 map textures with a second RGBA8888 picture. Round trip decode -> PNG -> encode (original as template) is
byte-identical for 11,084 fileset + 313 gundam.dat + 328 .gfp-embedded GIMs.
### ARK - `tools/img/ark.py`, `ark_patch.py`, `layo_render*.py`
`ARK ARKF`: TEXS (32-byte texture names), TXOS (0x30-byte sprite rects: [2] tex index, [3..6] u v w h, [11] sprite id),
LAYO: payload name[32]; u32 hdr[9] at 0x20 = (?, ?, ?, ?, node_count, layer_w, layer_h, node_size 0x50, keys_off);
node (0x50 B): u32 size, u32 type (5 sprite, 4 sprite/child-layer ref, 1/2 rect/group), name[32] at +0x10,
i32 w, h, pivot_x, pivot_y at +0x30, sprite id at +0x40. Keys per node: u32 60, u32 nkeys, keys of u16 size 0x34 +
u16 0x14 + ints: [5] x, [6] y (top-left in layer), [7] colour/alpha, [11]/[12] scale %. **The sprite rect is scaled
to the node's w x h**: widen TXOS and the node together.
Edits: charamake.ark (Pilot Edit labels, Gender label x 197->184), p_menu.ark (pause), taisen_0.ark (VS), shop.ark,
tips.ark (HOW TO categories; v0.6.2 Shop/Network sprite swap fixed), result_0.ark (results; v0.6 FUNDS EARNED aligned);
restriction tags `menu/face/rest/rest_*` (v0.6: 106/109/112 MEISTER ONLY; JP "GM-only" means Gundam Meister; 001 CYBER-NEWTYPE;
103/104/107/110/113 NT/CYBER-NT); all applied by `build_out.py` from `spec['arks']`.
### Rebuild
`gen_spec.py` (+ `spec_r3.py`, `translations/title_cards.tsv`) -> spec JSON (wording, rects, styles: Roboto Condensed
Bold / Italic Bold, Liberation Serif for the EXAM cut-in; ink sampled from the originals) -> `relabel.py` (clear modes
transparent/sample/rowmode/colcopy/inpaint; outline, shadow, glow, gradient, auto-fit, shared group sizes; pixels mapped
to the image's own palette; only edited rects change) -> `build_out.py` writes every byte-identical copy in both
archives. HOW TO: `tools/img/howto/build.py` re-typesets the 95 INDEX8 371x220 pages (`pages_*.py`; per-page checks:
same size/format/dims/swizzle, palette bytes unchanged, decode == source PNG). All results are checked against
`patches/images_expected.json`.

Objective banner tiles (`demo_*.gim`, 96 or 192 px) are drawn by the game as 48 px sprites at about 0.8 scale with nearest sampling; a column is lost or doubled at each sprite join, which cut letters in v0.6.3. Since v0.6.4 these ops carry `seams: [48, ...]`: `relabel.seam_mask` places the glyphs one by one, pushes glyphs right where needed and searches the start offset and size so the white fill stays off columns 47-48 (the dark outline may cross), with the least added space, then centred. MISSION COMPLETE (3 joins) and VICTORY TERMS CHANGED (5) are left unseamed.

## 6. Building from this repo
```
pip install -r requirements.txt
tools/repo/build_public.sh ULJS-00281.iso ULJS00281.BIN v0.6.2
```
Steps: `tools/setup_vm.sh` (copy ISO to `~/w/base.iso`, MD5 check, decode fileset.dat -> `~/w/fs`, gundam.dat minus
.at3 -> `~/w/gdall`) -> `tools/repo/restore_work.py` (inventories from your files, sha1-checked; EBOOT runs; font via
`vwf_build.py`; title cards; HOW TO sources) -> `gen_spec.py`, `build_out.py` (cwd `~/w`), `howto/build.py`,
`verify_images.py` -> `tools/build_version.sh` (insert CSV/FES with `--comma-alias 0x60`, gundam.dat crawls with
`--quote-csv`, font, images, ISO with `--eboot`, CHD + verify). Typical: decode ~3 min, images ~1 min, ISO+CHD ~1 min.

Verification done for this commit: built with `GAS_TL=<repo>` from fresh inputs (empty `work/`): all 1,324 staged files
are byte-identical to the maintainer's v0.6.2 stage and the ISO MD5 is `8f5326d596d57389f9dbc778ec25ea01` (= v0.6.2).
The repo copy of `tools/img/howto/build.py` also decodes the originals that a page's `pre_patch` borrows (a fresh
build otherwise failed tip01_04_00, which borrows from tip01_04_01).

**Needs the private work tree** (not reproducible from the repo alone): `tools/text/merge.py`, `prepare_text.py`,
`wrap.py` refits, `tools/eboot/build_eboot.py` (string build from the Japanese inventory + glossary),
`records_tr.py`, `strings_inv*.py` outputs, `tools/tl/*` glossary building, `gen_title_cards.py`. Maintainers export the
public data with `tools/repo/export_from_work.py`.

## 7. Dead ends and lessons
- v1.1 (an older partial fan patch) was used only as a reference; its '@' comma alias and 0.8x-squeezed ASCII were
  replaced by the VWF and backtick alias.
- Quoting every CSV cell (v0.5) to get real commas/quotes: most CSVs are read raw, so quotes were printed (v0.5.1 fix).
- Treating every EBOOT string as display text: some are lookup keys (v0.4/v0.5), digit tables indexed 2 bytes per digit
  (v0.6.1) or sources of fixed-length inline copies (v0.6.2). Audit tools now cover all three.
- Inventory filter that dropped strings containing bytes 0xA1-0xDF (meant for half-width kana) also dropped SJIS trail
  bytes -> 213 mission/pilot names missed until the v0.3 playtest.
- Key scan over fileset.dat only missed gundam.dat-only `event.csv`.
- Widening TXOS without the LAYO node -> squeezed labels (v0.1 Pilot Edit).
- The HOW TO topic colour (black vs blue) is not a bug: `0x253DC4` -> `0x88260` bit test of save+0x2998 (read/unread).

## 7b. v0.6.5
- UTF-8 savedata-utility strings: pointer table at VA `0x3A9A4C` (indexes 0, 4-15); `eb:333008` ("Delete save data?",
  VA `0x333008`, file offset VA+0xA0) is patched in place. The "inner references" reported for it earlier were false:
  the `lui` at `0xD4DF8/0xD4DFC` builds `0x373010/0x373014`. Patches live in the private `ui_eboot.json` and reach the
  repo through `patches/eboot_en.json`.
- `PARAM.SFO` TITLE rewritten in place (`build.py --sfo-title`), same file size.
- v0.6.4 shipped `intro_mj_0205.gim` cut to 7,168 of 9,572 bytes (copy step). `gate.py` checks GIM header size against
  file length and compares every staged file with its copy read back from the ISO.
- HOW TO per-page repairs are hooks in `tools/img/howto/fixes.py`, applied to 18 pages.
- `tools/repo/build_public.sh` used `$W` without setting it.

## 7c. v0.6.6
- Images only: 28 HOW TO GIMs differ from v0.6.5. In the ISO only `gundam.dat` and `gundam.md5` change.
- `tools/img/howto/fixes.py`: `tip02_00_00` and `tip03_07_00` rewritten. New `RESIDUE` table for 26 pages, applied after
  any existing page hook (after erasing, before typesetting). Ops: `flat` (per-row median over the same phase of the
  7 px grid), `dx`/`dy` (copy from an offset), `col`/`row`, `mirror`, `unink` (restore original pixels, inpaint only ink
  below a luminance threshold; used where mirroring failed on the console drawing of `tip06_01_00`).
- Pitfalls: rects 1-2 px too low leave dots; a rect 3 px too wide clipped a table border on `tip04_04_00`.
- Review method: erased-only renders against the originals at 3x.

## 7d. v0.6.7
- `data/menu/guide_bar/msg.csv` (one copy, fileset.dat set `guide_bar`): 10 cells. Usable width is about 415 px at 14 px
  text (widest line seen on screen without clipping: 414 px), not the 500 px budget used by the refit pass.
- 285 `.fes` strings in 86 scripts (27 distinct texts): 0x20 <-> 0x0A swaps only, same length and pool offsets. Message
  op `0x58` prints a string with `$NN` variables; op `0x2D` with bit 15 of its argument sets variable `NN` to a pool
  string. Each message was measured with every value its own script assigns; the box limit is 266 px.
- `wrap.py` assumes 120 px for `%s` and does not expand `$NN`: do not re-run it over these records.
- In the ISO only `fileset.dat` (87 entries in 87 sets), `fileset.md5` and the set table mirrored in `gundam.idx` differ
  from v0.6.6.

## 8. Known issues (v0.6.2 and later)
- PPSSPP only (decrypted, unsigned EBOOT).
- Faint smears remain in the semi-transparent background art of some HOW TO pages (e.g. `tip00_03_01`,
  `tip03_09_00`, `tip05_00_00`); no readable Japanese found.
- Unseen in game: MISSION COMPLETE after a win, network play, some shop tabs.
- Open wording decisions: CD/BM vs Coord./Boosted tag abbreviations, preset pilot names shortened to the 10-char OSK
  limit, BGM titles not checked against the official soundtrack.
- 13-17 long official titles are 1-16 px wider than the widest Japanese title and may be slightly squeezed.
- A small mark after some EXTRA mission titles (likely a status mark drawn by the list, not text) - unconfirmed.
- Prologue 0079 narration wording not checked against the official dub.
