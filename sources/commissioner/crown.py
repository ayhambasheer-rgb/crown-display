"""Crown lowercase on Commissioner (OFL). Keeps Commissioner's proportions, curves and spacing.
Crown refinements: flat tops, sharp notch at joins, flare only at entry (top left) and exit (bottom right),
square dots, single-storey g, straight edges on the 10-unit grid. Values are (Bold, Regular)."""
import sys,pathlib,functools; H=pathlib.Path(__file__).parent; sys.path[:0]=[str(H),str(H.parent/'modern')]
from base import base
import lower as L
from lower import tl,br,V_,line,cross,I,area,rev,ends
def simp(P):
    e=lambda p:p[-1] if isinstance(p[0],tuple) else p; out=[P[0]]
    for p in P[1:]:
        a=e(out[-1])
        if isinstance(p[0],tuple):
            b=p[-1]; D=((b[0]-a[0])**2+(b[1]-a[1])**2)**.5 or 1
            if max(abs((q[0]-a[0])*(b[1]-a[1])-(q[1]-a[1])*(b[0]-a[0]))/D for q in p[:2])<.8: p=b
        out.append(p)
    go=True
    while go:
        go=False
        for i in range(1,len(out)-1):
            a,b,c=e(out[i-1]),out[i],out[i+1]
            if not isinstance(b[0],tuple) and not isinstance(c[0],tuple):
                D=((c[0]-a[0])**2+(c[1]-a[1])**2)**.5 or 1
                if abs((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))/D<.8: out.pop(i); go=True; break
    return out
YK=([(-205,-210),(-196,-210),(-13,-10),(0,0),(113,118),(387,380),(499,500),(513,510),(740,740)],
    [(-203,-210),(-196,-210),(-11,-10),(0,0),(69,70),(427,430),(497,500),(508,510),(738,740)])
def interp(K,v):
    K=sorted(K)
    if v<=K[0][0]: return v+K[0][1]-K[0][0]
    for (a,b),(c,d) in zip(K,K[1:]):
        if v<=c: return b+(d-b)*(v-a)/(c-a)
    return v+K[-1][1]-K[-1][0]
def get(ch,w,XK):
    """Commissioner outline moved onto the grid: XK = [(commissioner x, grid x)]."""
    c,adv,_=base(ch,w); f=lambda p:I((interp(XK,p[0]),interp(YK[w],p[1])))
    return [[tuple(map(f,p)) if isinstance(p[0],tuple) else f(p) for p in simp(P)] for P in c],(XK[0][0],adv-XK[-1][0])
