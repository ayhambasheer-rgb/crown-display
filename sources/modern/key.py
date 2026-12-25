"""Modern Crown key letters, built on n version C. Units 1000/em, x-height 500, cap 700.
Values are (Bold, Regular). build(ch,w) -> dict(c=[contours], w=width, sb=(left,right)). Holes run the opposite way."""
import math, n as N
K=.5523
def I(p): return (round(p[0]),round(p[1]))
def arc(a,b,da,db,ka=K,kb=K):
    """Quarter-type curve from a to b; da/db say whether the tangent there is 'v'ertical or 'h'orizontal."""
    dx,dy=b[0]-a[0],b[1]-a[1]
    c1=(a[0],a[1]+dy*ka) if da=='v' else (a[0]+dx*ka,a[1]); c2=(b[0],b[1]-dy*kb) if db=='v' else (b[0]-dx*kb,b[1])
    return (I(c1),I(c2),I(b))
def ell(cx,cy,rx,ry,hole=False,k=K):
    q=[(cx,cy+ry),(cx+rx,cy),(cx,cy-ry),(cx-rx,cy)]
    if hole: q=[q[0],q[3],q[2],q[1]]
    t='hvhv'; return [I(q[0])]+[arc(q[j],q[(j+1)%4],t[j],t[(j+1)%4],k,k) for j in range(4)]
def at(a,c1,c2,b,t):
    m=lambda p,q:(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t); ab,bc,cd=m(a,c1),m(c1,c2),m(c2,b); x,y=m(ab,bc),m(bc,cd); return ab,x,m(x,y),y,cd
def tl(x,top,d,dx):   # entry flare, travelling down the left edge -> reversed: up the left edge
    a,b=N.flare(x,top,top-d,-dx); return [(x,top-d),(a,b,(x-dx,top))]
def br(x,d,dx):       # exit flare, travelling down the right edge
    a,b=N.flare(x,0,d,dx); return [(x,d),(a,b,(x+dx,0))]
