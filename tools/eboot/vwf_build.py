"""Build the GAS VWF + comma-alias patch set.
Outputs (under $GAS_TL/work/eboot/ unless --out):
  patches/vwf_eboot.json   EBOOT patches [{file_off, orig_hex, new_hex, note}]
  patches/vwf_font.json    font_data_j14x14.fnt patches (same format, offsets into the .fnt)
  font_data_j14x14.fnt     patched font (for the BUILD agent: data/extra/font_data_j14x14.fnt)
  vwf_widths.json          advance per ASCII char at size 14 (for text fitting tools)
Design (see NOTES.md): ASCII byte c -> full-width SJIS code via table 0x3330e8 (all of 0x20..0x7A now
go through the table; 0x60 '`' = comma alias -> 0x8143), FW Latin glyphs are re-cut as left-aligned
proportional glyphs, and a new advance routine NEWADV (cave 0x8fe74, dead code) returns per-glyph widths
for single-byte ASCII *and* the matching full-width SJIS codes, so draw and measure agree."""
import os, sys, json, struct, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from eb import *
from fnt import glyph, put
from mips import assemble
GAS_TL=os.path.expanduser(os.environ.get('GAS_TL',os.path.join(os.path.dirname(os.path.abspath(__file__)),*(['..']*2))))
W14=(14,14,32)
CODELIST_VA=0x3aac64; NCODES=6953
TABLE_VA=0x3330e8          # u16 LE (lead | trail<<8) per ASCII 0x20..0x7A
CAVE_VA=0x8fe74; CAVE_END=0x8ff50   # dead functions 0x8fe74/0x8fe8c/0x8fea8/0x8ff20 (no callers, no relocs in range)
ORIG_ADV=0x90c30
TABLE_FIX={0x24:0x8190,0x26:0x8195,0x3c:0x8183,0x3e:0x8184,0x40:0x8197,0x5e:0x814f,0x60:0x8143}
SPACE_W=4
MINW={0x31:6}
ADJ={0x72:-1,0x66:-1,0x74:-1}   # 'r','f','t': open right side (arm/crossbar) -> 1 px tighter          # '1' centred in a 6 px box so "11" doesn't look cramped
def _px(rows):
    g=[[0]*14 for _ in range(14)]
    for y,r in enumerate(rows):
        for x,ch in enumerate(r): g[y][x]='. 123'.index(ch) and '.123'.index(ch.replace(' ','.'))
    return g
CUSTOM={   # hand-drawn replacements where the FW glyph is unsuitable (2bpp, rows 0-13, baseline row 11)
 0x2d:_px(['']*7+['3333','3333']),                                   # hyphen (FW minus is 10 px)
 0x21:_px(['','33','33','33','33','33','23','13','12','','33','33']),  # '!' upright (FW one is italic)
 0x2c:_px(['']*10+['33','33','13','3']),                             # comma with a visible tail
 0x2f:_px(['     133','     33','    133','    33','   133','   33','  133','  33',' 133',' 33','133','33','3']), # narrow slash
 0x5f:_px(['']*13+['3333333']),                                      # underscore 7 px
}
for k,v in CUSTOM.items():
    for r in v:
        for i,x in enumerate(r): pass
