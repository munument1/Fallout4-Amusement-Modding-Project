"""The free fall tower, after ref/drop.png: base with one tower section, middle section (256 high, stacked), top, and the car: a collar
that climbs the tower and a ring on it that carries one seat round the tower.  Units are the game's; the tower's axis is x = y = 0."""
import math,numpy as np
from sculpt import Clay,smooth
from clay import unit
import ship as S
from ship import Mesh,sweep,ring,bar,pipe,turned,bolt,rivet,slab
def signed(lo,hi,step):
    c=Clay(lo,hi,step);c.Y=(c.lo[1]+step*np.arange(c.f.shape[1])).astype('f4')[None,:,None]*np.ones(c.f.shape,'f4');return c          # Clay itself mirrors y
POST=54.;HALF=10.;DECK=62.;SEC=256.;OUT=POST+HALF
def band(r,R,z,Z,n,c=1.5):
    """a flat hoop about the tower: inner radius, outer radius"""
    p=[(r+c,z),(R-c,z),(R,z+c),(R,Z-c),(R-c,Z),(r+c,Z),(r,Z-c),(r,z+c)];v=[(a*math.cos(q),a*math.sin(q),h) for q in np.arange(n)*math.tau/n for a,h in p];return v,[(i*8+j,i*8+(j+1)%8,((i+1)%n)*8+(j+1)%8,((i+1)%n)*8+j) for i in range(n) for j in range(8)]
def bulb(M,p,o,hi,r=1.):
    if hi:M.add(*turned([(5*r,-1),(5*r,3),(3.6*r,4)],p,o,12),'rust');M.add(*turned([(2.6*r,3.6),(4.*r,5.4),(4.5*r,8),(3.6*r,10.6),(1.4*r,12)],p,o,14),'bulb')
    else:M.add(*turned([(4.8*r,-1),(4.2*r,4)],p,o,5),'rust');M.add(*turned([(2.8*r,3.6),(4.6*r,7.4),(2.4*r,11.6)],p,o,6),'bulb')          # what the game gets
def section(M,hi,z,top=True):
    """one 256 high length of the tower"""
    Z=z+SEC;D=[(1,0),(-1,0),(0,1),(0,-1)]
    for x in(-POST,POST):
        for y in(-POST,POST):
            M.add(*sweep([(x,y,z),(x,y,Z)],bar(20,20,1.6),up=(0,1,0)),'red');a,b=np.sign(x),np.sign(y)
            for h in(z+108,z+232):          # splice plates with bolts, on both outer faces
                M.add(*slab(x-11.6,x+11.6,y+b*10-1.4,y+b*10+1.4,h-19,h+19,.8),'red');M.add(*slab(x+a*10-1.4,x+a*10+1.4,y-11.6,y+11.6,h-19,h+19,.8),'red')
                for u in(-6,6) if hi else ():
                    for w in(-12,0,12):M.add(*bolt((x+u,y+b*11.2,h+w),(0,b,0),1.9,2.2,6 if hi else 5),'rust');M.add(*bolt((x+a*11.2,y+u,h+w),(a,0,0),1.9,2.2,6 if hi else 5),'rust')
            if hi:
                for h in np.arange(z+9,Z-6,15.5):
                    for u in(-7,7):M.add(*rivet((x+u,y+b*9.9,h),(0,b,0),1.3),'red');M.add(*rivet((x+a*9.9,y+u,h),(a,0,0),1.3),'red')
    for a,b in D:
        n=np.array([a,b,0.]);t=np.array([-b,a,0.]);P=lambda u,h,o=0.:n*(POST+3.4+o)+t*u+np.array([0,0,h])
        for h in(z+124,Z-4):          # flats across
            M.add(*sweep([P(-POST,h),P(POST,h)],bar(14,3,.7),up=(0,0,1)),'cream')
            for u in(-38,38) if hi else ():M.add(*bolt(P(u,h,1.6),n,1.9,2.,6 if hi else 5),'rust')
        for q in(z+3,z+131):          # crossed diagonals, one over the other, bolted in the middle
            for s,o in((1,0.),(-1,3.2)):
                M.add(*sweep([P(-s*44,q+6,o),P(s*44,q+110,o)],bar(3,11,.7),up=n),'cream')
                if hi:
                    for e in(.06,.14,.86,.94):M.add(*rivet(P(s*(88*e-44),q+6+104*e,o+1.5),n,1.5),'rust')
            M.add(*turned([(8,4.4),(8,6.2),(5,6.6)],P(0,q+58)-np.array([0,0,0]),n,16 if hi else 8),'cream');bulb(M,P(0,q+58,6.),n,hi,.9)
    for x in(-15,15):M.add(*sweep([(x,8,z),(x,8,Z)],bar(7,7,1),up=(0,1,0)),'rust')          # ladder in the core
    for h in np.arange(z+10,Z,20 if hi else 32):M.add(*sweep([(-15,8,h),(15,8,h)],ring(1.6,8 if hi else 4),up=(0,0,1)),'rust')
    for x in(-11,11):cable(M,hi,x,-73.,z,Z)
