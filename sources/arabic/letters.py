"""Crown Arabic letters = Noto Sans Arabic (OFL) on the Crown grid + a slight serif where the pen starts (top right) and finishes (left).
Teeth inside a word get none (client's choice, version 2 of the noon trial)."""
import sys,pathlib,math,re; H=pathlib.Path(__file__).parent; sys.path.insert(0,str(H)); import base as B, noon as N
from noon import segs,itp,flare,tips,SER,pt,is_c,end
# glyph -> per weight (x guides, y guides), start serif?, finish serif?
HEAD=False   # the curled head of yeh, like the top of c and s
HARAKAT='\u064b\u064c\u064d\u064e\u064f\u0650\u0651\u0652\u0670'
VOWEL={'uni%04X'%ord(c) for c in HARAKAT}|{'glyph00342','glyph00343'}   # the last two: shadda with kasra, shadda with kasratan
MARKS={'uni0654','uni0655','uni0653','glyph00332'}|VOWEL   # hamza, madda and the small stroke inside kaf: Noto's own shapes, moved as one piece
SK={'uni066E':(([(40,40),(189,190),(832,830),(981,980)],[(-21,-20),(128,130),(700,700)]),([(30,30),(121,120),(854,850),(943,940)],[(-21,-20),(70,70),(700,700)]),True,True),
    'glyph00015':(([(40,40),(189,190)],[(-21,-20),(-5,0),(128,130),(143,150),(700,700)]),([(30,30),(121,120)],[(-21,-20),(-5,0),(70,70),(86,90),(700,700)]),False,True),
    'glyph00021':(([(0,0),(160,160),(309,310)],N.YK[0]),([(0,0),(161,160),(248,250)],N.YK[1]),True,False),
    'glyph00018':(([(0,0)],N.YK[0]),([(0,0)],N.YK[1]),False,False),
    'uni0649':(([(25,30),(177,180),(384,380),(536,530),(771,770)],[(-230,-230),(-81,-80),(341,340),(484,480)]),([(29,30),(120,120),(380,380),(469,470),(712,710)],[(-231,-230),(-139,-140),(336,340),(426,430)]),HEAD,True),
    'uniFBFD':(([(25,30),(177,180),(763,760)],N.YK[0]),([(29,30),(120,120),(708,710)],N.YK[1]),False,True)}
# dots: glyph -> radius per weight, offsets from the group's centre line and lowest dot. Every gap is about 30.
DOTS={'glyph00290':((75,[(0,0)]),(55,[(0,0)])),'glyph00307':((75,[(0,0)]),(55,[(0,0)])),'glyph00256':((75,[(0,0)]),(55,[(0,0)])),
      'glyph00261':((70,[(-85,0),(85,0)]),(55,[(-70,0),(70,0)])),'glyph00292':((70,[(-85,0),(85,0)]),(55,[(-70,0),(70,0)])),'glyph00266':((65,[(-80,0),(80,0),(0,140)]),(50,[(-65,0),(65,0),(0,110)]))}
def merge(C):
    """Noto's wide bowls are two overlapping halves; join them into one outline at the seam."""
    if len(C)==1:
        S=segs(C[0]); o=[]
        for z in S:   # tiny flat pieces become one straight line
            if len(z)==4 and math.dist(z[0],z[3])<20 and max(abs(q[1]-z[0][1]) for q in z)<.6: z=(z[0],z[3])
            if o and len(z)==2 and len(o[-1])==2 and abs(z[1][1]-o[-1][0][1])<.6: o[-1]=(o[-1][0],z[1])
            else: o.append(z)
        return o
    r,l=(segs(P) for P in C); r=r[1:]; l=[s for s in l if len(s)==4 or max(q[0] for q in s)<300 or min(q[1] for q in s)>200]
    k=l.index(next(s for s in l if math.dist(s[0],r[-1][-1])<3)); l=l[k:]+l[:k]; l[0]=(r[-1][-1],)+l[0][1:]; l[-1]=l[-1][:-1]+(r[0][0],); return r+l
