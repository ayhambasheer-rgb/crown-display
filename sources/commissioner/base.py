"""Reads Commissioner (OFL) and returns clean cubic outlines at 1000 units/em, with points at every extreme."""
import pathlib,functools
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont as inst
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.qu2cuPen import Qu2CuPen
from fontTools.misc.bezierTools import splitCubicAtT, solveQuadratic
H=pathlib.Path(__file__).parent
@functools.lru_cache(None)
def font(w): return inst(TTFont(H/'commissioner-latin-full-normal.woff2'),dict(wght=w,slnt=0,FLAR=0,VOLM=0))
WG=(700,432,100,280,575)   # Bold, Regular, Thin, Light, SemiBold: Commissioner weight for each
def base(ch,w):
    f=font(WG[w]); gs=f.getGlyphSet(); r=DecomposingRecordingPen(gs); gs[f.getBestCmap()[ord(ch)]].draw(Qu2CuPen(r,2.0,all_cubic=True)); out=[]
    s=lambda p:(p[0]/2,p[1]/2)
    for op,a in r.value:
        if op=='moveTo': c=[s(a[0])]
        elif op=='lineTo': c.append(s(a[0]))
        elif op=='curveTo':
            p0=c[-1][-1] if isinstance(c[-1][0],tuple) else c[-1]; q=[p0]+[s(p) for p in a]; T=set()
            for k in(0,1):
                A,B,C,D=[z[k] for z in q]; T|={t for t in solveQuadratic(3*(-A+3*B-3*C+D),6*(A-2*B+C),3*(B-A)) if .03<t<.97}
            for g in (splitCubicAtT(*q,*sorted(T)) if T else [q]): c.append(tuple(map(tuple,g[1:])))
        else:
            e=c[-1][-1] if isinstance(c[-1][0],tuple) else c[-1]
            if len(c)>1 and abs(e[0]-c[0][0])+abs(e[1]-c[0][1])<.6 and not isinstance(c[-1][0],tuple): c.pop()
            out.append(c)
    return out,f['hmtx'][f.getBestCmap()[ord(ch)]][0]/2,f['hmtx'][f.getBestCmap()[ord(ch)]][1]/2
if __name__=='__main__':
    for w in(0,1):
        print('stem',[tuple(map(round,p[-1] if isinstance(p[0],tuple) else p)) for p in base('l',w)[0][0]])
    for ch in 'nabcdefghijklmopqrstuvwxyz':
        c,a,_=base(ch,0); print(ch,round(a),' || '.join(' '.join(('~' if isinstance(p[0],tuple) else '')+'%.0f,%.0f'%(p[-1] if isinstance(p[0],tuple) else p) for p in P) for P in c))
