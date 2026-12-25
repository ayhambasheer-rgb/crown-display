"""Crown Display 2.0: the approved Latin (Commissioner) and Arabic (Noto Sans Arabic) in one font per weight. Run export_arabic.py first."""
import sys,json; import build_crown as L; from build_crown import *
OUT2=R/'dist/crown-2'; ASC,DESC=1090,-380   # capitals (710) exactly in the middle; tall enough that plain Arabic lines never meet
WASC,WDESC=1480,750                          # Windows cuts anything outside these: room for stacked vowel marks
NJ='0627 0623 0625 0622 062F 0630 0631 0632 0648 0624 0629 0621'.split()
def features(D):
    U=D['units']; base=[n for n in U if '.' not in n]; f=lambda x:[n for n in base if n+x in U]; la=[n for n in base if n.startswith('uni0644') and len(n)>7]; one=[n for n in base if n not in la]
    non=[n for n in U if any(n.split('.')[0]=='uni'+x for x in NJ)]+[n for n in U if n.split('.')[0] in la]
    t='languagesystem DFLT dflt; languagesystem latn dflt; languagesystem arab dflt;\n'
    t+='feature ccmp { sub uni0651 uni0650 by uni06510650; sub uni0650 uni0651 by uni06510650; sub uni0651 uni064D by uni0651064D; sub uni064D uni0651 by uni0651064D; } ccmp;\n'
    for x in('init','medi','fina'): t+=f'feature {x} {{ '+' '.join(f'sub {n} by {n}.{x};' for n in f('.'+x) if n in one)+f' }} {x};\n'
    t+='feature rlig { lookup lamalef { lookupflag IgnoreMarks; '+' '.join(f'sub uni0644.init uni{n[7:]}.fina by {n}; sub uni0644.medi uni{n[7:]}.fina by {n}.fina;' for n in la)+' } lamalef;\n'
    t+=f'lookup heh {{ lookupflag IgnoreMarks; sub [{" ".join(sorted(set(non)))}] uni0647\' by uni0647.word; }} heh; }} rlig;\n'
    t+='feature locl { script arab; sub space by space.arab; } locl;\n'   # Arabic words need more air than English ones
    return t+'feature tnum { '+' '.join(f'sub {gn(d)} by {gn(d)}.tf;' for d in '0123456789')+' } tnum;'
