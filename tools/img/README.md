# GIM / image tools (Gundam Assault Survive, ULJS-00281)

All scripts are Python 3 (numpy + Pillow). Run with `python3 -I script.py ...` from any directory.

| script | what it does |
|---|---|
| `gimcodec.py` | GIM decoder/encoder. `info`, `dec in.gim out.png`, `enc template.gim in.png out.gim [--quant]`, `rt file.gim...` (byte round-trip test). Indexed GIMs become palette-mode PNGs (full palette incl. duplicates, alpha in tRNS), so an unedited PNG re-encodes byte-identically. Encoding uses the original GIM as template (header, palette size, swizzle padding kept). Edited RGBA PNGs must use palette colours, or pass `--quant` (nearest colour). |
| `batch_decode.py SRC DST [shard N]` | Decode every .gim under SRC to PNG under DST, run the round-trip check from the PNG on disk, log `DST/_rt.<shard>.tsv` (path, OK/FAIL, fmt, w, h, pictures). Resumable. |
| `contact.py LIST.tsv OUTPREFIX [--cols 5 --per 30 --cell 300x190 --trio]` | Contact sheets. LIST lines: `label<TAB>png[<TAB>png2]` (2nd png drawn beside the 1st, e.g. original / v1.1). `--trio` draws each image on white, on black and its alpha mask (for dark-ink-on-transparent labels). |
| `ark.py file.ark` | Reader for `ARK ARKF` layout containers: TEXS (texture names), TXOS (sprite rects: tex index, u, v, w, h, sprite id), LAYO node names. ARKs hold no pixels and no text. |
| `gfp_extract.py OUTDIR *.gfp` | Pulls the embedded GIM out of `data/cockpit/gfp/*.gfp` cockpit face files and decodes it. |
| `draft_labels.py SPEC.json OUTDIR` | Draft English label GIMs: clears given rects, draws English in the original ink colour, maps to the existing palette, encodes, writes before/after previews. |
| `build_manifest.py W classify.json manifest.json` | Builds the image inventory from the decode logs + hand classification (`work/img/classify.json`). |

See `work/img/NOTES.md` for formats, counts and how to reproduce.

Round 2 (English replacements):
| `relabel.py SPEC SRCROOT OUTDIR` | redraws text in GIM rects (clear modes transparent/sample/rowmode/colcopy/inpaint; outline, shadow, glow, gradient, auto-fit). Keeps format, size, palette; only edited pixels change. |
| `gen_spec.py OUT.json` | all English wording, styles and rects for the 133 images. |
| `ark_patch.py in.ark out.ark id:w=56 ... --tex DIR` | TXOS rect edits with bounds/overlap checks. |
| `sprites.py ROOT... name.gim [--png p --out sheet]` | every ARK sprite rect cut from a GIM (+ overlay sheet; SCALE env). |
| `build_out.py SPEC OUTDIR` | full rebuild of work/img/out + out_manifest.json (incl. byte-identical copies in both archives). |
Fonts in `fonts/`: Roboto Condensed (OFL, OFL-RobotoCondensed.txt) and Liberation Serif (OFL).

Round 3 (English for everything v1.1 translated; see work/img/NOTES.md "Round 3"):
| `spec_r3.py` | round-3 wording, styles and ARK edits (imported by gen_spec.py). |
| `gen_title_cards.py` | work/img/title_cards_jp.tsv + glossary -> work/img/title_cards.tsv (title-card English). Rerun after glossary changes. |
| `layo_use.py ROOT NAME.gim` | every LAYO node that shows a sprite of NAME.gim (layer, node, rect, size, position). |
| `layo_render.py file.ark LAYER out.png TEXDIR...` | approximate screen composite of one LAYO layer (sprites scaled to node size). |
| `sprite_crops.py NAME.gim out.png png1 [png2]` | every ARK sprite crop of a GIM, side by side (orig / other). |
| `stack_sheet.py out.png -- label a.png b.png , ...` | simple before/after rows. |
ark.py now decodes LAYO (parse_layo, layo_nodes); ark_patch.py has patch_layo (node w/h/pivot/x/y); relabel.py has
'group' (shared font size) and 'oa' (outline alpha); build_out.py applies spec['arks'] (TXOS + LAYO, x "after:NODE[:gap]")
and writes copies of GIMs and ARKs to every byte-identical path.

Full rebuild (rounds 2+3), in the VM dir with fs/ and gdall/ (~/w):
  python3 -I tools/img/gen_title_cards.py
  python3 -I tools/img/gen_spec.py work/img/relabel_spec.json
  python3 -I tools/img/build_out.py work/img/relabel_spec.json work/img/out

v0.3 playtest fixes: ark_patch.patch TXOS field `tex` (move a sprite to another atlas listed in the same ark's TEXS);
patch_layo field `spr` (sprite id shown by a node). layo_render.py: negative node positions, colour keys applied.

v0.4 low fixes: `layo_render_deep.py file.ark LAYER out.png TEXDIR... [--final] [--box]` renders a layer with its type-4
child layers (child = LAYO layer index in the node's sprite field); `cmp3.py DIR NAME x0 y0 x1 y1 [scale]` stacks
NAME_jp/old/new renders.

v0.6.1: `edge_bleed.py file.ark TEXDIR... [--only tex.gim]` (ink in the 1-px ring outside sprite rects = bilinear bleed lines on
the PSP), `ink_left.py file.ark LAYER[,LAYER] TEXDIR...` (first ink x per LAYO row).
