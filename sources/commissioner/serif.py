"""Crown = Commissioner (OFL) + one idea: a slight serif at the top left and bottom right of the strokes. Nothing else is redesigned.
Straight edges are moved at most 5 units so they sit on the 10-unit grid."""
import sys,pathlib,functools,math; H=pathlib.Path(__file__).parent; sys.path[:0]=[str(H),str(H.parent/'modern')]
import base as B
from fontTools.pens.basePen import BasePen
from lower import V_,line,I,area,rev,ends,tl,br
from crown import simp,interp
@functools.lru_cache(None)
def stemw(w): x=[ends(p)[0] for P in B.base('l',w)[0] for p in P]; return max(x)-min(x)
def val(w):
    """Values are written (Bold, Regular). The other weights follow the stroke thickness."""
    if w<2: return lambda a,b:(a,b)[w]
    t=(stemw(w)-stemw(1))/(stemw(0)-stemw(1)); return lambda a,b:b+(a-b)*t
class Cub(BasePen):
    def __init__(s,g): super().__init__(g); s.c=[]
    def _moveTo(s,p): s.c.append([p])
    def _lineTo(s,p): s.c[-1].append(p)
    def _curveToOne(s,a,b,c): s.c[-1].append((a,b,c))
# Client request: a conventional question mark. Commissioner's top curve and dot, with a plain vertical stem instead of the curl.
QM={0:[(150,233),(150,270),((150,385),(266,455),(266,568)),((266,601),(237,622),(187,622)),((143,622),(90,605),(42,576)),(36,711),((77,727),(144,749),(222,749)),((345,749),(414,703),(414,597)),((414,478),(280,425),(280,300)),(280,233)],
    1:[(160,222),(160,262),((160,392),(290,468),(290,591)),((290,639),(251,667),(189,667)),((143,667),(93,650),(44,623)),(40,712),((76,727),(136,749),(205,749)),((313,749),(382,702),(382,604)),((382,486),(240,420),(240,290)),(240,222)]}
def raw(ch,w,original=False):
    if ch=='?' and not original:
        c,a=raw(ch,w,True)
        if w<2: return [list(QM[w]),c[1]],a
        P=c[0]; e=[ends(p) for p in P]; o=max(range(len(P)),key=lambda j:e[j][0]); t=max(range(len(P)),key=lambda j:e[j][1]); i=max((j for j in range(1,t) if isinstance(P[j][0],tuple)),key=lambda j:e[j][0]); v=val(w)
        (xi,yi),(xo,yo)=e[i],e[o]; cx=sum(ends(p)[0] for p in c[1][1:])/len(c[1][1:]); h=v(130,80)/2; b=min(p[1] for p in e); a0=b+v(37,40); a1=b+v(67,68)
        inn=((cx-h,a0+(yi-a0)*.50),(xi,yi-(yi-a0)*.42),(xi,yi)); pt=lambda A,q,t:tuple((1-t)**3*A[k]+3*(1-t)**2*t*q[0][k]+3*(1-t)*t*t*q[1][k]+t**3*q[2][k] for k in(0,1))
        N=[pt((cx-h,a0),inn,t/80) for t in range(81)]; out=lambda f:((xo,yo-(yo-a1)*f),(cx+h,a1+(yo-a1)*(.94-f)),(cx+h,a1)); lo,hi=.2,.6
        for _ in range(30):   # set the neck to the weight's own stroke thickness
            f=(lo+hi)/2; q=out(f); m=min(min(math.dist(pt((xo,yo),q,t/20),z) for z in N) for t in range(7,15)); lo,hi=(f,hi) if m<2*h*.98 else (lo,f)
        return [[(cx-h,b),(cx-h,a0),inn]+P[i+1:o+1]+[q,(cx+h,b)],c[1]],a
    if ch in 'ij' or (not ch.isalpha() and min(len(P) for P in B.base(ch,w)[0])<3):   # components with soft dots: straight conversion
        f=B.font(B.WG[w]); gs=f.getGlyphSet(); n=f.getBestCmap()[ord(ch)]; p=Cub(gs); gs[n].draw(p); h=lambda q:(q[0]/2,q[1]/2); c=[]
        for P in p.c:
            q=[tuple(map(h,z)) if isinstance(z[0],tuple) else h(z) for z in P]
            if len(q)>1 and ends(q[-1])==q[0] and not isinstance(q[-1][0],tuple): q.pop()
            if q not in c: c.append(q)
        return [simp(P) for P in c],f['hmtx'][n][0]/2
    c,adv,_=B.base(ch,w); return [simp(P) for P in c],adv
