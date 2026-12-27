# Gundam Assault Survive in English - engineering notes

*For software engineers who don't know game development or ROM hacking. Other levels:
[overview](01-overview.md) - [technical](03-technical.md)*

## The shape of the problem
A PSP game is an ISO image (a UMD disc) with one executable, `EBOOT.BIN` (an encrypted MIPS ELF), plus data files.
This game, by the developer Artdink, keeps almost all of its data in two big archive files. There is no source code and
no "translation file": text is spread over ~900 CSV and script files inside those archives, plus about two thousand
strings compiled into the executable, plus Japanese painted into textures. A translation therefore means:

1. unpack the archives into ordinary files,
2. find every piece of displayed Japanese and give it a stable ID,
3. translate, then fit the English into space and pixel budgets that were designed for Japanese,
4. patch the executable where the engine itself assumes Japanese,
5. repack everything so the game accepts it, byte-for-byte compatible with what the engine expects.

## The archives: PIDX/FSTS and RAI LZSS
- **`fileset.dat`** is like a tar of tars. A `PIDX0` header holds a *set table* (1,502 entries sorted by name, each an
  offset and size), similar to a directory index. Each set is an `FSTS` block: a small header, a table of
  `(name, data offset, uncompressed size, compressed size)` entries, a name string table, then the files.
  44,136 file entries live in these sets; the same file can appear in several sets (so a screen can load one set and
  get everything it needs in one read), and we must update every copy.
- Each file in a set is a **RAI block**: a 4-byte magic, a size, and the payload, all XOR-ed with `0x72` (light
  obfuscation, not encryption). `RAIB` = stored, `RAIC` = compressed with **LZSS**, the classic 1989 Okumura algorithm
  (a 4 KB sliding window; each item is either a literal byte or a back-reference "copy 3-18 bytes from N bytes ago").
  We wrote an encoder that reproduces the retail compressed blocks **byte for byte** (same match search as Okumura's
  `lzss.c`), which proves the format is understood completely: a no-change rebuild of all 1,502 sets gives a
  `fileset.dat` with the retail MD5.
- **`gundam.dat`** is simpler: plain file bodies addressed by a node tree in `gundam.idx` (directories and files, like
  inodes) with a list of per-file MD5s in `gundam.md5` that we recompute. 17,347 files, mostly voice clips; a few text
  and image files exist only here (the HOW TO pages and the prologue crawl).
- Rebuilding: a changed set that still fits its old disc sectors is written in place; otherwise it is appended at the
  end and the tables are repointed. The ISO writer then updates the disc's directory records and volume size and
  reads every file back to verify it.

## Text formats
- **CSV** (711 files): Shift-JIS (cp932) text, CRLF lines, comma-separated. A file can have sections
  (`CsvCategory,<name>`) and each section has a header row of column names. Mission data, unit and pilot descriptions,
  menu text and quiz questions are all CSV. Each translatable cell gets the ID `csv:<path>:<line>:<column>`.
  Two engineering details: commas inside English would split cells, so the build writes them as a backtick which our
  font patch draws as a comma; and only one file (`event.csv`) is read by a parser that understands `"quoted, cells"`.
  (Quoting every file in v0.5 printed literal quote marks in briefings - fixed in v0.5.1.)
- **FES** (182 mission scripts): compiled event scripts. Bytecode at the front, then a *string pool* of NUL-terminated
  strings; instructions refer to a string by its 16-bit offset into the pool. We append the English strings to the
  pool and rewrite the operands that pointed at the Japanese ones (asserting each operand held the old offset), the
  same way you'd relocate symbols. IDs are `fes:<path>:<pool offset>`.

## EBOOT strings and relocation
About 2,350 displayed strings are compiled into the executable (menu labels, mission names, pilot names, messages).
The executable is a relocatable PSP module: code refers to a string through a pointer word or a `lui`/`addiu`
instruction pair (high and low 16 bits of the address), and the module loader adjusts those at load time using
relocation tables. English is usually longer than the Japanese, so:
- if it fits the old slot (string + padding), it is written **in place**;
- otherwise it is **relocated**: written into a slot freed by an earlier relocation or into a **new loadable segment
  appended to the ELF**, and every pointer/instruction pair that referred to it is rewritten, keeping the relocation
  semantics intact. Instruction pairs whose high half is shared with another string can only move within the same
  64 KB window.
Result for v0.6.2: 1,836 in place, 520 relocated, 1 left Japanese (code points into the middle of it).
Mission and pilot names are different: they sit in fixed-size records in tables (a 48-byte title field per mission),
are read in place, and were found only after a playtest showed half the mission list still in Japanese.

