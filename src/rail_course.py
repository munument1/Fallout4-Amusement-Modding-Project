"""A test course from Nuka-World rails: where each rail stands and the legs the cart and rider follow."""
import numpy as np,math,track as T
ORIGIN=np.array([75008.,-62848.,2166.])
NAMES=['straight','up02','straight','down02','down02','straight','up02','turn02','turn02','turn01','straight','straight']
LIFT,BRAKE=(0,1,2,3),(10,11)
FORM=dict(straight=0x7bb8,turn01=0x7bb9,turn02=0x7bba,turn03=0x7bbb,turn04=0x7bbc,up01=0x7bc1,up02=0x7bc2,down01=0x7bb6,down02=0x7bb7)
SEAT=np.array([0.,0.,0.])                                          # rider's origin in the cart, see the fit shots
def angles(R,near=None):
    """Engine order: Rx(-x) Ry(-y) Rz(-z). Degrees; `near` keeps the turn continuous from leg to leg."""
    a=np.degrees([math.atan2(R[1,2],R[2,2]),-math.asin(np.clip(R[0,2],-1,1)),math.atan2(R[0,1],R[0,0])])
    if near is not None:a=a+360*np.round((near-a)/360)
    return a
def back(a):
    x,y,z=-np.radians(a);c,s=math.cos,math.sin
    return np.array([[1,0,0],[0,c(x),-s(x)],[0,s(x),c(x)]])@np.array([[c(y),0,s(y)],[0,1,0],[-s(y),0,c(y)]])@np.array([[c(z),-s(z),0],[s(z),c(z),0],[0,0,1]])
FACE=np.array([[0.,-1,0],[1,0,0],[0,0,1]])                         # a rider looks along +Y, a rail runs along -X
def build(chain=320.,step=.35):
    laid,_=T.lay(NAMES,(np.eye(3),ORIGIN));poses=[p for _,p in laid];r=T.run(NAMES,poses,lift=LIFT,brake=BRAKE,v0=120.,chain=chain,step=step)
    rails=[dict(form=FORM[n],pos=p[1].tolist(),ang=angles(p[0]).tolist()) for n,p in laid]
    legs=[];ca=ra=None;last=ORIGIN
    for q,R,v,t in r['legs']:
        ca=angles(R,ca);ra=angles(R@FACE,ra);assert np.abs(back(ca)-R).max()<1e-6 and np.abs(back(ra)-R@FACE).max()<1e-6
        legs.append(dict(pos=q.tolist(),ang=ra.tolist(),rpos=(q+R@SEAT).tolist(),rang=ra.tolist(),speed=float(np.linalg.norm(q-last)/t),run=float(np.linalg.norm(q-last)),t=t));last=q
    return dict(rails=rails,legs=legs,seconds=r['seconds'],top=r['top'],stall=r['stall'],jump=r['jump'],length=r['length'])
if __name__=='__main__':
    b=build();print({k:v for k,v in b.items() if k not in('rails','legs')},'legs',len(b['legs']))
