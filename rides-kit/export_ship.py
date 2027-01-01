"""The swinging ship for the game: the USS Constitution's hull (constitution.py) on its frame.  python rides-kit/export_ship.py"""
import sys
sys.dont_write_bytecode=True
from nifkit import *
import constitution as C,neon as N_,swing,ship as SH,ship_frame as FR
from ship import Mesh
AX,K=C.AX,SH.K
if __name__=='__main__':
    m=Model('ride_ship','P1NRC_Ship');m.dress('Frame','frame');f=E.frames();b=Mesh();b.k=K;FR.base(b);m.shape('Concrete',soup(b.v,b.f,400.,30),'tile_concrete')
    for h in E.hits():m.hit(h)
    m.booth(-150,FR.WY*K+46,math.pi);a=max(abs(p[1]) for p in f.v if p[2]>400)
    for s in(-1,1):
        m.light((0,s*(a+70),380))
    N_.put(m,'FrameNeon',None,f);ship=[];P=C.build();lo=(0,0,-AX)
    for n,g,mat in P:m.shape(n,shift(g,lo),mat,ship,(0,0,AX),alpha=C.ALPHA.get(n))
    N_.put(m,'ShipNeon',C.LAMPS[1],C.LAMPS[0],ship,d=lo,move=(0,0,AX),pair=2);k=0
    for row in sorted(C.ROWS,key=lambda r:(-abs(r),-r)):
        for y in(48,-48):s=1 if row>0 else -1;m.seat(f'Seat{k}',E.seat(row,y,s)+lo,(-s,0,0),ship);k+=1
    m.mover('Ship_Turn',(0,0,AX),ship);T,A=swing.run();m.sequence('Go',float(T[-1]),{'Ship_Turn':dict(axis='Y',turn=(T,A))});m.sequence('Rest',.1,{});m.write(seconds=float(T[-1]),seats=k)
    print(m.count,sum(m.count.values()),'triangles')
