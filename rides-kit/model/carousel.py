"""The carousel after ref/carousel.png, large enough to walk about on: a still plinth with steps, a turning floor with column and canopy,
sixteen carved horses that go up and down in four groups.  Axis x = y = 0, front along -y."""
import math,numpy as np
from sculpt import Clay,smooth
from clay import unit
from ship import Mesh,sweep,ring,bar,pipe,turned,bolt,rivet,slab
from drop import signed,band,bulb
DECK=46.;RIM=432.;FLOOR=404.;N=12;EAVE=296.;COL=104.;PEAK=486.
OUTER,INNER=338.,212.;BACK=91.          # radii of the two rows; height of a horse's back above the floor
def poly(r,k=N,off=.5):q=(np.arange(k)+off)*math.tau/k-math.pi/2;return np.c_[r*np.cos(q),r*np.sin(q)]
def base(M,hi):
    """plinth of upright boards between two hoops, with steps"""
    n=72;w=math.tau/n;rng=np.random.default_rng(3)
    for i in range(n):
        q=(i+.5)*w;c=np.array([math.cos(q),math.sin(q),0]);t=np.array([-c[1],c[0],0]);
        r=RIM-7+rng.uniform(-1.2,.8);h=RIM*w/2-.5;a=rng.uniform(-.012,.012);b=r*c;T=t*math.cos(a)+c*math.sin(a)
        if hi or i%2==0:
            m=1. if hi else 2.;o=t*(0 if hi else h+.5);M.add(*sweep([b+o+np.array([0,0,-14]),b+o+np.array([0,0,DECK-6])],bar(h*2*m,4,.9),up=T),'woodred')
    M.add(*band(RIM-14,RIM+1,DECK-8,DECK,n if hi else 48,1.6),'woodcream');M.add(*band(RIM-13,RIM,-22,6,n if hi else 48,1.6),'woodcream');M.add(*band(FLOOR+1.5,RIM-13,DECK-7,DECK-1,n if hi else 48,1),'woody')
    for i,(h,d) in enumerate(((DECK*.75,0),(DECK*.5,26),(DECK*.25,52))):          # three steps
        y=-RIM-26-d;M.add(*slab(-92,92,y,y+34,h-4.5,h,1.3),'woody');M.add(*slab(-90,90,y+2,y+7,-24,h-4,1),'woodred')
    for i,h in enumerate((DECK*.75,DECK*.5,DECK*.25)):M.add(*slab(-89,89,-RIM-22-26*i,-RIM+(20 if i==0 else 4.5-26*i),-24,h-4,1),'woodred')          # solid under every step, none inside another
    for i in range(24):
        q=(i+.5)*math.tau/24
        if abs(math.remainder(q+math.pi/2,math.tau))>.28:bulb(M,(math.cos(q)*(RIM-1),math.sin(q)*(RIM-1),DECK-4),(math.cos(q),math.sin(q),0),hi,.8)
def deck(M,hi):
    """the turning floor: boards laid in twelve fans"""
    P=poly(1.,N,.5)
    for i in range(N):
        a,b=P[i],P[(i+1)%N];m=unit(a+b);t=np.array([-m[1],m[0]]);R=FLOOR*math.cos(math.pi/N)
        n=12 if hi else 1;e=np.linspace(COL-14,R,n+1)
        for u,U in zip(e,e[1:]):
            g=.5 if hi else 0.;k=math.tan(math.pi/N);v=[(*(m*r+t*s*r*k*.998),h) for h in(DECK-5,DECK) for r,s in((u+g,-1),(U-g,-1),(U-g,1),(u+g,1))];M.add(v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'woodturn',False)
    M.add(*band(FLOOR*math.cos(math.pi/N)-7,FLOOR,DECK-7,DECK+1.4,72 if hi else 48,1.2),'gold')          # brass hoop: closes the straight fans to a circle
