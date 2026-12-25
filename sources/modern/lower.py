"""Modern Crown lowercase. Grid: 10 units = 1 cell. Straight edges sit on grid lines; curve points are whole units.
Heights: baseline 0, x-height 500, ascender 740, descender -210, overshoot 10. Values are (Bold, Regular)."""
import math, n as N
ASC,XH,DSC=740,500,-210; K=.5523; R=round
I=lambda p:(R(p[0]),R(p[1])); ends=lambda p:p[2] if isinstance(p[0],tuple) else p
def arc(a,b,da,db,ka=K,kb=K):
    dx,dy=b[0]-a[0],b[1]-a[1]
    return (I((a[0],a[1]+dy*ka) if da=='v' else (a[0]+dx*ka,a[1])),I((b[0],b[1]-dy*kb) if db=='v' else (b[0]-dx*kb,b[1])),I(b))
def ell(cx,cy,rx,ry):
    q=[(cx,cy+ry),(cx+rx,cy),(cx,cy-ry),(cx-rx,cy)]; t='hvhv'; return [q[0]]+[arc(q[j],q[(j+1)%4],t[j],t[(j+1)%4]) for j in range(4)][:]
def rev(P):
    on=[ends(p) for p in P]; m=len(P); out=[on[0]]
    closed=on[0]==on[-1]
    for j in range(m-1,0,-1): p=P[j]; out.append((p[1],p[0],on[j-1]) if isinstance(p[0],tuple) else on[j-1])
    if closed: return out
    return [on[-1]]+out[1:]
def area(P):
    q=[ends(p) for p in P]; s=[]
    for p in P: s+=list(p) if isinstance(p[0],tuple) else [p]
    return sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(s,s[1:]+s[:1]))/2
def rot(P,cx2,cy2): f=lambda p:(cx2-p[0],cy2-p[1]); return [tuple(map(f,p)) if isinstance(p[0],tuple) else f(p) for p in P]
def tl(L,top,d,dx):
    """Entry flare going up a left edge x=L(y)."""
    return [I((L(top-d),top-d)),(I((L(top-d*.42),top-d*.42)),I((L(top-d*.14)-dx*.4,top-d*.14)),I((L(top)-dx,top)))]
def br(L,bot,d,dx):
    """Exit flare going down a right edge x=L(y)."""
    return [I((L(bot+d),bot+d)),(I((L(bot+d*.42),bot+d*.42)),I((L(bot+d*.14)+dx*.4,bot+d*.14)),I((L(bot)+dx,bot)))]
V_=lambda x:(lambda y:x)
def line(a,b): return lambda y:a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1])
def cross(f,g):
    lo,hi=-1000,1500; s=(f(lo)-g(lo))>0
    for _ in range(70):
        m=(lo+hi)/2
        if ((f(m)-g(m))>0)==s: lo=m
        else: hi=m
    return I((f(lo),lo))
def split(a,c1,c2,b,y):
    """Cut a falling/rising curve where it reaches height y; returns the two halves."""
    m=lambda p,q,t:(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t); up=b[1]>a[1]; lo,hi=0,1
    for _ in range(60):
        t=(lo+hi)/2; ab,bc,cd=m(a,c1,t),m(c1,c2,t),m(c2,b,t); x,z=m(ab,bc,t),m(bc,cd,t); p=m(x,z,t)
        if (p[1]<y)==up: lo=t
        else: hi=t
    return (I(ab),I(x),I(p)),(I(z),I(cd),b)
ARCH={0:dict(o=(.60,.655),ir=(.68,.64),il=(.64,.585)),1:dict(o=(.586,.667),ir=(.66,.65),il=(.594,.576))}  # handle ratios (horizontal, vertical) read off the approved n
def true_curves(ch,w,P):
    """Every quarter curve is an exact oval, except arches, which repeat the shoulder of the approved n."""
    if ch in 'hmnu': return P
    out=[P[0]]
    for j,q in enumerate(P[1:],1):
        if isinstance(q[0],tuple):
            a,(c1,c2,b)=ends(P[j-1]),q; hv=c1[1]==a[1] and c2[0]==b[0]; vh=c1[0]==a[0] and c2[1]==b[1]
            if (hv or vh) and a[0]!=b[0] and a[1]!=b[1]:
                h,v=K,K; A=ARCH[w]; top=max(a[1],b[1]); right=(max(a[0],b[0])==(b[0] if hv else a[0]))
                if ch=='a' and top in(510,): h,v=A['o']
                elif ch=='a' and top in(380,430) and right: h,v=A['ir']
                elif ch=='r' and top in(382,432): h,v=A['il']
                hp,vp=(a,b) if hv else (b,a)   # hp has the horizontal tangent, vp the vertical one
                H=I((hp[0]+(vp[0]-hp[0])*h,hp[1])); V=I((vp[0],vp[1]+(hp[1]-vp[1])*v)); q=(H,V,b) if hv else (V,H,b)
        out.append(q)
    return out