def cable(M,hi,x,y,z,Z):
    if not hi:M.add(*sweep([(x,y,z),(x,y,Z)],ring(2.3,5),up=(0,1,0),caps=False),'rust');return
    n=int((Z-z)/5)
    for k in range(3):q=k*math.tau/3+np.linspace(0,(Z-z)/26*math.tau,n);M.add(*sweep(np.c_[x+1.15*np.cos(q),y+1.15*np.sin(q),np.linspace(z,Z,n)],ring(1.25,6),up=(0,1,0),caps=False),'rust')
CUT=74.;SIDE=232.          # corner cut and half width of the concrete
def plan(s,cut):return [(-s+cut,-s),(s-cut,-s),(s,-s+cut),(s,s-cut),(s-cut,s),(-s+cut,s),(-s,s-cut),(-s,-s+cut)]
def concrete(step):
    c=signed((-250,-342,-70),(250,250,84),step);rng=np.random.default_rng(11);a=np.maximum(np.abs(c.X),np.abs(c.Y))-SIDE;d=(np.abs(c.X)+np.abs(c.Y)-(2*SIDE-CUT))/math.sqrt(2)
    n=sum(k*np.sin(c.X*w+p)*np.sin(c.Y*w*1.13+q)*np.sin(c.Z*w*.9+p+q) for k,w,p,q in((1.2,.05,1,2),(.8,.12,3,.4),(.5,.25,.7,5)))
    box=lambda cx,cy,cz,x,y,z,r:np.sqrt(np.maximum(np.abs(c.X-cx)-x+r,0)**2+np.maximum(np.abs(c.Y-cy)-y+r,0)**2+np.maximum(np.abs(c.Z-cz)-z+r,0)**2)-r
    c.f=np.maximum(np.maximum(a,d),c.Z-DECK)
    c.f=np.minimum(c.f,np.maximum(np.maximum(a-3.5,d-3.5),np.abs(c.Z-DECK+5)-5))          # lip along the top
    for i in range(3):h=DECK*(3-i)/4;c.f=np.minimum(c.f,box(0,-SIDE-12-22*i,h/2-40,72,24,h/2+40,2.5))
    c.f=c.f+n*.7
    for _ in range(40):
        q=rng.uniform(0,math.tau);p=np.array([math.cos(q),math.sin(q)]);r=min(SIDE/max(abs(p)),(2*SIDE-CUT)/abs(p).sum())+3;w=(p[0]*r,p[1]*r,DECK+rng.uniform(-3,3))
        if abs(w[0])<80 and w[1]<0:continue
        c.cut(c.ball(w,(rng.uniform(6,20),rng.uniform(6,20),rng.uniform(4,11))),3)
    for _ in range(9):i=rng.integers(3);c.cut(c.ball((rng.uniform(-74,74),-SIDE-35-22*i,DECK*(3-i)/4+2),(rng.uniform(5,12),rng.uniform(4,8),rng.uniform(4,7))),3)
    return c
