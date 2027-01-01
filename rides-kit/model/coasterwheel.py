"""The great wheel with rolling cars, after ref/wheel2.png (the way of Intamin's coaster wheels): eight cars hang from the rim, eight more roll
round closed rails between the spokes and swing.  Axle along y at z = AXLE; steps towards -y.  Wheel and cars are drawn about their own pivots."""
import math,numpy as np
from clay import unit
from ship import Mesh,sweep,ring,turned,slab,square
N=8;R=1180.;DECK=60.;HANG=175.;AXLE=DECK+24+HANG+R;RIM=84.;RAIL=66.;W,B=540.,340.;STEP=110.;FOOT,LEGY,TOPY=400.,238.,122.
IN,RI,OUT,RO=345.,95.,755.,200.          # the loop: a small circle near the axle, a large one near the rim, straight rails between
box4=lambda w,h:square(w,h,False)
def loop(n=600):
    """points of one loop, evenly spaced, along (outward, across); first point nearest the axle"""
    a=math.acos((RI-RO)/(OUT-IN));t=np.linspace(math.pi,a,200);small=np.c_[IN+RI*np.cos(t),RI*np.sin(t)];t=np.linspace(a,-a,400);big=np.c_[OUT+RO*np.cos(t),RO*np.sin(t)];t=np.linspace(-a,-math.pi,200);back=np.c_[IN+RI*np.cos(t),RI*np.sin(t)]
    P=np.r_[small,big,back];d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];P=P[np.r_[True,np.diff(d)>1e-9]];d=np.unique(d);s=np.linspace(0,d[-1],n,endpoint=False);return np.c_[np.interp(s,d,P[:,0]),np.interp(s,d,P[:,1])],d[-1]
LOOP,LONG=loop()
def turned2(i):q=i*math.tau/N;return np.array([[math.sin(q),math.cos(q)],[math.cos(q),-math.sin(q)]])          # (outward, across) of loop i -> (x, z); loop 0 stands upright
def lamp(M,p,o,r=1.):M.add(*turned([(2.8*r,0),(4.8*r,5),(2.4*r,9.6)],p,o,4),'bulb')
def deck(M):
    n=5
    M.add(*slab(-W,W,-B,B,-30,DECK-7,3),'concrete');M.add(*slab(-W-6,W+6,-B-6,B+6,DECK-9,DECK,2),'concretes')
    for i in range(5):h=DECK*(5-i)/6;a=-B-24*(i+1);M.add(*slab(-STEP,STEP,a-1,a+30,-20,h,1.5),'concretes')
    y,x=B-8,W-8;P=[(-STEP-5,-y),(-x,-y),(-x,y),(x,y),(x,-y),(STEP+5,-y)]
    for a,b in zip(P,P[1:]):
        a,b=np.array(a),np.array(b);L=np.linalg.norm(b-a);m=max(1,round(L/210))
        for h,r in((58,3.),(34,2.)):M.add(*sweep([(*a,DECK+h),(*b,DECK+h)],ring(r,n),up=(0,0,1)),'cream')
        for i in range(m+1):
            if i or tuple(a)==P[0]:c=a+(b-a)*i/m;M.add(*turned([(4.8,-2),(4.8,64)],(*c,DECK),(0,0,1),6),'cream');M.add(*turned([(3,64),(7.6,71),(3,78)],(*c,DECK),(0,0,1),6),'red')
    for s in(-1,1):
        M.add(*sweep([(s*(STEP+5),-y,DECK+58),(s*(STEP+5),-B-122,60)],ring(3,n),up=(1,0,0)),'cream');M.add(*turned([(4.8,-14),(4.8,62)],(s*(STEP+5),-B-122,2),(0,0,1),6),'cream')
