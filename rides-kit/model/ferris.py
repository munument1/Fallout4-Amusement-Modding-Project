"""The small Ferris wheel after ref/ferris.png: platform with steps and two A frames, the wheel, one car that is used eight times.
Axle along y at z = AXLE; steps towards -y.  The drawing braces the front legs to the back ones, straight through the path of the
cars: here each leg is a lattice of its own.  Wheel and car are drawn about their own pivots."""
import math,numpy as np
from clay import unit
from ship import Mesh,sweep,ring,bar,pipe,turned,bolt,rivet,slab
from drop import bulb,band
DECK=60.;R=330.;HANG=160.;AXLE=DECK+14+HANG+R;N=8;RIM=72.;LEG=100.;FOOT=196.;W,B=330.,226.;STEP=92.
def frame(M,hi):
    n=8 if hi else 5;rng=np.random.default_rng(4)
    # floor boards run from front to back
    k=30;e=np.linspace(-W,W,k+1)
    if hi:
        for a,b in zip(e,e[1:]):M.add(*slab(a+.5,b-.5,-B+rng.uniform(-1.5,1),B+rng.uniform(-1,1.5),DECK-5,DECK+rng.uniform(-.6,.2),1),'woody')
    else:M.add(*slab(-W,W,-B,B,DECK-5,DECK,.8),'woody')
    # upright boards of the skirt, posts and beam under them
    def skirt(p,q,o):
        p,q,o=np.array([*p,0.]),np.array([*q,0.]),np.array([*o,0.]);L=np.linalg.norm(q-p);t=(q-p)/L;m=max(1,round(L/19))
        for i in range(m if hi else 1):
            w=L/m if hi else L;c=p+t*((i+.5)*w);low=rng.uniform(4,12) if hi else 7;d=o*(rng.uniform(-.8,.8) if hi else 0);M.add(*sweep([c+d+(0,0,low),c+d+(0,0,DECK-14)],bar(w-(.9 if hi else 0),4,.7),up=t),'woodred')
        M.add(*sweep([p+(0,0,DECK-10),q+(0,0,DECK-10)],bar(11,8,1),up=(0,0,1)),'wood')
        for s in np.linspace(0,1,1+max(1,round(L/165))):c=p+t*(L*s)-o*7;M.add(*slab(c[0]-7,c[0]+7,c[1]-7,c[1]+7,-26,DECK-6,1.2),'wood')
    y=B-6;x=W-6;skirt((-x,-y),(-STEP-6,-y),(0,-1));skirt((STEP+6,-y),(x,-y),(0,-1));skirt((x,-y),(x,y),(1,0));skirt((x,y),(-x,y),(0,1));skirt((-x,y),(-x,-y),(-1,0))
    for i in range(5):h=DECK*(5-i)/6;a=-B-22*(i+1);M.add(*slab(-STEP,STEP,a,a+25,h-4.5,h,1.2),'woody');M.add(*slab(-STEP+4,STEP-4,a+18,a+21,h-DECK/6-1,h-4,.6),'wood') if hi or i%2==0 else None
    for s in(-1,1):          # strings and hand rails of the steps
        M.add(*sweep([(s*(STEP+2),-B+2,DECK-12),(s*(STEP+2),-B-116,-9)],bar(17,5,1),up=(0,0,1)),'wood')
        for a,h in((-B+4,DECK),(-B-112,2)):M.add(*turned([(4.4,-12 if h<9 else -6),(4.4,62),(3.2,64)],(s*(STEP+5),a,h),(0,0,1),n*2 if hi else 6),'cream');M.add(*turned([(3,63),(6,66),(7.2,70),(6,74.6),(2,77)],(s*(STEP+5),a,h),(0,0,1),16 if hi else 7),'rust')
        for h in(57,30):M.add(*sweep([(s*(STEP+5),-B+4,DECK+h),(s*(STEP+5),-B-112,2+h)],ring(2.8 if h>40 else 2.1,n),up=(1,0,0)),'cream')
    # railing with balusters and ball posts
    P=[(-STEP-5,-y),(-x,-y),(-x,y),(x,y),(x,-y),(STEP+5,-y)]
    for a,b in zip(P,P[1:]):
        a,b=np.array(a),np.array(b);L=np.linalg.norm(b-a);m=max(1,round(L/165))
        for h,r in((56,2.8),(13,2.1)):M.add(*sweep([(*a,DECK+h),(*b,DECK+h)],ring(r,n),up=(0,0,1)),'cream')
        for i in range(m*6+1):
            c=a+(b-a)*i/(m*6)
            if i%6:M.add(*turned([(1.6,13),(1.6,56)],(*c,DECK),(0,0,1),n if hi else 4),'cream')
            elif (i or tuple(a)==P[0]) and tuple(c) not in((-STEP-5,-y),(STEP+5,-y)):M.add(*turned([(4.6,-2),(4.6,64),(3.2,66)],(*c,DECK),(0,0,1),n*2 if hi else 6),'cream');M.add(*turned([(3,65),(6,68),(7.4,72),(6,76.6),(2,79)],(*c,DECK),(0,0,1),16 if hi else 7),'rust');M.add(*turned([(7.6,-1),(7.6,1.8),(4.6,3)],(*c,DECK),(0,0,1),n*2 if hi else 6),'rust')
    # A frames: each leg is two channels with a zigzag between them
    for s in(-1,1):
        yy=s*LEG
        for g in(-1,1):
            top=np.array([g*15,yy,AXLE-6.]);foot=np.array([g*FOOT,yy,DECK+12.]);t=unit(foot-top);o=np.array([t[2],0,-t[0]])*g;L=np.linalg.norm(foot-top);A=lambda u,v,w=0.:top+t*u+o*v*(.45+.55*min(1,u/150))+np.array([0,w,0])
            for v in(-17,17):
                M.add(*sweep([A(-4,v),A(150,v),A(L,v)],bar(9,17,1.2),up=o),'rustred')
                if hi:
                    for u in np.arange(20,L-14,17):
                        for w in(-5,5):M.add(*rivet(A(u,v,s*8.4+0)+np.array([0,0,0])+o*w*.6,(0,s,0),1.5),'rustred')
            k=9;U=np.linspace(24,L-16,k+1)
            for i in range(k):M.add(*sweep([A(U[i],-15*(-1)**i),A(U[i+1],15*(-1)**i)],bar(7,4,.7),up=(0,1,0)),'rustred')
            for i in(2,5,8):M.add(*sweep([A(U[i],-16,s*6),A(U[i],16,s*6)],bar(9,4,.7),up=t),'rustred')
            M.add(*slab(g*FOOT-34,g*FOOT+34,yy-20,yy+20,DECK-2,DECK+16,2),'rust')
            for a in(-26,26):
                for b in(-13,13):M.add(*bolt((g*FOOT+a,yy+b,DECK+16),(0,0,1),2.8,4),'rust')
        M.add(*sweep([(-62,yy,AXLE-150),(62,yy,AXLE-150)],bar(12,7,1),up=(0,0,1)),'rustred')
        M.add(*slab(-30,30,yy-13,yy+13,AXLE-26,AXLE+9,2.4),'rustred');M.add(*turned([(25,-15),(27,-13),(27,13),(25,15)],(0,yy,AXLE),(0,1,0),32 if hi else 14),'rust');M.add(*turned([(13,14),(15,16),(15,20),(6,22)],(0,yy,AXLE),(0,s,0),20 if hi else 9),'red')
        for q in range(6):a=q*math.tau/6;M.add(*bolt((21*math.cos(a),yy+s*15,AXLE+21*math.sin(a)),(0,s,0),2.2,3),'rust')
    # drive: motor on the platform behind, with a belt guard up the back leg's foot
    M.add(*slab(-250,-190+0,150,196,DECK-1,DECK+34,3),'red');M.add(*turned([(14,-24),(16,-22),(16,22),(14,24)],(-220,173,DECK+44),(1,0,0),24 if hi else 10),'rust')
    x0,y0=STEP+42,-B+34;M.add(*turned([(9,0),(9,2),(4,3),(4,44)],(x0,y0,DECK),(0,0,1),n*2 if hi else 7),'rust');M.add(*slab(x0-13,x0+13,y0-7,y0+7,DECK+42,DECK+70,2.4),'red');M.add(*turned([(2,0),(2,17),(4.4,19),(4.4,24),(2,26)],(x0,y0,DECK+68),(.25,0,1),10 if hi else 6),'cream')
    for i in range(13):          # bulbs along the front edge
        a=-W+14+i*(2*W-28)/12
        if abs(a)>STEP+14:bulb(M,(a,-B-2,DECK-3),(0,-1,0),hi,.8)
