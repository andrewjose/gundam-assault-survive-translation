"""v0.6.5 clean-up of 18 HOW TO pages: leftovers, Japanese watermarks, cut CHECK tab, screenshot names.
apply(spec) returns the spec with extra keys: 'hook'(rgba, rgba0) runs after erasing and before typesetting;
'patches' (existing key) pastes original pixels after typesetting."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import render

def wipe(a, rect, period=10, cols=(), light=False):
    """rebuild background: each pixel = most common colour of its row and x-phase (keeps the 10 px grid and
    horizontal borders). cols = x ranges holding vertical lines: filled with their column's most common colour."""
    x0, y0, x1, y1 = rect
    src = a[y0:y1, x0:x1].copy()
    isc = np.zeros(x1 - x0, bool)
    for c0, c1 in cols: isc[max(c0 - x0, 0):max(c1 - x0, 0)] = True
    for y in range(y1 - y0):
        for ph in range(period):
            xs = np.arange(ph, x1 - x0, period)
            xs = xs[~isc[xs]]
            if not len(xs): continue
            px = src[y, xs]
            if light:                  # light panel with dark text left in it: ignore the darker half
                lm = px[:, :3].astype(np.int32).sum(1)
                px = px[lm >= np.percentile(lm, 60)]
            a[y0 + y, x0 + xs] = render.mode_color(px)
    for x in np.nonzero(isc)[0]:
        a[y0:y1, x0 + x] = render.mode_color(src[:, x])

def vline(a, o, x0, x1, y0, y1, ref):
    """restore a vertical border through rows y0..y1 by repeating the original's clean row `ref`."""
    a[y0:y1, x0:x1] = o[ref, x0:x1]

def mark(a, text, box, color, alpha=1.0):
    """faint outlined watermark text fitted into box (x0,y0,x1,y1)."""
    x0, y0, x1, y1 = box
    S = 4; W, H = (x1 - x0) * S, (y1 - y0) * S
    f = ImageFont.truetype(render.FONT, H); f.set_variation_by_name('Bold')
    l, t, r, b = f.getbbox(text)
    tmp = Image.new('L', (r - l + 2 * S, b - t + 2 * S), 0)
    ImageDraw.Draw(tmp).text((S - l, S - t), text, font=f, fill=255)
    tmp = tmp.resize((W, H), Image.LANCZOS)
    m = np.array(tmp) > 128
    outline = m & ~(cv2.erode(m.astype(np.uint8), np.ones((S + 1, S + 1), np.uint8)) > 0)
    cov = np.array(Image.fromarray((outline * 255).astype(np.uint8)).resize((x1 - x0, y1 - y0), Image.BOX), np.float32) / 255
    cov = np.clip(cov * 1.6, 0, 1)[..., None] * alpha
    reg = a[y0:y1, x0:x1, :3].astype(np.float32)
    a[y0:y1, x0:x1, :3] = np.clip(reg * (1 - cov) + np.array(color, np.float32) * cov, 0, 255).astype(np.uint8)

def small(a, text, x, y, size=8, fill=(255, 255, 255), shadow=(20, 30, 50), right=None):
    f = ImageFont.truetype(render.FONT, size); f.set_variation_by_name('SemiBold')
    im = Image.fromarray(a, 'RGBA'); d = ImageDraw.Draw(im)
    if right is not None: x = right - int(round(f.getlength(text)))
    if shadow: d.text((x + 1, y + 1), text, font=f, fill=shadow + (255,))
    d.text((x, y), text, font=f, fill=fill + (255,))
    a[:] = np.array(im)

def inpaint(a, rect, thr_rect=True):
    x0, y0, x1, y1 = rect
    m = np.zeros(a.shape[:2], np.uint8); m[y0:y1, x0:x1] = 1
    a[..., :3] = cv2.inpaint(np.ascontiguousarray(a[..., :3]), m, 2, cv2.INPAINT_TELEA)