def turned8(M,prof,mat,n=8,off=.5):
    P=poly(1.,n,off);v=[(x*r,y*r,h) for r,h in prof for x,y in P];f=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(prof)-1) for j in range(n)];M.add(v,f+[tuple(range(n))[::-1],tuple((len(prof)-1)*n+j for j in range(n))],mat)
def column(M,hi):
    turned8(M,[(COL+10,DECK),(COL+10,DECK+16),(COL+5,DECK+22),(COL,DECK+24),(COL,EAVE-22),(COL+4,EAVE-20),(COL+12,EAVE-8),(COL+12,EAVE+10)],'woodcream');k=COL*math.cos(math.pi/8);w=COL*math.sin(math.pi/8)
    for i in range(8):
        q=(i+1)*math.tau/8-math.pi/2;c=np.array([math.cos(q),math.sin(q),0]);t=np.array([-c[1],c[0],0]);P=lambda s,h,o:c*(k+o)+t*s+np.array([0,0,h])
        for z,Z in((DECK+34,DECK+88),(DECK+100,EAVE-32)):          # red panels in raised frames
            M.add(*sweep([P(0,z,0),P(0,Z,0)],bar(w*2-22,3,.8),up=t),'woodred')
            for s in(-1,1):M.add(*sweep([P(s*(w-9),z-5,1),P(s*(w-9),Z+5,1)],bar(6,5,1.4),up=t),'gold')
            for h in(z-2,Z+2):M.add(*sweep([P(-w+9,h,1),P(w-9,h,1)],bar(6,5,1.4),up=(0,0,1)),'gold')
        for s in(-1,1):M.add(*turned([(3.4,0),(3.4,6),(2.6,8),(2.6,EAVE-DECK-58),(3.4,EAVE-DECK-56),(3.4,EAVE-DECK-48)],P(s*(w-1),DECK+25,1),(0,0,1),10 if hi else 5),'gold') if s>0 else None