def wheel(M,hi):
    n=96 if hi else 48;q=np.arange(n)*math.tau/n
    for s in(-1,1):
        y=s*RIM;M.add(*sweep(np.c_[R*np.cos(q),0*q+y,R*np.sin(q)],bar(9,13,1.2),up=(0,1,0),closed=True),'cream')
        if hi:
            for a in np.arange(96)*math.tau/96+.03:M.add(*rivet((R*math.cos(a),y+s*4.6,R*math.sin(a)),(0,s,0),1.5),'rust')
        M.add(*turned([(20,-6),(50,-5),(52,-3),(52,3),(50,5),(20,6)],(0,y+s*4,0),(0,s,0),40 if hi else 18),'red')
        for a in np.arange(10)*math.tau/10:M.add(*bolt((42*math.cos(a),y+s*9,42*math.sin(a)),(0,s,0),3.2,4),'rust')
        for i in range(N):
            a=(i+.0)*math.tau/N-math.pi/2;d=np.array([math.cos(a),0,math.sin(a)]);p=np.array([-math.sin(a),0,math.cos(a)]);o=np.array([0,y,0.])
            for g in(-1,1):M.add(*sweep([o+d*34+p*g*15,o+d*(R-4)+p*g*2.4],bar(7,5.5,1),up=(0,1,0)),'cream')
            M.add(*sweep([o+d*150+p*-9.2,o+d*150+p*9.2],bar(5,4,.6),up=(0,1,0)),'cream');M.add(*turned([(9,-8),(11,-6),(11,6),(9,8)],o+d*R,(0,1,0),20 if hi else 9),'rust')
            M.add(*sweep([o+d*(R-20)+np.array([0,s*6,0]),o+d*(R+13)+np.array([0,s*6,0])],bar(17,3,.8),up=p),'rust');M.add(*bolt(o+d*(R-14)+np.array([0,s*7,0]),(0,s,0),2,2.6),'rust')
            for e in(1/5,2/5,3/5,4/5):b=a+e*math.tau/N;w=(math.cos(b),math.sin(b));bulb(M,(w[0]*R,y+s*4,w[1]*R),(0,s,0),hi,.8)
            for r in(110,185,260):bulb(M,d*r+np.array([0,y+s*2,0]),(0,s,0),hi,.7)
    for i in range(N):          # pins that carry the cars, and tubes that tie the two rims
        a=i*math.tau/N-math.pi/2;c=np.array([math.cos(a),0,math.sin(a)]);M.add(*turned([(5,-RIM-13),(5,RIM+13)],c*R,(0,1,0),16 if hi else 8),'rust')
        for s in(-1,1):M.add(*bolt(c*R+np.array([0,s*(RIM+10),0]),(0,s,0),4.4,5),'rust')
        a+=math.pi/N;c=np.array([math.cos(a),0,math.sin(a)]);M.add(*turned([(3.4,-RIM),(3.4,RIM)],c*(R-2),(0,1,0),12 if hi else 6),'cream')
    M.add(*turned([(17,-LEG+4),(17,LEG-4)],(0,0,0),(0,1,0),24 if hi else 12),'rust')