def move(S,xk,yk): return [tuple((itp(xk,p[0]),itp(yk,p[1])) for p in s) for s in S]
SMOOTH={'uni0649','uniFBFD'}
def smooth(S,lim=4):
    """Moving points onto the grid can bend a smooth join by a degree; line the two handles up again."""
    S=[list(z) for z in S]
    for i,b in enumerate(S):
        a=S[i-1]
        if len(a)==len(b)==4:
            p=b[0]; u,v=N.unit(a[2],p),N.unit(p,b[1]); d=abs((math.degrees(math.atan2(v[1],v[0])-math.atan2(u[1],u[0]))+180)%360-180)
            if d<lim: m=N.unit((0,0),(u[0]+v[0],u[1]+v[1])); la,lb=math.dist(a[2],p),math.dist(p,b[1]); a[2]=(p[0]-m[0]*la,p[1]-m[1]*la); b[1]=(p[0]+m[0]*lb,p[1]+m[1]*lb)
    return [tuple(z) for z in S]
# ---- tall letters: the open top of every upright stem gets the start serif (right); an upright that stands free gets the finish serif at its foot (left)
_J=lambda w:N.YK[w][:-1]+[(400,400),((737,713)[w],710)]            # joining stroke on the baseline, stem top at the English capital height
_L=([(-230,-230),(-85,-80),(400,400),(737,710)],[(-231,-230),(-140,-140),(400,400),(713,710)])
_LJ=([(-230,-230),(-85,-80),(-5,0),(143,150),(400,400),(737,710)],[(-231,-230),(-140,-140),(-5,0),(86,90),(400,400),(713,710)])
_K=([(-21,-20),(128,130),(400,400),(737,710)],[(-21,-20),(70,70),(400,400),(713,710)])
_O=([(0,0)],[(0,0)])
TALL={'uni0627':(([(59,60),(80,80),(209,210),(230,230)],[(69,70),(90,90),(160,160),(180,180)]),([(0,0),(737,710)],[(0,0),(713,710)]),('top','foot')),
 'uniFE8E':(([(59,60),(81,80),(209,210),(230,230)],[(69,70),(90,90),(161,160),(181,180)]),(_J(0),_J(1)),('top',)),
 'glyph00012':(([(59,60),(78,80),(209,210),(228,230)],[(69,70),(87,90),(160,160),(177,180)]),([(0,0),(668,670)],[(0,0),(643,640)]),('top','foot')),
 'glyph00013':(([(59,60),(78,80),(209,210),(228,230)],[(69,70),(88,90),(161,160),(179,180)]),(N.YK[0][:-1]+[(400,400),(668,670)],N.YK[1][:-1]+[(400,400),(643,640)]),('top',)),
 'uni0644':(([(25,30),(177,180),(545,545),(694,695)],[(29,30),(120,120),(546,545),(636,635)]),_L,('top','left')),
 'uniFEDF':(_O,(_J(0),_J(1)),('top',)),
 'uniFEE0':(_O,(_J(0),_J(1)),('top',)),
 'uniFEDE':(([(25,30),(177,180),(544,545)],[(29,30),(120,120),(548,548)]),_LJ,('top','left')),
 'glyph00058':(([(32,30),(181,180),(735,735),(885,885)],[(30,30),(121,120),(735,735),(826,825)]),_K,('top','left')),
 'glyph00059':(([(32,30),(181,180),(735,735),(885,885)],[(30,30),(121,120),(735,735),(826,825)]),_K,('top','left')),
 'uniFEDB':(_O,(N.YK[0],N.YK[1]),('arm',)),'uniFEDC':(_O,(N.YK[0],N.YK[1]),('arm',)),
 'glyph00073':(_O,([(0,0),(151,150),(400,400),(737,710)],[(0,0),(89,90),(400,400),(714,710)]),('top',)),'glyph00071':(_O,(_J(0),_J(1)),('top',)),
 'glyph00010':(_O,_O,('cross',)),'glyph00011':(_O,_O,('cross',))}
