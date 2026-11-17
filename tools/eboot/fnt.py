"""Artdink font_data_*.fnt -- layout (from font descriptors at .data 0x3ae2f4.. and draw routine 0x8ff80):
headerless linear 4bpp texture (low nibble = left pixel), COLS cells per row (desc+0x10), each cell WxH.
Every 4bpp cell holds TWO 2bpp glyphs: glyph 2k in bits 0-1, glyph 2k+1 in bits 2-3 (CLUT picks one, index&1).
j14x14: COLS=32 (448 px wide), 3488 cells -> 6976 glyphs.  eWxH: COLS=16, 48 cells -> 96 glyphs (ASCII 0x20-0x7F)."""
from PIL import Image
FONTS={'j14x14':(14,14,32),'e10x12w':(10,12,16),'e10x12t':(10,12,16),'e06x08':(6,8,16),'e06x06':(6,6,16),'e10x10':(10,10,16)}
def _pos(w,h,cols,i,x,y):
    c=i//2; px=(c%cols)*w+x; py=(c//cols)*h+y; p=py*cols*w+px
    return p//2, 4*(p&1)+2*(i&1)
def glyph(d,w,h,cols,i):
    out=[]
    for y in range(h):
        row=[]
        for x in range(w):
            o,s=_pos(w,h,cols,i,x,y); row.append((d[o]>>s)&3)
        out.append(row)
    return out
def put(d,w,h,cols,i,pix):
    for y in range(h):
        for x in range(w):
            o,s=_pos(w,h,cols,i,x,y); d[o]=(d[o]&~(3<<s)&0xff)|((pix[y][x]&3)<<s)
def count(d,w,h,cols): return len(d)*4//(w*h)
def sheet(d,w,h,cols,start,n,ncols,name,scale=3):
    rows=(n+ncols-1)//ncols
    im=Image.new('L',(ncols*(w+2),rows*(h+2)),60)
    for i in range(n):
        if start+i>=count(d,w,h,cols): break
        g=glyph(d,w,h,cols,start+i); x0=(i%ncols)*(w+2); y0=(i//ncols)*(h+2)
        for y in range(h):
            for x in range(w): im.putpixel((x0+x,y0+y),g[y][x]*85)
    im=im.resize((im.width*scale,im.height*scale),Image.NEAREST); im.save(name); return im
