"""What the player uses to board: solid boxes as large as the ticket machine, the cart and the car (nothing to see but a grain of
metal inside the body), and a whole ticket machine for the game's own wheel.  python rides-kit/export_handles.py"""
import sys
sys.dont_write_bytecode=True
from nifkit import *
import booth as B_
from ship import Mesh,slab
def grip(name,lo,hi):
    m=Model(name,'P1NRC_'+name);M=Mesh();c=(np.array(lo)+hi)/2;M.add(*slab(c[0]-.5,c[0]+.5,c[1]-.5,c[1]+.5,c[2]-.5,c[2]+.5,.1),'rust');m.shape('Grain',soup(M.v,M.f,64.),'tile_rust');m.hit(box(lo[0],hi[0],lo[1],hi[1],lo[2],hi[2]));m.P=[np.array([lo,hi],float)];m.write()
if __name__=='__main__':
    W,D_,H=B_.W,B_.D,B_.H;grip('hold_booth',(-W-3,-D_-4,5),(W+3,D_+3,H+43));c=json.loads((OUT/'mono_car.json').read_text());lo,hi=np.array(c['lo']),np.array(c['hi']);grip('hold_car',(lo[0]-1,lo[1]+6,max(lo[2],0.)),(hi[0]+1,hi[1]-6,hi[2]-10))
    grip('hold_cart',(-44,-138,8),(44,136,98));grip('hold_mine',(-50,-54,8),(50,94,100));m=Model('ride_booth','P1NRC_Booth');m.booth(0,0);m.write()