ARM,CROSS=False,False      # diagonal arm of kaf and crossing alef of lam-alef: no serif, see design-decisions
BLEND={'glyph00059':(((760,1000),(700,900)),(_J(0),_J(1)))}
def cubic(z): a,b=z[0],z[-1]; return z if len(z)==4 else (a,tuple(a[k]+(b[k]-a[k])/3 for k in(0,1)),tuple(a[k]+(b[k]-a[k])*2/3 for k in(0,1)),b)
def straight(z): return (z[0],z[3]) if len(z)==4 and all(abs((q[0]-z[0][0])*(z[3][1]-z[0][1])-(q[1]-z[0][1])*(z[3][0]-z[0][0]))<.05*max(1,math.dist(z[0],z[3])) for q in z[1:3]) else z
def cutat(S,kind):
    c=[i for i,z in enumerate(S) if len(z)==2 and CUT[0]<math.dist(*z)<CUT[1]]; m=lambda i,k:(S[i][0][k]+S[i][1][k])/2
    if kind in('top','arm','cross'): return max(c,key=lambda i:m(i,1))
    if kind=='foot': return min(c,key=lambda i:m(i,1))
    return min((i for i in c if m(i,1)>120),key=lambda i:m(i,0))
def tall(g,C,w,serif=True):
    X,Y,F=TALL[g]; a,b,d=SER[w]
    if g in('glyph00058','glyph00059'): P=[merge(C)]
    elif len(C)>1: P=[merge([c]) for c in C]
    else: P=[merge(C)]
    if g in BLEND:
        (lo,hi),J=B.pick(*BLEND[g][0],w),BLEND[g][1][w]
        def f(p): t=min(1,max(0,(p[0]-lo)/(hi-lo))); t=t*t*(3-2*t); return itp(X[w],p[0]),itp(Y[w],p[1])*(1-t)+itp(J,p[1])*t
        P=[[tuple(map(f,z)) for z in S] for S in P]
    else: P=[move(S,X[w],Y[w]) for S in P]
    if g in('uniFEDB','uniFEDC'):   # swing the arm down slightly so its tip meets the capital height too
        dy=(-20,-2)[w] if w<2 else 702-max(q[1] for S in P for z in S for q in z)
        def h(p): t=min(1,max(0,(p[0]-200)/210)) if p[1]>430 else 0; return p[0],p[1]+dy*t
        P=[[tuple(map(h,z)) for z in S] for S in P]
    P=[smooth(S,4 if w<2 else 9) for S in P]
    if serif:
        for k in F:
            if k=='arm' and not ARM or k=='cross' and not CROSS: continue
            j=max(range(len(P)),key=lambda j:max(q[1] for z in P[j] for q in z)) if k in('top','arm','cross') else 0; S=P[j]; i=cutat(S,k); n=len(S); S=[z if q==i or (len(z)==2 and q not in((i-1)%n,(i+1)%n)) else cubic(z) for q,z in enumerate(S)]
            z=S[i]; right=k in('top','cross'); after=(z[1][0]>z[0][0])==right
            if k=='arm': after=z[1][1]>z[0][1]
            P[j]=[z if q is None else straight(z) for q,z in enumerate(flare(S,i,after,b if k in('foot','left') else a,d))]
    return P
# ---- open letters: jeem and ain families. One guide pair (x, y) per outline; HEAD_SERIF / TAIL_SERIF were tried and compared
_JC=lambda w,*t:N.YK[w][:-1]+list(t)
_HB=([(21,20),(172,170)],[(-392,-390),(-240,-240),(360,360),(514,510)]),([(11,10),(102,100)],[(-392,-390),(-300,-300),(335,340),(427,430)])
_HS=([(0,0)],_JC(0,(295,300),(448,450))),([(0,0)],_JC(1,(272,270),(363,360)))
_JR=([(0,0)],N.YK[0]),([(0,0)],N.YK[1])
CURL={'uni062D':[_HB],'uniFEA3':[_HS],'uniFEA4':[_JR,_HS],'uniFEA2':[_JR,_HB],
 'uni0639':[(([(21,20),(171,170)],[(-392,-390),(-243,-240)]),([(11,10),(102,100)],[(-392,-390),(-301,-300)])),(([(48,50),(200,200)],[(422,420),(567,570)]),([(38,40),(127,130)],[(415,420),(506,510)]))],
 'uniFECB':[(([(0,0)],_JC(0,(360,360),(505,510))),([(0,0)],_JC(1,(355,360),(446,450))))],'uniFECC':[(([(0,0)],_JC(0,(352,350),(480,480))),([(0,0)],_JC(1,(331,330),(418,420))))],
 'uniFECA':[(([(15,20),(169,170)],[(-392,-390),(-243,-240),(352,350),(480,480)]),([(10,10),(101,100)],[(-392,-390),(-301,-300),(331,330),(418,420)]))]}
