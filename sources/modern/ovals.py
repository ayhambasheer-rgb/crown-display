"""Construction ovals. Any curve running from a vertical to a horizontal tangent is a quarter of one ideal oval;
its centre and radii follow from the two end points. dev = largest distance between the drawn curve and that oval."""
import math
from lower import ends
def pt(a,c1,c2,b,t): return tuple((1-t)**3*a[k]+3*(1-t)**2*t*c1[k]+3*(1-t)*t*t*c2[k]+t**3*b[k] for k in(0,1))
def dist(p,cx,cy,rx,ry):
    x,y=p[0]-cx,p[1]-cy; return min(math.hypot(x-rx*math.cos(a),y-ry*math.sin(a)) for a in [math.atan2(y/ry,x/rx)+d*.004 for d in range(-40,41)])
def quarters(P):
    out=[]
    for j,q in enumerate(P):
        if not isinstance(q[0],tuple): continue
        a,(c1,c2,b)=ends(P[j-1]),q
        va,ha,vb,hb=c1[0]==a[0],c1[1]==a[1],c2[0]==b[0],c2[1]==b[1]
        if ha and vb: cx,cy=a[0],b[1]
        elif va and hb: cx,cy=b[0],a[1]
        else: continue
        rx,ry=abs(a[0]-b[0]),abs(a[1]-b[1])
        S=[pt(a,c1,c2,b,t/40) for t in range(1,40)]; sg=[(math.hypot((p[0]-cx)/rx,(p[1]-cy)/ry)-1) for p in S]
        D=[dist(p,cx,cy,rx,ry) for p in S]; m=max(range(39),key=lambda i:D[i])
        out.append(dict(o=(cx,cy,rx,ry),dev=round(D[m],1)*(1 if sg[m]>0 else -1),seg=j))
    return out
if __name__=='__main__':
    import lower
    for ch in 'abcdefghijklmnopqrstuvwxyz':
        for w in(0,1):
            r=[(('hole ' if i else '')+f"{x['o']} {x['dev']:+}") for i,P in enumerate(lower.build(ch,w)['c']) for x in quarters(P)]
            if r: print(ch,'BR'[w],' | '.join(r))
