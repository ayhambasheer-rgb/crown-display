"""Arabic numerals, punctuation and vowel marks.
Numerals and vowel marks: Noto Sans Arabic (OFL). Question mark, comma and semicolon: Crown's own English signs, turned for right-to-left. Dots are true circles; zero keeps the traditional diamond."""
import sys,json,pathlib,math,functools; H=pathlib.Path(__file__).parent; sys.path.insert(0,str(H)); import base as B, noon as N, letters as A
R=H.parents[1]; EN=json.loads((R/'approved/serif-figures/serif-figures.json').read_text()); DIG='٠١٢٣٤٥٦٧٨٩'; PUN='،؛؟٪٫٬ـ'; HAR='ًٌٍَُِّْٰ'
TOP=dict(zip(DIG,((None,None),(683,678),(683,678),(683,679),(687,679),(536,515),(689,679),(694,688),(681,678),(679,676)))); ROUND_ZERO=False   # a round zero was tried: next to the colon in 24:00 it reads as one more dot
@functools.cache
def _serif():
    """The English drawings (their own 'base' module must not mix with this one)."""
    import subprocess,types; code='import sys,json; sys.path.insert(0,sys.argv[1]); import serif; print(json.dumps({c+str(w):serif.build(c,w) for c in ",.;?:" for w in (2,3,4)},default=list))'; J=json.loads(subprocess.run([sys.executable,'-c',code,str(R/'sources/commissioner')],capture_output=True,text=True,check=True).stdout)
    return types.SimpleNamespace(build=lambda c,w:J[c+str(w)])
def english(ch,w):
    if w>1: g=_serif().build(ch,w); d=dict(contours=g['c'],width=g['w'],sidebearings=g['sb'])
    else: d=EN[ch][B.NM[w]]
    tup=lambda p:tuple(map(tuple,p)) if isinstance(p[0],list) else tuple(p); out=[]
    for P in d['contours']:
        P=[tup(p) for p in P]; S=[]
        for i,p in enumerate(P):
            a=N.end(P[i-1]); s=(a,)+(p if N.is_c(p) else (p,))
            if math.dist(s[0],s[-1])>.01: S.append(s)
        out.append(S)
    return out,d['width'],d['sidebearings']
def mapped(C,f): return [[tuple(f(q) for q in s) for s in c] for c in C]
def box(C): p=[q for c in C for s in c for q in(s[0],s[-1])]; return min(q[0] for q in p),max(q[0] for q in p),min(q[1] for q in p),max(q[1] for q in p)
def noto(ch,w):
    G,a=B.shape(ch,w); return [N.segs(P) for P in G[0][1]],a
@functools.cache
def sign(ch,w,serif=True,round_zero=False):
    """outlines, advance, dots"""
    A.setcut(w); a_,b_,d=A.SER[w]; my=lambda z:sum(q[1] for q in z)/2; mx=lambda z:sum(q[0] for q in z)
    if ch in DIG:
        C,a=noto(ch,w); WD=round(B.pick(610,590,w)); e=(WD-a)/2; C=mapped(C,lambda q:(q[0]+e,q[1])); a=WD   # one width for all, wider than Noto (574, 569), where two sevens nearly touch
        if ch=='٠':
            x0,x1,y0,y1=box(C); r=B.pick(90,65,w); c=(round(a/2),B.pick(300,290,w),r); return ([A.circle(*c)],a,(c,)) if round_zero else (C,a,())
        t=TOP[ch][w] if w<2 else box(C)[3]; T=((540,520)[w] if w<2 else round(t)) if ch=='٥' else 690   # the height of the English numerals
        C=[A.smooth([tuple((q[0],N.itp([(0,0),(t,T)],q[1])) for q in s) for s in c]) for c in C]
        if serif and ch in '١٢٣٦٩': C[0]=A.tip(C[0],lambda z:my(z)<60,my,b_,d,left=True)
        if serif and ch=='١': C[0]=A.tip(C[0],lambda z:my(z)>600,mx,a_,d)
        return C,a,()
    if ch=='؟':
        C,W,(l,r)=english('?',w); return mapped(C,lambda q:(r+W-q[0],q[1])),round(W+l+r),()
    if ch in '،؛':
        C,W,(l,r)=english(',',w); x0,x1,y0,y1=box(C); up=0 if ch=='،' else B.pick(240,190,w); C=mapped(C,lambda q:(r+W-q[0],y0+y1-q[1]-y0+up))
        if ch=='؛': D,W2,(l2,r2)=english('.',w); bx=box(D); cx=sum(box(C)[:2])/2; C+=mapped(D,lambda q:(q[0]-(bx[0]+bx[1])/2+cx,q[1]))
        return C,round(W+l+r),()
    C,a=noto(ch,w)
    if ch=='٪':
        r=B.pick(75,55,w); D=[]
        for c in C[1:]: x0,x1,y0,y1=box([c]); D.append((round((x0+x1)/10)*5,round((y0+y1)/10)*5,r))
        return [C[0]]+[A.circle(*q) for q in D],round(a),tuple(D)
    if ch=='ـ': return mapped(C,lambda q:(q[0],N.itp(N.YK[w],q[1]))),round(a),()
    return C,round(a),()
def colon(w): C,W,(l,r)=english(':',w); return mapped(C,lambda q:(q[0]+l,q[1])),round(W+l+r),()
def line(items,w,gap=None,**k):
    """Right-to-left line. Words are shaped as Arabic; numbers run left to right inside it. Returns outlines, width."""
    out=[]; x=0; gap=gap or B.pick(250,240,w)
    for t in reversed(items):
        num=all(c in DIG+'٫٬٪:' for c in t)
        if num or all(c in DIG+PUN for c in t):
            for c in t: C,a,_=sign(c,w,**k) if c!=':' else colon(w); out.append(mapped(C,lambda q:(q[0]+x,q[1]))); x+=a
        else:
            if t[-1] in PUN: C,a,_=sign(t[-1],w); out.append(mapped(C,lambda q:(q[0]+x,q[1]))); x+=a; t=t[:-1]
            q,a,_=A.draw(t,w,**({'serif':k['serif']} if 'serif' in k else {})); out+=[mapped(C,lambda q:(q[0]+x,q[1])) for C,_ in q]; x+=a
        x+=gap
    return [(C,None) for C in out],x-gap