# ---- short letters that never join to the left: dal, reh, waw
CURL|={'uni062F':[(([(33,30),(483,480)],[(-6,0),(148,150),(530,530)]),([(35,35),(437,440)],[(-6,0),(86,90),(474,470)]))],
 'uniFEAA':[(([(33,30),(319,319)],[(-6,0),(148,150),(530,530)]),([(35,35),(345,345)],[(-6,0),(86,90),(474,470)]))],
 'uni0631':[(([(-35,-35),(208,210),(357,360)],[(-229,-230),(392,390)]),([(-27,-30),(222,220),(307,310)],[(-229,-230),(344,340)]))],
 'uniFEAE':[(([(-35,-35),(208,210)],[(-230,-230),(-5,0),(143,150),(392,390)]),([(-27,-30),(222,220)],[(-231,-230),(-5,0),(86,90),(344,340)]))],
 'uni0648':[(([(26,25),(49,50),(193,195),(316,315),(463,465)],[(-229,-230),(263,260),(410,410)]),([(38,37),(61,60),(149,150),(312,310),(400,400)],[(-229,-230),(254,255),(346,345)]))],
 'uniFEEE':[(([(26,25),(49,50),(193,195),(316,315),(463,465)],[(-229,-230),(-5,0),(143,150),(263,262),(410,410)]),([(38,37),(61,60),(149,150),(312,310),(400,400)],[(-229,-230),(-5,0),(86,90),(254,255),(346,345)]))]}
# ---- wide letters: seen, sad, tah
_SB=([(25,30),(177,180)],N.YK[0]),([(29,30),(120,120)],N.YK[1])
_ST=([(0,0)],_J(0)),([(0,0)],_J(1))
CURL|={'uni0633':[_SB],'uniFEB3':[_JR],'uniFEB4':[_JR],'uniFEB2':[_SB],'uni0635':[_SB],'uniFEBB':[_JR],'uniFEBC':[_JR,_JR],'uniFEBA':[_JR,_SB],'uni0637':[_JR,_ST],'uniFEC3':[_JR,_ST],'uniFEC4':[_JR,_JR,_ST],'uniFEC2':[_JR,_JR,_ST]}
FLARES={'uni0633':('first','bowl'),'uniFEB3':('first',),'uniFEB2':('bowl',),'uni0635':('bowl',),'uniFEBA':('bowl',),'uni0637':('stem',),'uniFEC3':('stem',),'uniFEC4':('stem',),'uniFEC2':('stem',)}
# ---- round letters: feh, qaf, meem, heh, teh marbuta, hamza
_D=lambda a,b:(([(0,0)],a),([(0,0)],b))
_QX=[(25,30),(177,180)],[(29,30),(124,120)]
CURL|={'uni06A1':[(([(32,30),(181,180)],[(-21,-20),(128,130),(583,580)]),([(30,30),(121,120)],[(-21,-20),(70,70),(511,510)]))],
 'glyph00051':[_D(_JC(0,(482,480)),_JC(1,(423,420))),(([(32,30),(181,180)],[(-21,-20),(128,130),(482,480)]),([(30,30),(121,120)],[(-21,-20),(70,70),(423,420)]))],
 'glyph00053':[_D(_JC(0,(581,580)),_JC(1,(511,510)))],'glyph00052':[_D(_JC(0,(482,480)),_JC(1,(423,420)))]*2,
 'uni066F':[((_QX[0],[(-187,-190),(-38,-40),(316,315),(453,450)]),(_QX[1],[(-187,-190),(-94,-100),(329,330),(420,420)]))],
 'glyph00055':[((_QX[0],[(-270,-270),(-122,-120),(-5,0),(143,150),(395,395)]),(_QX[1],[(-270,-270),(-178,-180),(-5,0),(86,90),(339,340)]))],
 'uni0645':[(([(15,15),(164,165)],[(-391,-390),(303,300),(451,450)]),([(19,20),(110,110)],[(-391,-390),(300,300),(390,390)]))],
 'uniFEE3':[_D(_JC(0,(427,430)),_JC(1,(366,365)))],'uniFEE4':[_D(_JC(0,(429,430)),_JC(1,(369,370)))]*2,'uniFEE2':[_D(_JC(0,(432,430)),_JC(1,(370,370)))]*2,
 'uni0647':[_D([(-8,-10),(136,140),(342,340),(567,570)],[(-8,-10),(79,80),(333,330),(506,505)])],'uniFEEB':[_JR],'uniFEEC':[_JR]*3,
 'uniFEEA':[_D(_JC(0,(600,600)),_JC(1,(525,525)))]*2,'uni06D5':[_D([(0,0)],[(0,0)])]*2,'uni0621':[_D([(0,0)],[(0,0)])]*2}
