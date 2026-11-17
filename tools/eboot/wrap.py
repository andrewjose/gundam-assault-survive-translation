"""Balanced line wrapping / refit check for GAS text, using the patched engine's real glyph widths (measure.py).

  wrap.py --id "csv:data/menu/text/inst_ms.csv:12:3" "English text"     -> wrapped text (CSV: literal \\n, FES: real newline)
  wrap.py --field "data/menu/text/inst_ms.csv::None.\u8aac\u660e\u6587" "text"        -> same, by budget key
  wrap.py --report merge/tr_csvfes.json [--write wrapped.json] [--tsv overflow.tsv]
          -> rewraps every string, lists the ones that cannot fit (overflow px / lines)

Limits per field come from work/eboot/width_budgets.json: width = widest original Japanese line (px @14),
lines = most lines any original string in that field used. FES (script) messages share one window: global FES
width/lines (FES_W/FES_LINES) are used. Widths are measured at 14 px; at 10/12 px both the Japanese and the English scale,
so the comparison holds (the engine scales advance as (w*size+7)/14; ±1 px rounding per glyph).
Text sizes per field are not recoverable statically (callers pass 10/12/14 from layout data); not needed for fitting.

Rules: minimum line count, then balanced (minimise sum of squared slack, last line counts half), no single stranded
word on the last line when avoidable, no breaks inside {C=..}..{CE} / {B=..}..{BE} / {S=..}..{SE} spans, no break between a
number and a short unit ("1,300 G", "85 %", "No. 3"), placeholders measured at assumed widths (PH), hyphenation only when
one word is wider than the line. Existing line breaks are dropped (reflow) unless --keep-breaks."""
import os,sys,json,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from measure import en_width
GAS_TL=os.path.expanduser(os.environ.get('GAS_TL',os.path.join(os.path.dirname(os.path.abspath(__file__)),*(['..']*2))))
WB=os.path.join(GAS_TL,'work/eboot/width_budgets.json')
STR=os.path.expanduser('~/w/strings.json')
PH={'%s':120,'%d':40,'%S':120,'%D':40}     # px @14 assumed for placeholders (%s: 10-char name; %d: 5 digits)
PHRE=re.compile(r'%(?:\d+[dsDS]?|[sdDS])')
def ph_width(tok):
    if tok in PH: return PH[tok]
    m=re.fullmatch(r'%0?(\d+)([dsDS]?)',tok)
    if m: return 8*min(int(m.group(1)),3) if not m.group(2) else 8*int(m.group(1))   # FES %08 = number param (assume 3 digits)
    return 40
UNITS={'G','%','km','m','sec','s','min','pts','pt','HP','EN','kg','t','x','MS'}
_budget=None; _strings=None
def budgets():
    global _budget
    if _budget is None:
        _budget=json.load(open(WB))
        fes=[v for k,v in _budget.items() if k.endswith('.fes')]
        _budget['__FES__']=dict(max_line_px14=max(v['max_line_px14'] for v in fes),max_lines=max(v['max_lines'] for v in fes))
    return _budget
def field_of(sid):
    global _strings
    if _strings is None: _strings={s['id']:s for s in json.load(open(STR))}
    s=_strings[sid]
    if s['kind']=='fes': return '__FES__','fes'
    return s['file']+'::'+str(s.get('cat'))+'.'+str(s.get('field')),'csv'
def limits(field):
    b=budgets()[field]; return b['max_line_px14'],b['max_lines']
def tok_width(t):
    w=0
    for part in re.split(r'(%(?:\d+[dsDS]?|[sdDS]))',t):
        if not part: continue
        w+=ph_width(part) if PHRE.fullmatch(part) else en_width(part)
    return w
SPACE=en_width(' ')
def tokens(text):
    """split into unbreakable words; spaces inside control spans and number+unit pairs are glued"""
    words=text.split(' '); out=[]; depth=0
    for w in words:
        if out and (depth>0 or (w in UNITS and re.search(r'\d$',re.sub(r'\{[^}]*\}','',out[-1]))) or (out[-1] in ('No.','Lv','Lv.') and re.match(r'\d',w))):
            out[-1]+=' '+w
        else: out.append(w)
        for m in re.finditer(r'\{([A-Za-z])(E|=[^}]*)?\}',w):     # refit fix: {CE}/{BE}/{SE} now close the span
            if m.group(2) and m.group(2)!='E' and m.group(2)[:1]=='=': depth+=1
            elif (m.group(2) or '').upper()=='E': depth=max(0,depth-1)
    return [t for t in out if t!='']
def hyphenate(tok,W):
    parts=[]; cur=''
    for ch in re.findall(r'\{[^}]*\}|.',tok):                # refit fix: never split inside a {..} control code
        if cur and tok_width(cur+ch+'-')>W: parts.append(cur+'-'); cur=ch
        else: cur+=ch
    parts.append(cur); return parts
