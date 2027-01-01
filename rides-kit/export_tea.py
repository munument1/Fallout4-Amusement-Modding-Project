"""The teacups of Kiddie Kingdom: Nuka-World's own models, read from the player's archives while building and set up as they stand in the park.
Three turns on top of one another, as in the real ride: the floor, three plates on it, and every cup about its own middle.
python rides-kit/export_tea.py"""
import sys
sys.dont_write_bytecode=True
from nifkit import *
import vanilla,neon as N_
from export_caro import drum
from ship import Mesh
from neon import pieces,middle,edge,along
SINK=118.;GROUND=-60.;PLATE=7.          # the park's ride stands in a pit: here the pit's wall goes down to GROUND
MAIN=142.08;PLATES=[('01',(145.99,-403.32,149.67)),('02',(145.99,404.35,149.62)),('03',(-425.05,0.,148.61))]          # where the map puts them, from the middle of the fixed part
ROUND,SOFT=62.,7.;TURNS,BACK=4,-7;CUPS=(8,-9,10,-8,9,-10,8,-9,10)          # whole turns, so that every seat comes back to where it began
def take(g,w):return tuple(a[w] for a in g)
def cut(g,z):
    """what lies above z"""
    A=[a.reshape(-1,3,a.shape[1]) for a in g];out=[[] for _ in A]
    for i in range(len(A[0])):
        h=A[0][i][:,2]-z
        if (h>=0).all():q=np.eye(3)
        elif (h<=0).all():continue
        else:
            q=[]
            for j in range(3):
                k=(j+1)%3
                if h[j]>=0:q.append(np.eye(3)[j])
                if (h[j]>=0)!=(h[k]>=0):t=h[j]/(h[j]-h[k]);q.append(np.eye(3)[j]*(1-t)+np.eye(3)[k]*t)
        for j in range(1,len(q)-1):
            for o,a in zip(out,A):o.append(np.array([q[0],q[j],q[j+1]])@a[i])
    return tuple(np.concatenate(o) for o in out)
def doors(P,c):
    """the side on which a cup is open: no bench between 42 and 50 from its middle"""
    T=P.reshape(-1,3,3);o=[]
    for a in range(0,360,10):
        x=c[:2]+46*np.array([math.cos(math.radians(a)),math.sin(math.radians(a))]);A,B,D=T[:,0,:2],T[:,1,:2],T[:,2,:2];d=(B[:,0]-A[:,0])*(D[:,1]-A[:,1])-(B[:,1]-A[:,1])*(D[:,0]-A[:,0]);ok=abs(d)>1e-6;d=np.where(ok,d,1);u=((x[0]-A[:,0])*(D[:,1]-A[:,1])-(x[1]-A[:,1])*(D[:,0]-A[:,0]))/d;v=((B[:,0]-A[:,0])*(x[1]-A[:,1])-(B[:,1]-A[:,1])*(x[0]-A[:,0]))/d;i=ok&(u>=0)&(v>=0)&(u+v<=1);z=T[i,0,2]+u[i]*(T[i,1,2]-T[i,0,2])+v[i]*(T[i,2,2]-T[i,0,2])
        if not ((z>66)&(z<78)).any():o.append(math.radians(a))
    return math.atan2(sum(map(math.sin,o)),sum(map(math.cos,o))),len(o)*10
def steady(t,turns):
    a=easing(turns*math.tau,ROUND,SOFT)(t);a[-1]=turns*math.tau;return t,a
def light(m,floor,z0):
    """neon that lies on the hoops of the model: both bands of the roof, the wheel under it, the edge of the pit, the floor that turns, and up the column"""
    Z,Y=Mesh(),Mesh();six=N_.ROUND;P={n.rsplit('_',1)[1]:g[0]-(0,0,SINK) for n,_,_,g in vanilla.read('dlc04rideteacupsstatic01')};P={k:[v[q] for q in pieces(v)] for k,v in P.items()}
    roof=sorted((q for q in P['8'] if q[:,2].min()>300),key=lambda q:q[:,2].mean());assert len(roof)==2
    for q,c in zip(roof,(six*2,('pink','blue','gold')*4)):along(Z,edge(q,N_.low),c,3.6)
    wheel=min((q for q in P['4'] if np.hypot(*q[:,:2].T).max()>350),key=lambda q:q[:,2].mean());along(Z,edge(wheel,lambda r,z:r-z*.01),('violet','pink','blue','green')*2,3.)          # its lower outer corner
    along(Z,edge(max(P['22'],key=len),N_.low),six*3,3.)
    post=next(q for q in P['19'] if q[:,2].min()<60);lo,hi=post[post[:,2]<60],post[post[:,2]>300];A=lambda q:np.arctan2(q[:,1],q[:,0])
    for i in range(8):
        a=-math.pi+(i+.5)*math.tau/8;d=lambda q:abs((A(q)-a+math.pi)%math.tau-math.pi);p=lo[d(lo).argmin()];a=math.atan2(p[1],p[0]);q=hi[d(hi).argmin()];o=np.array([math.cos(a),math.sin(a),0]);N_.tube(Z,[p+(q-p)*.16+o*2,p+(q-p)*.97+o*2],six[i%6],2.8,up=(1,0,0))
    N_.put(m,'Neon',Z);disc=next(g for _,mat,_,g in vanilla.read('dlc04rideteacupsdiscmain01') if 'painted' in mat.lower());along(Y,edge(disc[0],lambda r,z:z*9+r,1.),six*3,3.2);N_.put(m,'FloorNeon',Y,None,floor,move=(0,0,z0))