def legs(M):
    for s in(-1,1):
        for g in(-1,1):
            top=np.array([g*26,s*TOPY,AXLE-10.]);foot=np.array([g*FOOT,s*LEGY,DECK+14.]);t=unit(foot-top);o=unit(np.cross((0,1.,0),t));L=np.linalg.norm(foot-top);w=lambda u:16+34*min(1,u/420);A=lambda u,v,k=0.:top+t*u+o*v*w(u)+np.array([0,k,0])
            for v in(-1,1):M.add(*sweep([A(-10,v),A(420,v),A(L,v)],box4(15,26),up=o),'red')
            k=13;U=np.linspace(40,L-24,k+1)
            for i in range(k):q=(-1)**i;M.add(*sweep([A(U[i],-q),A(U[i+1],q)],box4(9,8),up=(0,1,0)),'rust')
            for i in range(1,k,2):M.add(*sweep([A(U[i],-1),A(U[i],1)],box4(9,8),up=(0,1,0)),'rust')
            M.add(*slab(g*FOOT-72,g*FOOT+72,s*LEGY-34,s*LEGY+34,DECK-2,DECK+26,3),'red')
            for a in(-58,58):
                for b in(-22,22):M.add(*turned([(6,0),(6,5),(3,7)],(g*FOOT+a,s*LEGY+b,DECK+26),(0,0,1),6),'rust')
        for d,k in((520,14),(1000,12)):          # ties between the two legs of a side
            q=[(lambda top,foot:top+unit(foot-top)*d)(np.array([g*26,s*TOPY,AXLE-10.]),np.array([g*FOOT,s*LEGY,DECK+14.])) for g in(-1,1)];M.add(*sweep(q,box4(k,k),up=(0,0,1)),'red')
        M.add(*slab(-46,46,min(s*(TOPY-13),s*(TOPY+17)),max(s*(TOPY-13),s*(TOPY+17)),AXLE-52,AXLE+34,4),'red');M.add(*turned([(30,0),(30,10),(12,15)],(0,s*(TOPY+17),AXLE),(0,s,0),12),'rust')
    M.add(*slab(-W+60,-W+190,B-130,B-50,DECK-1,DECK+78,4),'red');M.add(*turned([(24,-46),(28,-42),(28,42),(24,46)],(-W+125,B-90,DECK+98),(1,0,0),10),'rust')          # drive
def frame(M,hi=False):deck(M);legs(M)
def frame_lamps(M):
    for s in(-1,1):
        for g in(-1,1):
            top=np.array([g*26,s*TOPY,AXLE-10.]);foot=np.array([g*FOOT,s*LEGY,DECK+14.]);t=unit(foot-top);o=unit(np.cross((0,1.,0),t));L=np.linalg.norm(foot-top)
            for u in np.arange(90,L-60,62):lamp(M,top+t*u+o*g*-(16+34*min(1,u/420))+np.array([0,s*13,0]),(0,s,0),1.25)