def check_tab(rgba0):
    """bbox of the red CHECK tab on the original page."""
    r, g, b = (rgba0[..., i].astype(int) for i in range(3))
    red = (r > 120) & (g < 110) & (r - g > 60) & (r - b > 40)
    sub = red[95:212, 18:80]
    rows = np.nonzero(sub.sum(1) > 15)[0] + 95
    assert len(rows), 'no CHECK tab'
    first = rows[0]
    return [14, first - 2, 92, first + 9]

def deink(a, rect, thr=25, k=9, grow=1, o=None):
    """remove thin dark strokes (JP text / outline watermark) inside rect, keeping long straight lines
    (box borders, grid) and large shapes. o = take the pixels from the original page first."""
    x0, y0, x1, y1 = rect
    reg = (o if o is not None else a)[y0:y1, x0:x1].copy()
    d, _ = render.text_mask(render.lum(reg.astype(np.float32)), thr, 'dark', k)
    m = (d > thr).astype(np.uint8)
    if grow: m = cv2.dilate(m, np.ones((2 * grow + 1, 2 * grow + 1), np.uint8))
    if thr < 10:       # faint watermark: fill from the same row and 10 px grid phase (no inpaint speckle)
        src = reg.copy()
        for y in range(reg.shape[0]):
            for ph in range(10):
                xs = np.arange(ph, reg.shape[1], 10)
                ok = xs[m[y, xs] == 0]
                if len(ok): reg[y, xs[m[y, xs] > 0]] = render.mode_color(src[y, ok])
    else:
        reg[..., :3] = cv2.inpaint(np.ascontiguousarray(reg[..., :3]), m, 3, cv2.INPAINT_TELEA)
    a[y0:y1, x0:x1] = reg

# ------------------------------------------------------------------ per page
def p_tip02_00_00(a, o):
    # The page background is a 7 px lattice (columns x % 7 == 0, rows y % 7 == 5) with two white text panels.
    # Rebuild the right side, where the large Japanese watermark was, from that structure.
    X0, X1 = 248, 364
    PANELS = ((58, 98), (123, 189))          # rows from top edge to shadow, per panel
    for y in range(52, 200):
        panel = next((p for p in PANELS if p[0] <= y < p[1]), None)
        edge = panel and (y < panel[0] + 2 or y >= panel[1] - 4)
        stop = 348 if panel else X1
        for x in range(X0, stop):
            if panel and not edge:           # interior: commonest pixel of the same grid phase on a blank row
                a[y, x] = render.mode_color(o[131 if y % 7 == 5 else 128, [c for c in range(30, 248) if c % 7 == x % 7]])
            elif edge:                       # top edge and shadow are one colour along the row
                a[y, x] = render.mode_color(o[y, 30:248])
            else:                            # between the panels: background of the same grid phase
                a[y, x] = render.mode_color(o[y, [c for c in range(30, 248) if c % 7 == x % 7]])
    # right edge of each panel (x 348..357) and the margin outside it
    for y0, y1 in PANELS:
        prof = o[182, 348:358].copy()        # a row of the lower panel that the watermark does not cross
        for y in range(y0 + 2, y1 - 5):
            a[y, 348:358] = prof
    cols = list(range(354, 368))             # margin: same columns on a clean row, plus the horizontal lines
    for y in range(52, 200):
        base = o[197, cols].astype(np.int32)
        px = np.minimum(base, o[194, 16].astype(np.int32)) if y % 7 == 5 else base     # y % 7 == 5: grid row
        a[y, cols] = px.astype(np.uint8)
    mark(a, 'SETUP', (262, 60, 344, 92), (208, 208, 208))
    mark(a, 'CREW', (268, 106, 344, 140), (206, 206, 206))
    mark(a, 'TUNING', (262, 156, 344, 183), (208, 208, 208))
def p_tip02_02_00(a, o):
    deink(a, (150, 148, 368, 189), thr=4, k=9)
    mark(a, 'TUNE POINTS', (160, 153, 354, 182), (204, 204, 204))