def plates(m,plate,g,at):
    Y=Mesh();along(Y,edge(max((g[w] for w in pieces(g)),key=len),lambda r,z:z*9+r,1.),('gold','pink','blue')*3,3.);N_.put(m,'PlateNeon',Y,None,plate,move=at)
if __name__=='__main__':
    m=Model('ride_teacups','P1NRC_Teacups');fixed=[]
    for name,mat,alpha,g in vanilla.read('dlc04rideteacupsstatic01'):g=cut(shift(g,(0,0,-SINK)),GROUND);fixed.append(g[0]);m.shape(name,g,mat.lower(),alpha=alpha)
    F=np.concatenate(fixed);r=np.hypot(F[:,0],F[:,1]);rim=F[r>740];print('fixed: wall top',rim[rim[:,2]<100][:,2].max().round(1),'roof from',F[(r>400)&(F[:,2]>200)][:,2].min().round(1),'radius',r[F[:,2]>200].max().round())
    floor=[];z0=MAIN-SINK
    for name,mat,alpha,g in vanilla.read('dlc04rideteacupsdiscmain01'):m.shape(name,g,mat.lower(),floor,(0,0,z0),alpha)
    seat=0;spins={};cupno=0
    for j,(w,at) in enumerate(PLATES):
        at=np.array(at)-(0,0,MAIN);plate=[];L=vanilla.read('dlc04rideteacupsdisccups'+w);every=np.concatenate([g[0] for _,_,_,g in L]);mids=[]
        for n,mat,_,g in L:
            if 'metaltrim01' in mat.lower():mids+=[middle(g[0][q]) for q in pieces(g[0]) if max(np.ptp(g[0][q],axis=0)[:2])<15 and np.ptp(g[0][q],axis=0)[2]<1]
        assert len(mids)==3,mids;cups=[[] for _ in mids]
        for n,mat,alpha,g in L:
            keep=np.zeros(len(g[0]),bool);to=[keep.copy() for _ in mids]
            for q in pieces(g[0]):
                c=middle(g[0][q])
                if np.hypot(*c[:2])<30:keep|=q
                else:to[int(np.argmin([np.hypot(*(c-k)[:2]) for k in mids]))]|=q
            if keep.any():m.shape(n,take(g,keep),mat.lower(),plate,at+(0,0,z0),alpha)
            if 'paintedmetal' in mat.lower():plates(m,plate,take(g,keep)[0],at+(0,0,z0))
            for k,q in enumerate(to):
                if q.any():m.shape(f'{n}_cup{k}',shift(take(g,q),-mids[k]),mat.lower(),cups[k],at+mids[k]+(0,0,z0),alpha)
        for k,c in enumerate(mids):
            a,wide=doors(every,c);print('cup',w,k,'open to',round(math.degrees(a)),'over',wide,'radius of its plate',round(max(np.hypot(*(x[0][:,:2]).T).max() for x in [(shift(take(g,q),-c)[0],) for _,_,_,g in L for q in pieces(g[0]) if np.hypot(*(middle(g[0][q])-c)[:2])<80])))
            for s in(-1,1):b=a+math.pi+s*math.radians(52);m.seat(f'Seat{seat}',(46*math.cos(b),46*math.sin(b),72-c[2]+60),(-math.cos(b),-math.sin(b),0),cups[k]);seat+=1
            nm=f'Tea_Cup{cupno}';m.mover(nm,c,cups[k],plate);spins[nm]=CUPS[cupno];cupno+=1
        nm=f'Tea_Plate{j}';m.mover(nm,at,plate,floor);spins[nm]=BACK
    m.mover('Tea_Floor',(0,0,z0),floor);spins['Tea_Floor']=TURNS
    light(m,floor,z0)
    drum(m,766,-60,z0+PLATE);drum(m,150,z0+PLATE+1,700,8);m.booth(0,-880.)
    for a in np.arange(6)*math.tau/6:m.light((470*math.cos(a),470*math.sin(a),330),None,106)
    t=np.r_[np.arange(0,ROUND,.1),ROUND];m.sequence('Go',ROUND,{k:dict(axis='Z',turn=steady(t,v)) for k,v in spins.items()});m.sequence('Rest',.1,{});m.write(seconds=ROUND,seats=seat)