def polar(r,a,y):return np.array([r*math.sin(a),y,r*math.cos(a)])
def wheel(M,hi=False):
    k=80
    for s in(-1,1):
        y=s*RIM
        for r,w,h in((R+12,16,11),(R-96,13,10)):M.add(*sweep([polar(r,i*math.tau/k,y) for i in range(k)],box4(w,h),up=(0,1,0),closed=True),'cream')
        for i in range(k):a,b=((R+8,R-92) if i%2 else (R-92,R+8));M.add(*sweep([polar(a,i*math.tau/k,y),polar(b,(i+1)*math.tau/k,y)],box4(6,6),up=(0,1,0),caps=False),'rust')
        for i in range(N):
            a=(i+.5)*math.tau/N;c=i*math.tau/N;D=np.array([math.cos(a),0,-math.sin(a)]);E=np.array([math.cos(c),0,-math.sin(c)])
            M.add(*sweep([polar(70,a,y),polar(R-92,a,y)],box4(18,14),up=D),'cream')          # spoke
            M.add(*sweep([polar(OUT+RO+16,c,y),polar(R+26,c,y)],box4(26,12),up=E),'cream');M.add(*sweep([polar(80,c,y),polar(IN-RI-14,c,y)],box4(30,12),up=E),'cream')
            M.add(*turned([(24,-7),(24,9),(9,13)],polar(R,c,y+s*3),(0,s,0),10),'red')
            # the loop: two rails for the wheels, ties and a beam on the outside
            T=turned2(i);P,L=loop(200);d=np.roll(P,-1,0)-np.roll(P,1,0);d/=np.linalg.norm(d,axis=1)[:,None];O=np.c_[-d[:,1],d[:,0]];O*=np.sign((O*(P-(IN+120,0))).sum(1)[0]);put=lambda q,Y:np.array([(lambda x:(x[0],Y,x[1]))(T@v) for v in q])
            pick=curve(P)
            for off,r,Y in((14,4.6,s*RAIL),(-14,3.8,s*RAIL)):M.add(*sweep(put((P+O*off)[pick],Y),ring(r,4),up=(0,1,0),closed=True),'rust')
            M.add(*sweep(put((P+O*20)[pick],y),box4(13,18),up=(0,1,0),closed=True),'cream')
            for j in range(0,200,7):M.add(*sweep(put([P[j]-O[j]*18,P[j]+O[j]*24],s*(RAIL+10)),box4(5,9),up=(0,1,0),caps=False),'rust')
        M.add(*turned([(150,0),(150,10),(138,16),(60,18),(52,24)],(0,s*(RIM+4),0),(0,s,0),24),'red')
        for i in range(12):M.add(*turned([(8,0),(8,5),(4,8)],polar(122,(i+.5)*math.tau/12,s*(RIM+21)),(0,s,0),6),'cream')
    M.add(*turned([(40,-TOPY-20),(40,TOPY+20)],(0,0,0),(0,1,0),12),'rust')
    for i in range(N):
        for d in(-.13,.13):
            for r in(R+8,R-92):a=(i+.5)*math.tau/N+d;M.add(*sweep([polar(r,a,-RIM),polar(r,a,RIM)],box4(9,9),up=(0,0,1) if abs(math.cos(a))<.9 else (1,0,0),caps=False),'rust')
        c=i*math.tau/N;M.add(*sweep([polar(R,c,-RIM),polar(R,c,RIM)],ring(6,8),up=(0,0,1) if abs(math.cos(c))<.9 else (1,0,0)),'rust')
def curve(P):
    """few points on the straights, more on the bends"""
    n=len(P);d=np.roll(P,-1,0)-P;h=np.unwrap(np.arctan2(d[:,1],d[:,0]));keep=[0];last=h[0]
    for i in range(1,n):
        if abs(h[i]-last)>math.radians(9):keep.append(i);last=h[i]
    return keep
def wheel_lamps(M):
    P,L=loop(200);d=np.roll(P,-1,0)-np.roll(P,1,0);d/=np.linalg.norm(d,axis=1)[:,None];O=np.c_[-d[:,1],d[:,0]];O*=np.sign((O*(P-(IN+120,0))).sum(1)[0])
    for s in(-1,1):
        for i in range(120):lamp(M,polar(R+12,i*math.tau/120,s*(RIM+7)),(0,s,0),1.25)
        for i in range(N):
            T=turned2(i)
            for j in range(4,200,8):x,z=T@(P[j]+O[j]*20);lamp(M,np.array([x,s*(RIM+8),z]),(0,s,0),1.1)
        for i in range(16):lamp(M,polar(98,i*math.tau/16,s*(RIM+21)),(0,s,0),1.2)