def p_tip03_01_00(a, o):
    wipe(a, (190, 166, 353, 204), period=1)
    mark(a, '>> ANOTHER', (222, 180, 346, 202), (170, 215, 190), alpha=0.6)
def p_tip03_07_00(a, o):
    for y in range(53, 82):                  # text panel interior: copy a clean column of the same grid phase
        for x in range(20, 356):
            a[y, x] = o[y, 14 + (x - 14) % 7]
    for y in range(86, 103):                 # caption line left of the screenshot: blank row + grid lines
        a[y, 8:144] = o[101, 8:144]
        if int(o[y, 5, :3].astype(int).sum()) < 680:
            a[y, 8:144] = np.minimum(a[y, 8:144], o[y, 5])
    # names inside the battle screenshot: erase the 1-line Japanese tags, write the English name
    for rc in ((318, 103, 344, 108), (318, 111, 344, 116), (265, 114, 292, 119)): inpaint(a, rc)
    small(a, 'Ramba Ral', 0, 100, 7, right=344)
    small(a, 'Amuro Ray', 0, 108, 7, right=344)
    small(a, 'Ramba Ral', 264, 111, 7)
    # squad names on the three bottom HP bars are illegible at this size: restore the plain bar gradient
    for x0, x1, xe, xc, y0, y1 in ((147, 176, 200, 178, 198, 202), (218, 250, 279, 252, 196, 202), (291, 326, 343, 328, 198, 202)):
        for y in range(y0, y1):
            xs = np.arange(xc, xe)
            for ch in range(3):
                k, m = np.polyfit(xs, o[y, xc:xe, ch].astype(float), 1)
                a[y, x0:x1, ch] = np.clip(k * np.arange(x0, x1) + m, 0, 255).astype(np.uint8)
def p_tip00_03_01(a, o):
    deink(a, (12, 56, 362, 186), thr=28, k=9, o=o)
def p_tip01_01_00(a, o):
    wipe(a, (14, 154, 356, 164))
def p_tip03_02_01(a, o):
    pass
def p_tip03_05_00(a, o):
    wipe(a, (194, 55, 203, 72), period=1)
    wipe(a, (148, 180, 250, 187))
    wipe(a, (208, 159, 214, 176), period=1)
    wipe(a, (12, 150, 178, 182))
    wipe(a, (214, 158, 250, 183))
    wipe(a, (12, 184, 356, 208))
    y0, y1, x0, x1 = 140, 158, 214, 264      # leader line from the icon to the screenshot
    a[y0:y1, x0:x1] = o[y0:y1, x0:x1]
def p_tip01_05_01(a, o):
    wipe(a, (79, 124, 182, 138), period=1)
    wipe(a, (170, 162, 350, 177), period=1)
    wipe(a, (122, 180, 350, 195), period=1)
def p_tip07_01_00(a, o):
    wipe(a, (66, 196, 353, 204))
    wipe(a, (66, 204, 228, 206))
def p_tip04_02_00(a, o):
    wipe(a, (17, 57, 357, 192), light=True)
    bar = o[166, 240].copy()
    bar = np.array((228, 228, 228, 255), np.uint8)
    for x0, y0, x1, y1 in ((80, 84, 308, 98), (80, 84, 93, 156), (295, 84, 308, 150), (128, 161, 264, 175)):
        a[y0:y1, x0:x1] = bar
    # the three handhelds: the right-hand one has no text over it on the original page, reuse it
    unit = o[148:193, 260:361].copy()
    g = unit[..., :3].astype(np.int32).sum(-1)
    keep = g < np.median(g) - 8               # line art
    for x, y in ((260, 148), (30, 148), (144, 62)):
        dst = a[y:y + 45, x:x + 101]
        dst[..., :3][keep] = unit[..., :3][keep]
    mark(a, 'CO-OP PLAY', (52, 100, 344, 140), (205, 205, 205))