def base(M,hi):
    for x in(-POST,POST):
        for y in(-POST,POST):
            M.add(*slab(x-24,x+24,y-24,y+24,DECK-3,DECK+13,2.5),'concretes');M.add(*slab(x-16,x+16,y-16,y+16,DECK+12,DECK+16,1),'rust')
            for u in(-1,1):
                for w in(-1,1):M.add(*bolt((x+u*12.6,y+w*12.6,DECK+16),(0,0,1),2.2,3.4),'rust')
            for a,b in((1,0),(-1,0),(0,1),(0,-1)):          # stiffeners at the foot
                v=[(x+a*10+b*e,y+b*10+a*e,DECK+15.5) for e in(-1.2,1.2)]+[(x+a*15.4+b*e,y+b*15.4+a*e,DECK+15.5) for e in(1.2,-1.2)]+[(x+a*10+b*e,y+b*10+a*e,DECK+34) for e in(-1.2,1.2)]+[(x+a*11+b*e,y+b*11+a*e,DECK+34) for e in(1.2,-1.2)]
                M.add(v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'red')
    M.add(*slab(-26,26,-26,26,DECK-2,DECK+22,2),'rust')          # buffer block with two springs
    for x in(-34,34):
        M.add(*turned([(12,0),(12,5),(8,6)],(x,-POST-19,DECK),(0,0,1),18 if hi else 9),'rust')
        if hi:q=np.linspace(0,6*math.tau,110);M.add(*sweep(np.c_[x+7*np.cos(q),-POST-19+7*np.sin(q),DECK+6+q/math.tau*4.6],ring(1.5,6),up=(0,0,1)),'rust')
        else:M.add(*turned([(8.3,5),(8.3,34)],(x,-POST-19,DECK),(0,0,1),8),'rust')
        M.add(*turned([(10,33),(10,37),(8,39)],(x,-POST-19,DECK),(0,0,1),18 if hi else 9),'rust')
    s=SIDE-12;p=plan(s,CUT-4);n=8 if hi else 5          # railing round the edge, open in front of the steps
    path=[(-86,-s)]+[p[i] for i in(0,7,6,5,4,3,2,1)]+[(86,-s)];path=[(x,y) for x,y in path];Q=[(-84,-s)]+[p[0]]+[p[i] for i in(7,6,5,4,3,2)]+[p[1],(84,-s)]
    for h,r in((56,3.1),(30,2.6)):
        w=[(x,y,DECK+h) for x,y in Q]
        if h==56:w=[(-84,-s,DECK+2)]+w+[(84,-s,DECK+2)]
        M.add(*pipe(w,r,10 if hi else 6,5 if hi else 3),'rust')
    for i,(x,y) in enumerate(Q[1:-1]+[(0,s),(s,0),(-s,0)]):
        M.add(*turned([(2.7,0),(2.7,56)],(x,y,DECK),(0,0,1),n),'rust');M.add(*turned([(6.5,-1),(6.5,1.6),(3.4,3)],(x,y,DECK),(0,0,1),n*2 if hi else 6),'rust')
        for h in(30,56):M.add(*turned([(3.9,-4),(4.3,-3),(4.3,3),(3.9,4)],(x,y,DECK+h),(0,0,1),n*2 if hi else 6),'rust')
    for x in(-1,1):          # the operator's post at the steps
        pass
    x,y=112,-SIDE+34;M.add(*turned([(9,0),(9,2),(4,3),(4,46)],(x,y,DECK),(0,0,1),n*2 if hi else 7),'rust');v,f=slab(-13,13,-6,6,0,30,2.4);t=math.radians(20);v=[(x+a,y+b*math.cos(t)+(h-15)*math.sin(t),DECK+58+(h-15)*math.cos(t)-b*math.sin(t)) for a,b,h in v];M.add(v,f,'red')
    o=np.array([0,-math.cos(t),math.sin(t)]);u=np.array([0,math.sin(t),math.cos(t)]);c=np.array([x,y,DECK+58])+o*6
    M.add(*turned([(6.4,0),(6.4,1.4),(4.6,1.6),(4.6,4.4),(3.8,5.4)],c+u*5,o,18 if hi else 8),'cream');M.add(*turned([(2.6,0),(2.6,2.4)],c-u*7+np.array([-6,0,0]),o,12 if hi else 6),'rust');M.add(*turned([(2.6,0),(2.6,2.4)],c-u*7+np.array([6,0,0]),o,12 if hi else 6),'rust')
    q=plan(SIDE+3.5,CUT)
    for i in range(8):          # bulbs under the lip
        a,b=np.array(q[i]),np.array(q[(i+1)%8]);L=np.linalg.norm(b-a);o=unit(np.array([(b-a)[1],-(b-a)[0]]))
        for e in(np.arange(round(L/52))+.5)/round(L/52):
            w=a+(b-a)*e
            if i==0 and abs(w[0])<80:continue
            bulb(M,(w[0]-o[0]*3,w[1]-o[1]*3,DECK-17),(o[0],o[1],0),hi)