def wrap_para(text,W,maxlines):
    toks=[]
    for t in tokens(text):
        toks+= hyphenate(t,W) if tok_width(t)>W else [t]
    n=len(toks); w=[tok_width(t) for t in toks]
    if n==0: return ['']
    sp=[en_width(t[-1:]+' ')-en_width(t[-1:]) if t else SPACE for t in toks]   # space after token k (pair rule f/r/t)
    def lw(i,j): return sum(w[i:j])+sum(sp[i:j-1])
    # min line count (greedy)
    lines=1; cur=0
    for k in range(n):
        add=w[k] if cur==0 else sp[k-1]+w[k]
        if cur and cur+add>W: lines+=1; cur=w[k]
        else: cur+=add
    INF=float('inf')
    # DP over exactly `lines` lines: best[k][i] = cost of first i tokens in k lines
    best=[[INF]*(n+1) for _ in range(lines+1)]; prev=[[0]*(n+1) for _ in range(lines+1)]; best[0][0]=0
    for k in range(1,lines+1):
        for j in range(1,n+1):
            for i in range(j-1,-1,-1):
                L=lw(i,j)
                if L>W: break
                if best[k-1][i]==INF: continue
                last=(k==lines and j==n)
                c=((W-L)**2)*(0.5 if last else 1)
                if last and lines>1 and j-i==1 and n>2: c+=W*W   # stranded last word
                if best[k-1][i]+c<best[k][j]: best[k][j]=best[k-1][i]+c; prev[k][j]=i
    if best[lines][n]==INF:   # fall back to greedy
        out=[]; cur=[]
        for t in toks:
            if cur and lw(0,0)>=0 and tok_width(' '.join(cur+[t]))>W: out.append(' '.join(cur)); cur=[t]
            else: cur.append(t)
        return out+[' '.join(cur)]
    out=[]; j=n
    for k in range(lines,0,-1):
        i=prev[k][j]; out.append(' '.join(toks[i:j])); j=i
    return out[::-1]
def wrap(text,field,kind='csv',keep_breaks=False):
    W,maxlines=limits(field)
    nl='\\n' if kind=='csv' else '\n'
    t=text.replace('\\n','\n')
    if maxlines==1 and '\n' not in t:
        lines=[t]                                   # single-line field: never wrap, just measure
    else:
        paras=t.split('\n') if keep_breaks else [re.sub(r'\s*\n\s*',' ',t)]
        lines=[]
        for p in paras: lines+=wrap_para(p,W,maxlines)
    widest=max(tok_width(l) for l in lines)
    return nl.join(lines), dict(width=W,max_lines=maxlines,lines=len(lines),widest=widest,
                                over_px=max(0,widest-W),over_lines=max(0,len(lines)-maxlines))
if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser(); ap.add_argument('text',nargs='?'); ap.add_argument('--id'); ap.add_argument('--field'); ap.add_argument('--kind',default='csv')
    ap.add_argument('--report'); ap.add_argument('--write'); ap.add_argument('--tsv'); ap.add_argument('--keep-breaks',action='store_true')
    a=ap.parse_args()
    if a.report:
        tr=json.load(open(a.report)); out={}; bad=[]
        if isinstance(tr,list): tr={x.get('id') or x.get('key'):x['en'] for x in tr}
        for sid,en in tr.items():
            try: field,kind=field_of(sid)
            except KeyError: out[sid]=en; continue      # record not in strings.json (e.g. work/tl/strings_extra.json key cells): pass through
            if field not in budgets(): out[sid]=en; continue
            single=limits(field)[1]==1
            txt,info=wrap(en,field,kind,a.keep_breaks or single)
            out[sid]=txt
            if info['over_px'] or info['over_lines']: bad.append((sid,field,info,en))
        print('strings',len(out),'cannot fit',len(bad))
        for sid,field,info,en in bad[:40]: print('%s\t%s\t+%dpx\t+%dlines\t%s'%(sid,field,info['over_px'],info['over_lines'],en[:70]))
        if a.write: json.dump(out,open(a.write,'w'),ensure_ascii=False,indent=0)
        if a.tsv:
            with open(a.tsv,'w') as f:
                f.write('id\tfield\twidth_px\tmax_lines\tlines\twidest_px\tover_px\tover_lines\ten\n')
                for sid,field,info,en in bad: f.write('\t'.join(map(str,[sid,field,info['width'],info['max_lines'],info['lines'],info['widest'],info['over_px'],info['over_lines'],en.replace('\n','\\n')]))+'\n')
    else:
        field,kind=(field_of(a.id) if a.id else (a.field,a.kind))
        txt,info=wrap(a.text,field,kind,a.keep_breaks); print(txt); print(info,file=sys.stderr)
