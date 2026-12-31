"""Course logic on the measured Nuka-World rails: put pieces end to end, check the joints, run the cart by energy, close the loop.
Frame of a piece: starts at the origin heading -X, Z up. A pose is (R, p); R's columns are the piece's axes in the world."""
import numpy as np,itertools,math
LEN=1024.
def arc(yaw=0.,pitch=0.,n=1):
    """End pose of a constant-curvature piece (yaw + turns towards +Y, pitch + climbs) after the fraction n."""
    w=np.radians([0,pitch,-yaw])*n                                 # rotation vector in the piece frame
    a=np.linalg.norm(w);K=np.array([[0,-w[2],w[1]],[w[2],0,-w[0]],[-w[1],w[0],0]]);d=np.array([-1.,0,0])*LEN*n
    if a<1e-9:return np.eye(3),d
    R=np.eye(3)+math.sin(a)/a*K+(1-math.cos(a))/a**2*K@K;V=np.eye(3)+(1-math.cos(a))/a**2*K+(a-math.sin(a))/a**3*K@K
    return R,V@d
A,B=12.0,31.8                                                      # measured from the vertices, see check_measured
PIECES=dict(straight=(0,0),turn01=(A,0),turn02=(B,0),turn03=(-A,0),turn04=(-B,0),up01=(0,A),up02=(0,B),down01=(0,-A),down02=(0,-B))
END={k:arc(*v) for k,v in PIECES.items()}
def mul(a,b):return a[0]@b[0],a[0]@b[1]+a[1]
def inv(a):return a[0].T,-a[0].T@a[1]
def lay(names,at=(np.eye(3),np.zeros(3))):
    out=[]
    for n in names:out.append((n,at));at=mul(at,END[n])
    return out,at
def rot(R):return np.degrees(np.arccos(np.clip((np.trace(R)-1)/2,-1,1)))
def check(placed,station,tol=12.,deg=4.):
    """placed: {id:(name,pose)} in any order. Follow the rails from the station's exit; say why a train may not leave."""
    order=[station];left=set(placed)-{station}
    while True:
        n,p=placed[order[-1]];end=mul(p,END[n])
        fit=[i for i in left|{station} if i!=order[-1] and np.linalg.norm(placed[i][1][1]-end[1])<=tol and rot(placed[i][1][0].T@end[0])<=deg]
        near=min(((float(np.linalg.norm(placed[i][1][1]-end[1])),i) for i in left|{station} if i!=order[-1]),key=lambda q:q[0],default=(None,None))
        if len(fit)>1:return dict(ok=False,why='two rails start here',at=order[-1],rails=fit,order=order)
        if not fit:return dict(ok=False,why='open end',at=order[-1],nearest=near,order=order,end=end)
        if fit[0]==station:return dict(ok=not left,why='closed' if not left else 'closed, but some rails are not on the course',unused=sorted(left),order=order)
        order.append(fit[0]);left.remove(fit[0])
G=9.81*70                                                          # game units per second squared
def run(names,poses,lift=(),brake=(),v0=60.,chain=170.,mu=.012,drag=2.2e-5,stop=340.,step=.35,ds=8.):
    """Speed from height: v dv/ds = -g sin(pitch) - friction - drag. Chain rails hold a least speed, brake rails slow down.
    Returns SplineTranslateTo legs (one speed each, about `step` seconds long) and what limits the course."""
    s=0;v=v0;prof=[];stall=None
    for i,(n,p) in enumerate(zip(names,poses)):
        for k in range(int(LEN/ds)):
            R,q=mul(p,arc(*PIECES[n],n=(k+.5)*ds/LEN));f=R@[-1,0,0];a=-G*f[2]-mu*G*math.hypot(f[0],f[1])-drag*v*v
            if i in brake:a-=stop
            v2=v*v+2*a*ds;v=math.sqrt(max(v2,0.))
            if i in lift:v=max(v,chain)
            if i in brake:v=max(v,60.)
            if v<25 and stall is None:stall=(i,n);
            v=max(v,25.);prof.append((i,s,v,q,f,R));s+=ds
    legs=[];t=0;at=0
    for j,(i,s_,v_,q,f,R) in enumerate(prof):
        t+=ds/v_
        if t>=step or j==len(prof)-1:legs.append((q,R,(prof[j][1]-prof[at][1])/max(t,1e-6),t));t=0;at=j
    vs=np.array([x[2] for x in prof]);sp=np.array([l[2] for l in legs[:-1]]);curv=max(math.radians(math.hypot(*PIECES[n]))/LEN*vs[[x[0]==i for x in prof]].max()**2/G for i,n in enumerate(names))
    return dict(stall=stall,legs=legs,length=s,seconds=float(sum(ds/x[2] for x in prof)),top=float(vs.max()),jump=float(np.abs(np.diff(sp)).max()),side_g=float(curv),speed=vs,z=np.array([x[3][2] for x in prof]))
def line(names,poses,per=5):
    return np.array([mul(p,arc(*PIECES[n],n=k/per))[1] for n,p in zip(names,poses) for k in range(per)])