def wheel(M,hi,x,y,z,r):
    """spoked rope sheave, axle along x"""
    n=48 if hi else 20;w=5.5;p=[(r-7,-w),(r-1,-w),(r,-w+1),(r-3.2,-1.6),(r-3.2,1.6),(r,w-1),(r-1,w),(r-7,w)];v=[(x+h,y+a*math.cos(q),z+a*math.sin(q)) for q in np.arange(n)*math.tau/n for a,h in p];M.add(v,[(i*8+j,i*8+(j+1)%8,((i+1)%n)*8+(j+1)%8,((i+1)%n)*8+j) for i in range(n) for j in range(8)],'rust')
    M.add(*turned([(8,-8),(9,-7),(9,7),(8,8)],(x,y,z),(1,0,0),20 if hi else 9),'rust')
    for q in np.arange(8)*math.tau/8:
        a=np.array([0,math.cos(q),math.sin(q)]);M.add(*sweep([np.array([x,y,z])+a*7,np.array([x,y,z])+a*(r-6)],bar(5,3,.8),up=(1,0,0),scale=(1.25,.8)),'rust')
TOPH=30.;LIFT=700.
def top(M,hi):
    """machinery deck; z = 0 is the end of the last section"""
    n=10 if hi else 6;e=84.
    for a,b in((1,0),(-1,0),(0,1),(0,-1)):
        q=np.array([a,b,0.]);t=np.array([-b,a,0.]);M.add(*sweep([q*(POST)+t*-(POST-9)+np.array([0,0,11.]),q*(POST)+t*(POST-9)+np.array([0,0,11.])],bar(24,8,1.4),up=(0,0,1)),'red')
        for u in(-POST,POST):          # brackets under the deck
            f=q*(OUT-1)+t*u;g=[(f+t*s+np.array([0,0,h])+q*d) for s in(-1.6,1.6) for d,h in((0,-24),(0,TOPH-8),(22,TOPH-8),(22,TOPH-14))];M.add([tuple(k) for k in g],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'red')
    for x in(-POST,POST):
        for y in(-POST,POST):M.add(*sweep([(x,y,0),(x,y,TOPH-6)],bar(20,20,1.6),up=(0,1,0)),'red')
    hole=(-24,24,-86,-62)          # the ropes come up through a slot in front
    for x,X,y,Y in((-e,e,hole[3],e),(-e,hole[0],-e-2,hole[3]),(hole[1],e,-e-2,hole[3])):M.add(*slab(x,X,y,Y,TOPH-7,TOPH,1.2),'woody')
    for a,b in((1,0),(-1,0),(0,1),(0,-1)):
        q=np.array([a,b,0.]);t=np.array([-b,a,0.]);M.add(*sweep([q*(e+2)-t*(e+3.5)+np.array([0,0,TOPH-5.]),q*(e+2)+t*(e+3.5)+np.array([0,0,TOPH-5.])],bar(13,4,1),up=(0,0,1)),'cream')
        for u in np.linspace(-66,66,4):bulb(M,q*(e+3.)+t*u+np.array([0,0,TOPH-5.]),q,hi)
    s=e-3
    for h,r in((44,2.6),(23,2.2)):
        for w in([(-30,-s),(-s,-s),(-s,s),(s,s),(s,-s),(30,-s)],):M.add(*pipe([(x,y,TOPH+h) for x,y in w],r,n,5 if hi else 3),'rust')
    for x,y in((-30,-s),(-s,-s),(-s,0),(-s,s),(0,s),(s,s),(s,0),(s,-s),(30,-s)):
        M.add(*turned([(2.4,0),(2.4,44)],(x,y,TOPH),(0,0,1),n),'rust');M.add(*turned([(5.6,0),(5.6,1.6),(3,3)],(x,y,TOPH),(0,0,1),n*2 if hi else 6),'rust')
    R=35.;y,z=-73+R-1.6,TOPH+50
    for x in(-11,11):wheel(M,hi,x,y,z,R);cable(M,hi,x,-73.,0,z)
    M.add(*turned([(4.4,-34),(4.4,34)],(0,y,z),(1,0,0),16 if hi else 8),'rust')
    for x in(-29,29):          # cheeks that carry the axle, and the cover beam
        M.add(*sweep([(x,y+4,TOPH),(x,y+4,z+42)],bar(26,7,1.4),up=(0,1,0)),'cream');M.add(*slab(x-7,x+7,y-10,y+10,z-8,z+8,2),'rust')
        M.add(*sweep([(x,y+58,TOPH+1),(x,y+10,z+18)],bar(10,6,1),up=(0,1,0)),'red')
        for w in(-5,5):M.add(*bolt((x+math.copysign(7,x),y+w,z+5),(math.copysign(1,x),0,0),1.8,2),'rust');M.add(*bolt((x+math.copysign(7,x),y+w,z-5),(math.copysign(1,x),0,0),1.8,2),'rust')
    M.add(*slab(-46,46,y-15,y+23,z+42,z+48,1.4),'cream')
    M.add(*slab(-24,24,30,72,TOPH,TOPH+34,3),'red');M.add(*turned([(13,-20),(15,-18),(15,18),(13,20)],(0,51,TOPH+42),(1,0,0),24 if hi else 10),'rust')          # winch
    for x in(-20,20):M.add(*turned([(20,-2),(21,0),(20,2)],(x,51,TOPH+42),(1,0,0),28 if hi else 12),'rust')
