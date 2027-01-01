"""The carousel: Nuka-World's own, enlarged, with sixteen Giddyup Buttercups that go up and down, bulbs and a ticket machine.  Everything of
the game's is read from the player's archives while building.  python rides-kit/export_caro.py"""
import sys
sys.dont_write_bytecode=True
from nifkit import *
import vanilla,buttercup,neon as N_
from drop import bulb
from ship import Mesh,sweep,ring,turned
K,SINK=1.3,20.;TOY,LIFT,PIERCE=1.9,20.,3.;FLOOR=56*K-SINK;EAVE=290*K-SINK
PLACES=[(363*K,i*45.,(i%2)*2) for i in range(8)]+[(229*K,i*45.+22.5,1+(i%2)*2) for i in range(8)]          # radius, angle, which group goes up
ROUND,TURNS,SOFT=26.,3,6.;UP,BEAT=11.,5.25
def big(g):return ((g[0]-(4,-1,0))*K-(0,0,SINK),*g[1:])
def bare(g):
    """without the game's own poles: ours carry more horses"""
    P=g[0];_,w=np.unique(P.round(1),axis=0,return_inverse=True);w=w.ravel();p=np.arange(w.max()+1)
    def f(a):
        while p[a]!=a:p[a]=p[p[a]];a=p[a]
        return a
    for a,b,c in w.reshape(-1,3):x=f(a);p[f(b)]=x;p[f(c)]=x
    r=np.array([f(a) for a in w]);keep=np.ones(len(P),bool)
    for k in np.unique(r):
        s=np.ptp(P[r==k],axis=0)
        if s[2]>20 and max(s[:2])<60:keep[r==k]=False
    return tuple(a[keep] for a in g)