HALVES={'uni06A1':[(0,1)],'glyph00051':[(1,),(0,2)]}   # bowls that Noto draws as two overlapping halves
FLARES|={'uni06A1':('bowl',),'glyph00051':('bowl',),'uni066F':('bowl',),'glyph00055':('bowl',),'uni0645':('foot',),'uniFEE2':('foot',),'uniFEEA':('short stem',)}
START={'uni062F','uni0631'}; TURN={'uniFEAA','uniFEAE'}; TURN_SERIF=False   # joined: the pen only turns at the tip, so no serif
AIN_JOIN=((430,600),(400,520)); HEAD_SERIF=TAIL_SERIF=False
def curl(g,C,w,serif=True):
    a,b,d=SER[w]; P=[]
    for c,k in zip(HALVES.get(g) or [(i,) for i in range(len(C))],CURL[g]):
        X,Y=k[w]; S=merge([C[i] for i in c])
        if g in('uniFECA','uniFEAA'):
            lo,hi=B.pick(*AIN_JOIN,w) if g=='uniFECA' else B.pick((400,510),(390,480),w); J=N.YK[w][:-1]+(Y[2:] if g=='uniFECA' else Y[-1:])
            def f(p): t=min(1,max(0,(p[0]-lo)/(hi-lo))); t=t*t*(3-2*t); return itp(X,p[0]),itp(Y,p[1])*(1-t)+itp(J,p[1])*t
            S=[tuple(map(f,z)) for z in S]
        else: S=move(S,X,Y)
        P.append(smooth(S,4 if w<2 else 9))
    if serif and (g in START or g in TURN and TURN_SERIF): P[0]=tip(P[0],lambda z:True,lambda z:-sum(q[1] for q in z),a,d)
    if serif and g in('uni062D','uniFEA3','uniFEA4','uniFEA2') and HEAD_SERIF: P[-1]=tip(P[-1],lambda z:sum(q[1] for q in z)/2>200,lambda z:sum(q[0] for q in z),a,d)
    if serif and g in('uni062D','uniFEA2','uni0639','uniFECA') and TAIL_SERIF: j=-1 if g!='uni0639' else 0; P[j]=tip(P[j],lambda z:True,lambda z:sum(q[1] for q in z),b,d,False)
    for k in FLARES.get(g,()) if serif else ():   # first tooth and stem: start serif; end of the bowl: finish serif
        my=lambda z:sum(q[1] for q in z)/2; mx=lambda z:sum(q[0] for q in z)
        if k=='first': P[-1]=tip(P[-1],lambda z:my(z)>250,lambda z:-mx(z),a,d)
        elif k=='bowl': P[-1]=tip(P[-1],lambda z:my(z)>120,mx,b,d)
        elif k=='foot': P[0]=tip(P[0],lambda z:my(z)<-300,my,b,d,False)
        elif k=='short stem': P[0]=tip(P[0],lambda z:my(z)>450,mx,a,d,right=True)
        else: P[-1]=tip(P[-1],lambda z:my(z)>600,mx,a,d,right=True)
    return P