def make2(w):
    n=NM[w]; G=glyphs(w); K,_=kerning(w,G); D=json.loads((R/f'sources/arabic/export/{n}.json').read_text()); u=ufoLib2.Font(); i=u.info
    i.familyName='Crown Display'; i.styleName=n; i.styleMapFamilyName='Crown Display' if w<2 else f'Crown Display {n}'; i.styleMapStyleName=n.lower() if w<2 else 'regular'; i.postscriptFontName='CrownDisplay-'+n; i.versionMajor,i.versionMinor=2,0; i.unitsPerEm=1000
    i.ascender,i.descender,i.capHeight,i.xHeight=770,-230,710,500; i.openTypeHheaAscender=i.openTypeOS2TypoAscender=ASC; i.openTypeHheaDescender=i.openTypeOS2TypoDescender=DESC; i.openTypeHheaLineGap=i.openTypeOS2TypoLineGap=0; i.openTypeOS2WinAscent,i.openTypeOS2WinDescent=WASC,WDESC
    i.openTypeOS2WeightClass=CLS[w]; i.openTypeOS2Selection=[7]; i.openTypeOS2Type=[]; i.openTypeOS2VendorID='CRWN'; i.postscriptUnderlinePosition=-50; i.postscriptUnderlineThickness=25
    i.copyright='Copyright 2019 The Commissioner Project Authors (https://github.com/kosbarts/Commissioner). Copyright 2022 The Noto Project Authors (https://github.com/notofonts/arabic). Modifications copyright 2026 Crown Car Wash & Cafe.'
    i.openTypeNameLicense='This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org'; i.openTypeNameLicenseURL='https://openfontlicense.org'; i.openTypeNameDescription='Crown brand typeface for Latin and Arabic. A modified version of Commissioner and Noto Sans Arabic.'
    nd=u.newGlyph('.notdef'); nd.width=500; p=nd.getPen()
    for q in ([(50,0),(450,0),(450,700),(50,700)],[(90,40),(90,660),(410,660),(410,40)]): p.moveTo(q[0]); [p.lineTo(z) for z in q[1:]]; p.closePath()
    for name,(ch,c,a) in G.items():
        g=u.newGlyph(name); g.width=round(a); g.unicodes=[ord(ch)] if ch else []; p=g.getPen()
        for P in c: p.moveTo(I(P[0])); [p.curveTo(*map(I,z)) if isinstance(z[0],tuple) else p.lineTo(I(z)) for z in P[1:]]; p.closePath()
    cat={}
    for part,kind in(('units','base'),('marks','mark'),('signs','base')):
        for name,d in D[part].items():
            g=u.newGlyph(name); g.width=round(d['a']); g.unicodes=[d['uni']] if d['uni'] else []; p=g.getPen(); cat[name]='ligature' if name.startswith('uni0644') and len(name.split('.')[0])>7 else kind
            for c in d['c']:
                P=[[I(q) for q in s] for s in c]; p.moveTo(P[0][0]); 
                for s in P: 
                    if len(s)==4: p.curveTo(*s[1:])
                    elif s[1]!=P[0][0] or s is not P[-1]: p.lineTo(s[1])
                p.closePath()
            for k,(x,y) in d.get('anchors',{}).items(): g.appendAnchor(dict(name=k,x=round(x),y=round(y)))
    g=u.newGlyph('space.arab'); g.width=D['space']; cat['space.arab']='base'
    for z in(0x200C,0x200D):   # joiners used in Arabic text
        g=u.newGlyph('uni%04X'%z) if 'uni%04X'%z not in u else u['uni%04X'%z]; g.width=0; g.unicodes=[z]
    gr,kr=classes(K,G); AK={tuple(k.split()):v for k,v in D['kern'].items()}; gr2,kr2=classes(AK,None); u.groups.update(gr|gr2); u.kerning.update(kr|kr2)
    u.features.text=features(D); u.lib['public.openTypeCategories']=cat; u.lib['public.glyphOrder']=['.notdef']+list(G)+[x for q in('units','marks','signs') for x in D[q]]
    OUT2.mkdir(parents=True,exist_ok=True); (R/'sources/crown-ufo-2').mkdir(exist_ok=True); u.save(R/f'sources/crown-ufo-2/CrownDisplay-{n}.ufo',overwrite=True)
    o=ufo2ft.compileOTF(u,removeOverlaps=True,overlapsBackend='pathops'); o.save(OUT2/f'CrownDisplay-{n}.otf')
    t=ufo2ft.compileTTF(u,removeOverlaps=True,overlapsBackend='pathops'); q=newTable('prep'); q.program=Program(); q.program.fromAssembly(['PUSHW[] 511','SCANCTRL[]','PUSHB[] 4','SCANTYPE[]']); t['prep']=q; g=newTable('gasp'); g.version=1; g.gaspRange={0xFFFF:15}; t['gasp']=g; t['head'].flags|=8; t.save(OUT2/f'CrownDisplay-{n}.ttf')
    t=TTFont(OUT2/f'CrownDisplay-{n}.ttf'); t.flavor='woff2'; t.save(OUT2/f'CrownDisplay-{n}.woff2'); return n,len(u),len(kr2),[f.FeatureTag for f in t['GSUB'].table.FeatureList.FeatureRecord],sorted({f.FeatureTag for f in t['GPOS'].table.FeatureList.FeatureRecord})
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(4) as P: print(*P.map(make2,range(5),chunksize=1),sep='\n')
