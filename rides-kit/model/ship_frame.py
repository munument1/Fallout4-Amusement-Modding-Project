"""What stands still: concrete, the two A frames, axle, drive wheel and motor, landing."""
import math,numpy as np
from sculpt import Clay,smooth
from clay import unit
from ship import K,FLOOR,AXLE,sweep,ring,bar,pipe,turned,bolt,rivet,slab
THIN=.74
Y0,Y1,FOOT,TOP=186.,160.,322.,36.      # legs: y at the foot, at the top; x of the feet; top of the concrete
def concrete(step=5.):
    c=Clay((-430,-245,-90),(430,245,60),step);rng=np.random.default_rng(7);box=lambda cx,cy,cz,x,y,z,r:np.sqrt(np.maximum(np.abs(c.X-cx)-x+r,0)**2+np.maximum(np.abs(c.Y-cy)-y+r,0)**2+np.maximum(np.abs(c.Z-cz)-z+r,0)**2)-r
    n=sum(a*np.sin(c.X*k+p)*np.sin(c.Y*k*1.13+q)*np.sin(c.Z*k*.9+p+q) for a,k,p,q in((1.5,.045,1,2),(.9,.11,3,.4),(.6,.23,.7,5)))
    c.f=np.minimum(box(0,0,-24,372,205,54,5),box(FOOT,0,0,0,0,0,0)+1e3)
    for x in(-FOOT,FOOT):c.f=np.minimum(c.f,box(x,Y0,-20,68,44,56,5))
    c.f=c.f+n
    for _ in range(46):       # broken edges
        x,z=rng.uniform(-385,385),TOP-6+rng.uniform(-3,3);y=205 if abs(x)<250 else 230
        if rng.random()<.25:x,y=math.copysign(372 if rng.random()<.5 else 388,x),rng.uniform(0,220)
        c.cut(c.ball((x,y,z+4),(rng.uniform(7,24),rng.uniform(6,14),rng.uniform(6,16))),3)
    c.cut(box(8,0,30,66,34,34,3),2)      # pit for the drive wheel
    return c
WX,WY=392.,232.          # half width and depth of the base
STEPS=((300,440,WY*K,WY*K+34,2/3),(300,440,WY*K+34,WY*K+68,1/3))          # full-size units; the last is the share of the base's height
def base(M):
    """a plain cast base that reaches deep enough for a slope: body, a top course that stands out a little, two steps up"""
    k=M.k;M.add(*slab(-WX+5,WX-5,-WY+5,WY-5,-170,TOP-13,1.),'concrete');M.add(*slab(-WX,WX,-WY,WY,TOP-14,TOP,2.5),'concrete')
    for x,X,y,Y,h in STEPS:M.add(*slab(x/k,X/k,(y-8)/k,Y/k,-170,TOP*h,2.),'concrete')
def leg(M,hi,x,s):
    a=np.array([x,s*Y0,TOP+7.]);b=np.array([x*.075,s*Y1,AXLE-12.]);t=unit(b-a);L=np.linalg.norm(b-a);n=np.array([0,1.,0]);n=unit(n-t*np.dot(n,t));w=np.cross(t,n);k0=len(M.v)
    M.add(*sweep([a,b],bar(42,38,1.4),up=n),'red')          # box girder: plate core, four angle irons, cover plates
    for i in(1,-1):
        for j in(1,-1):M.add(*sweep([a+n*i*20.4+w*j*18.6,b+n*i*20.4+w*j*18.6],bar(6,6,.8),up=n),'red')
    k=0
    for h in np.arange(16,L-20,30 if hi else 1e9):
        for i in(1,-1):
            for j in(1,-1):M.add(*rivet(a+t*h+n*i*23.8+w*j*18.6,n*i),'rust');M.add(*rivet(a+t*(h+7)+n*i*20.4+w*j*22.,w*j),'rust')
    for h,l,m in((L-60,70,'rust'),):
        for i in(1,-1):M.add(*sweep([a+t*(h-l/2)+n*i*21.6,a+t*(h+l/2)+n*i*21.6],bar(2.4,24,.6),up=n),m)
    for i in range(k0,len(M.v)):          # slimmer than first drawn
        q=np.array(M.v[i])/M.k-a;d=t*np.dot(q,t);M.v[i]=tuple((a+d+(q-d)*THIN)*M.k)
    for h in np.arange(44,L-50,33):          # bulbs along the outer flange
        p=a+t*h+n*s*24*THIN;o=n*s;from drop import bulb;bulb(M,p,o,hi)
    M.add(*slab(x-46,x+46,s*Y0-34,s*Y0+34,TOP-1,TOP+7,1.2),'rust')
    for i in(1,-1):
        for j in(1,-1):M.add(*turned([(8,7),(8,9),(5.4,9),(5.4,15),(3.4,15.4),(3.4,22),(2.4,23)],(x+i*36,s*Y0+j*25,TOP),(0,0,1),6 if not hi else 12),'rust')
    for j in(1,-1):          # gussets at the foot
        v=[(x+d,s*Y0+j*22*THIN,z) for d,z in((-34,TOP+6),(34,TOP+6),(14-x*.06,TOP+66),(-14-x*.06,TOP+66))];v+=[(p[0],p[1]+j*3,p[2]) for p in v];f=[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)];M.add(v,f if j<0 else [g[::-1] for g in f],'rust')
