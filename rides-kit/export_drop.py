"""The free fall tower for the game: base with the car, middle section, top.  The car's whole ride is animation: one for every height."""
import sys
sys.dont_write_bytecode=True
from nifkit import *
import neon as N_
import drop as T
from ship import Mesh
G=686.7;UP=88.;TOP=40         # fall in GU/s2, climb in GU/s (faster on tall towers, see ride), tallest tower in sections
def made(fn,*a):M=Mesh();fn(M,False,*a);return M
def ease(L,v,r=.9):
    """time for a distance at a speed with soft ends -> (seconds, function)"""
    T_=L/v+r;return T_,lambda t:np.where(t<r,v*t*t/(2*r),np.where(t<T_-r,v*(t-r/2),L-v*np.maximum(T_-t,0)**2/(2*r)))
def ride(n):
    H=T.SEC*n-152.;t1,rise=ease(H,max(UP,H/32));t2=t1+1.4;t3,turn=ease(2*math.pi,2*math.pi/11.,1.6);t4=t2+t3+1.9;d=H*.68;tf=math.sqrt(2*d/G);v=G*tf;b=H-d;tb=2*b/v;A=t4+tf+tb+2.6
    def z(t):
        u=t-t4;w=u-tf;return np.where(t<t1,rise(t),np.where(u<0,H,np.where(u<tf,H-G*u*u/2,np.where(w<tb,b-v*w+v*v/(4*b)*w*w,-5*np.sin(np.minimum(w-tb,9)*8)*np.exp(-2.2*np.maximum(w-tb,0))*np.clip((A-t)/.8,0,1)+0))))
    t=np.r_[np.arange(0,t4,.1),np.arange(t4,A,1/30),A];Z=z(t);Z[-1]=0;q=np.arange(0,t3+.05,.1);return float(A),float(t4),(t,np.c_[0*t,0*t,Z]),(np.r_[0,t2+q,A],np.r_[0,turn(np.minimum(q,t3)),2*math.pi]),H,v
def tower():
    """a tube up each corner of a section, in the bevel between its two faces"""
    Z=Mesh()
    for (x,y),c in zip(((-1,-1),(1,-1),(1,1),(-1,1)),('red','blue','gold','violet')):N_.tube(Z,[(x*(T.OUT+1.5),y*(T.OUT+1.5),8),(x*(T.OUT+1.5),y*(T.OUT+1.5),T.SEC-8)],c,3.,up=(1,0,0))
    return Z
def rails():
    s=T.SIDE-12;c=T.CUT-4;z,Z=T.DECK+2,T.DECK+58;h=[box(-s-2,-s+2,-s+c,s-c,z,Z),box(s-2,s+2,-s+c,s-c,z,Z),box(-s+c,s-c,s-2,s+2,z,Z),box(-s+c,-82,-s-2,-s+2,z,Z),box(82,s-c,-s-2,-s+2,z,Z)]
    for a in(-1,1):
        for b in(-1,1):p,q=np.array([a*s,b*(s-c)]),np.array([a*(s-c),b*s]);n=np.array([a,b])*1.5;V=np.array([[*(w+n*o),k] for w in(p,q) for o in(-1,1) for k in(z,Z)]);h.append(V[[4*(i>0)+2*(j>0)+t for i,j,t in Q.havok.CORN]])
    return h
if __name__=='__main__':
    for k in('drop_car',):
        E.sheets(k)
        for c in'dns':(OUT/'png'/f'{k}_{c}.png').replace(OUT/'png'/f'ride_{k}_{c}.png')
        E.bgsm('ride_'+k)
    E.dds();D0=T.DECK;s=T.SIDE;c=T.CUT
    m=Model('ride_drop_base','P1NRC_DropBase');m.dress('Base','drop_base');m.dress('Tower','drop_tower',side=[5],d=(0,0,D0));N_.put(m,'BaseNeon',None,made(T.base));N_.put(m,'Neon',tower(),made(T.section,0.),d=(0,0,D0))
    for h in(box(-s,s,-s+c,s-c,-60,D0),box(-s+c,s-c,-s,-s+c,-60,D0),box(-s+c,s-c,s-c,s,-60,D0),wedge(-72,72,-s-86,-s,-4.,D0),box(-66,66,-66,66,D0,D0+256),box(99,125,-s+27,-s+41,D0,D0+74)):m.hit(h)
    for h in rails():m.hit(h)
    m.booth(150,-s-52)
    m.port('Drop-Dif',(0,0,D0+256),1);m.light((0,-130,D0+190));turn=[];lift=[];m.shape('Ring',part('drop_car',[0]),'ride_drop_car',turn,(0,0,D0));N_.put(m,'RingNeon',None,made(T.carrier),turn,move=(0,0,D0));m.seat('Seat0',(0,-157,104),(0,-1,0),turn)
    m.shape('Collar',part('drop_car',[7]),'ride_drop_car',lift,(0,0,D0));m.mover('Drop_Turn',(0,0,0),turn,lift);m.mover('Drop_Lift',(0,0,D0),lift);sec=[0.];falls=[0.]
    for n in range(1,TOP+1):A,t4,mv,tu,H,v=ride(n);sec.append(round(A,2));falls.append(round(t4,2));m.sequence(f'Go{n}',A,{'Drop_Lift':dict(move=mv),'Drop_Turn':dict(axis='Z',turn=tu)});print(n,'sections: rise %.0f m, %.0f s, top speed %.0f km/h'%(H/70,A,v/70*3.6))
    m.sequence('Rest',.1,{});m.write(seconds=sec,falls=falls,seats=1)
    m=Model('ride_drop_mid','P1NRC_DropMid');m.dress('Tower','drop_tower',side=[5]);N_.put(m,'Neon',tower(),made(T.section,0.));m.hit(box(-66,66,-66,66,3,253));m.port('Drop-Dif',(0,0,256),1);m.port('Drop',(0,0,0),-1);m.write()
    m=Model('ride_drop_top','P1NRC_DropTop');m.dress('Top','drop_tower',side=[6],d=(0,0,-T.LIFT));N_.put(m,'Neon',None,made(T.top));m.hit(box(-84,84,-84,84,4,30));m.hit(box(-46,46,-60,74,30,130));m.light((0,-120,60));m.port('Drop',(0,0,0),-1);m.write()
