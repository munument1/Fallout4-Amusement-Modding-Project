"""The swinging ship.  GU, x along the ship (head at -x), y across, z up from the ground.  The ship turns about the y axis at z = AXLE."""
import math,numpy as np
from sculpt import Clay,smooth
from clay import unit
import head as H
AXLE=670.;R=604.;HL=332.        # axle height, keel radius about the axle, half length of the hull
K=1.5                             # the hull, head and frame are drawn small and built this much larger; seats, steps and rails keep the size of a person
HS=.61*K;HX,HZ=-287.*K,205.*K          # head: size of one drawing pixel, where its neck stands
def outward(v,f):
    """a closed piece whose faces look inwards is turned inside out"""
    e={}
    for q in f:
        for a,b in zip(q,q[1:]+q[:1]):e[(a,b)]=e.get((a,b),0)+1
    if any((b,a) not in e for a,b in e):return f
    P=np.array(v,float);P=P-P.mean(0);vol=sum(float(np.dot(P[q[0]],np.cross(P[q[i]],P[q[i+1]]))) for q in f for i in range(1,len(q)-1));return f if vol>=0 else [q[::-1] for q in f]
class Mesh:
    def __init__(s):s.v=[];s.f=[];s.m=[];s.s=[];s.side=[];s.now=0;s.k=1.      # side: 0 in the middle, 1 the +y half, -1 its mirror
    def add(s,v,f,mat,smooth=True):
        f=outward(v,[tuple(q) for q in f]);k=len(s.v);s.v+=[tuple(float(c)*s.k for c in p) for p in v];s.f+=[tuple(k+i for i in q) for q in f];s.m+=[mat]*len(f);s.s+=[smooth]*len(f);s.side+=[s.now]*len(f);return s
    def both(s,v,f,mat,smooth=True):
        """the piece and its mirror across the ship"""
        s.now=1;s.add(v,f,mat,smooth);s.now=-1;s.add([(x,-y,z) for x,y,z in v],[q[::-1] for q in f],mat,smooth);s.now=0;return s
# ---- basic shapes: all return (points, faces)
def sweep(path,prof,up=(0,1,0),scale=None,caps=True,closed=False):
    """prof: closed outline (a, b); a along `up`, b along the other side.  scale: one number per path point"""
    P=np.array(path,float);n,m=len(P),len(prof);v=[];f=[];T=np.gradient(P,axis=0) if not closed else np.roll(P,-1,0)-np.roll(P,1,0)
    for i in range(n):
        t=unit(T[i]);a=np.array(up,float);a=unit(a-t*np.dot(a,t));b=np.cross(t,a);k=1 if scale is None else scale[i]
        for x,y in prof:v.append(P[i]+(a*x+b*y)*k)
    for i in range(n if closed else n-1):
        j=(i+1)%n
        for q in range(m):f.append((i*m+q,i*m+(q+1)%m,j*m+(q+1)%m,j*m+q))
    if caps and not closed:f+=[tuple(range(m))[::-1],tuple((n-1)*m+q for q in range(m))]
    return v,f