COL=(98.,105.);RING=(107.,118.);MID=76.          # collar, turning ring, height of the ring above the deck
def collar(M,hi):
    """climbs the tower on eight rollers; does not turn"""
    n=72 if hi else 32
    M.add(*band(*COL,MID-36,MID+36,n),'cream')
    for h in(MID-36,MID+36):M.add(*band(COL[0]-1.5,COL[1]+4,h-3,h+3,n,1),'red')
    if hi:
        for q in np.arange(36)*math.tau/36:
            for h in(MID-28,MID+28):M.add(*rivet((COL[1]*math.cos(q),COL[1]*math.sin(q),h),(math.cos(q),math.sin(q),0),1.6),'rust')
    for h in(MID-26,MID+26):
        for a,b in((1,0),(-1,0),(0,1),(0,-1)):
            q=np.array([a,b,0.]);t=np.array([-b,a,0.])
            for u in(-POST,POST):
                o=q*(OUT+12.6)+t*u+np.array([0,0,h]);M.add(*turned([(6,-6),(9,-5),(9,5),(6,6)],o,t,20 if hi else 9),'rubber');M.add(*turned([(2.4,-9.4),(2.4,9.4)],o,t,8 if hi else 5),'rust')
                L=math.sqrt((COL[0]+3)**2-(abs(u)+9)**2)
                for w in(-8.4,8.4):M.add(*sweep([o+t*w-q*5,q*(math.sqrt((COL[0]+3)**2-(u+w)**2))+t*(u+w)+np.array([0,0,h])],bar(2.4,9,.6),up=t),'red')
    for x in(-11,11):M.add(*sweep([(x,-73,MID+24),(x,-73,MID+46)],bar(8,8,1.2),up=(0,1,0)),'rust');M.add(*bolt((x,-77,MID+34),(0,-1,0),2,2),'rust')          # rope sockets on a bridge
    M.add(*slab(-40,40,-79,-67,MID+19,MID+27,1.4),'red')
    for x in(-38,38):M.add(*slab(x-5,x+5,-93,-70,MID+19,MID+27,1.2),'red')
def carrier(M,hi):
    """the ring that turns, with the seat's brackets"""
    n=72 if hi else 32;M.add(*band(*RING,MID-13,MID+13,n),'red');M.add(*band(RING[0]+1,RING[1]+2.4,MID+12,MID+16,n,1),'cream');M.add(*band(RING[0]+1,RING[1]+2.4,MID-16,MID-12,n,1),'cream')
    for i in range(20):
        q=(i+.5)*math.tau/20-math.pi/2;o=(math.cos(q),math.sin(q),0)
        if abs(math.remainder(q+math.pi/2,math.tau))>.3:bulb(M,(o[0]*(RING[1]-1),o[1]*(RING[1]-1),MID),o,hi)
    for x in(-17,17):
        M.add(*sweep([(x,-112,MID),(x,-130,MID)],bar(24,7,1.2),up=(0,0,1)),'rust');M.add(*slab(x-5,x+5,-134,-128,MID-46,MID+30,1.4),'rust')
        for h in(-38,-14,12,24):M.add(*bolt((x,-128,MID+h),(0,1,0),2.2,2.4),'rust')