X_,Y_=62.,52.
def cabin(M,mat,top,floor):
    """pan with seats facing each other, cage of bars, flat roof"""
    b=floor;M.add(*slab(-X_,X_,-Y_,Y_,b-5,b,1.5),'rust')
    for x,X,y,Y in((-X_,X_,-Y_-1,-Y_+3),(-X_,X_,Y_-3,Y_+1),(-X_-1,-X_+3,-Y_,Y_),(X_-3,X_+1,-Y_,Y_)):M.add(*slab(x,X,y,Y,b-3,b+42,1),mat)
    for x in(-X_,X_):
        for y in(-Y_,Y_):M.add(*sweep([(x*.985,y*.985,b),(x*.985,y*.985,top)],box4(6,6),up=(1,0,0),caps=False),mat)
    for z in(b+44,top-3):
        for x in(-X_,X_):M.add(*sweep([(x,-Y_-2,z),(x,Y_+2,z)],box4(6,7),up=(0,0,1)),mat)
        for y in(-Y_,Y_):M.add(*sweep([(-X_-2,y,z),(X_+2,y,z)],box4(6,7),up=(0,0,1)),mat)
    for y in(-Y_,Y_):
        for x in np.linspace(-X_,X_,8)[1:-1]:M.add(*sweep([(x,y,b+44),(x,y,b+72)],box4(2.4,2.4),up=(1,0,0),caps=False),'rust')
        M.add(*sweep([(-X_,y,b+72),(X_,y,b+72)],box4(3.4,3.4),up=(0,0,1),caps=False),'rust')
    M.add(*slab(-X_-7,X_+7,-Y_-6,Y_+6,top,top+5,2),mat);M.add(*slab(-X_+12,X_-12,-Y_+12,Y_-12,top+5,top+10,2),mat)
    for s in(-1,1):M.add(*slab(min(s*(X_-4),s*(X_-34)),max(s*(X_-4),s*(X_-34)),-Y_+4,Y_-4,b+20,b+26,1.5),'leather');M.add(*slab(min(s*(X_-4),s*(X_-9)),max(s*(X_-4),s*(X_-9)),-Y_+4,Y_-4,b+27,b+54,1.5),'leather');M.add(*slab(min(s*(X_-6),s*(X_-32)),max(s*(X_-6),s*(X_-32)),-Y_+8,Y_-8,b,b+20,1),'rust')
def fixed(M,hi=False):
    cabin(M,'red',-50,-HANG+5)
    for y in(-34,34):M.add(*sweep([(0,y,6),(0,y,-42)],box4(16,7),up=(1,0,0)),'red')
    M.add(*turned([(13,-44),(13,44)],(0,0,0),(0,1,0),8),'rust')
ROLL=150.          # floor of a rolling car below its wheels
def roll(M,hi=False):
    cabin(M,'cream',-28,-ROLL+5);M.add(*slab(-34,34,-RAIL+6,RAIL-6,-16,-6,2),'rust')
    for x in(-24,24):
        M.add(*sweep([(x,-RAIL,0),(x,RAIL,0)],ring(3.4,6),up=(0,0,1)),'rust')
        for s in(-1,1):M.add(*turned([(7,-5),(9.6,-4),(9.6,4),(7,5)],(x,s*RAIL,0),(0,1,0),10),'black');M.add(*sweep([(x,s*(RAIL-14),2),(x,s*(RAIL-14),-24)],box4(8,5),up=(1,0,0)),'rust')
PIVOTS=[polar(R,i*math.tau/N,0.) for i in range(N)]
SHEETS=['cw_frame','cw_wheel','cw_fixed','cw_roll']
def objects(sheet,hi):
    import bake as B
    M=Mesh();M.k=1;dict(cw_frame=frame,cw_wheel=wheel,cw_fixed=fixed,cw_roll=roll)[sheet](M);return [B.objects(sheet+'m',M,(0,))]
