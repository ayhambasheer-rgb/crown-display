"""Crown noon = Noto Sans Arabic (OFL) + the English serif idea, mirrored for right-to-left writing. Curves otherwise only move onto the grid.
Versions: 1 = where the pen starts; 2 = where it starts and ends; 3 = every open tip, teeth included. 0 = no serif."""
import sys,pathlib,math; H=pathlib.Path(__file__).parent; sys.path.insert(0,str(H)); import base as B
SER=((16,20,150),(12,14,130))                                  # start serif, end serif, length: same as the English letters
TOOTH=(11,8)                                                  # gentler on the short teeth, or they look like claws
YK=([(-230,-230),(-81,-80),(-5,0),(143,150),(700,700)],[(-230,-230),(-138,-140),(-5,0),(86,90),(700,700)])
XK={'alone':([(25,30),(177,180),(547,550),(699,700)],[(29,30),(120,120),(550,550),(641,640)]),'end':([(25,30),(177,180),(550,550)],[(29,30),(120,120),(550,550)]),'start':([(0,0),(124,120),(273,270)],[(0,0),(140,140),(226,230)]),'middle':([(0,0)],[(0,0)])}
FORM={'uni06BA':'alone','glyph00019':'start','glyph00016':'middle','uniFB9F':'end'}; DOT=(75,55)
CUT=[85/1.02,1e9]                                               # length of the straight cut at a stroke's tip; letters.py sets it per weight
is_c=lambda p:isinstance(p[0],tuple); end=lambda p:p[-1] if is_c(p) else p
def itp(K,v):
    if v<=K[0][0]: return v+K[0][1]-K[0][0]
    for (a,x),(b,y) in zip(K,K[1:]):
        if v<=b: return x+(v-a)*(y-x)/(b-a)
    return v+K[-1][1]-K[-1][0]
def grid(C,form,w):
    fx=lambda x:itp(XK[form][w],x) if form else x; f=lambda p:(fx(p[0]),itp(YK[w],p[1]))
    return [[tuple(map(f,p)) if is_c(p) else f(p) for p in P] for P in C]
def segs(P):
    e=[end(p) for p in P]; return [(e[i-1],)+(P[i] if is_c(P[i]) else (P[i],)) for i in range(1,len(P))]+([(e[-1],e[0])] if math.dist(e[-1],e[0])>.5 else [])
def pt(s,t):
    if len(s)==2: return tuple(s[0][k]+(s[1][k]-s[0][k])*t for k in(0,1))
    return tuple((1-t)**3*s[0][k]+3*(1-t)**2*t*s[1][k]+3*(1-t)*t*t*s[2][k]+t**3*s[3][k] for k in(0,1))
def split(s,t):
    m=lambda a,b:tuple(a[k]+(b[k]-a[k])*t for k in(0,1)); a,b,c,d=s; ab,bc,cd=m(a,b),m(b,c),m(c,d); x,y=m(ab,bc),m(bc,cd); z=m(x,y); return (a,ab,x,z),(z,y,cd,d)
unit=lambda a,b:tuple((b[k]-a[k])/(math.dist(a,b) or 1) for k in(0,1)); rv=lambda s:tuple(reversed(s))
def flare(S,i,after,f,d):
    """S[i] is the straight cut at a stroke's tip. Pull its outer corner out along the cut by f, blending in over the last d units of the outer edge."""
    cut=S[i]; n=len(S); inn,cor=(cut if after else rv(cut)); u=unit(inn,cor); new=tuple(cor[k]+f*u[k] for k in(0,1)); L=0; T=[]; j=i
    while True:                                                  # walk along the outer edge away from the tip
        j=(j+1)%n if after else (j-1)%n; s=S[j] if after else rv(S[j]); ln=sum(math.dist(pt(s,a/20),pt(s,(a+1)/20)) for a in range(20))
        if L+ln>=d or len(s)==2: break
        L+=ln; T.append(j)
    t=0; q=0
    while q<d-L and t<1: q+=math.dist(pt(s,t),pt(s,t+.005)); t+=.005
    _,rest=split(s,min(t,.98)); p0=rest[0]; back=unit(rest[1],p0); tip=unit(S[(i+1)%n][1],cor) if after else unit(S[(i-1)%n][-2],cor)
    c1=tuple(p0[k]+back[k]*d*.55 for k in(0,1)); c2=tuple(cor[k]+f*.3*u[k]-tip[k]*d*.2 for k in(0,1)); fl=(new,c2,c1,p0)
    ns={i:[(inn,new) if after else (new,inn)],j:[fl,rest] if after else [rv(rest),rv(fl)]}; 
    return [z for k,s0 in enumerate(S) if k not in T for z in ns.get(k,[s0])]
def tips(S):
    """The straight cuts at open tips (not the cut hidden inside a join at x = 0)."""
    return [i for i,s in enumerate(S) if len(s)==2 and CUT[0]<math.dist(*s)<CUT[1] and max(s[0][1],s[1][1])>150 and min(s[0][1],s[1][1])>95]
def noon(form,C,w,ver):
    S=segs(grid(C,form,w)[0]); a,b,d=SER[w]
    for kind in('start','end'):
        for i in sorted(tips(S),key=lambda i:S[i][0][0]):
            s=S[i]; xs=(s[0][0]+s[1][0])/2; left=form in('alone','end') and xs<260
            if kind=='end' and left and ver>=2: S=flare(S,i,s[1][0]<s[0][0],b,d); break
            if kind=='start' and not left and (form in('alone','start') and ver>=1 or ver>=3): S=flare(S,i,s[1][0]>s[0][0],a if form in('alone','start') else B.pick(*TOOTH,w),d if form in('alone','start') else B.pick(118,120,w)); break
    return [S]
def dot(C,w):
    x=[q[0] for P in C for p in P for q in [end(p)]]; y=[end(p)[1] for P in C for p in P]; r=B.pick(*DOT,w); cx,cy=round((min(x)+max(x))/10)*5,round((min(y)+max(y))/10)*5; k=.5523*r
    return [[((cx+r,cy),(cx+r,cy+k),(cx+k,cy+r),(cx,cy+r)),((cx,cy+r),(cx-k,cy+r),(cx-r,cy+k),(cx-r,cy)),((cx-r,cy),(cx-r,cy-k),(cx-k,cy-r),(cx,cy-r)),((cx,cy-r),(cx+k,cy-r),(cx+r,cy-k),(cx+r,cy))]],(cx,cy,r)
def draw(txt,w,ver):
    """[(contours as segments, form or None)], advance, dots. Only noon gets serifs; every letter shares the baseline."""
    G,a=B.shape(txt,w); o=[]; D=[]
    for n,C,ch,x in G:
        mv=lambda q:(q[0]-x,q[1]); L=[[tuple(map(mv,p)) if is_c(p) else mv(p) for p in P] for P in C]; form=None
        if ch=='ن' and n in FORM: form=FORM[n]; R=noon(form,L,w,ver)
        elif ch=='ن': R,(cx,cy,r)=dot(L,w); D.append((cx+x,cy,r))
        else: R=[segs(P) for P in grid(L,None,w)]
        o.append(([[tuple((q[0]+x,q[1]) for q in s) for s in c] for c in R],form))
    return o,a,D
def svg(o): return ''.join('M%.2f %.2f'%c[0][0]+''.join(('L%.2f %.2f'%s[1]) if len(s)==2 else 'C'+' '.join('%.2f %.2f'%q for q in s[1:]) for s in c)+'Z' for C,_ in o for c in C)
