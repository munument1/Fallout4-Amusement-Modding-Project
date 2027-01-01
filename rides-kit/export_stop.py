"""The stop box for rails: the ride photo camera.  The game's own flash camera, twice its size, on our steel arm beside the track.
python rides-kit/export_stop.py   (reads the game's own model; nothing of it goes into the repository)
The part's zero is the joint under the rail, +y points to the middle of the track, which lies at y 17, z 46."""
import sys,struct
sys.dont_write_bytecode=True
from nifkit import *
sys.path.insert(0,str(D.parent/'src'))
import vanilla as V,coaster_kit as B
from ba2 import BA2
from ship import Mesh,sweep,bar,slab,pipe
BIG,AT=2.0,np.array([0,-62.,66.])          # its scale, and where the middle of its foot stands
if __name__=='__main__':
    V.Q.A=BA2(str(B.V.DATA/'Fallout4 - Meshes.ba2'));cam=merge(*[g[3] for g in V.read('camera')]);R=np.diag([-1,-1,1.]);cam=(cam[0]@R*BIG+AT,cam[1],cam[2]@R,cam[3]@R,cam[4]@R,np.ones((len(cam[0]),4)))      # turned to look at the track
    m=Model('rail_stop','P1NRC_rail_stop');m.shape('Camera',cam,'rail_stop');y,z=AT[1],AT[2];M=Mesh();a=lambda *q:M.add(*q,'rust')
    a(*slab(-10,10,2,21,11.5,16,.8));a(*slab(-5,5,-4,8,3,12,.8))          # under the rail
    a(*sweep([(0,8,4),(0,y,4)],bar(8,8,.8),up=(0,0,1)));a(*sweep([(0,y,0),(0,y,z-3)],bar(8,8,.8),up=(1,0,0)));a(*pipe([(0,y+32,6),(0,y+2,38)],2.2,8))
    a(*slab(-17,17,y-15,y+15,z-4,z,.8))
    m.shape('Arm',soup(M.v,M.f,96.),'tile_rust');m.hit(box(-5,5,y-5,-8,0,8));m.hit(box(-5,5,y-5,y+5,9,z-5));m.hit(box(-18,18,y-16,y+16,z-4,z+46))
    h=math.sqrt(.5);m.ports=[('','P-WS-Origin',1,0,0,0,0,y,0,1.),('WorkshopConnectPoints','P-P1NRC-Wire',h,0,0,h,0,0,0,1.)];m.write()
    E.bgsm('rail_stop');f=OUT/'Materials'/NAME/'rail_stop.bgsm';b=f.read_bytes()
    for c in'dns':o=f'{NAME}/rail_stop_{c}.dds'.encode()+b'\0';n=f'Props/Camera_{c}.dds'.encode()+b'\0';assert b.count(o)==1;b=b.replace(S('<I',len(o))+o,S('<I',len(n))+n)
    f.write_bytes(b)
