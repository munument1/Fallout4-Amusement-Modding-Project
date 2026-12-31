"""The carousel for the game: floor, column and canopy turn slowly, the horses go up and down in four groups.  python rides-kit/export_caro.py [model]"""
import sys
sys.dont_write_bytecode=True
from nifkit import *
import carousel as T
from ship import Mesh
def made(fn):M=Mesh();fn(M,False);return M
ROUND,TURNS,SOFT=21.,3,6.;UP,BEAT=11.,5.25          # one turn lasts 21 s: 1.4 m/s in the outer row
if __name__=='__main__':
    if 'model' not in sys.argv:finish(T.SHEETS)
    m=Model('ride_carousel','P1NRC_Carousel');m.shape('Base',sheet('caro_base'),'ride_caro_base');m.shape('BaseBulbs',lamp(made(T.base)),'ride_bulb');D0=T.DECK
    r=T.RIM*math.cos(math.pi/12);w=T.RIM*math.sin(math.pi/12)
    for i in range(6):a=i*math.pi/6;c,s=math.cos(a),math.sin(a);h=box(-r,r,-w,w,-24,D0);m.hit(np.c_[h[:,0]*c-h[:,1]*s,h[:,0]*s+h[:,1]*c,h[:,2]])
    m.hit(wedge(-90,90,-T.RIM-104,-r,-2.,D0));k=T.COL*math.cos(math.pi/8);q=T.COL*math.sin(math.pi/8)
    for i in range(4):a=i*math.pi/4;c,s=math.cos(a),math.sin(a);h=box(-k,k,-q,q,D0+1,T.EAVE);m.hit(np.c_[h[:,0]*c-h[:,1]*s,h[:,0]*s+h[:,1]*c,h[:,2]])
    turn=[];m.shape('Top',sheet('caro_top'),'ride_caro_top',turn);m.shape('TopBulbs',lamp(made(T.canopy)),'ride_bulb',turn);still=[];horse=part('caro_horse',[0]);pole=shift(part('caro_horse',[6]),(-150,0,0));plank=shift(part('caro_horse',[5]),(0,-120,0));group=[[] for _ in range(4)]
    for R,a,g in T.PLACES:
        q=math.radians(a);p=np.array([R*math.cos(q),R*math.sin(q),D0+T.BACK]);still.append(shift(spin(pole,q+math.pi/2),p));group[g].append((R,q,p))
    R=(T.RIM+4)*math.cos(math.pi/T.N)
    for i in range(T.N):q=(i+1)*math.tau/T.N-math.pi/2;still.append(shift(spin(plank,q-math.pi/2),(math.cos(q)*R,math.sin(q)*R,T.EAVE)))
    m.shape('Poles',merge(*still),'ride_caro_horse',turn);seat=0
    for g,L in enumerate(group):
        kids=[];m.shape(f'Horses{g}',merge(*[shift(spin(horse,q+math.pi/2),p) for _,q,p in L]),'ride_caro_horse',kids)
        for R_,q,p in L:
            if R_==T.OUTER:m.seat(f'Seat{seat}',p+(0,0,64),(-math.sin(q),math.cos(q),0),kids);seat+=1
        m.mover(f'Caro_Horse{g}',(0,0,0),kids,turn)
    m.mover('Caro_Turn',(0,0,0),turn);A=ROUND*TURNS+SOFT;t=np.r_[np.arange(0,A,.1),A];a=easing(TURNS*math.tau,A,SOFT)(t);a[-1]=TURNS*math.tau;soft=np.clip(t/SOFT,0,1)*np.clip((A-t)/SOFT,0,1);soft=soft*soft*(3-2*soft)
    m.sequence('Go',A,{'Caro_Turn':dict(axis='Z',turn=(t,a))}|{f'Caro_Horse{g}':dict(move=(t,np.c_[0*t,0*t,UP*soft*np.sin(t*math.tau/BEAT+g*math.pi/2)])) for g in range(4)});m.sequence('Rest',.1,{});m.write(seconds=A,seats=seat)