def tail(cx,cy,rx,ry,x):
    """Exact slice of an oval, from its lowest point round to the point at x."""
    th=math.asin((x-cx)/rx); k=4/3*math.tan(th/4); p=lambda a,b:I((cx+rx*a,cy-ry*b)); S,C=math.sin(th),math.cos(th)
    return (p(k,1),p(S-k*C,C+k*S),p(S,C))
FI,FO,FD=(16,12),(20,14),(150,130)
def build(ch,w):
    v=lambda a,b:(a,b)[w]; s=v(150,90); fi,fo,d=v(*FI),v(*FO),v(*FD); top,bot=v(380,430),v(120,70); bar=v(120,80); st=v(46,66); rd=v(26,38); dg=v(26,28)
    c=[]; G=[]; sb=(st,st)
    nin=v([(150,222),((150,318),(188,386),(256,386)),((320,386),(350,350),(350,286))],[(90,236),((90,350),(142,434),(218,434)),((292,434),(330,392),(330,314))])
    nout=v([(500,290),((500,434),(420,510),(300,510)),((238,510),(186,466),(150,392))],[(420,306),((420,442),(348,510),(246,510)),((178,510),(122,458),(90,378))])
    W=v(500,420)
    def bowl(W,stemleft,yt,yb,ft=True,fb=False):
        """Bowl with the signature notch where it meets the stem, above and below."""
        m=v(300,262); no=v(392,378); mir=(lambda x:x) if stemleft else (lambda x:W-x)
        up=[(s,no),(v((186,466),(124,458)),v((238,510),(186,510)),(m,510)),arc((m,510),(W,250),'h','v',.56,.56)]
        dn=[arc((W,250),(m,-10),'v','h',.56,.56),(v((238,-10),(186,-10)),v((186,34),(124,42)),(s,500-no))]
        B=[tuple((mir(q[0]),q[1]) for q in p) if isinstance(p[0],tuple) else (mir(p[0]),p[1]) for p in up+dn]
        H=ell(R((s+W-s)/2),250,R((W-2*s)/2),v(130,180))
        if stemleft: P=[(0,yb)]+(tl(V_(0),yt,d,fi) if ft else [(0,yt)])+[(s,yt)]+B+(br(V_(s),yb,d-40,fo) if fb else [(s,yb)])
        else: P=[(W,yt)]+(br(V_(W),yb,d,fo) if fb else [(W,yb)])+[(W-s,yb)]+rev(B)+(tl(V_(W-s),yt,d,fi) if ft else [(W-s,yt)])
        return [P,H]
    BW=v(520,480)
    if ch=='a':
        W=v(480,424); W=v(480,420); x=W-s
        P=v([(x,0),(x,64),((288,14),(242,-10),(186,-10)),((68,-10),(0,50),(0,140)),((0,240),(76,290),(186,290)),(x,290),((330,358),(300,380),(244,380)),((198,380),(156,362),(120,330)),(50,428),((100,480),(168,510),(252,510)),((398,510),(480,436),(480,304))],
            [(x,0),(x,82),((288,22),(238,-10),(178,-10)),((62,-10),(0,46),(0,140)),((0,238),(72,290),(178,290)),(x,290),(x,316),((330,390),(290,430),(216,430)),((160,430),(110,408),(68,360)),(28,436),((82,484),(148,510),(224,510)),((348,510),(420,438),(420,316))])
        H=v([(x,210),(x,164),((294,122),(258,98),(218,98)),((172,98),(146,116),(146,154)),((146,190),(172,210),(218,210))],[(x,230),(x,160),((296,96),(244,62),(190,62)),((120,62),(88,92),(88,146)),((88,202),(128,230),(190,230))])
        c=[P+br(V_(W),0,d,fo),H]; sb=(v(28,42),v(40,60))
    elif ch=='b': W=BW; c=bowl(W,True,ASC,0); sb=(st,rd)
    elif ch=='d': W=BW; c=bowl(W,False,ASC,0,True,True); sb=(rd,st-6)
    elif ch=='p': W=BW; c=bowl(W,True,XH,DSC,True,True); sb=(st,rd)
    elif ch=='q': W=BW; c=bowl(W,False,XH,DSC,False,True); sb=(rd,st)
    elif ch=='c':
        W=v(446,424); m=v(260,250); f=lambda p:(p[0],500-p[1])
        o=tail(m,250,v(260,250),260,v(446,424)); u=tail(m,250,v(110,160),v(130,180),v(350,372)); ti=u[2]; i=(u[1],u[0],(m,bot))
        c=[[(m,510),arc((m,510),(0,250),'h','v',.56,.56),arc((0,250),(m,-10),'v','h',.56,.56),o,ti,i,arc((m,bot),(s,250),'h','v'),arc((s,250),(m,top),'v','h'),(f(i[1]),f(i[0]),f(ti)),f(o[2]),(f(o[1]),f(o[0]),(m,510))]]; sb=(rd,v(20,30))
    elif ch=='e':
        W=v(520,500); m=W//2; y0,y1=v(210,210),v(290,280); xl=v(155,92)
        o=tail(m,250,m,260,v(414,424)); u=tail(m,250,v(110,160),v(130,180),v(326,368)); ti=u[2]; i=(u[1],u[0],(m,bot))
        P=[(W,y0),(W,250),arc((W,250),(m,510),'v','h',.56,.56),arc((m,510),(0,250),'h','v',.56,.56),arc((0,250),(m,-10),'v','h',.56,.56),o,ti,i,tuple((2*m-q[0],q[1]) for q in tail(m,250,v(110,160),v(130,180),m+v(110,160)*math.sqrt(1-((250-y0)/v(130,180))**2)))]; G=[(m,250,v(110,160),v(130,180))]
        H=[(xl,y1),(W-xl,y1),arc((W-xl,y1),(m,top),'v','h',.62,.56),arc((m,top),(xl,y1),'h','v',.56,.62)]; c=[P,H]; sb=(rd,v(22,34))
    elif ch=='f':
        x=70; W=v(344,310)
        c=[v([(x,0),(x,380),(0,380),(0,500),(x,500),(x,556),((70,680),(140,750),(258,750)),((304,750),(342,742),(374,724)),(340,612),((314,624),(292,630),(272,630)),((238,630),(220,610),(220,566)),(220,500),(340,500),(340,380),(220,380)]+br(V_(220),0,d,fo),
             [(x,0),(x,420),(0,420),(0,500),(x,500),(x,570),((70,688),(128,750),(230,750)),((274,750),(310,740),(342,720)),(312,648),((288,662),(266,670),(242,670)),((186,670),(160,640),(160,580)),(160,500),(310,500),(310,420),(160,420)]+br(V_(160),0,d,fo))]; sb=(v(14,22),v(36,38))
    elif ch=='g':
        W=BW; P,H=bowl(W,False,XH,0,False,False)
        t=v([((520,-156),(420,-220),(256,-220)),((164,-220),(88,-198),(30,-158)),(84,-60),((132,-92),(186,-110),(250,-110)),((330,-110),(370,-78),(370,-22))],[((480,-154),(386,-220),(246,-220)),((164,-220),(94,-200),(40,-162)),(78,-96),((128,-132),(184,-150),(244,-150)),((338,-150),(390,-108),(390,-30))])
        c=[[(W,XH),(W,-40)]+t+P[3:],H]; sb=(rd,st)
    elif ch in 'hn':
        P=N.build('C',w)[0]
        if ch=='h': P=[(s,0)]+nin+[(W-s,0)]+br(V_(W),0,d,fo)[::-1][:0]+[(W+fo,0)]+[(br(V_(W),0,d,fo)[1][1],br(V_(W),0,d,fo)[1][0],(W,d))]+nout+[(s,ASC)]; a=tl(V_(0),ASC,d,fi); P+=[ends(a[1]),(a[1][1],a[1][0],a[0]),(0,0)]
        c=[P]
    elif ch=='m':
        cn=v(180,210); a1=2*s+cn; W=3*s+2*cn; f=lambda p,x0:(R(x0+(p[0]-s)*(cn/v(200,240))),p[1]); g=lambda p,x0:(R(x0+(p[0]-s)*((cn+s)/v(350,330))),p[1])
        mp=lambda Q,F,x0:[tuple(F(q,x0) for q in p) if isinstance(p[0],tuple) else F(p,x0) for p in Q]
        o1,o2=mp(nout,g,s),mp(nout,g,a1); l,h2=split(o1[0],*o1[1],v(384,372)); J=l[2]
        o2[2]=(o2[2][0],(R(o2[2][1][0]-v(6,5)),o2[2][1][1]),J)
        G=[(o1[1][2][0],v(290,306),s+cn+s-o1[1][2][0],v(220,204))]
        b=br(V_(W),0,d,fo); a=tl(V_(0),XH,d,fi)
        c=[[(s,0)]+mp(nin,f,s)+[(s+cn,0),(a1,0)]+mp(nin,f,a1)+[(W-s,0),(W+fo,0),(b[1][1],b[1][0],b[0])]+o2+[h2]+o1[2:]+[(s,XH),ends(a[1]),(a[1][1],a[1][0],a[0]),(0,0)]]
    elif ch=='u':
        c=[rot(N.build('C',w)[0],W,XH)]
    elif ch=='r':
        W=v(378,318); a=tl(V_(0),XH,d,fi)
        c=[[(0,0)]+a+v([(150,500),(150,392),((186,466),(232,510),(290,510)),tuple((q[0],580-q[1]) for q in tail(290,290,200,220,378)),(344,364),((318,376),(296,382),(270,382)),((196,382),(150,330),(150,230))],[(90,500),(90,378),((122,458),(168,510),(230,510)),tuple((q[0],612-q[1]) for q in tail(230,306,174,204,318)),(292,412),((268,426),(246,432),(224,432)),((142,432),(90,362),(90,250))])+[(s,0)]]; G=[(v(290,230),v(290,306),v(200,174),v(220,204))]; sb=(st,v(2,6))
    elif ch in 'il':
        W=s; t=XH if ch=='i' else ASC; c=[[(0,0)]+tl(V_(0),t,d,fi)+[(s,t)]+br(V_(s),0,d,fo)]
        if ch=='i': q=v(150,110); x=(s-q)//2; c.append([(x,v(590,600)),(x,v(590,600)+q),(x+q,v(590,600)+q),(x+q,v(590,600))])
    elif ch=='j':
        x=v(120,110); W=x+s; t=v([((270,-150),(200,-220),(100,-220)),((60,-220),(28,-214),(0,-200)),(26,-94),((44,-102),(58,-104),(72,-104)),((100,-104),(120,-88),(120,-56))],[((200,-160),(146,-220),(78,-220)),((48,-220),(22,-214),(0,-200)),(22,-130),((38,-138),(52,-142),(66,-142)),((92,-142),(110,-124),(110,-90))])
        q=v(150,110); y=x+(s-q)//2; z=v(590,600); c=[tl(V_(x),XH,d,fi)+[(W,XH),(W,v(-60,-90))]+t,[(y,z),(y,z+q),(y+q,z+q),(y+q,z)]]; sb=(v(-70,-46),st)
    elif ch=='k':
        W=v(540,440); u0,u1=v(((334,500),(150,280)),((300,500),(90,240))); t=v(168,102); lk=v(.62,.66); lt=v(174,106)
        up=line(u0,u1); lw=lambda y:up(y)+t; r=lambda y:W-lk*y; l=lambda y:W-lt-lk*y
        c=[[(0,0)]+tl(V_(0),ASC,d,fi)+[(s,ASC),u1,u0,(u0[0]+t,500),cross(lw,r)]+br(r,0,d-20,fo)+[(W-lt,0),cross(lw,l),cross(lw,lambda y:s),(s,0)]]; sb=(st,v(6,12))
    elif ch=='o': W=v(520,500); r=W//2; c=[ell(r,250,r,260),ell(r,250,r-s,v(130,180))]; sb=(rd,rd)
    elif ch=='s':
        p=v(dict(T=(228,510),L=(20,362),r=(304,152),b=(222,102),i=(72,176),o=(6,72),B=(224,-10),R=(450,150),l=(166,356),t=(232,400),j=(364,330),u=(430,434)),
            dict(T=(204,510),L=(18,374),r=(298,138),b=(200,66),i=(54,130),o=(8,60),B=(200,-10),R=(390,140),l=(108,370),t=(206,434),j=(320,376),u=(366,446)))
        sp=lambda a,b:(I((a[0],a[1]+(b[1]-a[1])*.78)),I((b[0],b[1]-(b[1]-a[1])*.435)))
        en=lambda a,b,g:(I((a[0]+(b[0]-a[0])*.44,a[1])),I((b[0]-(b[0]-a[0])*.29,b[1]-(b[1]-a[1])*g)),b)
        bk=lambda a,b,g:(en(b,a,g)[1],en(b,a,g)[0],b); x=sp(p['R'],p['l']); y=sp(p['L'],p['r'])
        c=[[p['T'],en(p['T'],p['u'],.60),p['j'],bk(p['j'],p['t'],.62),arc(p['t'],p['l'],'h','v'),(x[1],x[0],p['R']),arc(p['R'],p['B'],'v','h'),en(p['B'],p['o'],.60),p['i'],bk(p['i'],p['b'],.62),arc(p['b'],p['r'],'h','v'),(y[1],y[0],p['L']),arc(p['L'],p['T'],'v','h')]]; W=p['R'][0]; sb=(v(24,36),v(24,36))
    elif ch=='t':
        x=80; W=v(350,310); a=tl(V_(x),640,v(110,100),fi)
        c=[v([(80,500)]+a+[(230,640),(230,500),(350,500),(350,380),(230,380),(230,176),((230,130),(244,112),(286,112)),((300,112),(314,116),(328,124)),(356,20),((326,0),(286,-10),(238,-10)),((138,-10),(80,44),(80,150)),(80,380),(0,380),(0,500)],
             [(80,500)]+a+[(170,640),(170,500),(310,500),(310,420),(170,420),(170,140),((170,92),(192,70),(236,70)),((258,70),(280,78),(302,92)),(326,24),((296,2),(258,-10),(214,-10)),((132,-10),(80,36),(80,130)),(80,420),(0,420),(0,500)])]; sb=(v(14,22),v(14,20))
    elif ch in 'vy':
        W=v(540,470); vw=v(120,70); t=v(152,92); m=W//2; b0,b1=m-vw//2,m+vw//2; Lo=line((0,500),(b0,0)); Ri=line((W,500),(b1,0)); Li=lambda y:Lo(y)+t; Rl=lambda y:Ri(y)-t; k=cross(Li,Rl)
        ex=tl(lambda y:-Ri(y),500,d-20,fi); ex=[(-ex[1][2][0],500),((-ex[1][1][0],ex[1][1][1]),(-ex[1][0][0],ex[1][0][1]),(-ex[0][0],ex[0][1]))]
        if ch=='v': c=[[(b0,0)]+tl(Lo,500,d-20,fi)+[I((Li(500),500)),k,I((Rl(500),500))]+ex+[(b1,0)]]
        else: c=[[cross(Lo,Rl)]+tl(Lo,500,d-20,fi)+[I((Li(500),500)),k,I((Rl(500),500)),(W,500)]+[I((Ri(DSC),DSC)),I((Rl(DSC),DSC))]]
        sb=(dg,dg)
    elif ch=='w':
        W=v(790,710); ob=v(170,156); vw=v(112,70); t=v(144,88); aw=v(106,66); ti=v(132,82); q=(W-aw)//2
        Lo=line((0,500),(ob,0)); Li=lambda y:Lo(y)+t; Ir=line((q+ti,500),(ob+vw,0)); Il=lambda y:Ir(y)-ti; k=cross(Li,Il); y=[z for z in [cross(Ir,lambda y:W/2)]][0]
        e=tl(Lo,500,v(150,125),fi); mx=lambda p:(W-p[0],p[1]); ex=[mx(e[1][2]),(mx(e[1][1]),mx(e[1][0]),mx(e[0]))]
        c=[[(ob,0)]+e+[(t,500),k,(q,500),(q+aw,500),mx(k),(W-t,500)]+ex+[(W-ob,0),(W-ob-vw,0),y,(ob+vw,0)]]; sb=(dg,dg)
    elif ch=='x':
        W=v(530,460); a,b=v(184,112),v(176,108); A=line((0,500),(W-a,0)); A2=lambda y:A(y)+a; B_=line((0,0),(W-b,500)); B2=lambda y:B_(y)+b
        c=[[(0,0),cross(A,B_)]+tl(A,500,d-30,fi)+[(a,500),cross(A2,B_),(W-b,500),(W,500),cross(A2,B2)]+br(A2,0,d-30,fo)+[(W-a,0),cross(A,B2),(b,0)]]; sb=(dg,dg)
    elif ch=='z':
        W=v(440,400); c=[v([(0,0),(0,100),(224,380),(10,380),(10,500),(430,500),(430,400),(206,120),(440,120),(440,0)],[(0,0),(0,64),(270,420),(10,420),(10,500),(390,500),(390,436),(120,80),(400,80),(400,0)])]; sb=(v(24,34),v(24,34))
    c=[true_curves(ch,w,P) for P in c]
    out=[]
    for j,P in enumerate(c):
        if len(P)>2 and ends(P[0])==ends(P[-1]) and not isinstance(P[-1][0],tuple): P=P[:-1]
        hole=j>0 and ch not in 'ij'; out.append(rev(P) if (area(P)>0)!=hole else P)
    return dict(c=out,w=W,sb=sb,g=G)