def tip(S,ok,key,f,d,up=True,right=False,left=False):
    i=min((i for i,z in enumerate(S) if len(z)==2 and CUT[0]<math.dist(*z)<CUT[1] and ok(z)),key=lambda i:key(S[i])); n=len(S); S=[z if q==i or (len(z)==2 and q not in((i-1)%n,(i+1)%n)) else cubic(z) for q,z in enumerate(S)]
    return [straight(z) for z in flare(S,i,(S[i][1][0]>S[i][0][0])==right if right or left else (S[i][1][1]>S[i][0][1])==up,f,d)]
def skeleton(g,C,w,serif=True):
    if g in N.FORM: S=N.noon(N.FORM[g],C,w,2 if serif else 0)[0]; return S if w<2 else smooth(S,9)
    *K,st,fi=SK[g]; S=merge(C); a,b,d=SER[w]
    if g=='glyph00015':   # the bowl follows its own guides and hands over smoothly to the joining stroke's guides
        xk,bowl,join=K[w][0],SK['uni066E'][w][1],N.YK[w]; lo,hi=B.pick((700,960),(660,900),w)
        def f(p): t=min(1,max(0,(p[0]-lo)/(hi-lo))); t=t*t*(3-2*t); return itp(xk,p[0]),itp(bowl,p[1])*(1-t)+itp(join,p[1])*t
        S=[tuple(map(f,q)) for q in S]
    else: S=move(S,*K[w])
    if g in SMOOTH or w>1: S=smooth(S,4 if w<2 else 9)
    if serif and fi: i=min(tips(S),key=lambda i:S[i][0][0]); s=S[i]; S=flare(S,i,s[1][0]<s[0][0],b,d)
    if serif and st: i=max(tips(S),key=lambda i:S[i][0][0]); s=S[i]; S=flare(S,i,s[1][0]>s[0][0],a,d)
    return S
def circle(cx,cy,r):
    k=.5523*r; return [((cx+r,cy),(cx+r,cy+k),(cx+k,cy+r),(cx,cy+r)),((cx,cy+r),(cx-k,cy+r),(cx-r,cy+k),(cx-r,cy)),((cx-r,cy),(cx-r,cy-k),(cx-k,cy-r),(cx,cy-r)),((cx,cy-r),(cx+k,cy-r),(cx+r,cy-k),(cx+r,cy))]
def dots(g,C,w):
    e=[[end(p) for p in P] for P in C]; m=[((min(q[0] for q in z)+max(q[0] for q in z))/2,(min(q[1] for q in z)+max(q[1] for q in z))/2) for z in e]; low=min(c[1] for c in m); L=[c[0] for c in m if c[1]<low+20]; r,O=DOTS[g][w]
    cx,cy=round(sum(L)/len(L)/5)*5,round(low/5)*5; return [(cx+a,cy+b,r) for a,b in O]