def plan(a,b,c):return [(-a+c,-b),(a-c,-b),(a,-b+c),(a,b-c),(a-c,b),(-a+c,b),(-a,b-c),(-a,-b+c)]
def loft(rows):
    """rows of (half length, half width, corner, z); both ends are closed"""
    v=[(x,y,z) for a,b,c,z in rows for x,y in plan(a,b,c)];k=len(rows);return v,[(i*8+j,i*8+(j+1)%8,(i+1)*8+(j+1)%8,(i+1)*8+j) for i in range(k-1) for j in range(8)]+[tuple(range(8))[::-1],tuple((k-1)*8+j for j in range(8))]
def car(M,hi):
    n=10 if hi else 5;H=HANG
    M.add(*loft([(42,34,12,-H),(49,41,13,-H+7),(56,48,14,-H+58),(58,50,14,-H+59),(58,50,14,-H+63),(53,45,12,-H+63),(52,44,12,-H+57),(47,39,11,-H+8)]),'red')
    if hi:
        for z,a,b in((-H+16,50.2,42.2),(-H+51,55.,47.)):
            for t in np.linspace(-.72,.72,9):
                for s in(-1,1):M.add(*rivet((a*t,s*b,z),(0,s,0),1.3),'rust');M.add(*rivet((s*a,b*t,z),(s,0,0),1.3),'rust')
        for s in(-1,1):          # pressed panels and the door's edge
            f=lambda x,z:(x,s*(41.8+(z+H-7)*7/51),z)
            for x in(-30,30):M.add(*sweep([f(x,-H+22),f(x,-H+46)],bar(2,1.6,.4),up=(1,0,0)),'red')
            for z in(-H+22,-H+46):M.add(*sweep([f(-30,z),f(30,z)],bar(1.6,2,.4),up=(0,1,0)),'red')
    C=[(x*50,y*42) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]
    for x,y in C:M.add(*sweep([(x,y,-H+60),(x*.98,y*.98,-19)],ring(2.7,n),up=(0,1,0)),'rust')
    for z,r in((-H+80,2.2),):
        for a,b in zip(C,C[1:]+C[:1]):M.add(*sweep([(*a,z),(*b,z)],ring(r,n),up=(0,0,1)),'rust')
    M.add(*loft([(56,48,14,-21),(58,50,14,-19),(57,49,14,-14),(40,33,10,-9),(20,16,5,-7)]),'red')
    for s in(-1,1):M.add(*sweep([(0,s*30,-15),(0,s*30,4)],bar(18,5,1),up=(1,0,0)),'rust');M.add(*turned([(8,-5),(10,-4),(10,4),(8,5)],(0,s*30,0),(0,1,0),20 if hi else 9),'rust');M.add(*bolt((0,s*36,-9),(0,s,0),2,2),'rust') if hi else None
    M.add(*sweep([(-44,0,-22),(44,0,-22)],bar(6,4,.8),up=(0,0,1)),'rust')
    for s in(-1,1):          # two benches that face each other
        for k in range(3 if hi else 1):w=7.4 if hi else 24;a=s*(24+k*8.2) if hi else s*33;M.add(*slab(a-w/2,a+w/2,-39,39,-H+31,-H+34,.7),'woody')
        M.add(*slab(s*24-1.5,s*24+1.5,-38,38,-H+8,-H+31,.5),'woodred')
    M.add(*slab(-40,40,-32,32,-H+6,-H+9.5,.5),'woody')