def sj(code): return struct.pack('<H',((code&0xff)<<8)|(code>>8))  # SJIS 0x8143 -> stored 43 81
def tbl_code(v): return ((v&0xff)<<8)|(v>>8)   # stored u16 -> SJIS int
NEWADV_SRC='''
NEWADV:
  lhu   v0, 0(a1)          # font flags; bit0 = e-font proportional mode -> original routine
  andi  v0, v0, 1
  bnez  v0, ORIG
  andi  t1, a2, 0xff       # c = first byte
  move  t4, ra
  bal   L1
  addiu t2, t1, -0x20      # t2 = c-0x20 (unsigned compare below)
L1:
  move  t9, ra             # t9 = runtime address of L1 (PC-relative base)
  move  ra, t4
  sltiu t3, t2, 0x5b       # single byte 0x20..0x7A -> width table (via SPX: space after f/r/t gets 5 px)
  bnez  t3, SPX
  addiu t3, t1, -0x81
  sltiu t3, t3, 2          # SJIS lead 0x81/0x82 only (FW punctuation/digits/Latin)
  beqz  t3, ORIG
  lbu   t3, 1(t0)          # trail byte (t0 = char pointer, set at every patched call site)
  sll   t3, t3, 8
  or    t3, t3, t1         # code as stored in TABLE (lead | trail<<8)
  lui   t5, %hi(TABLE - L1)
  addiu t5, t5, %lo(TABLE - L1)
  addu  t5, t9, t5
  move  t2, zero
LOOP:
  lhu   t6, 0(t5)
  beq   t6, t3, WIDTH
  addiu t5, t5, 2
  sltiu t6, t2, 0x5a
  bnez  t6, LOOP
  addiu t2, t2, 1
ORIG:
  b     ORIGADV
  nop
WIDTH:                     # t2 = ascii-0x20 ; w = nibble table ; return (w*size+7)/14
  srl   t6, t2, 1
  addu  t6, t9, t6
  lbu   t6, WT - L1(t6)
  andi  t7, t2, 1
  sll   t7, t7, 2
  srlv  t6, t6, t7
  andi  t6, t6, 0xf
  mult  t6, a3
  mflo  t6
  addiu t6, t6, 7
  li    t7, 14
  div   zero, t6, t7
  jr    ra
  mflo  v0
WT:
'''
# v0.4 playtest (pause menu "Wipe outenemy"): 'f','r','t' advance = ink width (ADJ -1), so a following space looked 1 px
# narrower than after other letters. SPX (in the remaining dead words of the old 0x8ff20 helper) gives a space whose
# previous byte b has (b & 31) in {6,18,20} (f r t; also F R T 2 4 & and some SJIS trail bytes) the spare width-table
# index 0x5f (= SPACE_W+1). Same routine for draw/measure/clip, so they stay consistent. 0x8ff68/0x8ff6c carry a
# HI16/LO16 relocation pair: they keep their original 'lui v1,0x33 / addiu v1,v1,0x31ac' (only clobber v1 = harmless).
SPX_VA=0x8ff58
SPX_SRC='''
SPX:
  bnez  t2, WIDTH          # not a space
  lbu   t7, -1(t0)         # previous byte (t0 = char pointer)
  lui   t1, 0x14
  ori   t1, t1, 0x40       # bits 6, 18, 20
.word 0x3c030033
.word 0x246331ac
  srlv  t1, t1, t7         # uses (prev & 31)
  andi  t1, t1, 1
  b     WIDTH
  ori   t2, t1, 0x5e       # index 0x5e (space, 4 px) or 0x5f (5 px)
'''
SPACE_IDX=(0x5e,0x5f)
# e-font space: 0x90c30 returns size>>2 for ' ' (2 px @10, 3 px @12) in the e-fonts (weapon names in the tuning list:
# "BEAMRIFLE", the open L looked like the gap: "SHIEL D"). size>>1 -> 5 px @10, 6 px @12.
EFONT_SPACE_VA=0x90d7c
def build(eboot, fontb):
    d=eboot
    codes=[struct.unpack_from('<H',d,v2o(CODELIST_VA)+2*i)[0] for i in range(NCODES)]
    gidx={c:i for i,c in enumerate(codes)}         # stored-u16 -> glyph index
    tab={c:struct.unpack_from('<H',d,v2o(TABLE_VA)+2*(c-0x20))[0] for c in range(0x20,0x7b)}
    newtab=dict(tab)
    for c,code in TABLE_FIX.items(): newtab[c]=struct.unpack('<H',sj(code))[0]
    for c,v in newtab.items(): assert v in gidx,(hex(c),hex(v))
    # ---- glyphs
    font=bytearray(fontb); fpat=[]
    widths={}; done={}
    DIG=[c for c in range(0x30,0x3a)]
    def ink(g):
        cols=[x for x in range(14) if any(g[y][x] for y in range(14))]
        return (cols[0],cols[-1]) if cols else None
    glyphs={}
    for c in range(0x20,0x7b):
        if c==0x7b: continue
        v=newtab[c]; gi=gidx[v]
        g=glyph(fontb,*W14,gi)
        if c in CUSTOM: g=CUSTOM[c]
        glyphs[c]=(gi,g)
    dmax=0   # proportional digits (only '1' is padded, see MINW)
    for c,(gi,g) in glyphs.items():
        if gi in done: widths[c]=widths[done[gi]]; continue
        if c==0x20: ng=[[0]*14 for _ in range(14)]; w=SPACE_W
        else:
            x0,x1=ink(g); iw=x1-x0+1
            box=max(iw,MINW.get(c,0)); off=(box-iw)//2
            ng=[[ (g[y][x+x0-off] if 0<=x+x0-off<14 and x-off<iw else 0) for x in range(14)] for y in range(14)]
            w=box+1+ADJ.get(c,0)
        assert w<=15,(chr(c),w)
        put(font,*W14,gi,ng); widths[c]=w; done[gi]=c
    widths[0x60]=widths[0x2c]
    # ---- EBOOT code + data
    wt=bytearray(48)
    for c in range(0x20,0x7b):
        i=c-0x20; wt[i>>1]|=widths[c]<<(4*(i&1))
    for i,w in zip(SPACE_IDX,(SPACE_W,SPACE_W+1)): wt[i>>1]|=w<<(4*(i&1))
    src=NEWADV_SRC+'.bytes '+','.join(str(b) for b in wt)+'\n'
    code,labels=assemble(src,CAVE_VA,{'TABLE':TABLE_VA,'ORIGADV':ORIG_ADV,'SPX':SPX_VA})
    spx,sl=assemble(SPX_SRC,SPX_VA,{'WIDTH':labels['WIDTH']})
    assert sl['SPX']==SPX_VA and SPX_VA+len(spx)==0x8ff80,hex(SPX_VA+len(spx))
    assert spx[16:24]==bytes(d[v2o(0x8ff68):v2o(0x8ff70)])   # relocated pair kept as is
    code,labels=assemble(src,CAVE_VA,{'TABLE':TABLE_VA,'ORIGADV':ORIG_ADV,'SPX':SPX_VA})
    assert CAVE_VA+len(code)<=CAVE_END,(hex(CAVE_VA+len(code)))
    P=[]
    def patch(va,new,note):
        o=v2o(va); P.append(dict(file_off=o,va=va,orig_hex=bytes(d[o:o+len(new)]).hex(),new_hex=new.hex(),note=note))
    def asm1(va,s): return assemble(s,va,{'NEWADV':labels['NEWADV']})[0]
    patch(SPX_VA,spx,'SPX: space after f/r/t (prev byte & 31 in 6/18/20) -> width index 0x5f (5 px), else 0x5e (4 px); dead words 0x8ff58-0x8ff7f of the old 0x8ff20 helper (0x8ff68/6c unchanged: relocated lui/addiu v1)')
    assert bytes(d[v2o(EFONT_SPACE_VA):v2o(EFONT_SPACE_VA)+4])==assemble('sra v1, a3, 2',EFONT_SPACE_VA)[0]
    patch(EFONT_SPACE_VA,assemble('sra v1, a3, 1',EFONT_SPACE_VA)[0],'e-font space advance size>>2 -> size>>1 (tuning list weapon names, playtest v0.3 #19)')
    patch(CAVE_VA,code,'NEWADV: proportional advance for ASCII 0x20-0x7A and matching FW SJIS codes + 4-bit width table (dead code cave 0x8fe74-0x8ff4f)')
    # call sites (a0 is not an input of the advance routine; reuse that slot to pass the char pointer in t0)
    patch(0x911c8,asm1(0x911c8,'move t0, s0'),'draw 0x90fe0: pass char ptr (was move a0,s1)')
    patch(0x911d0,asm1(0x911d0,'jal NEWADV'),'draw 0x90fe0: advance -> NEWADV')
    patch(0x92680,asm1(0x92680,'move t0, v1'),'measure 0x925c8: pass char ptr (was move a0,s5)')
    patch(0x92688,asm1(0x92688,'jal NEWADV'),'measure 0x925c8: advance -> NEWADV')
    patch(0x92824,asm1(0x92824,'move t0, s1'),'clip 0x927d0: pass char ptr (was move a0,s4)')
    patch(0x92898,asm1(0x92898,'move t0, s1'),'clip 0x927d0: pass char ptr (was move a0,s4)')
    patch(0x92850,asm1(0x92850,'jal NEWADV'),'clip 0x927d0: advance -> NEWADV')
    patch(0x91488,asm1(0x91488,'b 0x915d0\nnop'),'draw: single-byte glyphs drawn at pen x, unscaled (drop 0.8x squeeze and ( [ half-cell shifts)')
    patch(0x91408,asm1(0x91408,'li v0, -1'),'draw: 0x60 no longer forced to box glyph -> table (comma alias)')
    patch(0x91560,asm1(0x91560,'move v0, zero'),'draw: skip jump table (which boxed $ & < > @ ^) -> every 0x20-0x7A via table')
    for c,code in sorted(TABLE_FIX.items()):
        patch(TABLE_VA+2*(c-0x20),sj(code),'ASCII %r -> SJIS %04X'%(chr(c),code))
    # font patches as ranges
    o=0
    while o<len(font):
        if font[o]!=fontb[o]:
            e=o
            while e<len(font) and (font[e]!=fontb[e] or (e+1<len(font) and font[e+1]!=fontb[e+1])): e+=1
            fpat.append(dict(file_off=o,orig_hex=fontb[o:e].hex(),new_hex=bytes(font[o:e]).hex(),note='VWF glyph recut'))
            o=e
        else: o+=1
    return P,fpat,bytes(font),widths,labels,newtab,gidx
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--eboot',default=ORIG); ap.add_argument('--font',default=os.path.expanduser('~/w/fs/data/extra/font_data_j14x14.fnt'))
    ap.add_argument('--out',default=os.path.join(GAS_TL,'work/eboot'))
    a=ap.parse_args()
    import hashlib
    d=load(a.eboot); assert hashlib.sha1(d).hexdigest()==ORIG_SHA1
    fb=open(a.font,'rb').read(); assert len(fb)==341824
    P,FP,font,widths,labels,newtab,gidx=build(d,fb)
    os.makedirs(a.out+'/patches',exist_ok=True)
    json.dump(P,open(a.out+'/patches/vwf_eboot.json','w'),indent=1)
    json.dump(dict(file='data/extra/font_data_j14x14.fnt',orig_sha1=hashlib.sha1(fb).hexdigest(),patches=FP),open(a.out+'/patches/vwf_font.json','w'),indent=1)
    open(a.out+'/font_data_j14x14.fnt','wb').write(font)
    json.dump({chr(c):w for c,w in sorted(widths.items())},open(a.out+'/vwf_widths.json','w'),indent=0,ensure_ascii=False)
    print('eboot patches',len(P),'font ranges',len(FP),'NEWADV',hex(labels['NEWADV']),'WT',hex(labels['WT']),'end',hex(labels['WT']+48))
    print(' '.join('%s%d'%(chr(c),w) for c,w in sorted(widths.items())))