# Extra space where Noto lets a tail or mark nearly touch the next letter. (letter, what follows, units). Becomes kerning in the font.
_IN=f'[{HARAKAT}]*[\u0620\u0622-\u064a\u200d]'   # every letter that joins, so not hamza
SPACE=[(f'ل[{HARAKAT}]*[أآ]','[اأإآلك]',40),('إ',f'[جحخعغ](?!{_IN})',30),('[رز]',f'ي{_IN}',(30,30,30,30,36)),('[رز]',f'[عغ](?!{_IN})',(0,0,0,0,22)),('[رز]','إ',65),('[وؤ]',f'[عغ](?!{_IN})',20)]
def spaced(txt,w):
    G,a=B.shape(txt,w); body=lambda g:g not in DOTS and g not in MARKS
    for c,after,d in SPACE:   # a list gives Bold, Regular, Thin, Light, SemiBold; in SemiBold Noto's own gap before a final ain dips to 8
        d=d if isinstance(d,int) else d[w]
        if not d: continue
        for m in re.finditer(f'{c}(?=[{HARAKAT}]*{after})',txt):
            ch=m.group()[-1]; n=txt[:m.end()-1].count(ch); x0=sorted((x for g,_,k,x in G if k==ch and body(g)),reverse=True)[n]
            mv=lambda P:[tuple((q[0]+d,q[1]) for q in p) if is_c(p) else (p[0]+d,p[1]) for p in P]
            G=[(g,[mv(P) for P in C],k,x+d) if x>=x0-.5 else (g,C,k,x) for g,C,k,x in G]; a+=d
    return G,a
_MEMO={}
CUT=[75,175]
STEMS={'uni0627','uniFE8E','uni0644','uniFEDF','uniFEE0','uniFEDE','glyph00058','glyph00059','glyph00071','glyph00073'}   # not tah: its marks sit beside the stem
def setcut(w): CUT[:]=(75,175) if w<2 else (.75*B.STEM[w],1.3*B.STEM[w]); N.CUT[:]=(85/1.02,1e9) if w<2 else CUT
def body(g,L,w,serif):
    setcut(w)
    k=(g,w,serif,TAIL_SERIF,HEAD_SERIF,TURN_SERIF,ARM,CROSS)
    if k not in _MEMO: _MEMO[k]=tall(g,L,w,serif) if g in TALL else curl(g,L,w,serif) if g in CURL else [skeleton(g,L,w,serif)]
    return _MEMO[k]
def draw(txt,w,serif=True):
    """[(outline, glyph or None if not a finished letter)], advance, dots [(x,y,radius)]"""
    G,a=spaced(txt,w); o=[]; D=[]; sh=lambda S,x:[tuple((q[0]+x,q[1]) for q in s) for s in S]
    for g,C,ch,x in G:
        if g not in DOTS and g not in MARKS:   # Noto may shift a letter sideways inside a word; measure from the letter itself
            x=min(end(p)[0] for P in C for p in P)-B.xmin(g,w)
        L=[[tuple((q[0]-x,q[1]) for q in p) if is_c(p) else (p[0]-x,p[1]) for p in P] for P in C]
        if ch in LETTERS and g in DOTS:
            d=dots(g,L,w); D+=[(c+x,y,r) for c,y,r in d]; o.append(([sh(circle(*q),x) for q in d],None if False else 'dots'))
        elif (ch in LETTERS or ch in HARAKAT) and g in MARKS:
            Z=[segs(P) for P in L]; mx,my=min(q[0] for c in Z for z in c for q in z),min(q[1] for c in Z for z in c for q in z); up=itp(N.YK[w],my)
            if g in VOWEL and my>600 and any(b in STEMS and abs(x2-x)<1 for b,_,_,x2 in G): up-=(27,3)[w] if w<2 else max(q[1] for q in map(end,B.outline('uni0627',w)[0]))-710   # stems were lowered to the capital height; keep the vowel mark just as close
            dx,dy=round((x+mx)/5)*5-x-mx,round(up/5)*5-my; o.append(([[tuple((q[0]+x+dx,q[1]+dy) for q in z) for z in c] for c in Z],'mark'))
        elif ch in LETTERS and (g in TALL or g in CURL): o.append(([sh(c,x) for c in body(g,L,w,serif)],g))
        elif ch in LETTERS and (g in SK or g in N.FORM): o.append(([sh(c,x) for c in body(g,L,w,serif)],g))
        else: o.append(([sh(segs(P),x) for P in N.grid(L,None,w)],None))
    return o,a,D
LETTERS='نبتثيىئاأإآلكجحخعغدذرزوؤسشصضطظفقمهةء'; svg=N.svg