def objects(sheet,hi):
    import bake as B
    M=Mesh();dict(ferris_frame=frame,ferris_wheel=wheel,ferris_car=car)[sheet](M,hi);return [B.objects(sheet+'m',M,(0,))]
SHEETS=['ferris_frame','ferris_wheel','ferris_car']
PIVOTS=[(R*math.cos(i*math.tau/N-math.pi/2),0.,R*math.sin(i*math.tau/N-math.pi/2)) for i in range(N)]
if __name__=='__main__':          # clearances over a whole turn: cars against legs, axle and floor
    A=Mesh();car(A,False);c=np.array(A.v);F=Mesh();frame(F,False);f=np.array([v for v in F.v if v[2]>DECK+3]);print('car',c.min(0).round(),c.max(0).round(),'axle at',AXLE)
    low=1e9
    for t in np.arange(0,45,1.):
        for i in range(N):
            a=math.radians(i*45+t)-math.pi/2;q=c+np.array([R*math.cos(a),0,AXLE+R*math.sin(a)]);low=min(low,q[:,2].min())
    print('lowest car point above the floor',round(low-DECK,1),'| widest car',abs(c[:,1]).max(),'inner face of the legs',round(LEG-8.5,1),'inner face of the rims',RIM-4.5)
    for nm,fn in(('frame',frame),('wheel',wheel),('car',car)):
        for hi in(False,True):M=Mesh();fn(M,hi);print(nm,'high' if hi else 'low',sum(len(x)-2 for x,m in zip(M.f,M.m) if m!='bulb'),'+ bulbs',sum(len(x)-2 for x,m in zip(M.f,M.m) if m=='bulb'))
