"""Modern Crown: three studies of 'n'. 1000 units/em, x-height 500. One closed contour each.
P(...) returns [(point),(c1,c2,point)|(point)...]; every coordinate is written by hand as (Bold, Regular)."""
def flare(x,y0,y1,dx):
    """Trace flare: vertical at (x,y1), leaning out by dx at (x+dx,y0). Returns the two handles going y1->y0."""
    d=y0-y1; return (x,round(y1+d*.58)),(x+round(dx*.4),round(y1+d*.86))
def build(k,w):
    v=lambda a,b:(a,b)[w]
    s,c=v(150,90),v(200,240); W=2*s+c
    if k=='A':   # Circle: arch cut from two true circles
        f=dict(tl=v(8,6),bl=v(8,6),br=v(8,6),ll=v(8,6),lr=v(8,6)); d=v(120,110); top=(500,500)
        h=v(128,78); ro=W//2; ri=c//2; m=W//2; T=510; ti=T-h; K=.5523
        ir=[(s,ti-ri),((s,round(ti-ri+K*ri)),(round(m-K*ri),ti),(m,ti)),((round(m+K*ri),ti),(W-s,round(ti-ri+K*ri)),(W-s,ti-ri))]
        yo=T-ro; out=[(W,yo),((W,round(yo+K*ro)),(round(m+K*ro),T),(m,T)),v(((204,510),(172,474),(150,436)),((158,510),(118,478),(90,430)))]
    if k=='B':   # Open: humanist branch, pen-cut head
        f=dict(tl=v(6,5),bl=v(8,6),br=v(8,6),ll=v(8,6),lr=v(8,6)); d=v(120,110); top=(v(474,480),500)
        ir=v([(150,246),((150,330),(196,384),(264,384)),((322,384),(350,346),(350,280))],[(90,262),((90,360),(148,432),(224,432)),((294,432),(330,388),(330,308))])
        out=v([(500,276),((500,424),(420,512),(292,512)),((230,512),(180,470),(150,406))],[(420,300),((420,438),(346,510),(240,510)),((172,510),(118,462),(90,396))])
    if k=='C':   # Signature: sharp logo crotch, flare only where the stroke enters and leaves
        f=dict(tl=v(16,12),bl=0,br=0,ll=0,lr=v(20,14)); d=v(150,130); top=(500,500)
        ir=v([(150,222),((150,318),(188,386),(256,386)),((320,386),(350,350),(350,286))],[(90,236),((90,350),(142,434),(218,434)),((292,434),(330,392),(330,314))])
        out=v([(500,290),((500,434),(420,510),(300,510)),((238,510),(186,466),(150,392))],[(420,306),((420,442),(348,510),(246,510)),((178,510),(122,458),(90,378))])
    def foot(x,dx,down):
        if not dx: return [(x,0)]
        a,b=flare(x,0,d,dx); return [(x,d),(a,b,(x+dx,0))] if down else [(x+dx,0),(b,a,(x,d))]
    P=foot(s,f['br'],0)+ir+foot(W-s,-f['ll'],1)+foot(W,f['lr'],0)+out+[(s,top[1])]
    a,b=flare(0,top[0],top[0]-d,-f['tl']); P+=[(-f['tl'],top[0]),(b,a,(0,top[0]-d))]
    P+=foot(0,-f['bl'],1); return P,dict(stem=s,counter=c,width=W,f=f)
def svg(P):
    t=lambda p:f'{p[0]} {-p[1]}'
    return 'M'+t(P[0])+''.join('L'+t(p) if not isinstance(p[0],tuple) else 'C'+' '.join(map(t,p)) for p in P[1:])+'Z'
