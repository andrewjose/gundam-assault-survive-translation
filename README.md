# Mobile Suit Gundam: Assault Survive - English fan translation (v0.5.1)

An English translation for the Japanese PSP game **Kidou Senshi Gundam: Assault Survive** (game ID **ULJS-00281**),
built from your own copy of the game.

This repository contains **only** tools, English text and our own patch code. It contains **no game data**: no ISO, no
EBOOT, no archive entries, no textures or image pixels, no Japanese script. Japanese strings are referred to by record id
and the SHA-1 of their original bytes. Everything game-derived is produced on your machine from your own copy and stays
in the git-ignored `orig/` and `work/` folders.

| | |
|---|---|
| Status | v0.5.1 - internal test build, **PPSSPP only** (uses the decrypted EBOOT); playable from Pilot Edit through missions, results, shop, VS setup and HOW TO |
| Text | 10,184 CSV/script strings (711 CSV files, 182 mission scripts), 2,357 EBOOT strings (menus, mission and pilot names), 32 prologue/epilogue crawl cells |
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
tools/repo/build_public.sh /path/to/ULJS-00281.iso /path/to/ULJS00281.BIN v0.5.1
```
This decodes the game into `~/w`, rebuilds the inventories from your files (every Japanese string is checked against the
hash stored with its translation), applies the EBOOT patch runs, rebuilds the VWF font from your font, draws the English
images onto your textures, checks every result against `patches/images_expected.json`, and writes
`~/w/out/GAS_en_v0.5.1.iso` and `.chd`. Load either in PPSSPP. It will not run on a real PSP (the EBOOT is not re-signed).

### What the repo build reproduces (honest status)
- **Text, EBOOT and font: byte-identical to the maintainer's v0.5.1 build** (verified: every staged CSV/FES file,
  the font and the EBOOT match).
- **Images: 13 of 429 differ from v0.5.1 on purpose.** The image specs in `tools/img/` were snapshotted while the v0.6
  polish was in progress (restriction tags "NT/CYBER-NT ONLY", HOW TO Versus page names, results layout). Those entries
  carry `v0.5.1_sha1` and a note in `patches/images_expected.json`; the ISO you build is therefore v0.5.1 text + these
  13 newer images (maintainer test ISO MD5 `18db53180b9c6e3250d6a19c6a96e24d`).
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
| `translations/eboot_keep_jp.json` | the 88 EBOOT strings that must stay Japanese (CSV lookup keys) |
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