@functools.lru_cache(None)
def capheight(w): return round(max(ends(p)[1] for P in raw('H',w)[0] for p in P),1)
def edges(c,k):
    r=set()
    for P in c:
        e=[ends(p) for p in P]
        for j,p in enumerate(P):
            a,b=e[j-1],e[j]
            if isinstance(p[0],tuple) and j: continue
            if j==0 and isinstance(P[0][0],tuple): continue
            if abs(a[k]-b[k])<.8 and abs(a[1-k]-b[1-k])>55: r.add(round((a[k]+b[k])/2,1))
    return sorted(r)
def soft(v,w):
    """Thin strokes cannot sit on a 10-unit grid without changing weight, so the other weights only share the key heights."""
    out=[]
    for y in v:
        g=0 if abs(y)<1 else 500 if abs(y-500)<6 else 710 if abs(y-capheight(w))<3 else None
        if g is not None and not any(g==q[1] for q in out): out.append((y,g))
    return out
def knots(v,o):
    out=[]
    for x in v:
        g=round((x-o)/10)*10
        if not out or (x-out[-1][0]>8 and g>out[-1][1]): out.append((x,g))
    return out
@functools.lru_cache(None)
def build(ch,w,k=1,qtop=True):
    """k = serif size; 1 = subtle (Bold 16 top, 20 foot), the client's final choice; 1.5 was used in 1.1. Rule: a serif where a straight stroke starts freely at the top left,
    and where the last stroke lands freely at the bottom right."""
    v=val(w); fi,fo,d=round(v(16,12)*k),round(v(20,14)*k),round(v(150,130)*(.8+.2*k)); c,adv=raw(ch,w)
    X=[ends(p)[0] for P in c for p in P]; x0=min(X); vx=[] if ch=='e' else edges(c,0); x0=vx[0]-10*round((vx[0]-x0)/10) if vx else x0
    KX=(knots(vx,x0) if w<2 else []) or [(x0,0)]; ky=sorted(set(edges(c,1)+[0]+([capheight(w)] if ch.isupper() else []))); KY=knots(ky,0) if w<2 else soft(ky,w)
    f=lambda p:I((interp(KX,p[0]),interp(KY,p[1]))); c=[[tuple(map(f,p)) if isinstance(p[0],tuple) else f(p) for p in P] for P in c]
    ORIG={tuple(p) for P in c for p in P if isinstance(p[0],tuple)}
    W=max(ends(p)[0] for P in c for p in P); sb=[x0,adv-max(X)]
    # find corners reached by a long straight stroke
    TL,BR=[],[]; gap=60 if w<2 else .6*stemw(w)
    for i,P in enumerate(c):
        e=[ends(p) for p in P]; n=len(P)
        for j in range(n):
            if isinstance(P[j][0],tuple): continue
            a,b,q=e[j-1],e[j],e[(j+1)%n]
            if abs(a[0]-b[0])<=1 and not isinstance(P[(j+1)%n][0],tuple):
                if b[1]-a[1]>180 and q[0]-b[0]>gap: TL.append((b[0],i,j))
                if a[1]-b[1]>180 and b[0]-q[0]>gap: BR.append((-b[0],i,j))
    # one entry (leftmost stroke) and one exit (rightmost stroke) per letter
    todo=[]
    if not ch.isalpha(): TL=[]; BR=BR if ch in '14' else []   # figures and symbols: only a free foot takes a serif
    if TL and ch not in 'aTYG': todo.append(('T',)+min(TL)[1:])
    if BR and ch not in 'kbtEKLRG': todo.append(('B',)+min(BR)[1:])
    for kind,i,j in sorted(todo,key=lambda t:-t[2]):
        P=c[i]; x,y=ends(P[j]); nx=ends(P[(j+1)%len(P)])
        if kind=='T': s=tl(V_(x),y,d,fi); sl=(nx[1]-y)/(nx[0]-x); s[1]=(s[1][0],s[1][1],I((x-fi,y-fi*sl)))
        else: s=br(V_(x),y,d,fo)
        if j==0: P=P[1:]+[P[0]]; j=len(P)-1
        c[i]=P[:j]+s+P[j+1:]
    if ch=='q' and qtop:   # the stem's free top is short above the bowl, so its serif is shorter too
        P=c[0]; e=[ends(p) for p in P]; t=max(range(len(P)),key=lambda j:(e[j][1]>450)*(e[j][0]<W-(60 if w<2 else .5*stemw(w)))*e[j][0]); a,b,q=e[t-1],e[t],e[(t+1)%len(P)]; sl=(q[1]-b[1])/(q[0]-b[0]); h=b[1]-a[1]
        c[0]=P[:t]+[(I((a[0]+(b[0]-a[0])*.45,a[1]+h*.45)),I((b[0]-fi*.3,b[1]-h*.18)),I((b[0]-fi,b[1]-fi*sl)))]+P[t+1:]
    if ch in 'vwxyk':
        for i,P in enumerate(c):
            e=[ends(p) for p in P]; n=len(P); done=[]
            for j in range(n):
                a,b,q=e[j-1],e[j],e[(j+1)%n]
                if ch!='k' and b[0]<=(2 if w<2 else 15) and b[1]>450: done.append((j,tl(line(a,b),b[1],d-20,fi)))
                if ch in 'kx' and b[0]==W and b[1]==0: done.append((j,br(line(a,b),0,d-20,fo)))
                if ch in 'vw' and b[0]==W and b[1]>450:   # exit at the top right, mirrored
                    R=line(b,q); m=tl(lambda y:-R(y),b[1],d-20,fi); g=lambda p:(-p[0],p[1]); done.append((j,[g(m[1][2]),(g(m[1][1]),g(m[1][0]),g(m[0]))]))
            for j,s in sorted(done,key=lambda t:-t[0]): P=P[:j]+s+P[j+1:]
            c[i]=P
        if ch!='k': sb[0]+=fi-round(v(2,6))
        if ch in 'vwx': sb[1]+=fi-round(v(2,6))
    if ch in 'AKMRVWXY&':   # slanted strokes of the capitals, same rule
        i=max(range(len(c)),key=lambda i:max(ends(p)[0] for p in c[i])) if ch!='Y' else min(range(len(c)),key=lambda i:min(ends(p)[0] for p in c[i])); P=c[i]; e=[ends(p) for p in P]; n=len(P); top=max(p[1] for p in e); done=[]
        T=min((j for j in range(n) if e[j][1]>top-12),key=lambda j:e[j][0]); F=max((j for j in range(n) if abs(e[j][1])<4),key=lambda j:e[j][0],default=0); X2=max((j for j in range(n) if e[j][1]>top-12),key=lambda j:e[j][0])
        if ch in 'MVWXY': done.append((T,tl(line(e[T-1],e[T]),e[T][1],v(250,220) if ch=='M' else d-20,fi)))
        if ch=='M': q=done[0][1]; a,b=q[0],q[1][2]; q[1]=(I((a[0]+(b[1]-a[1])*.045,a[1]+(b[1]-a[1])*.36)),I((b[0]+fi*.45,b[1]-(b[1]-a[1])*.22)),b)
        if ch in 'AKMRX&': done.append((F,br(line(e[F-1],e[F]),e[F][1],d-20,fo)))
        if ch in 'VW': R=line(e[X2],e[(X2+1)%n]); m=tl(lambda y:-R(y),e[X2][1],d-20,fi); g=lambda p:(-p[0],p[1]); done.append((X2,[g(m[1][2]),(g(m[1][1]),g(m[1][0]),g(m[0]))]))
        for j,q in sorted(done,key=lambda t:-t[0]):
            if j==0: P=P[1:]+[P[0]]; j=n-1+len(P)-n
            P=P[:j]+q+P[j+1:]
        c[i]=P
        if ch in 'VWXY': sb[0]+=fi-round(v(2,6))
        if ch in 'VW': sb[1]+=fi-round(v(2,6))
        if ch in 'AKRX': sb[1]+=round(fo*.6)
    if not ch.isalpha(): sb[1]=adv-sb[0]-W+(round(fo*.6) if ch=='&' else 0)   # keep Commissioner's advance widths
    Z=[ends(p) for P in c for j,p in enumerate(P) if isinstance(p[0],tuple) and tuple(p) not in ORIG]
    out=[]; s0=area(c[0])>0
    for P in c:
        q=[P[0]]
        for p in P[1:]:
            if isinstance(p[0],tuple) or p!=ends(q[-1]): q.append(p)
        out.append(rev(q) if s0 else q)
    return dict(c=out,w=round(W),sb=(round(sb[0]),round(sb[1])),g=[],k=(KX,KY),z=Z)
def under(ch,w):
    c,_=raw(ch,w,True); KX=build(ch,w)['k'][0]; dx=KX[0][1]-KX[0][0]
    return ''.join('M%.1f %.1f'%(P[0][0]+dx,-P[0][1])+''.join('C'+' '.join('%.1f %.1f'%(z[0]+dx,-z[1]) for z in p) if isinstance(p[0],tuple) else 'L%.1f %.1f'%(p[0]+dx,-p[1]) for p in P[1:])+'Z' for P in c)
if __name__=='__main__':
    for ch in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
        for w in(0,1):
            g=build(ch,w); mv=max([abs((a-g['k'][0][0][0])-(b-g['k'][0][0][1])) for a,b in g['k'][0]]+[abs(a-b) for a,b in g['k'][1]]); print(ch,'BR'[w],'w',g['w'],'moved max %.1f'%mv,'contours',len(g['c']),end=' | ')
        print()