def shell(step):
    c=signed((-46,-194,8),(46,-122,136),step);box=lambda cx,cy,cz,x,y,z,r:np.sqrt(np.maximum(np.abs(c.X-cx)-x+r,0)**2+np.maximum(np.abs(c.Y-cy)-y+r,0)**2+np.maximum(np.abs(c.Z-cz)-z+r,0)**2)-r
    c.f=box(0,-138,66,33,5.5,42,5);c.f=np.minimum(c.f,1e9);g=lambda b,k=8.:c.add(b,k)
    g(box(0,-138,108,25,5.5,20,5.5),12);g(box(0,-159,27,33,26,5.5,5))
    for s in(-1,1):
        g(box(s*31.5,-148,62,4,14,34,4),7);g(box(s*31.5,-160,43,4.2,24,17,4.2),10);g(box(s*31.5,-172,33,4.2,13,10,4.2),7);g(box(s*25,-142,104,4,8,16,4),7)
    return c
def cushion(step):
    c=signed((-34,-192,24),(34,-134,128),step);box=lambda cx,cy,cz,x,y,z,r:np.sqrt(np.maximum(np.abs(c.X-cx)-x+r,0)**2+np.maximum(np.abs(c.Y-cy)-y+r,0)**2+np.maximum(np.abs(c.Z-cz)-z+r,0)**2)-r
    c.f=box(0,-146,50,25.5,6,9.5,5.5);k=2.2
    for z,w in((67,25.5),(84,25.),(101,21.)):c.add(box(0,-146,z,w,6,9.3,5.5),k)
    c.add(box(0,-146,117,17,7,7.5,6),k)
    for y in(-157,-174):c.add(box(0,y,35,26,9.6,6,5.5),k)
    c.cut(np.sqrt(c.X**2+np.maximum(c.Y+152.4,0)**2*0+(np.maximum(np.abs(c.Y+153.4),0))**2)-1.2,2.)
    for z in(50,67,84,101):
        for x in(-12,12):c.cut(c.ball((x,-152.6,z),(3.2,3.2,3.2)),2.4)
    return c
def restraint(M,hi):
    n=16 if hi else 8
    for s in(-1,1):M.add(*pipe([(s*14,-139,122),(s*15,-147,131),(s*16,-159,122),(s*16.5,-166,98),(s*15,-168,74),(s*9,-169,60)],5.6,n,6 if hi else 3),'leather');M.add(*slab(s*14-5,s*14+5,-143,-133,112,124,1.5),'rust')
    M.add(*slab(-11,11,-175,-163,50,64,2),'rust');M.add(*slab(-7,7,-177,-174,53,61,.8),'cream');M.add(*sweep([(0,-170,52),(0,-174,42),(0,-168,38)],bar(2,9,.5),up=(0,1,0)),'leather')
def objects(sheet,hi):
    """the Blender objects of one sheet, ready to be joined"""
    import bpy,clay as Q,bake as B
    M=Mesh();L=[]
    def sculpted(name,c,tris,surf,side=0):
        v,f=c.skin();q=v-v.mean(0);vol=sum(float(np.dot(q[g[0]],np.cross(q[g[i]],q[g[i+1]]))) for g in f for i in range(1,len(g)-1));o=Q.obj(name,v,f if vol>0 else [g[::-1] for g in f],True)
        if not hi:
            o.select_set(True);bpy.context.view_layer.objects.active=o;m=o.modifiers.new('d','DECIMATE');m.ratio=min(1,tris/max(1,sum(len(p.vertices)-2 for p in o.data.polygons)));bpy.ops.object.modifier_apply(modifier='d');o.data.shade_smooth();o.data.set_sharp_from_angle(angle=math.radians(50))
        o.data.materials.clear();o.data.materials.append(B.surface(surf));L.append(B.tag(o,side));return o
    if sheet=='drop_base':base(M,hi);sculpted('slab',concrete(2.6 if hi else 5.),2600,'panel',4)
    if sheet=='drop_tower':M.now=5;section(M,hi,0.);M.now=6;k=len(M.v);top(M,hi);M.v[k:]=[(x,y,h+LIFT) for x,y,h in M.v[k:]]          # apart from the section, so that the two do not shade each other
    if sheet=='drop_car':
        M.now=7;collar(M,hi);M.now=0;carrier(M,hi);restraint(M,hi);sculpted('shell',shell(1.1 if hi else 2.),1100,'cream');sculpted('cushion',cushion(.9 if hi else 1.7),900,'leather')
    if M.f:L.insert(0,B.objects(sheet+'m',M,(0,1,2,4,5,6,7)))
    return L
SHEETS=['drop_base','drop_tower','drop_car']
