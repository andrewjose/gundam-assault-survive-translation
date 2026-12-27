# Changelog

All builds so far are internal test builds for PPSSPP (they use the decrypted EBOOT). ISO MD5s are of the builds made
from the maintainer's retail copy; yours will match when built from the same retail ISO.

## v0.6.7 (2026-12-26) - ISO MD5 `ad9c88ea9ea6899c5168e2b4b7baff9a`, patch from the retail ISO: xdelta
- Guide bar: 10 help lines shortened (rows 204, 210, 281, 287, 295-298, 311, 353 of `guide_bar/msg.csv`); nine of them
  ran off the right edge of the screen.
- In-mission messages: 27 messages (285 places in 86 mission scripts) could overflow the box once the game inserted a
  long pilot, unit or ship name. Line breaks moved; the wording is unchanged.
- Nothing else changed: same EBOOT, font and pictures as v0.6.6.

## v0.6.6 (2026-12-23) - ISO MD5 `a2cfebab4cae5fe1e9a2a99adfc61a14`, patch from the retail ISO: xdelta
- 28 HOW TO pages cleaned of leftovers missed in v0.6.5: Japanese watermark slivers, a Japanese name tag, text on box
  borders, jagged box edges and small marks. No text or code changes.
- `requirements.txt`: pins Pillow 12.3.0 and lists OpenCV.
- Repository build: see the README for the pictures that do not reproduce exactly.

## v0.6.5 (2026-12-22) - ISO MD5 `dcc9e092a06feb10066239b529d2a794`, patch from the retail ISO: xdelta
- **Data Install works.** Every earlier build left `USRDIR/fileset.md5` stale, so the game reported the installed data
  as corrupted and switched Data Install off. The build now regenerates it (`tools/build/fsmd5.py`).
- The 13 save-utility messages and save/install data descriptions (stored as UTF-8, missed by the Shift-JIS scan) and the
  "Delete save data?" prompt are English. PARAM.SFO title is "Gundam Assault Survive".
- Mission title card "The Path to Walk EX" was shipped truncated (broken picture); fixed. All 26 EX cards now read
  "... EX" instead of "..._EX".
- 18 HOW TO pages cleaned of leftover Japanese watermarks and stray marks.
- BGM 12 is "Boy from Shangri-La"; HOW TO list entry and hint for "G" no longer lose their quotes.
- New build gate (`tools/build/gate.py`, `tools/text/jp_scan_utf.py`): every staged file is re-read from the ISO and
  the EBOOT is scanned for UTF-8/UTF-16 Japanese. `tools/repo/build_public.sh`: fixed an unbound variable.
- Repository build caveat: a clean build reproduces all but a few pictures. One (`2d_ope151_0.gim`) depends on the
  Pillow version (12.3 matches); a handful of HOW TO pages differ from machine to machine. See README.

## v0.6.4 (2026-11-27) - ISO MD5 `716b6acfa58614bec7259d3e40a76d85`, CHD MD5 `2eb97e743096112095b7241b98491da9`
- Objective banners: the game draws each two-kanji banner tile as two 48 px sprites, scaled down, and a thin line showed
  where they meet, cutting a letter ("ENEMY RETRE|ATED", "SUP|PLY SITE SIGH|TED"). `tools/img/relabel.py` has a new
  `seams` option that lays the word out glyph by glyph so the join falls between letters; `gen_spec.py` uses it for the
  15 two-part tiles and TIME UP. MISSION COMPLETE and VICTORY TERMS CHANGED are unchanged.
- First mission win checked (headless PPSSPP): win messages, ENEMY RETREATED, MISSION SUCCESS, battle result,
  pilot growth and the return to the menu are all English.

## v0.6.3 (2026-11-27) - ISO MD5 `466d16305201253b0fa9dc47abe00268`, CHD MD5 `feea2114179be5079756fd4a59508d9e`
- Faction-variant suit names now follow Bandai's official product names: "Gundam Mk-II (A.E.U.G.)" (was "(A.E.U.G. Type)"),
  "GM III (A.E.U.G.)", "Hizack (Titans)", "Hizack (Federation)", "Asshimar (Titans)", "GM II / Zaku Cannon / Zaku II F2 Type
  (Federation)". Equipment variants ("Space Type", "Desert Type", "Cold Districts Type") keep "Type", as Bandai does.
- Naming review: the other open name questions were settled by keeping the current names (no confirmed official English
  form, or the font has no Greek letters for "ν Gundam"); see docs or the maintainer notes.

## v0.6.2 (2026-11-17) - ISO MD5 `8f5326d596d57389f9dbc778ec25ea01`, CHD MD5 `a724dc5dfe14737a197bb994c06b5304`
- HOW TO: the Network and Shop category labels were swapped in the label art; Network topics reachable again.
- Network: default room name "Create Room" (the game copies and compares it at the Japanese length).
- Storage-full message no longer cut off (same cause: a fixed-length inline copy).
- New EBOOT check `tools/eboot/inline_copy_check.py`, run by every maintainer build.
- Repository: exported at v0.6.2; the repo build reproduces the v0.6.2 ISO byte for byte.