def frame(M,hi):
    n=32 if hi else 16;P=lambda x,s,z:(x*(1-(z-TOP)/(AXLE-TOP)*.925),s*(Y0+(Y1-Y0)*(z-TOP)/(AXLE-TOP)),z)
    for s in(1,-1):
        for x in(-FOOT,FOOT):M.now=2 if x>0<s else -2;leg(M,hi,x,s)      # one leg is baked, the other three are its mirrors
        M.now=s
        y=s*Y1;M.add(*slab(-44,44,y-27,y+27,AXLE-42,AXLE+38,3.),'red');M.add(*slab(-50,50,y-31,y+31,AXLE+34,AXLE+43,1.4),'cream');M.add(*slab(-50,50,y-31,y+31,AXLE-46,AXLE-38,1.4),'cream')
        for k in(1,-1):
            M.add(*turned([(33,0),(35,2),(35,9),(31,11),(25,11),(25,15),(12,17)],(0,y+k*26,AXLE),(0,k,0),n),'rust')
            for q in np.arange(8)*math.tau/8:M.add(*bolt((29*math.cos(q)*1.0,y+k*36,AXLE+29*math.sin(q)),(0,k,0),2.6,2.6),'rust') if hi else None
            for i in(-1,1):
                for z in(-30,-10,10,28):M.add(*rivet((i*39,y+k*27,AXLE+z),(0,k,0),2.2),'rust') if hi else None
        for i in(-34,34):
            for j in(-18,18):M.add(*bolt((i,y+j,AXLE+43),(0,0,1),4,4),'rust')
        # ties: a low one between the feet, a short high one
        M.add(*sweep([P(-FOOT*.98,s,470),P(FOOT*.98,s,470)],bar(22,12,1),up=(0,0,1)),'rust')
        for x in(-1,1):M.add(*sweep([P(x*FOOT,s,TOP+34),(x*150,s*96,TOP+4)],bar(12,12,1.4),up=(0,0,1)),'rust');M.add(*slab(x*150-15,x*150+15,s*96-13,s*96+13,TOP-1,TOP+12,1.6),'rust')
    M.now=0
    M.add(*turned([(17,-Y1-20),(17,Y1+20)],(0,0,AXLE),(0,1,0),n),'rust')
    for y in(-92,92):M.add(*turned([(21,-6),(23,-4),(23,4),(21,6)],(0,y,AXLE),(0,1,0),n),'rust')