@functools.lru_cache(None)
def build(ch,w):
    v=lambda a,b:(a,b)[w]; s,no=v(150,90),v(392,378); fi,fo,d=v(16,12),v(20,14),v(150,130); XH,ASC,DSC=500,740,-210; b0=v(380,420); G=[]
    TL=lambda x,t=XH:tl(V_(x),t,d,fi); BR=lambda x,b=0:br(V_(x),b,d,fo)
    off=v((30,66),(30,72))
    def start(x,p,up=1,side=1):  # arch leaving the sharp notch
        y=no if up>0 else 500-no; return ((x+side*off[0],y+up*off[1]),p[1],p[2])
    def end(x,p,up=1,side=1): y=no if up>0 else 500-no; return (p[0],(x+side*off[0],y+up*off[1]),(x,y))
    if ch in 'bdpqg': no=v(402,414)   # bowls: notch sits higher so the joint keeps its strength
    if ch=='n' or ch=='h':
        W=v(470,420); P,sb=get('n',w,v([(62,0),(211,150),(376,320),(526,470)],[(83,0),(173,90),(412,330),(503,420)])); P=P[0]; t=ASC if ch=='h' else XH
        i=[k for k,p in enumerate(P) if isinstance(p[0],tuple)]
        c=[[(0,0)]+TL(0,t)+[(s,t),(s,no),start(s,P[i[0]]),P[i[1]]]+BR(W)+[(W-s,0),(W-s,P[i[2]-1][1]),P[i[2]],(P[i[3]][0],P[i[3]][1],(s,P[i[3]][2][1])),(s,0)]]
    elif ch=='m':
        W=v(760,740); a=v(310,330); X=v([(62,0),(211,150),(367,310),(516,460),(671,610),(820,760)],None)
        if w: X=list(zip(sorted({round(ends(p)[0]) for P in base('m',1)[0] for p in simp(P) if ends(p)[1]==0}),[0,90,330,420,660,750])); W=750
        P,sb=get('m',w,X); A,B_=P; x1,x2,x3,x4=[k[1] for k in X[2:]]
        i=[k for k,p in enumerate(A) if isinstance(p[0],tuple)]; j=[k for k,p in enumerate(B_) if isinstance(p[0],tuple)]
        J=(x2-v(10,8),v(388,376)); sh=A[i[1]]; ii=i[-2:]; jj=j[:2]; jo=j[-2:]
        c=[[(0,0)]+TL(0)+[(s,XH),(s,no),start(s,A[i[0]]),(sh[0],(J[0]-v(22,20),J[1]+v(66,72)),J),((J[0]+v(28,28),J[1]+v(66,72)),B_[jo[0]][1],B_[jo[0]][2]),B_[jo[1]]]+BR(W)+
            [(x3,0),(x3,B_[jj[0]-1][1]),B_[jj[0]],(B_[jj[1]][0],B_[jj[1]][1],(x2,B_[jj[1]][2][1])),(x2,0),(x1,0),(x1,A[ii[0]-1][1]),A[ii[0]],(A[ii[1]][0],A[ii[1]][1],(s,A[ii[1]][2][1])),(s,0)]]
    elif ch=='r':
        P,sb=get('r',w,v([(62,0),(211,150),(396,334)],[(83,0),(173,90),(378,296)])); P=P[0]; i=[k for k,p in enumerate(P) if isinstance(p[0],tuple)]; W=v(334,296)
        c=[[(0,0)]+TL(0)+[(s,XH),(s,no),start(s,P[i[0]])]+P[i[1]:i[3]]+[(P[i[3]][0],P[i[3]][1],(s,P[i[3]][2][1])),(s,0)]]
    elif ch=='u':
        W=v(460,410); P,sb=get('u',w,v([(53,0),(202,150),(366,310),(515,460)],[(71,0),(161,90),(397,320),(487,410)])); P=P[0]; i=[k for k,p in enumerate(P) if isinstance(p[0],tuple)]; x=W-s
        c=[[P[0],P[i[0]]]+TL(0)+[(s,XH),(s,P[i[1]-1][1]),P[i[1]],(P[i[2]][0],P[i[2]][1],(x,P[i[2]][2][1])),(x,XH),(W,XH)]+BR(W)+[(x,0),(x,500-no),start(x,P[i[3]],-1,-1)]]
    elif ch in 'bp':
        W=v(490,460); P,sb=get('b',w,v([(62,0),(211,150),(404,340),(556,490)],[(83,0),(173,90),(450,370),(543,460)])); P,Q=P; i=[k for k,p in enumerate(P) if isinstance(p[0],tuple)]; t=ASC if ch=='b' else XH; b=0 if ch=='b' else DSC
        ft=[(s,b)] if ch=='b' else BR(s,b)
        c=[[P[0],end(s,P[i[0]],-1)]+ft+[(0,b)]+TL(0,t)+[(s,t),(s,no),start(s,P[i[1]])]+P[i[2]:],[p if isinstance(p[0],tuple) else (s,p[1]) if p[0]<s+12 else p for p in Q]]
        Q=c[1]; c[1]=[(q[0],q[1],(s,q[2][1])) if isinstance(q[0],tuple) and abs(q[2][0]-s)<8 else q for q in Q]
    elif ch in 'dqg':
        W=v(490,460); P,sb=get('d',w,v([(36,0),(189,150),(381,340),(531,490)],[(49,0),(141,90),(418,370),(509,460)])); P,Q=P; i=[k for k,p in enumerate(P) if isinstance(p[0],tuple)]; x=W-s; t=ASC if ch=='d' else XH; b=0 if ch=='d' else DSC
        head=[P[0],P[i[0]],P[i[1]],end(x,P[i[2]],1,-1)]; tail=[(x,500-no),start(x,P[i[3]],-1,-1)]
        if ch=='g':
            g=L.build('g',w)['c'][0]; g0=v(520,480); f=lambda p:I((p[0]*W/g0,p[1])); q=[p for p in (rev(g) if g[0][0]!=g0 else g)]
            q=[p for p in L.rev(g)] if False else g
            T=v([((490,-156),(396,-220),(242,-220)),((160,-220),(94,-208),(40,-188)),(50,-82),((108,-101),(168,-110),(236,-110)),((310,-110),(340,-82),(340,-26))],[((460,-154),(370,-220),(236,-220)),((164,-220),(98,-210),(44,-191)),(52,-118),((108,-140),(166,-150),(234,-150)),((324,-150),(370,-112),(370,-34))])
            c=[head+[(x,XH),(W,XH),(W,-40)]+T+tail,Q]
        else: c=[head+(TL(x,t) if ch=='d' else [(x,t)])+[(W,t)]+BR(W,b)+[(x,b)]+tail,Q]
        c[1]=[(q[0],q[1],(x,q[2][1])) if isinstance(q[0],tuple) and abs(q[2][0]-x)<8 else (x,q[1]) if not isinstance(q[0],tuple) and abs(q[0]-x)<8 else q for q in c[1]]
    elif ch=='a':
        W=v(440,400); x=W-s; P,sb=get('a',w,v([(36,0),(182,140),(336,290),(475,440)],[(51,0),(143,90),(366,310),(453,400)])); P,Q=P; i=[k for k,p in enumerate(P) if isinstance(p[0],tuple)]
        mid=[p for p in P[i[1]+1:i[2]] if not isinstance(p[0],tuple)]; y=mid[0][1]
        k=i[2]; c=[[P[0],P[i[0]],P[i[1]],(x,y)]+([(x,mid[1][1])] if len(mid)>1 else [])+[P[k],P[i[3]],P[i[3]+1],P[i[4]],P[i[5]]]+BR(W)+[(x,0),(x,v(76,84)),((x-v(34,36),v(26,28)),P[i[6]][1],P[i[6]][2])],Q]
        c[1]=[(q[0],q[1],(x,q[2][1])) if isinstance(q[0],tuple) and q[2][0]>x-12 else (x,q[1]) if not isinstance(q[0],tuple) and q[0]>x-12 else q for q in Q]
    elif ch in 'co':
        K=dict(c=v([(35,0),(187,150),(451,410)],[(48,0),(140,90),(450,400)]),o=v([(35,0),(187,150),(411,370),(563,520)],[(48,0),(140,90),(457,410),(549,500)]))[ch]; c,sb=get(ch,w,K); W=K[-1][1]
    elif ch=='s':
        K=v([(43,0),(436,390)],[(55,0),(413,360)]); c,sb=get(ch,w,K); W=K[-1][1]
    elif ch=='e':
        K=v([(35,0),(181,146),(363,328),(493,460)],[(48,0),(140,92),(402,350),(483,430)]); P,sb=get('e',w,K); P=P[0]; W=K[-1][1]; i=[k for k,p in enumerate(P) if isinstance(p[0],tuple)]; y0,y1=v(220,230),v(300,300); xl=v(147,93); xr=v(328,350)
        a,b=P[i[4]],P[i[5]]   # eye: right->top, top->left
        c=[[P[0]]+P[i[0]:i[2]+1]+[(P[i[3]][0],P[i[3]][1],(P[i[3]][2][0],y0)),(xl,y0),((xl+v(4,3),y0-v(66,92)),P[i[6]][1],P[i[6]][2])]+P[i[7]:],
           [(xl,y1),(xr,y1),((xr,y1+(a[2][1]-y1)*.62),a[1],a[2]),(b[0],(xl,y1+(b[0][1]-y1)*.6),(xl,y1))]]
    elif ch=='f':
        K=v([(18,0),(101,80),(244,230),(410,396)],[(24,0),(116,90),(203,180),(392,366)]); P,sb=get('f',w,K); P=P[0]; W=v(370,350); x0,x1=v(80,90),v(230,180); i=[k for k,p in enumerate(P) if isinstance(p[0],tuple)]; sb=(sb[0],sb[1]+K[-1][1]-W)
        c=[[(x0,0),(x0,b0),(0,b0),(0,XH),(x0,XH),(x0,P[i[0]-1][1]),P[i[0]],P[i[1]],P[i[1]+1],P[i[2]],(P[i[3]][0],P[i[3]][1],(x1,P[i[3]][2][1])),(x1,XH),(W,XH),(W,b0),(x1,b0)]+BR(x1)]
    elif ch=='t':
        K=v([(18,0),(99,80),(247,230),(398,380)],[(24,0),(117,90),(207,180),(383,360)]); P,sb=get('t',w,K); P=P[0]; W=K[-1][1]; x0,x1=v(80,90),v(230,180); i=[k for k,p in enumerate(P) if isinstance(p[0],tuple)]
        c=[tl(V_(x0),v(670,660),v(110,100),fi)+[(x1,v(670,660)),(x1,XH),(W,XH),(W,b0),(x1,b0),(x1,P[i[1]-1][1]),P[i[1]],P[i[2]],P[i[2]+1],P[i[3]],P[i[0]],(x0,b0),(0,b0),(0,XH),(x0,XH)]]
        c[0][c[0].index(P[i[3]]):][:0]
    elif ch in 'il':
        W=s; _,adv,_x=base(ch,w); m=(adv-s)/2; sb=(m,m); t=XH if ch=='i' else ASC; c=[[(0,0)]+TL(0,t)+[(s,t)]+BR(s)]
        if ch=='i': q=v(150,110); x=(s-q)//2; y=v(590,600); c.append([(x,y),(x,y+q),(x+q,y+q),(x+q,y)])
    elif ch=='j':
        g=L.build('j',w); q=g['c'][0]; k=next(k for k,p in enumerate(q) if ends(p)==v((0,-200),(0,-200))); q=list(q)
        q[k]=v(((62,-220),(30,-216),(0,-206)),((48,-220),(24,-216),(0,-207))); q[k+1]=v((8,-94),(6,-133)); q[k+2]=v(((32,-101),(52,-104),(72,-104)),((26,-139),(46,-142),(66,-142))); g['c'][0]=q
        c,W,sb=g['c'],g['w'],(g['sb'][0],(base('i',w)[1]-s)/2)
    elif ch=='k':
        W=v(500,440); P,sb=get('k',w,v([(62,0),(211,150),(564,500)],[(83,0),(173,90),(527,440)])); K=P[0]; e=[ends(p) for p in K]
        ar,ax=e[5],e[6]; lo,arr=e[0],e[7]; up=line((e[5][0],500),(s,v(262,262))); R1=line((e[6][0],500),e[7]); R2=line((W,0),(e[8][0],e[8][1])); Lo=line((lo[0],0),(s,v(206,214))) 
        c=[[(0,0)]+TL(0,ASC)+[(s,ASC),(s,v(262,262)),(e[5][0],500),(e[6][0],500),cross(R1,R2)]+br(R2,0,d-20,fo)+[(lo[0],0),(s,v(206,214)),(s,0)]]
    elif ch in 'vy':
        K=v([(14,0),(529,510)],[(24,0),(493,470)]); P,sb=get('v',w,K); e=[ends(p) for p in P[0]]; W=K[-1][1]
        Lo=line((0,500),(e[0][0],0)); Li=line((e[2][0],500),(e[3])); Ri=line((W,500),(e[7][0],0)); Rl=line((e[5][0],500),e[4]); k=cross(Li,Rl)
        ex=[(-p[0],p[1]) if not isinstance(p[0],tuple) else tuple((-q[0],q[1]) for q in p) for p in tl(lambda y:-Ri(y),500,d-20,fi)]; ex=[ex[1][2],(ex[1][1],ex[1][0],ex[0])]
        if ch=='v': c=[[(e[0][0],0)]+tl(Lo,500,d-20,fi)+[(e[2][0],500),k,(e[5][0],500)]+ex+[(e[7][0],0)]]
        else: c=[[cross(Lo,Rl)]+tl(Lo,500,d-20,fi)+[(e[2][0],500),k,(e[5][0],500),(W,500),I((Ri(DSC),DSC)),I((Ri(DSC)-(Ri(cross(Lo,Rl)[1])-cross(Lo,Rl)[0]),DSC))]]
    elif ch=='w':
        K=v([(14,0),(816,800)],[(24,0),(780,750)]); P,sb=get('w',w,K); e=[ends(p) for p in P[0]]; W=K[-1][1]; mx=lambda p:(W-p[0],p[1])
        Lo=line((0,500),(e[0][0],0)); Li=line((e[2][0],500),e[3]); Il=line((e[5][0],500),e[4]); Ir=line((e[13][0],0),e[12]) if len(e)>13 else None
        k=cross(Li,Il); q=(W/2,(e[11][1]+e[12][1])/2) if len(e)>12 else None; Ir=line((e[-1][0],0),e[-2]); m=cross(Ir,lambda y:W/2)
        t=tl(Lo,500,d-20,fi); ex=[mx(t[1][2]),(mx(t[1][1]),mx(t[1][0]),mx(t[0]))]
        c=[[(e[0][0],0)]+t+[(e[2][0],500),k,(e[5][0],500),mx((e[5][0],500)),mx(k),mx((e[2][0],500))]+ex+[mx((e[0][0],0)),mx((e[-1][0],0)),m,(e[-1][0],0)]]
    elif ch=='x':
        K=v([(18,0),(551,530)],[(28,0),(510,480)]); P,sb=get('x',w,K); e=[ends(p) for p in P[0]]; W=K[-1][1]
        a0,a1=e[3],e[4]; A=line((a0[0],500),(e[12][0],0)); A2=line((a1[0],500),(W,0)); B1=line((e[0][0],0),(e[7][0],500)); B2=line((e[-1][0],0),(e[8][0],500))
        c=[[(e[0][0],0),cross(A,B1)]+tl(A,500,d-30,fi)+[(a1[0],500),cross(A2,B1),(e[7][0],500),(e[8][0],500),cross(A2,B2)]+br(A2,0,d-30,fo)+[(e[12][0],0),cross(A,B2),(e[-1][0],0)]]
    elif ch=='z':
        K=v([(32,0),(485,450)],[(38,0),(464,420)]); P,sb=get('z',w,K); e=[ends(p) for p in P[0]]; W=K[-1][1]; h=v(120,80)
        D1=line(e[1],e[2]); D2=line(e[7],e[8]); xt=round(e[6][0]/10)*10
        c=[[(0,0),e[1],I((D1(500-h),500-h)),(0,500-h),(0,500),(xt,500),(xt,e[7][1]),I((D2(h),h)),(W,h),(W,0)]]
    if ch in 'vwxy': sb=(sb[0]+v(14,6),sb[1]+(v(14,6) if ch!='y' else 0))
    out=[]
    for j_,P in enumerate(c):
        P=[p if isinstance(p[0],tuple) else I(p) for p in P]; P=[tuple(I(q) for q in p) if isinstance(p[0],tuple) else p for p in P]
        q=[P[0]]
        for p in P[1:]:
            if isinstance(p[0],tuple) or p!=ends(q[-1]): q.append(p)
        hole=j_>0 and ch not in 'ij'; out.append(rev(q) if (area(q)>0)!=hole else q)
    return dict(c=out,w=W,sb=(round(sb[0]),round(sb[1])),g=G)

def under(ch,w):
    """Commissioner's untouched outline, aligned with ours, for comparison."""
    c,_,_=base(ch,w); xs=[ends(p)[0] for P in c for p in P]; g=build(ch,w); q=[ends(p)[0] for P in g['c'] for p in P]; dx=(min(q)+max(q))/2-(min(xs)+max(xs))/2
    return ''.join('M%.1f %.1f'%(P[0][0]+dx,-P[0][1])+''.join('C'+' '.join('%.1f %.1f'%(z[0]+dx,-z[1]) for z in p) if isinstance(p[0],tuple) else 'L%.1f %.1f'%(p[0]+dx,-p[1]) for p in P[1:])+'Z' for P in c)