def drum(m,r,z,Z,n=12):
    a=math.pi/n;x,w=r*math.cos(a),r*math.sin(a)
    for i in range(n//2):q=i*math.tau/n;c,s=math.cos(q),math.sin(q);h=box(-x,x,-w,w,z,Z);m.hit(np.c_[h[:,0]*c-h[:,1]*s,h[:,0]*s+h[:,1]*c,h[:,2]])
# The bands of bulbs painted on the vanilla hoops and round its column are dark.  The game has the same band switched on, with four bulbs to a picture:
# those shapes take that material, and their picture is laid anew so that the bulbs stay round.
STRIPS=('dlc04ridecarousel01base_15','dlc04ridecarousel01spin_21');LIT='Materials\\DLC04\\SetDressing\\Signage\\dlc04lightingstrip01.bgsm'
def lit(g):
    uv=g[1].copy();lo,hi=uv[:,1].min(),uv[:,1].max();uv[:,1]=.02+.96*(uv[:,1]-lo)/(hi-lo);uv[:,0]*=4;return (g[0],uv,*g[2:])
def outside(P):
    """how far out the surface is, looked at from outside at an angle and a height; None where there is a gap"""
    T=P.reshape(-1,3,3);e,f=T[:,1]-T[:,0],T[:,2]-T[:,0]
    def ray(a,z):
        d=np.array([-math.cos(a),-math.sin(a),0]);o=np.array([900*math.cos(a),900*math.sin(a),z]);h=np.cross(d,f);q=(e*h).sum(1);ok=abs(q)>1e-6;w=np.where(ok,1/np.where(ok,q,1),0);s=o-T[:,0];u=(s*h).sum(1)*w;c=np.cross(s,e);v=(c@d)*w;t=(f*c).sum(1)*w;k=ok&(u>=-1e-4)&(v>=-1e-4)&(u+v<=1.0001)&(t>0);return 900-t[k].min() if k.any() else None
    return ray
def canopy(P,n=24):
    """striped tent over the ring: it sags between its ribs, a scalloped edge hangs outside"""
    ray=outside(P);zs=np.arange(300,600,1.);hit=[ray(.03,z) for z in zs];rim=max(z for z,h in zip(zs,hit) if h);R=max(h for h in hit if h);low=rim-1;peak=low+205
    A={k:([],[],[],[]) for k in('cloth','canvas')};W=math.tau/n;S=np.linspace(0,1,7)
    def at(i,u,s):          # u across the gore, s from the edge to the top
        a=(i+u)*W;r=(R+7)*(1-s)+30*s;z=low+3+(peak-low)*(s**1.12);z-=26*math.sin(math.pi*s)**.8*(.35+.65*math.sin(math.pi*u));return np.array([r*math.cos(a),r*math.sin(a),z])
    def face(k,q,uv,back=True):
        q=np.array(q);N=np.cross(q[1]-q[0],q[2]-q[0]);N/=np.linalg.norm(N);uv=np.array(uv);T=q[1]-q[0];T/=np.linalg.norm(T);B=np.cross(N,T)
        for o,sg in(((0,1,2),1),)+((((0,2,1),-1),) if back else ()):A[k][0].extend(q[list(o)]);A[k][1].extend(uv[list(o)]);A[k][2].extend([N*sg]*3);A[k][3].extend([T]*3)
    for i in range(n):
        k='cloth' if i%2 else 'canvas';U=np.linspace(0,1,4);L=R*1.15
        for s,t in zip(S,S[1:]):
            for u,v in zip(U,U[1:]):
                a,b,c,d=at(i,u,s),at(i,v,s),at(i,v,t),at(i,u,t);w=lambda u,s:(i*.37+(u-.5)*R*(1-s)*W/340,-s*L/340);face(k,(a,b,c),(w(u,s),w(v,s),w(v,t)));face(k,(a,c,d),(w(u,s),w(v,t),w(u,t)))
        U=np.linspace(0,1,7);edge=lambda u,z:(lambda a:np.array([(R+7.5)*math.cos(a),(R+7.5)*math.sin(a),z]))((i+u)*W);drop=lambda u:low+3-20-24*math.sin(math.pi*u)
        for u,v in zip(U,U[1:]):
            a,b,c,d=edge(u,low+3),edge(v,low+3),edge(v,drop(v)),edge(u,drop(u));w=lambda u,z:(i*.37+u*R*W/340,(low-z)/340);q=((a,d,c),(w(u,a[2]),w(u,d[2]),w(v,c[2]))),((a,c,b),(w(u,a[2]),w(v,c[2]),w(v,b[2])));[face(k,*x) for x in q]
    tent={}
    for k,(p,u,N,T) in A.items():
        p,u,N,T=map(lambda x:np.array(x,float),(p,u,N,T))
        if k:          # soft: neighbours on the cloth share a normal
            key=np.c_[p.round(1),np.sign(N[:,2:3])*(abs(N[:,2:3])>.3)];_,j=np.unique(key,axis=0,return_inverse=True);j=j.ravel();s=np.zeros((j.max()+1,3));np.add.at(s,j,N);N=s[j]/np.maximum(np.linalg.norm(s[j],axis=1),1e-6)[:,None]
        T=T-N*(T*N).sum(1)[:,None];T/=np.maximum(np.linalg.norm(T,axis=1),1e-6)[:,None];tent[k]=(p,u,N,T,np.cross(N,T))
    F_={'gold':Mesh(),'wood':Mesh()};top=np.array([0,0,peak]);F_['gold'].add(*turned([(34,-10),(36,0),(26,10),(9,16),(9,40),(20,48),(26,62),(20,76),(6,86),(2.5,120)],top,(0,0,1),10),'gold')
    for i in range(0,n,1):F_['wood'].add(*sweep([at(i,0,s)-(0,0,5) for s in S],[(-3,-2.5),(3,-2.5),(3,2.5),(-3,2.5)],up=(0,0,1)),'wood')
    return tent,{k:soup(v.v,v.f,240.) for k,v in F_.items()}
def shine(m,tent,turn):
    """neon round the sign band, up the tent, round the turning floor and the drum; coloured bulbs along the other ribs"""
    from coasterwheel import lamp as small
    P=np.concatenate([g[0] for g in tent.values()]);R_=np.hypot(P[:,0],P[:,1]).max();top=P[:,2].max();low=P[:,2].min();Z,Y,L=Mesh(),Mesh(),Mesh();six=N_.ROUND;up=(0,0,1)
    def hoop(M,r,z,c,w,e=8):
        for i,q in enumerate(c):N_.tube(M,[(r*math.cos(t),r*math.sin(t),z) for t in np.linspace((i+.01)*math.tau/len(c),(i+.99)*math.tau/len(c),e+1)],q,w,up=up)
    band={w:{n.rsplit('_',1)[1]:[big(g)[0][q] for q in N_.pieces(g[0])] for n,_,_,g in vanilla.read('dlc04ridecarousel01'+w) if n[-2:]!='_4'} for w in('base','spin')};wide=lambda k,w,r,z0,z1:[q for q in band[k][w] if r<np.hypot(*q[:,:2].T).max()<r+20 and z0<N_.middle(q)[2]<z1]
    hoop(Z,R_+2.5,top-206,six*2,3.8)          # the upper edge of the scallops
    lower=min(wide('base','11',535,300,400),key=lambda q:q[:,2].mean());N_.along(Z,N_.edge(lower,N_.low),('gold','red')*6,3.8)          # the hoop under the letters
    rib=lambda a,t,h:(lambda r:np.array([r*math.cos(a),r*math.sin(a),top-205*(1-t**1.12)-9*math.sin(math.pi*t)**.8+h]))(R_*(1-t)+30*t)
    for i in range(24):
        a=i*math.tau/24
        if i%2:N_.tube(Z,[rib(a,t,4) for t in np.linspace(.03,.94,8)],six[i//2%6],3.2,up=up)
        else:
            for t in np.linspace(.06,.9,8):small(L,rib(a,t,0),(0,0,1.),1.2)
    N_.along(Y,N_.edge(wide('spin','11',555,0,40)[0],lambda r,z:np.where(r>r.max()-4,z,-1e9)),('blue','violet','pink')*4,3.4)          # the edge of the floor turns with the horses
    ray=outside(np.concatenate([big(g)[0] for n,_,_,g in vanilla.read('dlc04ridecarousel01spin') if n[-3:] in('_11','_21') or n[-2:]=='_7']))
    def drum(a,z):          # braces that cross the view do not count
        return next((r for b in(0,.04,-.04,.09,-.09,.14,-.14) for r in[ray(a+b,z)] if r and r<190),176.)
    for i in range(12):a=(i+.5)*math.tau/12;N_.tube(Y,[((drum(a,z)+2)*math.cos(a),(drum(a,z)+2)*math.sin(a),z) for z in(74.,110.,150.,200.,250.,290.,322.)],six[i%6],3.,up=(1,0,0))
    N_.along(Y,N_.edge(wide('spin','7',405,340,365)[0],lambda r,z:r-z*.01),('pink','gold','green','blue')*3,3.)          # the wheel under the roof, over the horses
    N_.put(m,'Neon',Z,L);N_.put(m,'FloorNeon',Y,None,turn)
    for i in range(4):a=(i+.5)*math.tau/4;m.light((640*math.cos(a),640*math.sin(a),430),None,106)
if __name__=='__main__':
    m=Model('ride_carousel','P1NRC_Carousel');turn=[]
    for word,into in(('dlc04ridecarousel01base',None),('dlc04_sign_carousel01_on',None),('dlc04ridecarousel01spin',turn)):
        for name,mat,alpha,g in vanilla.read(word):
            if name in('dlc04ridecarousel01base_4','dlc04ridecarousel01spin_4'):continue          # torn trim that hangs into the view; their six horses
            if name in STRIPS:g,mat=lit(g),LIT
            m.shape(name,big(bare(g) if name=='dlc04ridecarousel01spin_7' else g),mat.lower(),into,alpha=alpha)
    drum(m,488*K,-60,26*K-SINK);drum(m,431*K,-59,FLOOR);drum(m,139*K,FLOOR+1,EAVE,8);m.booth(170,-489*K-26)
    top=[big(g) for n,_,_,g in vanilla.read('dlc04ridecarousel01base') if n[-2:]!='_4'];tent,ribs=canopy(np.concatenate([g[0] for g in top]))
    for k,g in tent.items():m.shape('Tent_'+k,g,'tile_'+k)
    for k,g in ribs.items():m.shape('TentFrame_'+k,g,'tile_'+k)
    shine(m,tent,turn)
    [m.light((430*math.cos(a),430*math.sin(a),EAVE-70),None,106) for a in np.arange(6)*math.tau/6]
    pole=soup(*(lambda q:(q.v,q.f))((lambda M:(M.add(*sweep([(0,0,FLOOR-2),(0,0,EAVE+6)],ring(4.6,8),up=(1,0,0)),'gold'),M.add(*turned([(12,0),(12,3),(6,9)],(0,0,FLOOR),(0,0,1),8),'gold'),M)[2])(Mesh())),240.);poles=[];group=[[] for _ in range(4)];toy=[buttercup.horse(TOY,(-PIERCE*TOY,0,LIFT),k%8,k>7) for k in range(16)]
    for k,(R,a,g) in enumerate(PLACES):q=math.radians(a);p=np.array([R*math.cos(q),R*math.sin(q),FLOOR]);poles.append(shift(pole,(p[0],p[1],0)));group[g].append((q,p,toy[k]))
    m.shape('Poles',merge(*poles),'tile_gold',turn);seat=0
    for g,row in enumerate(group):
        kids=[];[m.shape(f'Horses{g}'+('Eyes' if 'eye' in mat else ''),merge(*[shift(spin(h[mat],q+math.pi/2),p) for q,p,h in row]),mat,kids) for mat in toy[0]]
        for q,p,_ in row:m.seat(f'Seat{seat}',p+(-14*math.sin(q),14*math.cos(q),LIFT+46*TOY+62),(-math.sin(q),math.cos(q),0),kids);seat+=1
        m.mover(f'Caro_Horse{g}',(0,0,0),kids,turn)
    m.mover('Caro_Turn',(0,0,0),turn);A=ROUND*TURNS+SOFT;t=np.r_[np.arange(0,A,.1),A];a=easing(TURNS*math.tau,A,SOFT)(t);a[-1]=TURNS*math.tau;soft=np.clip(t/SOFT,0,1)*np.clip((A-t)/SOFT,0,1);soft=soft*soft*(3-2*soft)
    m.sequence('Go',A,{'Caro_Turn':dict(axis='Z',turn=(t,a))}|{f'Caro_Horse{g}':dict(move=(t,np.c_[0*t,0*t,UP*soft*np.sin(t*math.tau/BEAT+g*math.pi/2)])) for g in range(4)});m.sequence('Rest',.1,{});m.write(seconds=A,seats=seat)
