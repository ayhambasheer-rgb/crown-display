"""Approved Crown glyphs -> installable OTF / TTF / WOFF2 (Bold, Regular). Based on Commissioner, SIL OFL 1.1."""
import sys,pathlib,json,io,os; R=pathlib.Path(__file__).resolve().parents[2]; sys.path[:0]=[str(R/'sources/commissioner'),str(R/'sources/modern')]
import base as B, serif, ufoLib2, ufo2ft, uharfbuzz as hb
from fontTools.ttLib import TTFont,newTable
from fontTools.ttLib.tables.ttProgram import Program
from fontTools.agl import UV2AGL
from lower import ends,I,rot,area
NM=('Bold','Regular','Thin','Light','SemiBold'); CLS=(700,400,100,300,600); OUT=R/'dist/crown-1'; SKIP=set(range(0x300,0x370))|{0,0xD}
gn=lambda ch:'nbspace' if ch=='\u00a0' else UV2AGL.get(ord(ch),'uni%04X'%ord(ch))
def approved():
    D={}
    for k in('lowercase','uppercase','figures'): D|=json.loads((R/f'approved/serif-{k}/serif-{k}.json').read_text())
    tup=lambda P:[tuple(map(tuple,p)) if isinstance(p[0],list) else tuple(p) for p in P]
    return {c:[dict(c=[tup(P) for P in d[n]['contours']],w=d[n]['width'],sb=tuple(d[n]['sidebearings'])) for n in NM[:2]] for c,d in D.items()}
def cub(f,name,dx=0,dy=0):
    gs=f.getGlyphSet(); p=serif.Cub(gs); gs[name].draw(p); h=lambda q:(q[0]/2+dx,q[1]/2+dy); o=[]
    for P in p.c:
        q=[tuple(map(h,z)) if isinstance(z[0],tuple) else h(z) for z in P]
        if len(q)>1 and not isinstance(q[-1][0],tuple) and ends(q[-1])==q[0]: q.pop()
        o.append(serif.simp(q))
    return o
def glyphs(w):
    """name -> (char or None, contours in font position, advance)"""
    A=approved(); A=A if w<2 else {c:{w:serif.build(c,w)} for c in A}; f=B.font(B.WG[w]); cm=f.getBestCmap(); G={}
    place=lambda d:([[tuple((q[0]+d['sb'][0],q[1]) for q in p) if isinstance(p[0],tuple) else (p[0]+d['sb'][0],p[1]) for p in P] for P in d['c']],d['w']+sum(d['sb']))
    for ch,d in A.items(): c,a=place(d[w]); G[gn(ch)]=(ch,c,a)
    for u in sorted(cm):
        ch=chr(u)
        if ch in A or u in SKIP: continue
        g=f['glyf'][cm[u]]; adv=f['hmtx'][cm[u]][0]/2
        if ch in 'ÐÞþ': c,a=place(serif.build(ch,w))
        elif ch=='ı': c,a=place(A['i'][w]); c=[P for P in c if min(ends(p)[1] for p in P)<100]
        elif ch=='¿':
            c,a=place(A['?'][w]); Y=[ends(p)[1] for P in cub(f,cm[u]) for p in P]; c=[rot(P,a,max(Y)-13) for P in c]
        elif g.isComposite() and (g.components[0].glyphName=='dotlessi' or g.components[0].glyphName in A):
            b=g.components[0].glyphName; b='i' if b=='dotlessi' else b; c,a=place(A[b][w])
            if b=='i': c=[P for P in c if min(ends(p)[1] for p in P)<100]
            k=serif.build(b,w)['k'][0]; dv=[y-x for x,y in k]; dx=(max(dv)+min(dv))/2+A[b][w]['sb'][0]
            for m in g.components[1:]: c=c+cub(f,m.glyphName,m.x/2+dx,m.y/2)
        else: c,a=cub(f,cm[u]),adv
        G[gn(ch)]=(ch,c,a)
    # Y with dieresis (French): Commissioner's web file lacks it, so use its capital dieresis at the position of the Y acute
    y=next(m for m in f['glyf'][cm[0xDD]].components[1:]); u_=next(m for m in f['glyf'][cm[0xDC]].components[1:]); a_=next(m for m in f['glyf'][cm[0xDA]].components[1:])
    c,a=place(A['Y'][w]); k=serif.build('Y',w)['k'][0]; dv=[q-p for p,q in k]; dx=(max(dv)+min(dv))/2+A['Y'][w]['sb'][0]; G['Ydieresis']=('Ÿ',c+cub(f,u_.glyphName,(y.x+u_.x-a_.x)/2+dx,y.y/2),a)
    TW={0:620,1:606}.get(w) or round(G['zero'][2]*.928)
    for d in '0123456789':
        _,c,a=G[gn(d)]; s=(TW-a)/2; G[gn(d)+'.tf']=(None,[[tuple((q[0]+s,q[1]) for q in p) if isinstance(p[0],tuple) else (p[0]+s,p[1]) for p in P] for P in c],TW)
    return G
