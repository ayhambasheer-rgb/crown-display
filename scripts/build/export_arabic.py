"""Approved Arabic drawings -> sources/arabic/export/<weight>.json: glyphs, joining forms, anchors and spacing for build_crown2.py."""
import sys,json,pathlib; R=pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0,str(R/'sources/arabic')); import letters as A,base as B,signs as G
from multiprocessing import Pool; from noon import end
Z='\u200d'; NJ='اأإآدذرزوؤةء'; LA=['ل'+a for a in 'اأإآ']; HAR=list(G.HAR); SK='\u0651\u0650'; SKK='\u0651\u064d'; TOPM=[m for m in HAR if m not in '\u064d\u0650']+[SK,SKK]; BOT=['\u064d','\u0650']
nm=lambda u:'uni'+''.join('%04X'%ord(c) for c in u)
def forms(u):
    if u=='ء': return {'':u}
    if u in LA or u in NJ: return {'':u,'.fina':Z+u}
    return {'':u,'.init':u+Z,'.medi':Z+u+Z,'.fina':Z+u}
def corner(C): p=[q for c in C for s in c for q in(s[0],s[-1])]; return min(q[0] for q in p),min(q[1] for q in p)
def marks_of(t,w):
    """{mark shape: (left, bottom)} in the drawing of t"""
    H,_=A.spaced(t,w); o,_,_=A.draw(t,w); return [(g,corner(C),C) for (C,_),(g,_,_,_) in zip(o,H) if g in A.VOWEL]
def one(w):
    units={}; adv={}; U=list(A.LETTERS)+LA
    for u in U:
        for f,t in forms(u).items(): o,a,_=A.draw(t,w); units[nm(u)+f]=dict(uni=ord(u) if len(u)==1 and not f else None,c=[c for C,_ in o for c in C],a=a); adv[u,f]=a
    # heh at the end of a word, after a letter that does not join
    o,a,_=A.draw('اه',w); H,_=A.spaced('اه',w); units['uni0647.word']=dict(uni=None,c=[c for (C,g),(g0,*_) in zip(o,H) if g0=='uni06D5' for c in C],a=a-adv['ا','']); adv['ه','.word']=a-adv['ا','']
    # vowel marks: drawn as they sit on an isolated beh, then moved to the origin
    A0=(round(adv['ب','']/2),480); B0=(A0[0],-380); M={}; ref={}
    for m in HAR+[SK,SKK]:
        q=marks_of('ب'+m,w); assert len(q)==1,(m,q); g,pos,C=q[0]; an=B0 if m in BOT else A0; ref[m]=pos
        M[nm(m)]=dict(uni=ord(m) if len(m)==1 else None,c=[[tuple((p[0]-an[0],p[1]) for p in s) for s in c] for c in C],a=0,anchors={('_bottom' if m in BOT else '_top'):(0,an[1])})
    def attach(mk,make):
        """anchor on a letter = the average place where its marks sit, against where they sit on beh"""
        d=[(q[0][1][0]-ref[m][0],q[0][1][1]-ref[m][1]) for m in mk for q in[marks_of(make(m),w)]]; an=A0 if mk is TOPM else B0; xs=sorted(x for x,_ in d); ys=sorted(y for _,y in d); sp=max(xs[-1]-xs[0],ys[-1]-ys[0]); return (an[0]+xs[len(xs)//2],an[1]+ys[len(ys)//2]),sp
    spread=0
    for u in U:
        for f,t in forms(u).items():
            an={}
            for k,mk in(('top',TOPM),('bottom',BOT)):
                if u in LA:
                    pre=Z if f else ''; 
                    for i,mkf in enumerate((lambda m:pre+'ل'+m+u[1],lambda m:pre+u+m),1): an[f'{k}_{i}'],s=attach(mk,mkf); spread=max(spread,s)
                else: an[k],s=attach(mk,lambda m:t.replace(u,u+m)); spread=max(spread,s)
            units[nm(u)+f]['anchors']=an
    an={}
    for k,mk in(('top',TOPM),('bottom',BOT)): p,s=attach(mk,lambda m:'اه'+m); an[k]=p; spread=max(spread,s)
    units['uni0647.word']['anchors']=an
    # shadda carries the vowel above it
    d=[]
    for v in '\u064b\u064c\u064e\u064f\u0670':
        q=marks_of('ب\u0651'+v,w); s=min(q,key=lambda z:0 if z[0]=='uni0651' else 1); t=next(z for z in q if z is not s); d.append((t[1][0]-ref[v][0]-(s[1][0]-ref['\u0651'][0]),t[1][1]-ref[v][1]-(s[1][1]-ref['\u0651'][1])))
    xs=sorted(x for x,_ in d); ys=sorted(y for _,y in d); M['uni0651']['anchors']['top']=((xs[0]+xs[-1])/2,A0[1]+(ys[0]+ys[-1])/2); spread=max(spread,xs[-1]-xs[0],ys[-1]-ys[0])
    # spacing between letters that do not join
    K={}
    for u in U:
        for f,t in forms(u).items():
            if f in('.init','.medi'): continue
            for v in U:
                if v!='ء' and u[-1] not in NJ: continue
                for f2,t2 in forms(v).items():
                    if f2 in('.medi','.fina'): continue
                    f3='.word' if v=='ه' and not f2 else f2; a=A.spaced((Z if f else '')+u+v+(Z if f2=='.init' else ''),w)[1]; k=round(a-adv[u,f]-adv[v,f3])
                    if abs(k)>=1: K[nm(u)+f+' '+nm(v)+f3]=k
    signs={}
    for c in G.DIG+G.PUN: C,a,_=G.sign(c,w); signs[nm(c)]=dict(uni=ord(c),c=C,a=a)
    sp=round(A.draw('ا ا',w)[1]-2*adv['ا','']); out=dict(units=units,marks=M,kern=K,signs=signs,space=sp); (R/'sources/arabic/export').mkdir(exist_ok=True); (R/f'sources/arabic/export/{B.NM[w]}.json').write_text(json.dumps(out)); return B.NM[w],len(units),len(M),len(K),'mark spread',round(spread,1),'space',sp
if __name__=='__main__':
    with Pool(4) as p: print(*p.map(one,range(5),chunksize=1),sep='\n')
