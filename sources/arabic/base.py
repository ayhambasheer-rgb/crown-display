"""Noto Sans Arabic outlines at Crown's weights, in Crown units (1000/em, alef = capital height 710)."""
import io,pathlib,functools; import uharfbuzz as hb; from fontTools.ttLib import TTFont; from fontTools.pens.recordingPen import RecordingPen
R=pathlib.Path(__file__).resolve().parents[2]; WG=(772,456,151,326,621); K=710/714; NM=('Bold','Regular','Thin','Light','SemiBold'); Z='\u200d'
STEM=(150,90,30,60,122)   # the English lowercase stems: Bold, Regular, Thin, Light, SemiBold
def pick(a,b,w):
    """A value given for Bold and Regular; the other weights follow the stroke thickness."""
    if w<2: return (a,b)[w]
    if isinstance(a,(tuple,list)): return type(a)(pick(x,y,w) for x,y in zip(a,b))
    return b+(a-b)*(STEM[w]-90)/60
_REC={}
@functools.cache
def font(w):
    t=TTFont(R/'sources/arabic-candidates/noto.woff2'); t.flavor=None; b=io.BytesIO(); t.save(b); f=hb.Font(hb.Face(hb.Blob(b.getvalue()))); f.set_variations({'wght':WG[w]}); return f,t.getGlyphOrder()
def shape(txt,w):
    """[(glyph name, contours, character, origin x)], advance. A contour is [start, segment...]; a segment is a point or a (c1,c2,end) cubic."""
    f,o=font(w); k=K*1000/f.face.upem; b=hb.Buffer(); b.add_str(txt); b.guess_segment_properties(); hb.shape(f,b); out=[]; x=0
    for i,p in zip(b.glyph_infos,b.glyph_positions):
        key=(w,i.codepoint)
        if key not in _REC: _REC[key]=RecordingPen(); f.draw_glyph_with_pen(i.codepoint,_REC[key])
        r=_REC[key]; C=[]; X,Y=x+p.x_offset,p.y_offset; q=lambda a:((a[0]+X)*k,(a[1]+Y)*k)
        for op,a in r.value:
            if op=='moveTo': C.append([q(a[0])]); c=a[0]
            elif op=='lineTo':
                if a[0]!=c: C[-1].append(q(a[0])); c=a[0]
            elif op=='curveTo': C[-1].append(tuple(map(q,a))); c=a[2]
            elif op=='qCurveTo':
                for n in range(len(a)-1):
                    m=a[n]; e=a[-1] if n==len(a)-2 else ((a[n][0]+a[n+1][0])/2,(a[n][1]+a[n+1][1])/2); C[-1].append((q((c[0]+2/3*(m[0]-c[0]),c[1]+2/3*(m[1]-c[1]))),q((e[0]+2/3*(m[0]-e[0]),e[1]+2/3*(m[1]-e[1]))),q(e))); c=e
        if C: out.append((o[i.codepoint],C,txt[i.cluster],x*k))
        x+=p.x_advance
    return out,x*k
FORMS=lambda ch:dict(alone=ch,start=ch+Z,middle=Z+ch+Z,end=Z+ch)
@functools.cache
def xmin(g,w):
    """Left edge of a glyph as drawn, before any sideways shift inside a word."""
    f,o=font(w); r=RecordingPen(); f.draw_glyph_with_pen(o.index(g),r); X=[]
    for op,a in r.value:   # on-curve points only, the same points the contours use
        if op in('moveTo','lineTo','curveTo'): X.append(a[-1][0])
        elif op=='qCurveTo': X+=[(p[0]+q[0])/2 for p,q in zip(a[:-1],a[1:-1])]+[a[-1][0]]
    return min(X)*K*1000/f.face.upem
def outline(g,w):
    """One glyph on its own, in Crown units: same contour format as shape()."""
    f,o=font(w); k=K*1000/f.face.upem; r=RecordingPen(); f.draw_glyph_with_pen(o.index(g),r); C=[]; q=lambda a:(a[0]*k,a[1]*k)
    for op,a in r.value:
        if op=='moveTo': C.append([q(a[0])]); c=a[0]
        elif op=='lineTo':
            if a[0]!=c: C[-1].append(q(a[0])); c=a[0]
        elif op=='qCurveTo':
            for n in range(len(a)-1):
                m=a[n]; e=a[-1] if n==len(a)-2 else ((a[n][0]+a[n+1][0])/2,(a[n][1]+a[n+1][1])/2); C[-1].append((q((c[0]+2/3*(m[0]-c[0]),c[1]+2/3*(m[1]-c[1]))),q((e[0]+2/3*(m[0]-e[0]),e[1]+2/3*(m[1]-e[1]))),q(e))); c=e
    return C