def wheel(M,hi):
    """drive tyre under the keel, its motor on a skid"""
    c=(8,0,11.);n=48 if hi else 24;r=[(24,-17),(30,-22),(37,-22),(41,-18),(42,-9),(42,9),(41,18),(37,22),(30,22),(24,17)];M.add(*turned(r,c,(0,1,0),n),'rubber');M.add(*turned([(23,-12),(23.6,-10),(12,-7),(10,-13),(10,13),(12,7),(23.6,10),(23,12)],c,(0,1,0),24 if hi else 12),'rust')
    if hi:
        for i in range(24):
            q=i*math.tau/24
            for k in(1,-1):
                d=q+(.065 if k>0 else -.065);o=np.array([c[0]+42.3*math.cos(d),k*8.5,c[2]+42.3*math.sin(d)]);u=np.array([math.cos(d),0,math.sin(d)]);M.add(*sweep([o-np.array([0,6.5,0]),o+np.array([0,6.5,0])],bar(3,5.4,.6),up=u),'rubber')
    M.add(*turned([(6,-52),(6,60)],c,(0,1,0),12),'rust')
    for y in(-44,44):M.add(*slab(-8,24,y-7,y+7,8,38,2.),'rust')
    # the motor stands beside the keel's path, a chain case leads across to the wheel
    k=len(M.v)
    for y in(-22,22):M.add(*slab(-196,-54,y-5,y+5,TOP-1,TOP+9,1.),'rust')
    m=(-128,0,TOP+31);M.add(*turned([(16,-37),(21,-34),(22,-30),(22,30),(21,34),(16,37)],m,(1,0,0),28 if hi else 14),'red')
    if hi:
        for q in np.arange(18)*math.tau/18:
            u=np.array([0,math.cos(q),math.sin(q)]);o=np.array(m)+u*23.4;M.add(*sweep([o-np.array([28,0,0]),o+np.array([28,0,0])],bar(4,1.4,.3),up=u),'red')
    M.add(*slab(-150,-106,-13,13,TOP+48,TOP+66,2.),'rust');M.add(*slab(-88,-56,-19,19,TOP+6,TOP+52,3.),'cream');M.add(*turned([(6,0),(6,42)],(-92,0,TOP+31),(1,0,0),12),'rust')
    M.v[k:]=[(x+66*M.k,y-122*M.k,z) for x,y,z in M.v[k:]];M.add(*slab(-9,25,-112,-54,TOP-3,TOP+9,2.),'red')
def landing(M,hi):
    """steps and a boarding deck beside the ship's waist on the +y side, in full-size units"""
    Z=FLOOR;T=TOP*K;y,Y=178.,290.      # clear of the shoes on the ship's side, which come down past here
    for k in range(10):M.add(*slab(-88+k*17.6+.3,-88+k*17.6+17.3,y,Y,Z-4.5,Z,.8),'woody')
    for a in(y+4,Y-4):M.add(*sweep([(-88,a,Z-10),(88,a,Z-10)],bar(11,6,.8),up=(0,0,1)),'rust')
    for x in(-82,0,82):
        for a in(y+4,Y-4):M.add(*sweep([(x,a,T),(x,a,Z-5)],bar(7,7,.8),up=(1,0,0)),'rust')
        M.add(*pipe([(x,y+4,T+8),(x,Y-4,Z-14)],2.4,8),'rust')
    n=10;g=22.;r=(Z-T)/n
    for k in range(1,n):M.add(*slab(88+(n-1-k)*g,88+(n-1-k)*g+24,y+3,Y-3,T+k*r-4,T+k*r,.8),'woody')
    E=88+(n-1)*g
    for a in(y+1,Y-1):M.add(*sweep([(84,a,Z-8),(E+6,a,T+4)],bar(16,3,.6),up=(0,0,1)),'red')
    hr=lambda q,r=2.5:M.add(*pipe(q,r,10 if hi else 6,4 if hi else 1),'cream')
    a=Y-3;hr([(-84,y+4,Z+58),(-84,y+8,Z+62),(-84,a-6,Z+62),(-78,a,Z+62),(78,a,Z+62),(94,a,Z+59),(E-8,a,T+66),(E+2,a,T+60),(E+2,a,T)]);hr([(-84,y+4,Z+32),(-84,a,Z+32)],1.9);hr([(-84,a,Z+32),(84,a,Z+32)],1.9);hr([(88,a,Z+30),(E,a,T+34)],1.9)
    b=y+3;hr([(88,b,Z),(88,b,Z+56),(94,b,Z+59),(E-8,b,T+66),(E+2,b,T+60),(E+2,b,T)]);hr([(88,b,Z+30),(E,b,T+34)],1.9)
    for p in((-84,y+4),(-84,a),(0,a),(84,a)):hr([(p[0],p[1],Z-4),(p[0],p[1],Z+61)],2.5)