# v0.6.6: small leftovers of the erased Japanese (dots, kana fragments, dakuten, a clipped outline,
# unreadable name bars in screenshots). Operations run after erasing, before the English is drawn.
#   ('flat', x0,y0,x1,y1)      each row: median of the same 7 px grid phase inside the rect
#   ('dx', d, x0,y0,x1,y1)     copy from d pixels to the side      ('dy', d, ...) from d rows up/down
#   ('col', sx, x0,y0,x1,y1)   repeat column sx along each row     ('row', sy, ...) repeat row sy
#   ('unink', lum, ...) restore the original and inpaint only its dark ink
#   ('mirror', axis, ...) a[y,x]=a[y,axis-x]
def _table(x0, y0, x1, y1): return ('flat', x0, y0, x1, y1)
RESIDUE = {
    'tip00_02_01': [('dx', 14, 47, 153, 53, 162), ('dx', 14, 47, 178, 53, 186)],
    'tip01_02_00': [('dx', 14, 13, 109, 20, 120), ('dx', 14, 13, 140, 20, 156)],
    'tip01_04_00': [('dx', 7, 72, 153, 78, 159)],
    'tip01_05_01': [('dx', 14, 78, 83, 85, 87), ('dx', -14, 118, 83, 125, 87)],
    'tip01_05_02': [('dx', -14, 118, 61, 125, 65), ('dx', -14, 96, 69, 102, 73)],
    'tip01_05_03': [('dx', 14, 78, 56, 84, 61), ('dx', -14, 118, 55, 125, 60), ('dx', -14, 118, 130, 125, 135),
                    ('dx', -14, 96, 139, 102, 144)],
    'tip02_02_01': [_table(93, 69, 361, 207)],
    'tip02_02_02': [_table(93, 71, 361, 176)],
    'tip02_02_03': [_table(93, 71, 361, 206)],
    'tip02_02_04': [_table(93, 71, 361, 131)],
    'tip02_03_00': [('flat', 30, 154, 352, 159)],
    'tip03_08_00': [('flat', 93, 169, 182, 172), ('flat', 257, 169, 336, 172), ('flat', 84, 182, 294, 206),
                    ('flat', 186, 173, 199, 182)],
    'tip03_11_00': [('flat', 35, 161, 104, 164), _table(117, 99, 337, 112), _table(117, 112, 337, 125), _table(106, 125, 337, 138),
                    _table(126, 138, 337, 164), _table(140, 164, 337, 177), _table(106, 177, 337, 190)],
    'tip04_00_00': [('flat', 40, 126, 151, 128)],
    'tip04_04_00': [_table(65, 123, 350, 137), _table(86, 137, 350, 178)],
    'tip04_04_01': [_table(112, 55, 361, 83), _table(112, 83, 361, 97), _table(180, 97, 361, 130)],
    'tip05_00_01': [('dy', -15, 90, 150, 304, 157), ('dy', 15, 93, 88, 99, 94), ('dy', 15, 231, 99, 237, 108)],
    'tip05_01_00': [('dx', 7, 10, 156, 14, 198)],
    'tip06_01_00': [('unink', 150, 255, 150, 284, 173), ('dx', -14, 328, 108, 338, 125)],
    'tip07_01_01': [('dx', 35, 116, 84, 145, 97), ('dx', 14, 188, 142, 196, 156), ('dx', 14, 229, 54, 239, 57)],
    'tip07_02_00': [('dx', 35, 61, 54, 89, 68)],
    'tip07_03_00': [('dy', -2, 11, 205, 229, 206)],
    'tip07_06_00': [_table(107, 156, 361, 196)],
    'tip07_07_00': [('flat', 110, 144, 351, 154)],
    'tip07_07_01': [('dx', 14, 122, 171, 134, 178)],
    'tip07_08_00': [('col', 114, 91, 192, 113, 196), ('col', 270, 246, 192, 269, 196)],
}

