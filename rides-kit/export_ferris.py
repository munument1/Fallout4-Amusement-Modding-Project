"""The small Ferris wheel for the game: the wheel turns, the eight cars turn back by as much and so hang level.  python rides-kit/export_ferris.py [model]"""
import sys
sys.dont_write_bytecode=True
from nifkit import *
import neon as N_
import ferris as T
from ship import Mesh
def made(fn):M=Mesh();fn(M,False);return M
ROUND,TURNS,SOFT=30.,2,5.;RIMIN,SPOKE=7.5,4.6          # the inner edge of the rim, the outer face of a spoke
if __name__=='__main__':
    if 'model' not in sys.argv:finish(['ferris_car'])
    m=Model('ride_ferris','P1NRC_Ferris');m.dress('Frame','ferris_frame');Z=Mesh()
    for s in(-1,1):          # tubes up the outer side of the legs
        for g,c in((-1,'pink'),(1,'blue')):          # on the outer channel of each leg, as ferris.frame() lays it
            top=np.array([g*15,s*T.LEG,T.AXLE-6.]);foot=np.array([g*T.FOOT,s*T.LEG,T.DECK+12.]);L=np.linalg.norm(foot-top);t=(foot-top)/L;o=np.array([t[2],0,-t[0]])*g;v=17 if o[0]*g>0 else -17;N_.tube(Z,[top+t*u+o*v*(.45+.55*min(1,u/150))+(0,s*10.3,0) for u in(34.,150.,L-26)],c,2.8,up=(0,0,1))
        N_.tube(Z,[(28*math.cos(q),s*(T.LEG+13.5),T.AXLE+28*math.sin(q)) for q in np.arange(14)*math.tau/14],'gold',2.6,True)
    N_.put(m,'FrameNeon',Z,made(T.frame))
    W,B,D0,ST=T.W,T.B,T.DECK,T.STEP
    m.hit(box(-W,W,-B,B,-26,D0));m.hit(wedge(-ST,ST,-B-116,-B,-2.,D0))
    for x,X,y,Y in((-W,-W+8,-B,B),(W-8,W,-B,B),(-W,W,B-8,B),(-W,-ST-4,-B,-B+8),(ST+4,W,-B,-B+8)):m.hit(box(x,X,y,Y,D0+2,D0+60))
    for s in(-1,1):
        for g in(-1,1):          # the legs
            a=np.array([[g*T.FOOT+u*22,s*T.LEG+v*9,D0+2] for u in(-1,1) for v in(-1,1)]);b=np.array([[g*15+u*18,s*T.LEG+v*9,T.AXLE-4] for u in(-1,1) for v in(-1,1)]);V=np.stack([a,b],1).reshape(-1,3);m.hit(V[[4*(i>0)+2*(j>0)+k for i,j,k in Q.havok.CORN]])
    for x in(-190,190):
        for y in(-1,1):m.light((x,y*150,D0+150),kind=106)
    for y in(-1,1):m.light((0,y*(T.LEG+60),T.AXLE),kind=106)
    m.booth(ST+90,-B-60)
    wheel=[];m.dress('Wheel','ferris_wheel',wheel,(0,0,T.AXLE));Z=Mesh()
    for s in(-1,1):
        y=s*T.RIM;N_.hoop(Z,T.R-RIMIN,y+s*3,('red','gold','green','blue')*2,2.6,48,.02,-math.pi/2);N_.hoop(Z,53,y+s*4,('gold',),2.5,18)
        for i in range(T.N):          # on both bars of every spoke
            a=i*math.tau/T.N-math.pi/2;d=np.array([math.cos(a),0,math.sin(a)]);p=np.array([-math.sin(a),0,math.cos(a)])
            for g in(-1,1):N_.tube(Z,[d*r+p*g*(15-12.6*(r-34)/(T.R-38))+(0,y+s*SPOKE,0) for r in(62.,T.R-34)],N_.ROUND[(2*i+(g>0))%6],2.2,up=(0,1,0))
    N_.put(m,'WheelNeon',Z,made(T.wheel),wheel,move=(0,0,T.AXLE),pair=1);car=sheet('ferris_car')
    for i,p in enumerate(T.PIVOTS):
        k=[];m.shape(f'Car{i}',car,'ride_ferris_car',k,np.array(p)+(0,0,T.AXLE))
        if 1:
            for j,s in enumerate((1,-1)):m.seat(f'Seat{2*i+j}',(s*27,0,-T.HANG+34+56),(-s,0,0),k)
        m.mover(f'Ferris_Car{i}',p,k,wheel)
    m.mover('Ferris_Wheel',(0,0,T.AXLE),wheel);A=ROUND*TURNS+SOFT;t=np.r_[np.arange(0,A,.1),A];a=easing(TURNS*math.tau,A,SOFT)(t);a[-1]=TURNS*math.tau
    tr={'Ferris_Wheel':dict(axis='Y',turn=(t,a))}|{f'Ferris_Car{i}':dict(axis='Y',turn=(t,-a)) for i in range(8)};m.sequence('Go',A,tr);m.sequence('Rest',.1,{});m.write(seconds=A,seats=16)