# ---- Thin, Light, SemiBold: every guide sits on a point of the letter, so the same point tells where the guide is at the other weights
_RX=lambda g,w,k:[q[k] for P in B.outline(g,w) for p in P for q in [end(p)]]
def _guide(g,k0,k1,axis,w):
    """k0, k1: guides (from, to) for Bold and Regular. Returns the guides for weight w."""
    src=[(_RX(n,0,axis),_RX(n,1,axis),_RX(n,w,axis)) for n in((g,) if axis==0 else (g,'uni0640','uniFB9F'))]; out=[]; same=len(k0)==len(k1)
    for i,(s1,d1) in enumerate(k1):
        s0,d0=k0[i] if same else min(k0,key=lambda z:abs(z[1]-d1)); hit=None
        for A0,A1,Aw in src:
            hit=min((v for u,t,v in zip(A0,A1,Aw) if abs(u-s0)<.8 and abs(t-s1)<.8),key=lambda v:abs(v-B.pick(d0,d1,w)) if axis else 0,default=None)
            if hit is not None: break
        if hit is None and s0==s1: out.append((s1,d1)); continue
        if hit is None: hit=B.pick(s0,s1,w)
        t=max(0,(B.STEM[w]-90)/60); mv=hit+(d1-s1)+((d0-s0)-(d1-s1))*t   # the same small move as in Regular and Bold
        d=B.pick(d0,d1,w); key=axis==1 and (d0==710 or d0==d1<=0 or d0-d1==60 and d0<=150)   # baseline, depths, joining stroke, capital height
        d=d if key else mv; out.append((hit,d))
    return out
def _five():
    R5=(2,3,4); add=lambda t,f:list(t[:2])+[f(w) for w in R5]
    globals()['SER']=N.SER=add(N.SER,lambda w:B.pick(*N.SER[:2],w)); G={v:k for k,v in N.FORM.items()}
    for f,g in G.items(): N.XK[f]=add(N.XK[f],lambda w:_guide(g,*N.XK[f][:2],0,w))
    N.YK=add(N.YK,lambda w:_guide('uniFB9F',*N.YK[:2],1,w))
    pair=lambda g,X,Y:(add(X,lambda w:_guide(g,X[0],X[1],0,w)),add(Y,lambda w:_guide(g,Y[0],Y[1],1,w)))
    for g,(a,b,*r) in list(SK.items()): X,Y=pair(g,(a[0],b[0]),(a[1],b[1])); SK[g]=(*[(X[w],Y[w]) for w in range(5)],*r)
    for g,(X,Y,F) in list(TALL.items()): TALL[g]=(*pair(g,X,Y),F)
    for w in R5: Y=TALL['glyph00073'][1][w]; Y[1]=(end(B.outline('glyph00073',w)[0][25])[1],B.STEM[w])   # lam-alef: the foot stroke, not the corner beside it
    for g,(lh,J) in list(BLEND.items()): BLEND[g]=(lh,pair(g,([(0,0)],[(0,0)]),J)[1])
    for g,L in list(CURL.items()):
        o=[]
        for a,b in L: X,Y=pair(g,(a[0],b[0]),(a[1],b[1])); o.append([(X[w],Y[w]) for w in range(5)])
        CURL[g]=o
    for g,D in list(DOTS.items()):   # dots: Noto's size, a touch rounder in the total, and its own spacing
        def d(w):
            m=[(min(x),max(x),min(y),max(y)) for P in B.outline(g,w) for x,y in [zip(*[end(p) for p in P])]]; n=D[1][1]; r=round((m[0][1]-m[0][0])/2+1); c=[((a+b)/2,(p+q)/2) for a,b,p,q in m]; low=min(q[1] for q in c); base=[q for q in c if q[1]<low+20]; h=round((max(q[0] for q in base)-min(q[0] for q in base))/2); up=round(max(q[1] for q in c)-low)
            return r,[(0,0) if a==b==0 else (0,up) if b else (h if a>0 else -h,0) for a,b in n]
        DOTS[g]=add(D,d)
_five()