## Fonts and VWF
The game's main font is a 14x14 Japanese font with no ASCII glyphs at all: an ASCII byte is mapped to the full-width
character of the same letter and drawn in a full 14-px cell squeezed to 80%. English drawn that way looks like
`H e l l o`, with uneven gaps. We added a **variable-width font** (VWF): a small routine (44 MIPS instructions placed
in dead code inside the executable) returns a per-character width from a 4-bit table, and the draw, measure and clip
routines call it instead of the fixed advance. The glyphs themselves were re-cut from the game's own full-width letters
so they are left-aligned and proportional. Later fixes widened the space after f/r/t (letters with no right-side
bearing) and the space in the small HUD font. A Unicorn-based MIPS emulator harness runs the game's real measure and
draw routines on test strings to verify every change, including that pure Japanese text still draws identically.

With real widths, **wrapping** became a measurable problem: a wrap/refit tool uses the exact glyph widths and a budget
per field (the widest original Japanese line in that field, in pixels) and balances lines. The first full build had 910 overflows;
refitting (rewriting shorter) 252 text and 58 EBOOT strings brought that to 19, and the rest wrap automatically.

## Images: GIM, ARK, LAYO
- **GIM** is the PSP texture format: indexed-colour (4 or 8 bit) images with an RGBA palette, usually *swizzled*
  (stored in 16x8-byte tiles for the GPU cache). Our codec round-trips all 11,397 game textures byte-for-byte.
  English is drawn into the original image, mapped to its existing palette, so format, size and palette never change.