TORN=set()          # holes in the cloth looked like slots cut with a ruler
def canopy(M,hi):
    """twelve gores of cloth that sag between the ribs; two torn places"""
    P=poly(1.,N,.5);nu,nv=(24,24) if hi else (8,6);R=RIM+2;rng=np.random.default_rng(8)
    def at(i,a,b):          # a: 0 at the eaves .. 1 at the top; b across the gore
        k=math.sin(math.pi*a)*math.sin(math.pi*b);a,b=a+k*.05*math.sin(19*b+2.3*i),b+k*.075*math.sin(23*a+3.1*i)          # holes with crooked edges
        r=R+(26-R)*a;p=P[i]*(1-b)+P[(i+1)%N]*b;z=EAVE+34+(PEAK-EAVE-34)*(a**1.12)-19*math.sin(math.pi*b)*max(0,math.sin(math.pi*min(1,a*1.05+.12)))**.7*(1-a*.45)+(1.5*math.sin(b*math.pi*7+i)*math.sin(math.pi*b)*(1-a) if hi else 0);return np.array([p[0]*r,p[1]*r,z])
    for i in range(N):
        v=[];f=[]
        for side in(0,1):
            for a in range(nu+1):
                for b in range(nv+1):v.append(at(i,a/nu,b/nv)-np.array([0,0,side*2.2]))
        k=(nu+1)*(nv+1);keep=[(a,b) for a in range(nu) for b in range(nv) if (i,a*8//nu,b*6//nv) not in TORN];S_=set(keep)
        for a,b in keep:
            q=(a*(nv+1)+b,a*(nv+1)+b+1,(a+1)*(nv+1)+b+1,(a+1)*(nv+1)+b);f+=[q,tuple(k+j for j in q[::-1])]
            for (da,db),(m,n) in(((-1,0),(0,1)),((0,1),(1,2)),((1,0),(2,3)),((0,-1),(3,0))):
                if (a+da,b+db) not in S_:f.append((q[n],q[m],k+q[m],k+q[n]))
        M.v+=[tuple(p) for p in v];o=len(M.v)-len(v);M.f+=[tuple(o+j for j in q) for q in f];M.m+=['cloth']*len(f);M.s+=[True]*len(f);M.side+=[M.now]*len(f)          # wound outward already
        q=[at(i,a,0)+np.array([0,0,-5.5]) for a in np.linspace(0,1,7)];M.add(*sweep(q,bar(9,5,1),up=(0,0,1)),'wood');M.add(*pipe([at(i,a,0)+np.array([0,0,1.2]) for a in np.linspace(0,.985,7)],2.6,10 if hi else 5,2),'cloth')          # rib and the seam over it
        r=P[i];M.add(*sweep([(*(r*(COL+6)),EAVE+2),(*(r*(RIM-6)),EAVE+14)],bar(12,6,1.2),up=(0,0,1)),'wood');M.add(*sweep([(*(r*250),EAVE+7),(*(r*250),at(i,(R-250)/(R-26),0)[2]-8)],bar(5,5,.8),up=(1,0,0)),'wood')
    M.add(*turned([(30,PEAK-10),(32,PEAK-4),(26,PEAK+2),(13,PEAK+5),(11,PEAK+10),(22,PEAK+19),(24,PEAK+26),(19,PEAK+36),(8,PEAK+42),(6,PEAK+46),(9,PEAK+51),(6,PEAK+58),(1.5,PEAK+68)],(0,0,0),(0,0,1),28 if hi else 14),'gold')
    for i in range(N):          # bulbs that hang below the boards
        a,b=P[i]*(RIM+4),P[(i+1)%N]*(RIM+4)
        for e in(1/6,.5,5/6):p=a+(b-a)*e;M.add(*turned([(1.2,0),(1.2,9)],(*p,EAVE-15),(0,0,1),5),'rust');hang(M,(*p,EAVE-14),hi)
def hang(M,p,hi):M.add(*turned([(4.2,1),(4.2,-5),(3.4,-6)],p,(0,0,1),12 if hi else 6),'gold');M.add(*turned([(2.8,-5),(4.4,-8),(5.4,-12),(4.6,-16),(1.8,-18.4)],p,(0,0,1),14 if hi else 7),'bulb')
WIDE=2*(RIM+4)*math.sin(math.pi/N)
def board(step):
    """one carved board of the eaves: x along it, y outward, z up from the eaves"""
    w=WIDE/2;c=signed((-w-8,-12,-26),(w+8,20,66),step);top=lambda x:24+20*np.cos(np.clip(np.abs(x)/w,0,1)*math.pi/2)**1.4+7*np.exp(-((np.abs(x)-w)/17)**2);low=lambda x:-9-4*np.cos(np.clip(np.abs(x)/w,0,1)*math.pi)
    c.f=np.maximum(np.maximum(np.abs(c.Y)-4,np.abs(c.X)-w+.6),np.maximum((c.Z-top(c.X))*.8,(low(c.X)-c.Z)*.8))
    line=lambda fn,x0,x1,y,r,n=15:[(x,y,float(fn(np.array(x))),r) for x in np.linspace(x0,x1,n)]
    c.add(c.chain(line(top,-w+3,w-3,4,4.4)),3);c.add(c.chain(line(low,-w+3,w-3,4,3.4)),3)
    def curl(x,z,r,turns,s,start,t0,t1):
        q=np.linspace(0,1,14);a=start+s*turns*math.tau*q;R=r*(1-.86*q);return [(x+math.cos(k)*m,5.4,z+math.sin(k)*m,t0+(t1-t0)*u) for k,m,u in zip(a,R,q)]
    for s in(-1,1):
        c.add(c.chain(curl(s*(w-19),17,14,1.35,-s,math.pi/2,4.2,2.2)),2.5);c.add(c.chain(curl(s*52,14,13,1.25,s,math.pi/2,4.,2.)),2.5)          # volutes at the ends and beside the middle
        c.add(c.chain([(s*(w-20),5,31,3.6),(s*(w-40),6,25,4.6),(s*66,6,20,4.2),(s*52,5.4,27,3.4)]),3);c.add(c.chain([(s*(w-32),5,8,2.6),(s*(w-48),6,3,4.),(s*66,5,4,2.6)]),3)
        for k in range(4):x=s*(w-46+(-1)*k*1.0-k*3);c.add(c.chain([(x,5,22,2.4),(x-s*5,6,12-k,2.8),(x-s*13,5,6,1.2)]),2)
        c.add(c.chain([(s*30,5,-4,3),(s*36,6.4,14,4.6),(s*26,6,34,4.4),(s*10,6,43,3.6)]),3)          # frame of the shield
    for k in range(-4,5):          # shell in the middle
        a=k*.29;c.add(c.chain([(0,5,-2,2.2),(math.sin(a)*14,7.2,-2+math.cos(a)*15,3.1),(math.sin(a)*23,6,-2+math.cos(a)*26,3.6)]),1.6)
    c.add(c.ball((0,8,-3),(6,5,5)),2);c.add(c.ball((0,8,47),(7,6,6)),3)
    for s in(-1,1):c.add(c.chain([(0,6,47,4),(s*9,7,53,4),(s*17,6,48,2.6),(s*15,5,43,1.6)]),2.5)
    return c
def flanks(c,q,k=8.):
    """a stroke and its twin on the other side"""
    c.add(c.chain(q),k)
    if any(abs(p[1])>.01 for p in q):c.add(c.chain([(x,-y,z,r) for x,y,z,r in q]),k)
def body(c):
    flanks(c,[(-32,0,0,17.5),(-14,0,-3,17.5),(8,0,-2.5,17),(27,0,2,17)],1);flanks(c,[(-34,7,1,13),(-40,7,-4,12)],8);flanks(c,[(26,6,-2,12),(33,3,4,12)],8)
    c.add(c.chain([(26,0,8,15),(38,0,23,11.5),(46,0,38,9),(50,0,49,7.6)],(1,.72,1)),9)
def horse(step):
    c=signed((-84,-26,-76),(90,26,80),step);c.f[:]=1e3;body(c)
    c.add(c.chain([(48,0,53,8.2),(58,0,48,7),(68,0,40,5.2),(76,0,34,4.7)],(1,.78,1)),5);c.add(c.chain([(51,0,45,6.8),(59,0,41,5),(70,0,33,3.4)],(1,.8,1)),4)
    flanks(c,[(46,4,59,2.6),(47,5.4,66,2.2),(48,5.6,71,.7)],2);flanks(c,[(57,5.2,51.5,2.),(60,5.4,50.5,2)],1.4)
    for s in(-1,1):c.cut(c.ball((77.5,s*3,36),1.5),1);c.cut(c.ball((58.8,s*7.4,50.8),1.3),.8)
    c.cut(c.chain([(80,-6,32.2,.8),(71,0,32,.9),(80,6,32.2,.8)]),.8)
    L=lambda q,k=5:c.add(c.chain(q),k)
    L([(27,9,-4,9.5),(44,9,-13,6.8),(57,9,-22,4.8),(53,9,-37,3.3),(50,9,-44,3.9)]);L([(27,-9,-4,9.5),(47,-9,-8,6.8),(63,-9,-12,4.8),(62,-9,-28,3.3),(60,-9,-35,3.9)])
    L([(-35,9,-4,12.5),(-37,9,-20,9),(-50,9,-32,5.6),(-47,9,-46,3.7),(-58,9,-57,3.9)]);L([(-35,-9,-4,12.5),(-31,-9,-22,9),(-43,-9,-37,5.6),(-44,-9,-52,3.7),(-55,-9,-61,3.9)])
    return c
def hooves(c):
    c.f[:]=1e3
    for a,b in(((50,9,-45),(45,9,-53)),((60,-9,-36),(55,-9,-44)),((-59,9,-58),(-66,9,-65)),((-56,-9,-62),(-63,-9,-69))):c.f=np.minimum(c.f,1e3);w,g=c.chain([(*a,4.1),(*b,5.2)]);c.f[w]=np.minimum(c.f[w],g)
    return c
def hair(c):
    c.f[:]=1e3;rng=np.random.default_rng(5);L=lambda q,k=1.6:c.add(c.chain(q),k)
    for i in range(9):          # mane
        u=i/8;x=22+27*u;z=25+35*u-3*math.sin(math.pi*u);x-=9*(1-u)*.2
        for s in(-1,1):
            d=rng.uniform(-2,2);y=(9.5-3.5*u);L([(x,0,z,3.4),(x-6+d,s*y*.72,z-1,3.6),(x-12+d,s*(y+2.4),z-9,3.1),(x-13+d*2,s*(y+3.4),z-17,2.2),(x-18+d*2,s*(y+3.),z-22,.9)])
    for y in(-2,0,2):L([(47,y,62,3),(55,y*1.6,60,2.8),(61,y*1.8,54,2),(63,y*2,48,.9)])
    for i,(y,d) in enumerate(((0,0),(-3.5,3),(3.5,2),(-2,-3),(2,-4),(0,5))):          # tail
        L([(-49,y*.3,8,4),(-60,y*.8,9+d*.3,5),(-69-d*.5,y*1.3,-3,5.),(-71-d,y*1.6,-20,4.6),(-65-d*1.4,y*1.5,-36-d,3.4),(-70-d,y,-47-d,1.)])
    return c
def tack(c,what):
    """saddle cloth, saddle and straps lie on the body: its own shape a little larger, cut to their outline"""
    c.f[:]=1e3;body(c);b=c.f.copy();X,Y,Z=c.X,c.Y,c.Z;A=np.abs(Y)
    if what=='cloth':e=-13+3*np.cos(X*.42);return cutout(c,b-2.,np.maximum(np.abs(X+1)-25,np.maximum(e-Z,-9-Z)*.9),b-.2)
    if what=='trim':
        e=-13+3*np.cos(X*.42);o=np.maximum(np.abs(X+1)-26.2,(e-1.4-Z)*.9);i=np.maximum(np.abs(X+1)-22.6,(e+2.6-Z)*.9);g=cutout(c,b-3.1,np.maximum(o,-i),b-.2);f=g.f.copy()
        for lo,hi,ax in((-2,2.6,'g'),):f=np.minimum(f,np.maximum(np.maximum(b-2.2,-(b-.2)),np.maximum(np.abs(X-.5)-3.4,Z+8)))
        s=X*.55+Z;f=np.minimum(f,np.maximum(np.maximum(b-2.2,-(b-.2)),np.maximum(np.abs(s-13)-3.,14-X)));c.f=f;return c          # breast strap
    f=np.maximum(np.maximum(b-4.6,-(b-1.)),np.maximum(np.abs(X)-17,8-Z-.02*X*X));c.f=f
    c.add(c.chain([(-17,-10,17,2.6),(-19,0,24,3.8),(-17,10,17,2.6)]),4);c.add(c.chain([(14,-6,17,2.4),(17,0,23,3.),(14,6,17,2.4)]),3.5);return c
def cutout(c,outer,region,inner):c.f=np.maximum(np.maximum(outer,-inner),region);return c
def bridle(c):
    c.f[:]=1e3;w=(slice(None),)*3;P=[(48,0,53,8.2),(58,0,48,7),(68,0,40,5.2),(76,0,34,4.7)];Pj=[(51,0,45,6.8),(59,0,41,5),(70,0,33,3.4)];c.add(c.chain(P,(1,.78,1)),5);c.add(c.chain(Pj,(1,.8,1)),4);b=c.f.copy();s=c.X*.82-c.Z*.57
    f=np.minimum(np.abs(s-34)-1.7,np.abs(s-14.5)-1.7);c.f=np.maximum(np.maximum(b-1.2,-(b-.0)),f)
    return c
def pole(M,hi):
    z,Z=-BACK-0.,EAVE-DECK-BACK+4          # from the floor to the beams, about the horse's back
    if hi:
        n=130;m=10;v=[(math.cos(q+h*.16)*(2.7+.55*math.cos(2*(q))),math.sin(q+h*.16)*(2.7+.55*math.cos(2*q)),h) for h in np.linspace(z,Z,n) for q in np.arange(m)*math.tau/m];M.add(v,[(i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j) for i in range(n-1) for j in range(m)],'gold')
    else:M.add(*turned([(3.1,z),(3.1,Z)],(0,0,0),(0,0,1),6),'gold')
    M.add(*turned([(9,z),(9,z+3),(6.4,z+5),(5.2,z+9),(6,z+12),(4,z+14)],(0,0,0),(0,0,1),18 if hi else 8),'gold')
def stirrups(M,hi):
    for s in(-1,1):M.add(*pipe([(69,s*4.6,36),(60,s*7.6,34),(50,s*10.4,29),(40,s*12.4,25),(30,s*11.6,25),(20,s*3,27)],.9,8 if hi else 5,4 if hi else 2),'leather')          # reins
    for s in(-1,1):M.add(*sweep([(2,s*17.6,-4),(2,s*20,-24)],bar(3.4,1.2,.3),up=(1,0,0)),'leather');M.add(*pipe([(2,s*20,-23),(7,s*20,-30),(6,s*20,-36),(-2,s*20,-36),(-3,s*20,-30),(2,s*20,-23)],1.1,8 if hi else 4,4 if hi else 1),'gold')
def objects(sheet,hi):
    import bpy,clay as Q,bake as B
    M=Mesh();L=[]
    def sculpted(name,c,tris,surf,side=0,move=(0,0,0)):
        v,f=c.skin();q=v-v.mean(0);vol=sum(float(np.dot(q[g[0]],np.cross(q[g[i]],q[g[i+1]]))) for g in f for i in range(1,len(g)-1));o=Q.obj(name,v+np.array(move),f if vol>0 else [g[::-1] for g in f],True)
        if not hi:
            bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;m=o.modifiers.new('d','DECIMATE');m.ratio=min(1,tris/max(1,sum(len(p.vertices)-2 for p in o.data.polygons)));bpy.ops.object.modifier_apply(modifier='d');o.data.shade_smooth();o.data.set_sharp_from_angle(angle=math.radians(60))
        o.data.materials.clear();o.data.materials.append(B.surface(surf));L.append(B.tag(o,side));return o
    if sheet=='caro_base':M.now=0;base(M,hi)
    if sheet=='caro_top':M.now=0;deck(M,hi);column(M,hi);canopy(M,hi)
    if sheet=='caro_horse':
        s=1. if hi else 1.7;box=lambda k=1.:signed((-84,-26,-76),(90,26,80),s*k)
        sculpted('horse',horse(s),1250,'horse');sculpted('hooves',hooves(box()),110,'rust');sculpted('hair',hair(box(.8 if hi else 1.)),620,'mane');sculpted('cloth',tack(box(.7 if hi else .8),'cloth'),190,'woodred')
        sculpted('trim',tack(box(.7 if hi else .75),'trim'),300,'gold');sculpted('saddle',tack(box(.8 if hi else 1.),'saddle'),220,'leather')
        if hi:sculpted('bridle',bridle(box(.7)),0,'gold')
        M.now=0;stirrups(M,hi);M.now=6;k=len(M.v);pole(M,hi);M.v[k:]=[(x+150,y,z) for x,y,z in M.v[k:]];sculpted('board',board(1. if hi else 2.2),900,'gilded',5,(0,120,0))          # apart, so that nothing shades its neighbour
    if M.f:L.insert(0,B.objects(sheet+'m',M,(0,5,6)))
    return L
SHEETS=['caro_base','caro_top','caro_horse']
TOY,LIFT,PIERCE=1.9,20.,3.          # Buttercup: how much larger than the toy, how high her hooves hang, where the pole goes through her
PLACES=[(OUTER,i*45.+22.5,(i%2)*2) for i in range(8)]+[(INNER,i*45.,1+(i%2)*2) for i in range(8)]          # radius, angle, group
