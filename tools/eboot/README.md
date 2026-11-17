# tools/eboot — Gundam Assault Survive EBOOT tools

All scripts assert original bytes and never touch orig/. Python 3 + capstone, Pillow, unicorn (`pip install --user unicorn`).
Decoded game files expected under ~/w/fs (font: ~/w/fs/data/extra/font_data_j14x14.fnt). Findings: work/eboot/NOTES.md.

| file | purpose |
|---|---|
| eb.py | ELF/segment/relocation helpers (`load`, `v2o/o2v`, `relocs`, `refs`, `dis`, `cstr`) |
| fnt.py | font_data_*.fnt codec (2 glyphs per 4bpp cell), `glyph`, `put`, `sheet` |
| mips.py | tiny relocation-free MIPS assembler (PC-relative only) |
| vwf_build.py | builds VWF + comma-alias patches -> work/eboot/patches/vwf_eboot.json, vwf_font.json, font_data_j14x14.fnt, vwf_widths.json |
| apply.py | `apply.py IN OUT patch.json [...]` (asserts originals, idempotent, no overlaps) |
| emu.py / emu_check.py | Unicorn harness for measure 0x925C8 / draw 0x90FE0; regression orig vs patched |
| preview.py | renders sample text the way the patched engine does |
| strings_inv.py | EBOOT string inventory -> work/tl/eboot_strings.json |
| eboot_text.py | insert translations `{id: text}`; in place or relocate (freed slots / appended PT_LOAD) + verify |
| measure.py | pixel widths (patched and original engine), `--budgets` -> work/eboot/width_budgets.json |
| disasm.py | annotated .text disassembly |

Rebuild the test EBOOT:
```
python3 vwf_build.py
python3 apply.py $GAS_TL/orig/EBOOT_dec.BIN ../../work/eboot/EBOOT_test.BIN ../../work/eboot/patches/vwf_eboot.json
python3 emu_check.py ../../work/eboot/EBOOT_test.BIN        # expect ALL OK
```
Order for a full build: VWF patches (apply.py) -> eboot_text.py translations (may grow the ELF) -> ISO.
Off-limits for other EBOOT patches: 0x8FE74-0x8FF7F (NEWADV + SPX), 0x90D7C (e-font space), 0x91408, 0x91488-0x9148F, 0x91560, 0x911C8, 0x911D0, 0x92680,
0x92688, 0x92824, 0x92850, 0x92898, table 0x3330E8-0x3331A3.

## Round 2 additions
| file | purpose |
|---|---|
| build_eboot.py | full EBOOT build: orig -> VWF patches -> translations (glossary exact matches < out_eboot_*.json via eboot_batch_map.json < merge/tr_eboot.json < eboot_overrides.json) -> work/eboot/EBOOT_en.BIN + .report.txt/.json (fixed-slot overflows, shared-lui failures, cp932 errors, unknown ids, px wider than the Japanese). Values like `#NOTEXT#` are skipped. |
| eboot_overrides.json | engineering overrides: eb:3963fc default pilot name "New Pilot" (fits the fixed 17-byte inline copy and the 10-char OSK limit), eb:3966c4/3966c8 gender "M"/"F" (field is ~1 full-width char wide), eb:3961c0 "◆Question %d" (quiz header keeps the ◆, playtest v0.2) |
| wrap.py | balanced wrapping/refit with real glyph widths and width_budgets.json; `--report tr.json --tsv overflow.tsv --write wrapped.json` |
Relocation policy (eboot_text.py): pointer-only strings go to the appended segment (identical texts share one copy);
slots freed by relocation are reserved for strings whose lui is shared (must stay in the same 64 KB window).

## Record tables (playtest v0.3 #17)
| file | purpose |
|---|---|
| strings_inv_extra.py | mission (0x2ec1ec, stride 0x88, title char[48]) and pilot (0x364fc4, stride 0x54, name char[32]) table names missed by strings_inv.py -> work/tl/eboot_strings_extra.json (kind 'record', in place only) |
| records_tr.py | their translations (glossary, one JP = one EN; 'EX' variants) -> work/tl/merge/tr_eboot_records.json |
| records_check.py | `records_check.py EBOOT_en.BIN --tsv work/eboot/records_check.tsv`: emu measure/draw of every table name vs the widest original |
build_eboot.py loads both new files by default. After glossary changes: `python3 records_tr.py && python3 build_eboot.py`.

## v0.4 low fixes
| emu_pair_check.py | `emu_pair_check.py EBOOT_en.BIN`: space-after-f/r/t rule (SPX) and e-font space width, emu vs measure.py |
vwf_build.py now also emits SPX (0x8ff58-0x8ff7f) and the e-font space patch (0x90d7c); font and vwf_widths.json unchanged.

## v0.6.1
| numfmt_check.py | `numfmt_check.py EBOOT...`: emulates the int->full-width-digits routine 0x1FF5B4 and the squad-name builder 0x1C1BF8 (libc in Python); exit 1 if a number does not round-trip. Run after any change that could touch eb:393484 / eb:391990 (keep_jp). |

## v0.6.2
| key_audit.py | translated EBOOT strings reaching strcmp/strncmp/memcmp/CSV lookups (+ auto-found wrappers) or read per character -> work/eboot/key_audit.tsv (static, orig VAs; expect false positives from table over-runs and record-struct fields) |
| key_audit_csv.py | reverse check: compared strings kept JP vs the built CSV cells they match -> work/eboot/key_audit_csv.tsv |
| inline_copy_check.py | `inline_copy_check.py EBOOT_en.BIN`: compiler-inlined fixed-length copies (sizeof JP) of translated strings; exit 1 if the English does not fit with its NUL. Run after every build. |
build_eboot.py also applies work/eboot/patches/ui_eboot.json when it exists (small UI code patches; none active).