- **ARK** files hold no pixels: they cut rectangles (sprites) out of texture atlases (`TXOS` table) and arrange them on
  screen (`LAYO` layout tree with sizes, pivots and keyframed positions). If an English label is wider than the
  Japanese, we widen the sprite rect *and* the layout node; widening only the rect makes the game scale the wider
  sprite into the old box (that is why the first build's Pilot Edit labels looked squeezed).
- The 95 HOW TO pages are full-screen 371x220 images; each page is re-typeset from a spec (text, boxes, alignment).
- The repo stores none of these pixels: it stores the specs (what to write where, in which style) and the expected
  SHA-1 of every result, and redraws them from your own copy.

## The two big bugs: translated lookup keys
v0.3 had two blockers that the Japanese game did not have on the same save: **a crash at battle start** and **a hang
on the first sortie's prologue** (a starfield with no text, forever).

**Bisecting.** We built test ISOs that each removed one category of changes: `noFES` (scripts left Japanese),
`noCSV`, `noIMG`, and `retailEB` (the original executable with all our data). This is `git bisect` over components
instead of commits. For the prologue, every variant hung except `retailEB`, which showed the Japanese crawl - so the
cause had to be in our executable, not in the data we changed.

**Root cause (both bugs).** The game looks up CSV data **by name**: it finds a section by matching
`CsvCategory,<name>` and a column by matching the header row, and the names it searches for are strings stored in the
executable. Our EBOOT translation had translated those strings too ("Text 1", "Scroll Speed", "Display Name"...), while
the CSV headers correctly stayed Japanese - so every lookup missed, like renaming a database column in the queries but
not in the schema. The clue came from a third bug: the HOW TO topic list was empty ("page 1/0") because its category
names were translated. A scan then found every EBOOT string that equals a CSV category or header name: the mission
loader's generator/locate columns (cause of the battle crash, fixed in v0.4) and, in a file that exists only in
`gundam.dat` and so was missed by the first scan, the prologue loader's `event.csv` columns and its direction values
(cause of the hang, fixed in v0.5). Those 88 strings are now kept Japanese; nothing the player sees changes, because
they are keys, not display text.

## Three more ways a translated string can break the engine (v0.6.x)
The lookup-key lesson generalises: a string in the executable is not only "text to show", it can also be data the code
uses in other ways. After v0.6 we audited every way the code touches the translated strings, and found two more classes.

**Digit tables (v0.6.1).** Mission messages showed broken numbers ("durability at 01%"). The number formatter does
`sprintf("%d")` and then, for each ASCII digit, copies **two bytes** from a 20-byte string of full-width digits
(the full-width forms of 0-9), indexed `digit * 2`. In other words, that "string" is really a lookup table of 2-byte characters. Our
translation had turned it into ASCII `0123456789`, so index 5*2 landed in the middle of the wrong digits. The squad-name
builder (Japanese "No. 1 Squad" -> "Squad 1") uses a second such table. Both tables stay Japanese now (the VWF draws full-width
digits exactly like ASCII ones, so the player sees normal digits); "Squad " and an empty suffix replace the words around
the number. A checker emulates both formatters on the built executable.

**Inlined fixed-length copies (v0.6.2).** When C code initialises a `char buf[] = "..."` from a constant, the compiler
often emits a copy of exactly `sizeof` the original string - unrolled loads/stores or a short block-copy loop - instead
of calling `strcpy`. Translating the constant then silently truncates the English and drops its terminating NUL, because
the copy length was fixed when the Japanese was compiled. Two cases: the network room name ("Create New Room", 15 bytes
into a 15-byte copy; the game later `strcmp`s the buffer against the constant to detect the default name) and the
storage-full message (a 103-byte block copy). Fix: English that fits the original byte length ("Create Room", a shorter
message). `tools/eboot/inline_copy_check.py` disassembles every reference to a translated string, finds these copies,
and fails the build if any English is longer than the copy; it now runs in every maintainer build.

**Label art vs code (v0.6.2).** The HOW TO category menu seemed to skip "Network". Reading the cursor code showed a
plain `+1 mod 8`; the real cause was that our redrawn label art had the Shop and Network labels in each other's sprite
slots, so the player was on "Network" while it read "Shop". The fix was in the image spec, not the code - a reminder to
check the data before patching the engine.

**Meister tags (v0.6).** A tuning-screen tag read "GM ONLY". In Japanese it reads "GM-only", where GM means *Gundam Meister*
(Gundam 00), not the GM mobile suit; the restriction-tag images now read MEISTER ONLY and the other tags (NT/Cyber-NT,
Coordinator, Boosted Man) use the same terms as the HOW TO pages.

## Delivery
Each build produces an ISO and a CHD (a compressed disc image that PPSSPP reads directly). The CHD writer is our own
re-implementation of `chdman createdvd` and every CHD is verified to decompress to the exact ISO.

## Trade-offs
- Testing is emulator-only (decrypted EBOOT); a signed build for real hardware is not done.
- Some text is shortened to fit; the refit list is kept so wording can be revisited.
- Banner text that was built from per-kanji tiles became one English word per tile, so a few banners read slightly
  telegraphic ("SQUAD WIPED OUT").
- The public repo ships the final English rather than the full translation pipeline, because that pipeline's inputs
  contain the Japanese script. It does reproduce the v0.6.2 ISO byte for byte from your own copy.

## A second checksum file (v0.6.5)
The disc carries two hash lists. `gundam.md5` (per file) was found early and recomputed on every build. `fileset.md5`
was tested against the obvious inputs, matched none, and was assumed unused because the game ran fine without updating
it. It is only read by **Data Install** (the game copies the two big archives to the memory stick and then checks them).
The hash turned out to cover each set's compressed payloads joined together, skipping headers and padding, much like
hashing the file contents of a tar while ignoring its index. The clue was sets that differed only in header bytes but
had equal hashes. 503 of 1,502 entries were stale. Lesson: a checksum that "nothing uses" needs the feature that uses
it to be exercised. The test is to run Data Install and then Game Start, on the original disc as a control.

## Text that only overflows at run time (v0.6.7)
Mission messages are templates: `$22 durability at %08%` is filled in by the game, much like a format string. Checking the
template's width says nothing about the width after a long name is inserted. The fix was to read, from each mission
script, every value a placeholder can take, measure each message with its widest value, and move the line breaks where a
line passed 266 pixels. Only spaces and line breaks were swapped, so every string kept its length and no pointer moved.
The guide-bar lines were a simpler case of a wrong limit: the space was assumed to be 500 pixels, but on screen it is
about 415.

## Cleaning text out of pictures (v0.6.6)
The HOW TO pages are flat images, so "translating" one means erasing the old lettering, rebuilding the background under
it and drawing English on top. Checking the finished page at normal size missed thin leftovers. What worked was to render
each page with the erase step only (no English) and compare it with the original at 3x. Fixes are a small table per
page: copy the background from one grid period away (the grid repeats every 7 pixels, like a tiled CSS background),
take the median of matching rows, or restore the original pixels and paint out only the dark ink.

## Text in a second encoding (v0.6.5)
The save-utility strings are UTF-8, because they go to the system software, while the game's own text is Shift-JIS.
A Shift-JIS scanner cannot see them. `tools/text/jp_scan_utf.py` now runs on every build.