## v0.6.1 (2026-11-17) - ISO MD5 `5631feeb408951f290eefba461a0d36f`, CHD MD5 `ab7eb07b205c879f29fceaf06d54f6fe`
- Fixed numbers in messages (e.g. "Supply Point durability at 50%"): the game copies digits from a full-width digit
  table, which must stay Japanese. Squad names now "Squad 1".
- Shop: "Skill Name" and "Title" headers same size as the others; Titles tabs on one baseline.
- VS setup: stray line after "Sortie Limit [Terrain]" removed, all rows start at the same left edge, "Auto Skills" one style.

## v0.6 (2026-11-17) - ISO MD5 `047f5d8efc21fe1373f7004a9580f547`, CHD MD5 `b7f34cc4465cdc02c78308b3fa96e341`
- MS restriction tags: "GM ONLY" -> "MEISTER ONLY" (GM = Gundam Meister); NT/CD/BM tags unified with the HOW TO terms.
- Results: FUNDS EARNED aligned with the other rows.
- HOW TO VS pages use the VS menu mode names; "Area Exit Point"; "The Specter in Space" title made consistent.
- Builds now delivered as ISO + CHD.

## v0.5.1 (2026-11-16) - ISO MD5 `497ef18ccebcbf3a445190bde209775f`
- Fixed a v0.5 regression: briefings with quotation marks showed doubled quotes (`"" ... ""`). Quoted-cell escaping is
  now used only for `event.csv`, the one file read by the CSV reader that unescapes; every other CSV is written raw, as in v0.4.
- Repository: first public import (tools, English text keyed by record id + hash, EBOOT patch runs, image specs,
  three-level docs, scrub check).

## v0.5 (2026-11-16) - ISO MD5 `097b8cbbbbb5db8590a2d1bc25628e1b`
- Fixed: first-sortie prologue hang. The prologue/epilogue loader looks up `event.csv` columns by their Japanese names;
  those key strings in the EBOOT are now kept Japanese.
- Prologue/epilogue crawls translated (`event.csv`, the only text file stored only in `gundam.dat`).
- Quotation marks in CSV text now show in game (cells written quoted with `""` escapes; see v0.5.1).
- Results: SCORE / FUNDS EARNED; pause headers "Victory Terms" / "Defeat Terms"; wider word spaces (tuning list
  included); VS setup labels all one size; Shop Skills "Limit" header; Shop Titles tabs "Group 1/2/3", "Other".
- Titles: "I Want to Hold You, Gundam", "The Lightless Seabed"; "Flay Allster" spelling; 31 glossary names added.

## v0.4 (2026-11-16) - ISO MD5 `0e69079dee402702d3979e7d3a6bb23c`
- Fixed: HOW TO topic list empty, and the crash at battle start. The game looks up CSV sections/columns by name strings
  stored in the EBOOT; the 68 key strings that had been translated are now kept Japanese (this also covers the
  mission locate/generator columns and the aptitude-test tables).
- Translated 289 missed mission titles and pilot names (mission and pilot record tables in the EBOOT).
- HOW TO categories in English; OPTION, VS and SHOP menus redrawn at one size; "Faction"; VS lock/damage rule names;
  "MS deployed" popup fits in 2 lines; name-entry prompts shortened; skill-name keys matched.

## v0.3 (2026-11-16) - quiz bullet, Gender label, HOW TO part 1
- Quiz header "◆Question N" restored (translation override); Pilot Edit "Gender" label moved left (no overlap).
- HOW TO pages: first 45 of 95 pages in English.

## v0.2 (2026-11-16) - refits, anime titles, own images
- 252 text + 58 EBOOT dialog refits to measured widths (overflows 910 -> 19); wrap.py span bug fixed.
- 35 mission titles now the official English episode titles (anime audit); glossary rebuilt.
- All images the earlier v1.1 fan patch had translated redrawn in our own style: 172 title cards, 20 UI atlases
  (pause, shop, VS setup, my room, squad, tune); Pilot Edit labels un-squeezed (LAYO widths); pause/VS label order fixed.
- Fixed: the EBOOT build wrote "?" over one binary record (eb:3bac94) in v0.1; "t" spacing; default name.

## v0.1 (2026-11-16) - first full English build
- All CSV/script text (10,159 strings) and EBOOT strings (2,128) translated; names per official anime English.
- Proportional font (VWF) with real per-glyph widths; full-width Latin drawn as ASCII; comma alias.
- 136 untranslated UI images redrawn (Pilot Edit, Yes/No, stats, restriction stamps, results, title cards, mission
  banners, cut-ins). Default pilot name "New Pilot".
