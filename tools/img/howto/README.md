# HOW TO pages (data/ark/option/tips_gim/*.gim in gundam.dat, 95 pages, 371x220 INDEX8)

Rebuild everything (from _gas_tl):  python3 -I tools/img/howto/build.py
  options: --mods pages_03 / --only tip03_00_00,... / --nosheets
Inputs:  work/img/howto/src_gim/*.gim (unmodified copies of the gundam.dat originals)
Outputs: work/img/out/data/ark/option/tips_gim/*.gim, work/img/howto/{png,orig_png}/,
         howto_text.json [{page, region, jp, en}], howto_manifest.json [{path, archives, sha1, source_png, notes, ...}],
         build_report.tsv, work/img/sheets/howto/howto_<page>.png (before|after, 2 pages per sheet)
Files:   render.py (erase + typeset + palette mapping), build.py (driver + GIM checks), common.py (header: title, speaker,
         category tab), tables.py (key/value table helpers), pages_00/01/02/03/04/07.py (per-page specs; pages_04 also
         holds tip05/tip06), segments.py / gridview.py / detect.py (layout helpers).
Checks per page: same size as the original, same format/dims/swizzle, palette bytes unchanged (pixels mapped to the
page's own palette), decode == source PNG.
