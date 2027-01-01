"""The small Ferris wheel for the game: the wheel turns, the eight cars turn back by as much and so hang level.  python rides-kit/export_ferris.py [model]"""
import sys
sys.dont_write_bytecode=True
from nifkit import *
import neon as N_
import ferris as T
from ship import Mesh
def made(fn):M=Mesh();fn(M,False);return M
ROUND,TURNS,SOFT=30.,2,5.
if __name__=='__main__':
    if 'model' not in sys.argv:finish(['ferris_car'])
    m=Model('ride_ferris','P1NRC_Ferris');m.dress('Frame','ferris_frame');Z=Mesh()
    for s in(-1,1):          # tubes up the outer side of the legs
        for g,c in((-1,'pink'),(1,'blue')):N_.tube(Z,[(g*T.FOOT*.94,s*(T.LEG+15),T.DECK+40),(g*26,s*(T.LEG+15),T.AXLE-34)],c,3.2,up=(0,0,1))
        N_.tube(Z,[(30*math.cos(q),s*(T.LEG+19),T.AXLE+30*math.sin(q)) for q in np.arange(20)*math.tau/20],'gold',3.,True)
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
        y=s*(T.RIM+7);N_.hoop(Z,T.R-13,y,('red','gold','green','blue')*2,2.8,64,.02,-math.pi/2);N_.hoop(Z,T.R*.62,y,('violet','pink')*4,2.5,48,.02,-math.pi/2);N_.hoop(Z,58,y+s*3,('gold',),2.5,24)
        for i in range(T.N):a=(i+.5)*math.tau/T.N-math.pi/2;b=a+math.pi/T.N;c=a-math.pi/T.N;q=lambda r,t:(r*math.cos(t),y,r*math.sin(t));N_.tube(Z,[q(72,a),q(T.R*.6,b) if 0 else q(T.R*.58,a)],N_.ROUND[i%6],2.5,up=(0,1,0))
    N_.put(m,'WheelNeon',Z,made(T.wheel),wheel,move=(0,0,T.AXLE),pair=1);car=sheet('ferris_car')
    for i,p in enumerate(T.PIVOTS):
        k=[];m.shape(f'Car{i}',car,'ride_ferris_car',k,np.array(p)+(0,0,T.AXLE))
        if 1:
            for j,s in enumerate((1,-1)):m.seat(f'Seat{2*i+j}',(s*27,0,-T.HANG+34+56),(-s,0,0),k)
        m.mover(f'Ferris_Car{i}',p,k,wheel)
    m.mover('Ferris_Wheel',(0,0,T.AXLE),wheel);A=ROUND*TURNS+SOFT;t=np.r_[np.arange(0,A,.1),A];a=easing(TURNS*math.tau,A,SOFT)(t);a[-1]=TURNS*math.tau
    tr={'Ferris_Wheel':dict(axis='Y',turn=(t,a))}|{f'Ferris_Car{i}':dict(axis='Y',turn=(t,-a)) for i in range(8)};m.sequence('Go',A,tr);m.sequence('Rest',.1,{});m.write(seconds=A,seats=16)
