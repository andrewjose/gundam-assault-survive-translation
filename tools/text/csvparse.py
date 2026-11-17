"""Parse Artdink CSV files (cp932, CRLF, comma-split, no quoting).
Sections start with 'CsvCategory,<name>'; the next line holds field names. Files without any
CsvCategory line (e.g. menu/text/inst_*.csv) use line 0 as the field-name row."""
def parse(b):
    """yield (line_idx, category, fieldnames, cells) for data rows"""
    lines=b.split(b'\r\n'); has_cat=any(l.startswith(b'CsvCategory') for l in lines)
    cat=None; fields=None; expect_hdr=not has_cat
    for li,line in enumerate(lines):
        cells=line.split(b',')
        if cells[0]==b'CsvCategory':
            cat=cells[1].decode('cp932','replace') if len(cells)>1 else ''; expect_hdr=True; continue
        if expect_hdr:
            fields=[c.decode('cp932','replace') for c in cells]; expect_hdr=False; continue
        yield li,cat,fields,cells
def rebuild(b, edits):
    """edits: {(line_idx,col): new_bytes} -> new file bytes"""
    lines=b.split(b'\r\n')
    for (li,col),v in edits.items():
        cells=lines[li].split(b','); assert col<len(cells); cells[col]=v; lines[li]=b','.join(cells)
    return b'\r\n'.join(lines)