def build(ch,w):
    v=lambda a,b:(a,b)[w]; S,B=v(160,96),v(136,82); fi,fo,d=v(17,13),v(21,15),v(170,150)
    s,h=v(150,90),v(124,76); so,ro=v(46,66),v(26,38)
    if ch=='n':
        P,i=N.build('C',w); return dict(c=[P],w=i['width'],sb=(so,so))
    if ch=='H':
        W=v(600,560); y0,y1=v(286,316),v(286,316)+B
        return dict(c=[[(0,0)]+tl(0,700,d,fi)+[(S,700),(S,y1),(W-S,y1),(W-S,700),(W,700)]+br(W,d,fo)+[(W-S,0),(W-S,y0),(S,y0),(S,0)]],w=W,sb=(v(52,74),v(52,74)))
    if ch=='O':
        r=360; return dict(c=[ell(r,350,r,r),ell(r,350,r-v(162,98),r-v(138,84),True)],w=2*r,sb=(v(28,40),)*2)
    if ch=='o':
        r=v(264,252); return dict(c=[ell(r,250,r,260),ell(r,250,r-v(154,92),260-v(126,78),True)],w=2*r,sb=(ro,ro))
    if ch=='R':
        xr,yb=v(540,506),v(262,290); rad=(700-yb)/2; cy=(700+yb)//2; cx=round(xr-rad); lx=v(246,262); lb=v(404,432); t=v(186,113)
        k=(lb-lx)/yb; line=lambda y:lb+t-k*y
        a=(xr,cy); q=arc(a,(cx,yb),'v','h'); lo,hi=0,1
        for _ in range(60):   # where the bowl meets the leg's right edge
            m=(lo+hi)/2; p=at(a,*q,m)[2]
            if p[0]>line(p[1]): lo=m
            else: hi=m
        c=at(a,*q,lo); J=I(c[2]); yk=v(128,112); u=lambda y:(line(y),y)
        ri=(700-yb-2*B)/2; ci=xr-S-ri
        return dict(c=[[(0,0)]+tl(0,700,d,fi)+[(cx,700),arc((cx,700),(xr,cy),'h','v'),(I(c[0]),I(c[1]),J),I(u(yk)),(I(u(yk*.45)),I((line(0)+fo*.25,yk*.12)),I((line(0)+fo+v(8,6),0))),(lb,0),(lx,yb),(S,yb),(S,0)],
            [(S,yb+B),I((ci,yb+B)),arc((ci,yb+B),(xr-S,cy),'h','v'),arc((xr-S,cy),(ci,700-B),'v','h'),(S,700-B)]],w=lb+t+fo,sb=(v(52,74),v(8,14)))
    if ch=='e':
        W=v(528,504); m=W//2; y0,y1=v(204,216),v(298,276); st=v(154,92); Ti=510-v(124,76); Bi=-10+v(126,77)
        to,ti=v(((474,64)),((452,76))),v((408,174),(406,138))
        P=[(W,y0),(W,v(244,250)),arc((W,v(244,250)),(m,510),'v','h',.56,.56),arc((m,510),(0,250),'h','v',.56,.56),arc((0,250),(m+v(8,8),-10),'v','h',.56,.56)]
        P+=[v(((352,-10),(420,14),to),((338,-10),(402,20),to)),ti,v(((368,138),(330,116),(m+12,Bi)),((364,96),(320,67),(m+10,Bi))),v(((212,116),(166,150),(156,y0)),((166,67),(98,122),(94,y0)))]
        H=[(st,y1),(W-st,y1),arc((W-st,y1),(m,Ti),'v','h',.62,.56),arc((m,Ti),(st,y1),'h','v',.56,.62)]
        return dict(c=[P,H],w=W,sb=(ro,v(22,34)))
    if ch=='s':
        p=v(dict(T=(228,510),L=(20,362),r=(298,146),b=(222,112),i=(70,186),o=(4,68),B=(224,-10),R=(450,150),l=(172,364),t=(232,392),j=(364,324),u=(424,438)),
            dict(T=(204,510),L=(18,374),r=(298,138),b=(200,66),i=(50,136),o=(6,60),B=(200,-10),R=(388,140),l=(110,370),t=(206,434),j=(322,378),u=(368,452)))
        sp=lambda a,b:(I((a[0],a[1]+(b[1]-a[1])*.78)),I((b[0],b[1]-(b[1]-a[1])*.435)),b)
        end=lambda a,b,g:(I((a[0]+(b[0]-a[0])*.55,a[1])),I((b[0]-(b[0]-a[0])*.30,b[1]-(b[1]-a[1])*g)),b)
        rev=lambda a,b,g:(end(b,a,g)[1],end(b,a,g)[0],b)
        P=[p['T'],end(p['T'],p['u'],.42),p['j'],rev(p['j'],p['t'],.52),arc(p['t'],p['l'],'h','v'),(sp(p['R'],p['l'])[1],sp(p['R'],p['l'])[0],p['R']),arc(p['R'],p['B'],'v','h'),end(p['B'],p['o'],.42),p['i'],rev(p['i'],p['b'],.52),arc(p['b'],p['r'],'h','v'),(sp(p['L'],p['r'])[1],sp(p['L'],p['r'])[0],p['L']),arc(p['L'],p['T'],'v','h')]
        return dict(c=[P],w=p['R'][0],sb=(v(26,38),v(26,38)))
    if ch=='a':
        W=v(480,424); x=W-s
        if w==0:
            P=[(x,0),(x,64),((284,14),(232,-10),(168,-10)),((68,-10),(0,50),(0,144)),((0,240),(76,298),(206,298)),(x,298),((330,358),(300,388),(244,388)),((192,388),(144,362),(98,310)),(36,410),((92,474),(164,510),(252,510)),((398,510),(480,436),(480,304))]
            H=[(x,208),(x,164),((292,120),(254,96),(212,96)),((172,96),(146,114),(146,150)),((146,188),(172,208),(222,208))]
        else:
            P=[(x,0),(x,82),((288,22),(230,-10),(162,-10)),((62,-10),(0,46),(0,140)),((0,238),(72,294),(198,294)),(x,294),(x,320),((334,392),(292,434),(218,434)),((160,434),(110,410),(68,362)),(28,436),((82,484),(148,510),(224,510)),((348,510),(424,438),(424,316))]
            H=[(x,232),(x,160),((298,96),(238,62),(180,62)),((120,62),(88,92),(88,142)),((88,202),(128,232),(202,232))]
        return dict(c=[P+br(W,v(150,130),v(20,14)),H],w=W,sb=(v(28,42),v(40,60)))