def prof(c,a,n=118,lo=-230,hi=1023.75):   # reaches above the accents on capitals
    st=(hi-lo)/n; Lf=[9999]*n; Rt=[9999]*n
    for P in c:
        e=[]; prev=ends(P[-1])
        for p in P:
            if isinstance(p[0],tuple): e+=[tuple((1-t)**3*prev[k]+3*(1-t)**2*t*p[0][k]+3*(1-t)*t*t*p[1][k]+t**3*p[2][k] for k in(0,1)) for t in(.1,.2,.3,.4,.5,.6,.7,.8,.9,1)]
            else: e+=[(prev[0]+(p[0]-prev[0])*i/60,prev[1]+(p[1]-prev[1])*i/60) for i in range(1,61)]
            prev=ends(p)
        for x,y in e:
            j=int((y-lo)//st)
            if 0<=j<n: Lf[j]=min(Lf[j],x); Rt[j]=min(Rt[j],a-x)
    return Lf,Rt
def kerning(w,G):
    """Commissioner's own kerning, relaxed wherever Crown's serifs would come too close."""
    v=TTFont(R/'sources/commissioner/commissioner-latin-full-normal.woff2'); v.flavor=None; b=io.BytesIO(); v.save(b); hf=hb.Font(hb.Face(hb.Blob(b.getvalue()))); hf.set_variations({'wght':B.WG[w],'FLAR':0,'VOLM':0,'slnt':0}); L=[(n,c) for n,(c,_,_) in G.items() if c and (c.isalnum() or c in "&%.,:;!?'\"‘’“”-–—()/@#*$€£¥«»‹›") and ord(c)<0x2100]
    base={}
    def adv(t):
        q=hb.Buffer(); q.add_str(t); q.guess_segment_properties(); hb.shape(hf,q,{'liga':False,'calt':False}); return sum(p.x_advance for p in q.glyph_positions) if len(q.glyph_infos)==len(t) else None
    one={c:adv(c) for _,c in L}; F={n:prof(G[n][1],G[n][2]) for n,_ in L}; floor=round(serif.val(w)(16,26)); K={}; fixed=0
    for a,ca in L:
        ra=F[a][1]; rs=[min(ra[max(0,j-1):j+2]) for j in range(len(ra))]
        for c,cc in L:
            v=adv(ca+cc); k=(v-one[ca]-one[cc])/2 if v is not None else 0
            clr=min(x+y for x,y in zip(rs,F[c][0]))
            if clr+k<floor and clr<5000: k=min(floor-clr,max(0,k)+(140 if ord(ca)>191 and ord(cc)>191 else 60)) if floor-clr>k else k; fixed+=1
            if abs(k)>=2: K[a,c]=round(k)
    return K,fixed
def classes(K,names):
    """Group glyphs that kern identically, so the kerning table stays small."""
    rows={}; cols={}
    for (a,b),v in K.items(): rows.setdefault(a,{})[b]=v; cols.setdefault(b,{})[a]=v
    def grp(d,p): 
        g={}
        for n,r in d.items(): g.setdefault(tuple(sorted(r.items())),[]).append(n)
        return {f'public.{p}.{v[0]}':v for v in g.values()}
    g1,g2=grp(rows,'kern1'),grp(cols,'kern2'); i1={n:g for g,v in g1.items() for n in v}; i2={n:g for g,v in g2.items() for n in v}
    return g1|g2,{(i1[a],i2[b]):v for (a,b),v in K.items()}
def make(w):
    n=NM[w]; G=glyphs(w); K,fx=kerning(w,G); u=ufoLib2.Font(); i=u.info
    i.familyName='Crown Display'; i.styleName=n; i.styleMapFamilyName='Crown Display' if w<2 else f'Crown Display {n}'; i.styleMapStyleName=n.lower() if w<2 else 'regular'; i.postscriptFontName='CrownDisplay-'+n; i.versionMajor,i.versionMinor=1,3; i.unitsPerEm=1000
    i.ascender,i.descender,i.capHeight,i.xHeight=770,-230,710,500; i.openTypeHheaAscender=i.openTypeOS2TypoAscender=1005; i.openTypeHheaDescender=i.openTypeOS2TypoDescender=-295;   # capitals (710) sit exactly in the middle: 295 above, 295 below
    i.openTypeHheaLineGap=i.openTypeOS2TypoLineGap=0; i.openTypeOS2WinAscent,i.openTypeOS2WinDescent=1005,295
    i.openTypeOS2WeightClass=CLS[w]; i.openTypeOS2Selection=[7]; i.openTypeOS2Type=[]; i.openTypeOS2VendorID='CRWN'; i.postscriptUnderlinePosition=-50; i.postscriptUnderlineThickness=25
    i.copyright='Copyright 2019 The Commissioner Project Authors (https://github.com/kosbarts/Commissioner). Modifications copyright 2026 Crown Car Wash & Cafe.'
    i.openTypeNameLicense='This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org'; i.openTypeNameLicenseURL='https://openfontlicense.org'; i.openTypeNameDescription='Crown brand typeface. A modified version of Commissioner.'
    nd=u.newGlyph('.notdef'); nd.width=500; p=nd.getPen()
    for q in ([(50,0),(450,0),(450,700),(50,700)],[(90,40),(90,660),(410,660),(410,40)]): p.moveTo(q[0]); [p.lineTo(z) for z in q[1:]]; p.closePath()
    for name,(ch,c,a) in G.items():
        g=u.newGlyph(name); g.width=round(a); g.unicodes=[ord(ch)] if ch else []; p=g.getPen()
        for P in c:
            p.moveTo(I(P[0])); [p.curveTo(*map(I,z)) if isinstance(z[0],tuple) else p.lineTo(I(z)) for z in P[1:]]; p.closePath()
    gr,kr=classes(K,G); u.groups.update(gr); u.kerning.update(kr)
    u.features.text='languagesystem DFLT dflt; languagesystem latn dflt;\nfeature tnum { '+' '.join(f'sub {gn(d)} by {gn(d)}.tf;' for d in '0123456789')+' } tnum;'
    u.lib['public.glyphOrder']=['.notdef']+list(G); OUT.mkdir(parents=True,exist_ok=True); (R/'sources/crown-ufo').mkdir(exist_ok=True); u.save(R/f'sources/crown-ufo/CrownDisplay-{n}.ufo',overwrite=True)
    o=ufo2ft.compileOTF(u,removeOverlaps=True,overlapsBackend='pathops'); o.save(OUT/f'CrownDisplay-{n}.otf')
    t=ufo2ft.compileTTF(u,removeOverlaps=True,overlapsBackend='pathops'); q=newTable('prep'); q.program=Program(); q.program.fromAssembly(['PUSHW[] 511','SCANCTRL[]','PUSHB[] 4','SCANTYPE[]']); t['prep']=q; g=newTable('gasp'); g.version=1; g.gaspRange={0xFFFF:15}; t['gasp']=g; t['head'].flags|=8; t.save(OUT/f'CrownDisplay-{n}.ttf')
    t=TTFont(OUT/f'CrownDisplay-{n}.ttf'); t.flavor='woff2'; t.save(OUT/f'CrownDisplay-{n}.woff2')
    return n,len(G),len(K),fx,len(gr)
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(4) as P: print(P.map(make,range(5),chunksize=1))