def ring(r,n,sq=1.):return [(r*math.cos(q),r*sq*math.sin(q)) for q in np.arange(n)*math.tau/n]
def bar(w,h,c=1.5):x,y=w/2,h/2;return [(-x+c,-y),(x-c,-y),(x,-y+c),(x,y-c),(x-c,y),(-x+c,y),(-x,y-c),(-x,-y+c)]
def square(w,h,hi):return bar(w,h,.8) if hi else [(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]
def pipe(path,r,n=10,bend=5):return sweep(smooth(path,bend) if len(path)>2 else path,ring(r,n),up=(.13,.21,.97))
def turned(prof,o,ax,n=20):
    """prof: (radius, height) from bottom to top, spun about ax at o"""
    ax=unit(ax);u=unit(np.cross(ax,[.3,.9,.2]));w=np.cross(ax,u);o=np.array(o,float);v=[];f=[]
    for r,h in prof:v+=[o+ax*h+(u*math.cos(q)+w*math.sin(q))*r for q in np.arange(n)*math.tau/n]
    for i in range(len(prof)-1):f+=[(i*n+q,i*n+(q+1)%n,(i+1)*n+(q+1)%n,(i+1)*n+q) for q in range(n)]
    k=(len(prof)-1)*n;return v,f+[tuple(range(n))[::-1],tuple(k+q for q in range(n))]
def bolt(o,ax,r=3.4,h=3.,n=6):return turned([(r*1.5,0),(r*1.5,.7),(r,.7),(r,h*.8),(r*.75,h)],o,ax,n)
def rivet(o,ax,r=1.9,n=8):return turned([(r,0),(r*.86,r*.45),(r*.45,r*.8)],o,ax,n)
def slab(x,X,y,Y,z,Z,c=1.2):
    v=[];f=[];p=[(x+c,y),(X-c,y),(X,y+c),(X,Y-c),(X-c,Y),(x+c,Y),(x,Y-c),(x,y+c)];q=[(a+(c if a==x else -c if a==X else 0),b+(c if b==y else -c if b==Y else 0)) for a,b in p]
    for h,o in((z,q),(z+c,p),(Z-c,p),(Z,q)):v+=[(a,b,h) for a,b in o]
    for i in range(3):f+=[(i*8+j,i*8+(j+1)%8,i*8+8+(j+1)%8,i*8+8+j) for j in range(8)]
    return v,f+[tuple(range(8))[::-1],tuple(range(24,32))]
# ---- the hull
def keel(x):return AXLE-math.sqrt(R*R-x*x)+34*max(0,abs(x)/HL-.72)**1.5/.15
def sheer(x):u=abs(x)/HL;return 190+56*u**2.1+(96*u**6 if x>0 else 40*u**6)
def half(x):u=min(1,abs(x)/HL);return 94*(1-u**3.0)**.72+4.5
def skinpoint(x,t,off=0.):
    a=t*math.pi/2;w=half(x);z0,z1=keel(x),sheer(x);y=w*math.sin(a)**.80;z=z0+(z1-z0)*(1-math.cos(a))**.92;return np.array([x,y,z])
def normal(x,t):
    e=.004;a=skinpoint(x,max(t-e,.002))-skinpoint(x,min(t+e,1));b=skinpoint(x-1,t)-skinpoint(x+1,t);n=unit(np.cross(a,b));return n if n[1]>0 or t<.05 else -n
def stations(n):q=np.linspace(-1,1,n);return HL*np.sign(q)*(1-(1-np.abs(q))**1.35)*.999
def on_hull(x,z):
    lo,hi=0.,1.
    for _ in range(30):
        m=(lo+hi)/2
        if skinpoint(x,m)[2]<z:lo=m
        else:hi=m
    return skinpoint(x,lo),normal(x,lo)
def hull(M,hi):
    N=12;xs=stations(61 if hi else 27);T=np.linspace(.03,1,N+1);sub=3 if hi else 1;rng=np.random.default_rng(4)
    for j in range(N):           # overlapping planks: the lower edge of each stands out over the one below
        v=[];f=[];rows=sub+1;drop=.018 if j else 0;wob=rng.uniform(-.5,.5,len(xs)) if hi else np.zeros(len(xs))
        for i,x in enumerate(xs):
            for k in range(rows):t=T[j]-drop+(T[j+1]-T[j]+drop)*k/sub;v.append(skinpoint(x,t)+normal(x,t)*(5.4-4.6*k/sub+wob[i]*(1-k/sub)))
            v.append(skinpoint(x,max(.004,T[j]-drop))-normal(x,T[j])*.6)
        m=rows+1
        for i in range(len(xs)-1):
            a,b=i*m,(i+1)*m;f+=[(a+k,b+k,b+k+1,a+k+1) for k in range(sub)]+[(a+m-1,b+m-1,b,a)]
        M.both(v,f,'wood')
    v=[];f=[];ts=np.linspace(1,.32,7 if hi else 4);m=len(ts)            # inside
    for x in xs:v+=[skinpoint(x,t)-normal(x,t)*5 for t in ts]
    for i in range(len(xs)-1):f+=[(i*m+k,(i+1)*m+k,(i+1)*m+k+1,i*m+k+1) for k in range(m-1)]
    M.both(v,f,'wood')
    S=[skinpoint(x,1.) for x in xs]                                      # cap rail and the band under it
    M.both(*sweep([p+np.array([0,-1.5,2]) for p in S],bar(15,7,1.6),up=(0,1,0)),'red')
    v=[];f=[];Q=(.985,.80);dz=[(0,2.),(0,6.2),(1,6.2),(1,3.2)]
    for x in xs:v+=[skinpoint(x,Q[a])+normal(x,Q[a])*h for a,h in dz]
    for i in range(len(xs)-1):f+=[(i*4+k,(i+1)*4+k,(i+1)*4+k+1,i*4+k+1) for k in range(3)]
    M.both(v,f,'cream')
    for x in np.arange(-280,281,28):
        if not hi:break
        p,n=skinpoint(x,.89),normal(x,.89);M.both(*turned([(5.6,5.6),(5.6,7.6),(3.4,7.6),(2.9,6.4)],p,n,16 if hi else 8),'rust')
        if hi:M.both(*rivet(skinpoint(x+14,.89)+normal(x+14,.89)*6,normal(x+14,.89)),'rust')
    for x in np.linspace(-255,255,11):p=skinpoint(x,1);M.both(*turned([(4.6,5),(4.6,8),(3.2,9)] if hi else [(4.6,5),(3.8,8.6)],p,(0,0,1),12 if hi else 5),'rust');M.both(*turned([(2.6,8.6),(4.,10.2),(4.5,12.8),(3.6,15.4),(1.4,16.8)] if hi else [(2.8,8.6),(4.6,12.4),(2.2,16.6)],p,(0,0,1),14 if hi else 6),'bulb')
def post(M,hi):
    """keel, stem and the scroll at the stern: one long timber"""
    xs=stations(41 if hi else 23);P=[(x,0,keel(x)-3) for x in xs];q=np.array(P[-1]);c=np.array([HL-7,0,sheer(HL)+74.]);tail=[(HL+4,0,sheer(HL)-30),(HL+15,0,sheer(HL)+6),(HL+22,0,sheer(HL)+40)];a0=math.atan2(tail[-1][2]-c[2],tail[-1][0]-c[0]);r0=math.hypot(tail[-1][0]-c[0],tail[-1][2]-c[2])
    n=52 if hi else 22
    for i in range(1,n+1):
        u=i/n;a=a0+u*math.tau*1.55;r=r0*(1-u)**1.15+5.5*u;tail.append((c[0]+r*math.cos(a),0,c[2]+r*math.sin(a)))
    k=len(P);P=P+[tuple(p) for p in smooth([P[-1],*tail[:4]],4)[1:-4]]+tail[3:];n=len(P);z=np.array([1.]*n);j=np.arange(n);z[k:]=1.12-.55*((j[k:]-k)/(n-1-k))**1.1
    prof=[(-8,-7),(8,-7),(9.5,-3),(7,-1),(7,8),(9.5,10),(8,13),(-8,13),(-9.5,10),(-7,8),(-7,-1),(-9.5,-3)] if hi else [(-8.5,-7),(8.5,-7),(8.5,13),(-8.5,13)]
    M.add(*sweep(P,prof,up=(0,1,0),scale=z),'red');M.add(*turned([(7,-10),(9,-8.6),(9,8.6),(7,10)],c,(0,1,0),20 if hi else 10),'red')
    for i in range(0,k,2 if hi else 99):
        for s in(1,-1):M.add(*rivet((P[i][0],s*8.3,P[i][2]-3),(0,s,0)),'rust')
def shields(M,hi):
    n=28 if hi else 14
    for x in(-212,-128,-43,43,128,212):
        p,a=on_hull(x,keel(x)*.36+sheer(x)*.64);a=unit(a*(1,1,.45));o=p+a*6.5;R0=30.
        v,g=turned([(R0,0),(R0,2.),(R0*.8,4.2),(R0*.5,6.),(R0*.2,6.8)] if hi else [(R0,1.8),(R0*.5,6.),(R0*.2,6.8)],o,a,n);[M.both(v,[q for i,q in enumerate(g[:-2]) if (((i%n)//(n//4))%2==(h=='red'))],h) for h in('red','cream')];M.both(*turned([(R0-2.4,1.2),(R0-1.8,4.4),(R0+.6,5.2),(R0+2.2,3.4),(R0+2.2,.2)] if hi else [(R0-2.2,3.),(R0,5.2),(R0+2.2,3.),(R0+2.2,0)],o,a,n),'rust');M.both(*turned([(9.6,6),(9.6,7.6),(7.6,8.4),(6.6,11.4),(3.4,13.6)],o,a,16 if hi else 8),'rust')
        if hi:
            u=unit(np.cross(a,[0,0,1]));w=np.cross(a,u)
            for q in np.arange(16)*math.tau/16:M.both(*rivet(o+a*4.8+(u*math.cos(q)+w*math.sin(q))*R0,a,1.5),'rust')
            for q in(0,1):      # the quartered boards
                d=u if q else w;M.both(*sweep([o+d*(-R0+3)+a*4,o+d*(-R0*.5)+a*6.6,o+a*7.4,o+d*(R0*.5)+a*6.6,o+d*(R0-3)+a*4],bar(2.2,1.2,.3),up=u+w+.01*a),'rust')
FLOOR=212.
def wide(x,z):return on_hull(x/K,z/K)[0][1]*K
def benches(M,hi,rows=(-392,-314,-236,-158,-80,80,158,236,314,392)):
    """floor boards and ten rows, five each way, in full-size units"""
    fz=FLOOR;top=lambda x:sheer(x/K)*K
    for k in range(-17,17):
        x,X=k*26+.4,k*26+25.6;w=min(wide(x,fz),wide(X,fz))-9
        if w>20:M.add(*slab(x,X,-w,w,fz-5,fz,.8),'woody')
    for x0 in rows:
        s=-1 if x0<0 else 1;wall=lambda x,z:wide(x,min(z,top(x)-4))-11;S=lambda a:x0+s*a      # each half looks at the other; a grows away from the middle
        w=min(wall(S(-20),fz+38),wall(S(20),fz+38))
        for i in range(4):M.add(*slab(*sorted((S(-22+i*10.4),S(-12.4+i*10.4))),-w,w,fz+34,fz+39,1.),'woody')
        for i in range(6):       # slatted back, leaning away
            a=22+i*3.1;z=fz+42+i*10.;b=min(w+3,wall(S(a+2),z+9));M.add(*sweep([(S(a),-b,z+4.6),(S(a),b,z+4.6)],square(9.4,3.6,hi),up=(s*.30,0,.954)),'woody')
        for y in(-w+3,-w*.5,0,w*.5,w-3):
            M.add(*sweep([(S(-18),y,fz),(S(-18),y,fz+34)],square(5,5,hi),up=(1,0,0)),'rust');M.add(*sweep(smooth([(S(24),y,fz),(S(23),y,fz+30),(S(28),y,fz+60),(S(41),y,fz+103)],4 if hi else 1),square(5,5,hi),up=(0,1,0)),'rust')
        b=min(w+2,wall(S(42),fz+101));M.add(*pipe([(S(41),-b,fz+104),(S(41),b,fz+104)],4.2,12 if hi else 6),'red')
        for q in(1,-1):       # curved end boards
            y=q*(w-1);out=[(-26,34),(-27,52),(-20,60),(-4,60),(8,66),(17,82),(27,104),(36,110),(44,106),(42,92),(35,66),(27,34)];pts=smooth(out+out[:1],4 if hi else 1)[:-1];m=len(pts);v=[(S(a),y+d,fz+z) for d in(-2.2,2.2) for a,z in pts];f=[tuple(range(m)),tuple(range(m,2*m))[::-1]]+[(i,m+i,m+(i+1)%m,(i+1)%m) for i in range(m)]
            M.add(v,f,'red')
        for y0,y1 in((-w+8,-6),(6,w-8)):        # a lap bar for each side of the aisle post
            h=fz+66;M.add(*pipe([(S(6),y0,fz+47),(S(-4),y0,h-4),(S(-12),y0+5,h),(S(-14),y0+18,h),(S(-14),y1-18,h),(S(-12),y1-5,h),(S(-4),y1,h-4),(S(6),y1,fz+47)],2.9,12 if hi else 5,5 if hi else 1),'rust')
def arms(M,hi):
    n=24 if hi else 12
    for s in(1,-1):
        y=s*112.;M.add(*turned([(24,-9),(27,-7),(27,7),(24,9)],(0,y,AXLE),(0,1,0),n),'rust');M.add(*turned([(20,-13),(20,13)],(0,y,AXLE),(0,1,0),n),'rust')
        for q in(1,-1):
            x=q*196.;p,a=skinpoint(x,.80),normal(x,.80);p[1]*=s;a[1]*=s;foot=np.array([x,s*106.,sheer(x)+4]);top=np.array([q*16.,y,AXLE-20.]);t=unit(foot-top)
            I=[(-9,-8),(9,-8),(9,-5.4),(2.2,-5.4),(2.2,5.4),(9,5.4),(9,8),(-9,8),(-9,5.4),(-2.2,5.4),(-2.2,-5.4),(-9,-5.4)] if hi else bar(17,15,1.)
            M.add(*sweep([top,foot],I,up=(0,1,0)),'cream')
            for z in(0,1):
                c=top+t*18 if z==0 else foot-t*18
                for k in(-1,1):
                    M.add(*sweep([c-t*24+np.array([0,k*9.6,0]),c+t*24+np.array([0,k*9.6,0])],bar(2.6,24,.8),up=(0,1,0)),'rust')
                    for h in(-15,0,15):M.add(*bolt(c+t*h+np.array([0,k*10.8,0]),(0,k,0)),'rust') if hi else None
            # shoe bolted to the side of the ship
            u=unit(np.array([0,0,1.])-a*a[2]);M.add(*sweep([p+a*9+u*28,p+a*9-u*40],bar(34,6,1.2),up=(1,0,0)),'rust');M.add(*sweep([p+a*12+u*24,p+a*12+u*2],bar(18,8,1.2),up=(1,0,0)),'red')
            for h in(-34,-20,-6,20):
                for k in(-11,11):M.add(*bolt(p+a*12+u*h+np.array([k,0,0]),a),'rust') if hi else None
def dragon():
    """the carved skin as (points, faces) plus teeth and leaves, moved to the bow"""
    T=lambda p:(np.asarray(p,float)-(200,0,-1070))*HS+(HX,0,HZ);return T
