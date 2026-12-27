# Mobile Suit Gundam: Assault Survive - English fan translation (v0.6.7)

An English translation for the Japanese PSP game **Kidou Senshi Gundam: Assault Survive** (game ID **ULJS-00281**),
built from your own copy of the game.

This repository contains **only** tools, English text and our own patch code. It contains **no game data**: no ISO, no
EBOOT, no archive entries, no textures or image pixels, no Japanese script. Japanese strings are referred to by record id
and the SHA-1 of their original bytes. Everything game-derived is produced on your machine from your own copy and stays
in the git-ignored `orig/` and `work/` folders.

| | |
|---|---|
| Status | v0.6.7 - internal test build, **PPSSPP only** (uses the decrypted EBOOT); playable from Pilot Edit through missions, results, shop, VS setup and HOW TO |
| Text | 10,184 CSV/script strings (711 CSV files, 182 mission scripts), 2,356 EBOOT strings (menus, mission and pilot names), 32 prologue/epilogue crawl cells |
| Images | 334 redrawn UI images/layouts (title cards, menus, stamps, banners) + 95 HOW TO pages, all rebuilt from your own textures |
| Engine | proportional font (VWF) in the system text renderer, word-space fixes, string relocation into a new ELF segment |

## Documentation (three levels)

- [docs/01-overview.md](docs/01-overview.md) - what the translation does, in plain language
- [docs/02-engineering.md](docs/02-engineering.md) - for software engineers new to ROM hacking: how the game stores
  things, how each problem was solved, and how the two big bugs were found
- [docs/03-technical.md](docs/03-technical.md) - for ROM hackers: offsets, formats, routines, hooks, commands, dead ends
- [CHANGELOG.md](CHANGELOG.md) - version history

## What you need

- Linux (or WSL) with Python 3.10+, `pip install -r requirements.txt`, gcc (optional; speeds up the LZSS encoder ~40x).
  About 5 GB of free disk for the decoded game files and the output.
- Your own ISO of the retail game, **ULJS-00281**, MD5 `7406e7f7b8ad4136583431bd94da759b`.
- The **decrypted** EBOOT of that ISO: in [PPSSPP](https://www.ppsspp.org/) turn on *Settings > Tools > Developer
  tools > "Dump decrypted EBOOT.BIN on game boot"*, start the unmodified game once, and take
  `PSP/SYSTEM/DUMP/ULJS00281.BIN` (SHA-1 `9a3421424c3b020b2284ffd22a165a30dd066417`).

## Building

```
tools/repo/build_public.sh /path/to/ULJS-00281.iso /path/to/ULJS00281.BIN v0.6.7
```
This decodes the game into `~/w`, rebuilds the inventories from your files (every Japanese string is checked against the
hash stored with its translation), applies the EBOOT patch runs, rebuilds the VWF font from your font, draws the English
images onto your textures, checks every result against `patches/images_expected.json`, and writes
`~/w/out/GAS_en_v0.6.7.iso` and `.chd`. Load either in PPSSPP. It will not run on a real PSP (the EBOOT is not re-signed).

### What the repo build reproduces (honest status)
- **v0.6.2: the whole ISO is byte-identical to the maintainer's build** (ISO MD5 `8f5326d596d57389f9dbc778ec25ea01`):
  verified by building from this repo with fresh inputs and comparing every staged file and the final ISO.
- v0.6.3 (maintainer ISO MD5 `466d16305201253b0fa9dc47abe00268`) changes only exported text records and EBOOT patch runs;
  a full rebuild from the repo has not been re-run for it yet.
- v0.6.4 (maintainer ISO MD5 `716b6acfa58614bec7259d3e40a76d85`) adds 16 redrawn banner tiles to v0.6.3 (rendered by `relabel.py` from your ISO); a repo build of v0.6.4 has not been compared byte for byte yet.
- v0.6.6 (maintainer ISO MD5 `a2cfebab4cae5fe1e9a2a99adfc61a14`): a clean build does **not** reproduce every picture, so
  `verify_images.py` stops it. On the maintainer's cloud machine (Pillow 13.0 / OpenCV 5.0) 424 of 429 match. The five
  that differ are `2d_ope151_0.gim` (depends on the Pillow version: 12.3 matches, 13 does not) and the HOW TO pages
  `tip03_03_00`, `tip03_09_00`, `tip05_00_00`, `tip06_00_01`. On a second machine (Pillow 12.3 / OpenCV 5.1) 92 of the
  95 HOW TO pages match and `tip00_03_01`, `tip05_00_01`, `tip05_01_00` differ. The HOW TO differences are
  machine-specific: library versions (OpenCV 4.10 to 5.1) and CPU-feature switches did not explain them and the exact
  factor is unknown. The three on the second machine differ by 8 to 90 pixels, at most 15 of 255 per channel, which is
  not visible. All other pictures match.
- v0.6.7 (maintainer ISO MD5 `ad9c88ea9ea6899c5168e2b4b7baff9a`) changes only exported text records on top of v0.6.6; a repo build of it
  has not been run, and the picture differences listed for v0.6.6 still apply.
- The CHD is made from that ISO by `tools/build/chd/iso2chd.py` and verified against it (`chdverify.py`).
- **Editing the translation needs the private working tree.** The repo build inserts the final, already wrapped English.
  Re-running the translation pipeline itself (merge, refit, wrap, EBOOT string build, glossary build, title-card
  generation) needs the maintainer's `work/` data, which holds the Japanese inventories, agent batch outputs, the
  Japanese glossary and the v1.1 reference patch. Those tools are included (`tools/text`, `tools/eboot`, `tools/tl`)
  but cannot run from this repo alone. The EBOOT therefore ships as hash-checked patch runs (`patches/eboot_en.json`),
  not as a string build.

## Repository layout

| path | what |
|---|---|
| `translations/text_csv.json`, `text_fes.json`, `text_gd.json` | final English per record id (`csv:<file>:<line>:<col>`, `fes:<file>:<pool offset>`, `gd:csv:...`), with `h` = SHA-1 of the original cp932 bytes |
| `translations/text_extra_ids.json` | record ids that are lookup-key cells (skill-name keys) and their hashes |
| `translations/eboot_strings.json` | EBOOT English per string id (`eb:<VA>`), with hash and in-place/relocated (informational; the build uses the patch) |
| `translations/eboot_keep_jp.json` | the 90 EBOOT strings that must stay Japanese (CSV lookup keys, full-width digit tables) |
| `translations/glossary.csv` | names and terms: `jp_sha1` -> English, short form, category, era, confidence |
| `translations/title_cards.tsv`, `howto_text.json` | English of the mission title cards and HOW TO pages (Japanese as hashes) |
| `patches/eboot_en.json` | EBOOT byte runs `{file_off, orig_sha1, new_hex}` + appended segment; no original bytes |
| `patches/font_expected.json`, `images_expected.json` | SHA-1 of the rebuilt font and of every rebuilt image/ARK |
| `tools/` | the project tools (archives, codec, ISO/CHD, EBOOT, VWF, text, images, HOW TO); `tools/repo/` = public build scripts |
| `scripts/scrub_check.sh` | pre-publish check (no Japanese text, no game data, no private paths, only the no-reply identity) |

Tool paths: scripts read the project root from `GAS_TL` (default: this repository); decoded files live in `~/w`.
Fonts in `tools/img/fonts/` are Roboto Condensed and Liberation Serif (both SIL Open Font License).

## Credits and legal
Fan translation, not affiliated with Bandai Namco or Sunrise. You need your own legally obtained copy of the game.
Names follow the official English of the Gundam anime where one exists.