def residue(a, ops, o=None):
    for op in ops:
        kind = op[0]
        x0, y0, x1, y1 = op[-4:]
        if kind == 'flat':
            for y in range(y0, y1):
                for ph in range(7):
                    xs = np.arange(x0 + (ph - x0) % 7, x1, 7)
                    if len(xs):
                        a[y, xs] = np.median(a[y, xs].astype(np.float32), 0).astype(a.dtype)
        elif kind == 'dx':
            a[y0:y1, x0:x1] = a[y0:y1, x0 + op[1]:x1 + op[1]].copy()
        elif kind == 'dy':
            a[y0:y1, x0:x1] = a[y0 + op[1]:y1 + op[1], x0:x1].copy()
        elif kind == 'col':
            a[y0:y1, x0:x1] = a[y0:y1, op[1]:op[1] + 1].copy()
        elif kind == 'row':
            a[y0:y1, x0:x1] = a[op[1]:op[1] + 1, x0:x1].copy()
        elif kind == 'unink':      # original pixels back, dark text ink (lum < op[1]) inpainted: keeps the drawing under it
            sub = o[y0:y1, x0:x1, :3].copy()
            m = (sub.astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32) < op[1]).astype(np.uint8)
            m = cv2.dilate(m, np.ones((3, 3), np.uint8))
            a[y0:y1, x0:x1, :3] = cv2.inpaint(np.ascontiguousarray(sub), m, 2, cv2.INPAINT_TELEA)
        elif kind == 'mirror':
            a[y0:y1, x0:x1] = a[y0:y1, op[1] - x1 + 1:op[1] - x0 + 1][:, ::-1].copy()

def _chain(first, ops):
    def hook(a, o):
        if first: first(a, o)
        residue(a, ops, o)
    return hook

HOOKS = {k[2:]: v for k, v in globals().items() if k.startswith('p_')}
for _pg, _ops in RESIDUE.items():
    HOOKS[_pg] = _chain(HOOKS.get(_pg), _ops)
CHECK_PAGES = 'tip00_00_00 tip00_01_00 tip00_03_00 tip00_03_01 tip00_05_00 tip00_06_00 tip03_06_00'.split()
# region overrides {page: {region id: changes}}
OVR = {
    'tip01_00_01': {'ms_h': dict(erase=[22, 60, 135, 71], mode='rows'), 'ma_h': dict(erase=[22, 130, 140, 141], mode='rows')},
    'tip01_05_01': {'typea': dict(erase=[236, 204, 367, 216], mode='rows')},
    'tip03_02_01': {'typea': dict(erase=[235, 206, 367, 216], mode='rows')},
    'tip03_07_00': {'p1': dict(box=[18, 53, 360, 83], erase=[30, 58, 345, 80]), 'p2': dict(box=[8, 89, 142, 102], erase=[8, 90, 140, 101])},
    'tip04_02_00': {'p1': dict(seed=None, only_text=None, mode='none', box=[28, 62, 356, 188], ink=[78, 78, 78])},
}
PAGES = sorted(set(HOOKS) | set(CHECK_PAGES) | set(OVR))

def apply(spec, rgba0=None):
    pg = spec['page']
    if pg not in PAGES: return spec
    s = dict(spec)
    regs = []
    for R in s['regions']:
        ch = OVR.get(pg, {}).get(R.get('id'))
        if ch:
            R = {k: v for k, v in dict(R, **ch).items() if v is not None}
        regs.append(R)
    s['regions'] = regs
    if pg in HOOKS: s['hook'] = HOOKS[pg]
    if pg in CHECK_PAGES and rgba0 is not None:
        x0, y0, x1, y1 = check_tab(rgba0)
        s['patches'] = list(s.get('patches', [])) + [[x0, y0, x1 - x0, y1 - y0, x0, y0]]
        print(pg, 'CHECK tab restored', x0, y0, x1, y1)
    return s
