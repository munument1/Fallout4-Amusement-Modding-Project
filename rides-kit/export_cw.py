"""The great wheel with rolling cars for the game.  python rides-kit/export_cw.py"""
import sys
sys.dont_write_bytecode=True
from nifkit import *
import neon as N_
import coasterwheel as T
from ship import Mesh
def made(fn):M=Mesh();M.k=1;fn(M);return M
if __name__=='__main__':
    m=Model('ride_coaster_wheel','P1NRC_CoasterWheel');m.dress('Frame','cw_frame');N_.put(m,'FrameNeon',None,made(T.frame_lamps),order=('gold','red'));W,B,D0,ST=T.W,T.B,T.DECK,T.STEP
    m.hit(box(-W,W,-B,B,-30,D0));m.hit(wedge(-ST,ST,-B-124,-B,-2.,D0))
    for x,X,y,Y in((-W,-W+10,-B,B),(W-10,W,-B,B),(-W,W,B-10,B),(-W,-ST-4,-B,-B+10),(ST+4,W,-B,-B+10)):m.hit(box(x,X,y,Y,D0+2,D0+62))
    for s in(-1,1):
        for g in(-1,1):
            a=np.array([[g*T.FOOT+u*56,s*T.LEGY+v*14,D0+2] for u in(-1,1) for v in(-1,1)]);b=np.array([[g*26+u*22,s*T.TOPY+v*12,T.AXLE-20] for u in(-1,1) for v in(-1,1)]);V=np.stack([a,b],1).reshape(-1,3);m.hit(V[[4*(i>0)+2*(j>0)+k for i,j,k in Q.havok.CORN]])
    m.booth(ST+90,-B-60)
    for x in(-330,330):
        for y in(-1,1):m.light((x,y*200,D0+170),kind=106)
    for y in(-1,1):m.light((0,y*240,T.AXLE));m.light((0,y*200,D0+300))
    C=(0,0,T.AXLE);wheel=[];m.dress('Wheel','cw_wheel',wheel,C);Z=Mesh();P,_=T.loop(200);d=np.roll(P,-1,0)-np.roll(P,1,0);d/=np.linalg.norm(d,axis=1)[:,None];O=np.c_[-d[:,1],d[:,0]];O*=np.sign((O*(P-(T.IN+120,0))).sum(1)[0]);BEAM=(P+O*(20-8.5))[T.curve(P)]
    for s in(-1,1):
        y=s*T.RIM;N_.hoop(Z,T.R+1,y+s*3,('red','gold','green','blue')*4,4.,80,.01);N_.hoop(Z,T.R-106,y+s*2,('violet','pink')*4,3.6,80,.01);N_.hoop(Z,151,y+s*9,('gold',),4.,24)          # inner edges of both rims, edge of the hub
        for i in range(T.N):q=T.turned2(i);N_.tube(Z,[(*(lambda v:(v[0],y+s*4,v[1]))(q@p),) for p in BEAM],N_.ROUND[i%6],3.6,True)          # along the beam round the cars that roll
    N_.put(m,'WheelNeon',Z,made(T.wheel_lamps),wheel,move=C);t,a,cars=T.run();A=float(t[-1]);tr={'CW_Wheel':dict(axis='Y',turn=(t,a))}
    for i,p in enumerate(T.PIVOTS):
        k=[];m.dress(f'Fixed{i}','cw_fixed',k,np.array(p)+C)
        for j,s in enumerate((1,-1)):m.seat(f'Seat{2*i+j}',(s*24,0,-T.HANG+5+88),(-s,0,0),k)
        m.mover(f'CW_Fixed{i}',p,k,wheel);tr[f'CW_Fixed{i}']=dict(axis='Y',turn=(t,-a))
    for i,(q,f) in enumerate(cars):
        q=q-(q[-1]-q[0])*np.linspace(0,1,len(q))[:,None];p=np.array([q[0,0],0,q[0,1]]);k=[];m.dress(f'Roll{i}','cw_roll',k,p+C)
        for j,s in enumerate((1,-1)):m.seat(f'Seat{16+2*i+j}',(s*24,0,-T.ROLL+5+88),(-s,0,0),k)
        d=q-q[0];m.mover(f'CW_Roll{i}',p,k,wheel);tr[f'CW_Roll{i}']=dict(axis='Y',turn=(t,-a+f*np.clip((A-t)/2,0,1)),move=(t,np.c_[d[:,0],0*t,d[:,1]]))
    m.mover('CW_Wheel',C,wheel);m.sequence('Go',A,tr);m.sequence('Rest',.1,{});m.write(seconds=A,seats=32)
