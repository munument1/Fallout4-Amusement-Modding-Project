"""The small Ferris wheel for the game: the wheel turns, the eight cars turn back by as much and so hang level.  python rides-kit/export_ferris.py [model]"""
import sys
sys.dont_write_bytecode=True
from nifkit import *
import ferris as T
from ship import Mesh
def made(fn):M=Mesh();fn(M,False);return M
ROUND,TURNS,SOFT=30.,2,5.
if __name__=='__main__':
    if 'model' not in sys.argv:finish(T.SHEETS)
    m=Model('ride_ferris','P1NRC_Ferris');m.shape('Frame',sheet('ferris_frame'),'ride_ferris_frame');m.shape('FrameBulbs',lamp(made(T.frame)),'ride_bulb')
    W,B,D0,ST=T.W,T.B,T.DECK,T.STEP
    m.hit(box(-W,W,-B,B,-26,D0));m.hit(wedge(-ST,ST,-B-116,-B,-2.,D0))
    for x,X,y,Y in((-W,-W+8,-B,B),(W-8,W,-B,B),(-W,W,B-8,B),(-W,-ST-4,-B,-B+8),(ST+4,W,-B,-B+8)):m.hit(box(x,X,y,Y,D0+2,D0+60))
    for s in(-1,1):
        for g in(-1,1):          # the legs
            a=np.array([[g*T.FOOT+u*22,s*T.LEG+v*9,D0+2] for u in(-1,1) for v in(-1,1)]);b=np.array([[g*15+u*18,s*T.LEG+v*9,T.AXLE-4] for u in(-1,1) for v in(-1,1)]);V=np.stack([a,b],1).reshape(-1,3);m.hit(V[[4*(i>0)+2*(j>0)+k for i,j,k in Q.havok.CORN]])
    wheel=[];m.shape('Wheel',sheet('ferris_wheel'),'ride_ferris_wheel',wheel,(0,0,T.AXLE));m.shape('WheelBulbs',lamp(made(T.wheel)),'ride_bulb',wheel,(0,0,T.AXLE));car=sheet('ferris_car')
    for i,p in enumerate(T.PIVOTS):
        k=[];m.shape(f'Car{i}',car,'ride_ferris_car',k,np.array(p)+(0,0,T.AXLE))
        if i==0:
            for j,s in enumerate((1,-1)):m.seat(f'Seat{j}',(s*27,0,-T.HANG+34+56),(-s,0,0),k)
        m.mover(f'Ferris_Car{i}',p,k,wheel)
    m.mover('Ferris_Wheel',(0,0,T.AXLE),wheel);A=ROUND*TURNS+SOFT;t=np.r_[np.arange(0,A,.1),A];a=easing(TURNS*math.tau,A,SOFT)(t);a[-1]=TURNS*math.tau
    tr={'Ferris_Wheel':dict(axis='Y',turn=(t,a))}|{f'Ferris_Car{i}':dict(axis='Y',turn=(t,-a)) for i in range(8)};m.sequence('Go',A,tr);m.sequence('Rest',.1,{});m.write(seconds=A,seats=2)
