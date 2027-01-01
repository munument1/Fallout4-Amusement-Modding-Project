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
    M=Mesh();m=Model('ride_big_lights','P1NRC_BigLights');k=[];Z=Mesh();D=math.tau/18          # eighteen spokes, and three hoops of straight bars from spoke to spoke; it turns about x
    face=lambda r:np.interp(r,(200,300,600,900,1150,1400),(136.5,136,133,130,128,126));way=lambda a:(np.array([0,math.cos(a),math.sin(a)]),np.array([0,-math.sin(a),math.cos(a)]))
    for s in(-1,1):
        X=np.array([s,0,0])
        for R,x,c,w,n in((1381.,122.,('red','gold','green','blue'),6.,3),(933.,126.,('violet','pink'),5.5,2),(463.,130.,('gold',),5.,0)):
            for i in range(18):
                d,_=way(i*D);e,_=way((i+1)*D);p,q=d*R,e*R;L=np.linalg.norm(q-p);t=(q-p)/L;o=(d+e)/np.linalg.norm(d+e)
                N_.tube(Z,[p+t*25+X*(x+4)-o*6,q-t*25+X*(x+4)-o*6],c[i%len(c)],w,up=(1,0,0))
                for u in range(n):bulb(M,p+t*L*(u+1)/(n+1)+X*x+o*9,X,False,4.6)
        for i in range(18):
            d,e=way(i*D);N_.tube(Z,[d*r+X*(face(r)+4.5) for r in(190.,600.,900.,1340.)],N_.ROUND[i%6],6.,up=(1,0,0))
            for r in(330.,620.,1100.):bulb(M,d*r+e*14*(-1)**i+X*face(r),X,False,3.8)
    N_.put(m,'Neon',Z,M,k,move=HUB,pair=2)
    for i in range(6):a=i*math.tau/6;m.light(((-1)**i*230,1330*math.cos(a),1330*math.sin(a)),k)
    m.light((330,0,260));m.light((-330,0,260));m.mover('Big_Turn',HUB,k);t=np.r_[np.arange(0,44.667,.1),44.667];a=turned_by(t);a[-1]=math.tau;m.sequence('PlayAnim01',44.667,{'Big_Turn':dict(axis='X',turn=(t,a))});m.sequence('Rest',.1,{});m.write()
