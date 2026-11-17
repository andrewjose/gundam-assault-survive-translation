GAS translation glossary tools (python3, stdlib; run with the VM ~/w working copies or F: paths).
fs_extract.py   - extract .csv/.ark/.fes files from an Artdink fileset.dat (FSTS sets, RAIB/RAIC); used on GBU orig vs English v0.1.11 filesets.
csv_align.py    - align two trees of cp932 CSVs by file/row/column -> JP->EN cell pairs (GBU orig vs our GBU v0.1.11 build).
gas_terms.py    - collect GAS term candidates from inst_*.csv name columns, locate \u8868\u793a\u540d column and mission titles.
ref_maps.py     - build reference maps: GBU terms, Rengou (glossary.md + tl_out + tl_eboot in _gseed_tl), v1.1 token pairs.
build_glossary.py - merge candidates + refs + curated work/tl/glossary_src_*.tsv, title_words.txt, mission_titles.txt -> work/tl/glossary.csv, glossary.md, build_report.txt.
Pipeline (VM): python3 fs_extract.py o_fileset.dat o_fs; python3 fs_extract.py en_fileset.dat en_fs; python3 csv_align.py o_fs en_fs gbu_csv_pairs.json;
  (short cells -> gbu_terms.json, see glossary notes); python3 gas_terms.py ~/w/fs gas_terms.json; python3 ref_maps.py gbu_terms.json "$GSEED_TL" v11_pairs.json refmaps.json;
  python3 build_glossary.py gas_terms.json refmaps.json "$GAS_TL/work/tl"
gbu_text_files_orig_vs_v0.1.11.tgz - decoded GBU text files (orig o_fs/ vs our v0.1.11 en_fs/), input to csv_align.py
