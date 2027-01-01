"""Lights for the big vanilla Ferris wheel: a model of our own that stands in the same place and turns exactly as the wheel does.
python rides-kit/export_garland.py"""
import sys
sys.dont_write_bytecode=True
from nifkit import *
import neon as N_
from drop import bulb
from ship import Mesh
HUB=(-4.7,47.5,1791.3)
def turned_by(t):
    """the wheel's own keys: 0.8 s of starting, then one turn that dies away"""
    a=[(0.,0.,0.,.052),(.933,.026,0.,0.),(1.867,0.,0.,0.),(2.667,.026,.079,4.123),(44.667,math.tau,0.,0.)];o=np.zeros(len(t))
    for (p,v,_,m),(q,w,n,_) in zip(a,a[1:]):
        k=(t>=p)&(t<=q);u=(t[k]-p)/(q-p);o[k]=v*(2*u**3-3*u*u+1)+m*(u**3-2*u*u+u)+w*(3*u*u-2*u**3)+n*(u**3-u*u)
    return o
if __name__=='__main__':
    M=Mesh()
    for r,x,n in((1440.,131.,54),(1210.,120.,36)):
        for i in range(n):
            a=i*math.tau/n
            for s in(-1,1):bulb(M,(s*x,r*math.cos(a),r*math.sin(a)),(s,0,0),False,4.6)
    for i in range(18):          # along nine spokes
        a=i*math.tau/18
        for r in(420.,680.,940.):
            for s in(-1,1):bulb(M,(s*118,r*math.cos(a),r*math.sin(a)),(s,0,0),False,3.8)
    m=Model('ride_big_lights','P1NRC_BigLights');k=[];Z=Mesh()
    for s in(-1,1):          # the wheel turns about x here
        for r,x,c in((1462.,134.,('red','gold','green','blue')*4),(1186.,123.,('violet','pink')*4),(330.,122.,('gold',))):
            n=len(c);e=max(4,112//n)
            for i,q in enumerate(c):N_.tube(Z,[(s*x,r*math.cos(t),r*math.sin(t)) for t in np.linspace((i+.01)*math.tau/n,(i+.99)*math.tau/n,e+1)],q,8.,up=(1,0,0))
        for i in range(18):a=i*math.tau/18;N_.tube(Z,[(s*125,r*math.cos(a),r*math.sin(a)) for r in(350.,1160.)],N_.ROUND[i%6],7.,up=(1,0,0))
    N_.put(m,'Neon',Z,M,k,move=HUB,pair=2)
    for i in range(6):a=i*math.tau/6;m.light(((-1)**i*230,1330*math.cos(a),1330*math.sin(a)),k)
    m.light((330,0,260));m.light((-330,0,260));m.mover('Big_Turn',HUB,k);t=np.r_[np.arange(0,44.667,.1),44.667];a=turned_by(t);a[-1]=math.tau;m.sequence('PlayAnim01',44.667,{'Big_Turn':dict(axis='X',turn=(t,a))});m.sequence('Rest',.1,{});m.write()