# ---- how it moves
ROUND,TURNS,SOFT,REST=46.,2,6.,6.;G=686.
def run(dt=.005,keep=20,pull=.8,drag=.45,swing=.3):
    """times, angle of the wheel, and for each rolling car its place (outward and across, turned into x and z) and the swing of the cabin"""
    A=ROUND*TURNS+SOFT;end=A+REST;t=np.arange(0,end+dt/2,dt);v=math.tau/ROUND;w=v*np.clip(t/SOFT,0,1)*np.clip((A-t)/SOFT,0,1);a=np.cumsum(w)*dt;a*=TURNS*math.tau/a[-1];n=len(LOOP);step=LONG/n;out=[]
    for i in range(N):
        P=LOOP@turned2(i).T;T=np.roll(P,-1,0)-np.roll(P,1,0);T/=np.linalg.norm(T,axis=1)[:,None];s=np.argmin(P[:,1])*step;ds=0.;f=df=0.;S=[];F=[];ph=np.exp(1j*0);old=0.
        for j,b in enumerate(a):
            e=s/step;k=int(e)%n;u=e-int(e);tx,tz=T[k]*(1-u)+T[(k+1)%n]*u;g=(tx*math.sin(b)-tz*math.cos(b))*G;c=drag+(1.1 if t[j]>A-2 else 0);acc=pull*g-c*ds;ds+=acc*dt;s=(s+ds*dt)%LONG
            wx=tx*math.cos(b)+tz*math.sin(b);wz=-tx*math.sin(b)+tz*math.cos(b);L=120.;ddf=(-(G+acc*wz)*math.sin(f)-acc*wx*math.cos(f))/L*swing-.9*df;df+=ddf*dt;f+=df*dt
            if j%keep==0:S.append(s);F.append(f)
        S=np.array(S);e=S/step;k=e.astype(int)%n;u=(e-e.astype(int))[:,None];out.append((P[k]*(1-u)+P[(k+1)%n]*u,np.array(F)))
    return t[::keep],a[::keep],out
if __name__=='__main__':
    t,a,cars=run();print('seconds',t[-1],'height',AXLE+R+20)
    V=[np.linalg.norm(np.diff(p,axis=0),axis=1)/(t[1]-t[0]) for p,_ in cars];print('fastest along the rails, m/s',[round(v.max()/70,1) for v in V],'widest swing, degrees',[round(math.degrees(abs(f).max())) for _,f in cars],'left over at the end',[round(float(np.linalg.norm(p[-1]-p[0])),1) for p,_ in cars])
    def corners(top,low):return np.array([(x,z) for x in np.linspace(-X_-7,X_+7,5) for z in np.linspace(low,top,6)])
    def world(p,b):return np.array([p[0]*math.cos(b)+p[1]*math.sin(b),-p[0]*math.sin(b)+p[1]*math.cos(b)])
    def rot(q,f):c,s=math.cos(f),math.sin(f);return np.c_[q[:,0]*c+q[:,1]*s,-q[:,0]*s+q[:,1]*c]
    Cr,Cf=corners(-18,-ROLL),corners(-40,-HANG);hub=near=rim=1e9;apart=lambda a,b:max((lambda n:max((b@n).min()-(a@n).max(),(a@n).min()-(b@n).max()))(np.array(n)) for n in((1,0),(0,1),(.7071,.7071),(.7071,-.7071)))
    for j in range(0,len(t),3):
        r=[world(p[j],a[j])+rot(Cr,f[j]) for p,f in cars];q=[world((v[0],v[2]),a[j])+Cf for v in PIVOTS];hub=min(hub,min(np.linalg.norm(x,axis=1).min() for x in r))
        for x in range(N):
            near=min(near,apart(r[x],r[(x+1)%N]));rim=min(rim,min(apart(r[x],y) for y in q))
    print('rolling car to the middle of the axle',round(hub),'| two rolling cars apart',round(near),'| rolling and fixed car apart',round(rim))
    for nm,fn in(('frame',frame),('frame lamps',frame_lamps),('wheel',wheel),('wheel lamps',wheel_lamps),('fixed',fixed),('roll',roll)):M=Mesh();M.k=1;fn(M);v=np.array(M.v);print(nm,sum(len(f)-2 for f in M.f),v.min(0).round(),v.max(0).round())
