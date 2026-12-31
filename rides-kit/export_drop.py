"""The free fall tower for the game: base with the car, middle section, top.  The car's whole ride is animation: one for every height."""
import sys
sys.dont_write_bytecode=True
from nifkit import *
import drop as T
from ship import Mesh
G=686.7;UP=88.;TOP=8          # fall in GU/s2, climb in GU/s, tallest tower in sections
def made(fn,*a):M=Mesh();fn(M,False,*a);return M
def ease(L,v,r=.9):
    """time for a distance at a speed with soft ends -> (seconds, function)"""
    T_=L/v+r;return T_,lambda t:np.where(t<r,v*t*t/(2*r),np.where(t<T_-r,v*(t-r/2),L-v*np.maximum(T_-t,0)**2/(2*r)))
def ride(n):
    H=T.SEC*n-152.;t1,rise=ease(H,UP);t2=t1+1.4;t3,turn=ease(2*math.pi,2*math.pi/11.,1.6);t4=t2+t3+1.9;d=H*.68;tf=math.sqrt(2*d/G);v=G*tf;b=H-d;tb=2*b/v;A=t4+tf+tb+2.6
    def z(t):
        u=t-t4;w=u-tf;return np.where(t<t1,rise(t),np.where(u<0,H,np.where(u<tf,H-G*u*u/2,np.where(w<tb,b-v*w+v*v/(4*b)*w*w,-5*np.sin(np.minimum(w-tb,9)*8)*np.exp(-2.2*np.maximum(w-tb,0))*np.clip((A-t)/.8,0,1)+0))))
    t=np.r_[np.arange(0,t4,.1),np.arange(t4,A,1/30),A];Z=z(t);Z[-1]=0;q=np.arange(0,t3+.05,.1);return float(A),(t,np.c_[0*t,0*t,Z]),(np.r_[0,t2+q,A],np.r_[0,turn(np.minimum(q,t3)),2*math.pi]),H,v
def rails():
    s=T.SIDE-12;c=T.CUT-4;z,Z=T.DECK+2,T.DECK+58;h=[box(-s-2,-s+2,-s+c,s-c,z,Z),box(s-2,s+2,-s+c,s-c,z,Z),box(-s+c,s-c,s-2,s+2,z,Z),box(-s+c,-82,-s-2,-s+2,z,Z),box(82,s-c,-s-2,-s+2,z,Z)]
    for a in(-1,1):
        for b in(-1,1):p,q=np.array([a*s,b*(s-c)]),np.array([a*(s-c),b*s]);n=np.array([a,b])*1.5;V=np.array([[*(w+n*o),k] for w in(p,q) for o in(-1,1) for k in(z,Z)]);h.append(V[[4*(i>0)+2*(j>0)+t for i,j,t in Q.havok.CORN]])
    return h
if __name__=='__main__':
    for k in T.SHEETS:
        E.sheets(k)
        for c in'dns':(OUT/'png'/f'{k}_{c}.png').replace(OUT/'png'/f'ride_{k}_{c}.png')
        E.bgsm('ride_'+k)
    E.dds();D0=T.DECK;s=T.SIDE;c=T.CUT
    m=Model('ride_drop_base','P1NRC_DropBase');m.shape('Base',sheet('drop_base'),'ride_drop_base');m.shape('Tower',shift(part('drop_tower',[5]),(0,0,D0)),'ride_drop_tower');m.shape('Bulbs',merge(lamp(made(T.base)),lamp(made(T.section,0.),(0,0,D0))),'ride_bulb')
    for h in(box(-s,s,-s+c,s-c,-60,D0),box(-s+c,s-c,-s,-s+c,-60,D0),box(-s+c,s-c,s-c,s,-60,D0),wedge(-72,72,-s-86,-s,-4.,D0),box(-66,66,-66,66,D0,D0+256),box(99,125,-s+27,-s+41,D0,D0+74)):m.hit(h)
    for h in rails():m.hit(h)
    m.port('Drop-Dif',(0,0,D0+256),1);turn=[];lift=[];m.shape('Ring',part('drop_car',[0]),'ride_drop_car',turn,(0,0,D0));m.shape('RingBulbs',lamp(made(T.carrier)),'ride_bulb',turn,(0,0,D0));m.seat('Seat0',(0,-157,104),(0,-1,0),turn)
    m.shape('Collar',part('drop_car',[7]),'ride_drop_car',lift,(0,0,D0));m.mover('Drop_Turn',(0,0,0),turn,lift);m.mover('Drop_Lift',(0,0,D0),lift);sec=[0.]
    for n in range(1,TOP+1):A,mv,tu,H,v=ride(n);sec.append(round(A,2));m.sequence(f'Go{n}',A,{'Drop_Lift':dict(move=mv),'Drop_Turn':dict(axis='Z',turn=tu)});print(n,'sections: rise %.0f m, %.0f s, top speed %.0f km/h'%(H/70,A,v/70*3.6))
    m.sequence('Rest',.1,{});m.write(seconds=sec,seats=1)
    m=Model('ride_drop_mid','P1NRC_DropMid');m.shape('Tower',part('drop_tower',[5]),'ride_drop_tower');m.shape('Bulbs',lamp(made(T.section,0.)),'ride_bulb');m.hit(box(-66,66,-66,66,3,253));m.port('Drop-Dif',(0,0,256),1);m.port('Drop',(0,0,0),-1);m.write()
    m=Model('ride_drop_top','P1NRC_DropTop');m.shape('Top',shift(part('drop_tower',[6]),(0,0,-T.LIFT)),'ride_drop_tower');m.shape('Bulbs',lamp(made(T.top)),'ride_bulb');m.hit(box(-84,84,-84,84,4,30));m.hit(box(-46,46,-60,74,30,130));m.port('Drop',(0,0,0),-1);m.write()