def crash(new,old,side=170.,over=210.,skip=6):
    """Do two stretches of rail run through each other? Neighbours along the course do not count."""
    allp=np.concatenate([old,new]);L=len(allp);d=new[:,None]-allp[None];hit=(np.hypot(d[...,0],d[...,1])<side)&(np.abs(d[...,2])<over)
    i=np.arange(len(new))[:,None]+len(old);j=np.arange(L)[None];gap=np.abs(i-j);gap=np.minimum(gap,L-gap);return bool((hit&(gap>skip)).any())
def close(start,goal,maxturn=12,keep=1,most=26,old=None,floor=None):
    """Rails from an open end back to the station: turn, run, turn, run, turn; hills inside the runs carry the height.
    Whole pieces never fit exactly, so bend() then spreads the rest over the joints of the added rails."""
    rel=mul(inv(start),goal);yaw=lambda R:math.degrees(math.atan2(R[1,0],R[0,0]));want=yaw(rel[0])
    blocks=[]
    for sgn in(1,-1):
        for a in range(0,maxturn):
            for b in range(0,4):
                if a+b and a*B+b*A<=300:blocks.append((sgn*(a*B+b*A),['turn02' if sgn>0 else 'turn04']*a+['turn01' if sgn>0 else 'turn03']*b))
    blocks=[(0,[])]+blocks;ends=[lay(b)[1] for _,b in blocks]
    hills=[(0,[],0.)]+[(1,h,0) for h in(['up01','down01'],['down01','up01'],['up02','down02'],['down02','up02'])];dz=rel[1][2];plan=[]
    H=[(np.array(lay(h)[1][1]),h) for h in(['up01','down01'],['up02','down02'])]
    for x in range(0,5):                                           # x steep and y gentle hill pairs carry the height
        for y in range(0,3):
            z=x*H[1][0][2]+y*H[0][0][2]
            if abs(abs(dz)-z)<=115:plan.append(((['up02','down02']if dz>0 else['down02','up02'])*x+(['up01','down01']if dz>0 else['down01','up01'])*y,-(x*H[1][0][0]+y*H[0][0][0])))
    best=[];tried=0;hy=[float(-w) for w,_ in blocks]
    for i,(ya,_) in enumerate(blocks):
        d1=ends[i][0]@[-1.,0,0]
        for j,(yb,_) in enumerate(blocks):
            for k,(yc,_) in enumerate(blocks):
                e=(-(ya+yb+yc)-want+180)%360-180
                if abs(e)>3.5:continue
                tried+=1;R1=ends[i];R2=mul(R1,(ends[j][0],np.zeros(3)));d2=R2[0]@[-1.,0,0]
                fixed=R1[1]+R1[0]@ends[j][1]+R2[0]@ends[k][1];need=(rel[1]-fixed)[:2];M=np.array([d1[:2],d2[:2]]).T
                if abs(np.linalg.det(M))<.15:continue
                u,v=np.linalg.solve(M,need)
                for hs,hl in plan:
                    for first in(0,1):
                        a,b=(u-hl,v)if first else(u,v-hl);m,n=round(a/LEN),round(b/LEN)
                        if m<0 or n<0:continue
                        miss=math.hypot(*(M@[a-m*LEN,b-n*LEN]));count=len(blocks[i][1])+len(blocks[j][1])+len(blocks[k][1])+m+n+len(hs)
                        if count and count<=most:best.append((miss/ (count*LEN)*57*4+abs(e)+count*1.0,count,miss,i,j,k,m,n,hs,first))
    best.sort(key=lambda q:q[:3]);out=[]
    for sc,count,miss,i,j,k,m,n,hs,first in best[:1500]:
        names=blocks[i][1]+(hs if first else[])+['straight']*m+blocks[j][1]+([]if first else hs)+['straight']*n+blocks[k][1]
        path=line(names,[p for _,p in lay(names,start)[0]])
        if floor is not None and path[:,2].min()<floor:continue
        if old is not None and crash(path,old):continue
        out.append((names,miss))
        if len(out)>=keep:break
    return out,tried
def bend(names,start,goal,rounds=25):
    """Turn every joint of the added rails by the same small least-squares share until the last rail meets the station."""
    n=len(names)+1;w=np.zeros((n,3));skew=lambda a:np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]])
    def small(a):
        t=np.linalg.norm(a);K=skew(a);return np.eye(3)+K if t<1e-9 else np.eye(3)+math.sin(t)/t*K+(1-math.cos(t))/t**2*K@K
    def put():
        at=start;P=[]
        for x,k in zip(w,names):at=(at[0]@small(x),at[1]);P.append(at);at=mul(at,END[k])
        return P,(at[0]@small(w[-1]),at[1])
    for _ in range(rounds):
        P,e=put();E=e[0].T@goal[0];rv=np.array([E[2,1]-E[1,2],E[0,2]-E[2,0],E[1,0]-E[0,1]])/2;err=np.concatenate([(goal[1]-e[1])/LEN,e[0]@rv])
        if np.linalg.norm(err)<1e-7:break
        J=np.zeros((6,3*n))
        for i in range(n):
            R,p=P[i] if i<n-1 else e
            for c in range(3):J[:3,3*i+c]=np.cross(R[:,c],e[1]-p)/LEN;J[3:,3*i+c]=R[:,c]
        w=w+np.linalg.lstsq(J,err,rcond=None)[0].reshape(n,3)
    P,e=put();return P,float(np.linalg.norm(e[1]-goal[1])),float(np.degrees(np.linalg.norm(w,axis=1)).max())
