"""Read the Nuka-World coaster rails and measure where each piece starts and ends. Reads the user's own game files; copies nothing."""
import sys,struct,numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'american-roads/src/tools'))
from ba2 import BA2
import nif
DATA=Path('C:/Program Files (x86)/Steam/steamapps/common/Fallout 4/Data');P='meshes\\dlc04\\setdressing\\rides\\rollercoaster\\'
def shapes(raw):
    n=nif.Nif(raw);out=[]
    for t,b in zip(n.types,n.b):
        if t not in('BSTriShape','BSMeshLODTriShape'):continue
        name,ex=struct.unpack_from('<iI',b);q=8+4*ex+4+4;tr=np.array(struct.unpack_from('<3f',b,q));rot=np.array(struct.unpack_from('<9f',b,q+12)).reshape(3,3);sc,=struct.unpack_from('<f',b,q+48);q+=52+4+16+12
        desc,=struct.unpack_from('<Q',b,q);tri,vert,size=struct.unpack_from('<IHI',b,q+8);q+=18;st=(desc&15)*4
        if not size:continue
        full=desc>>54&1;a=np.frombuffer(b,np.uint8,st*vert,q).reshape(vert,st)
        v=np.frombuffer(a[:,:12 if full else 6].tobytes(),'<f4' if full else '<f2').reshape(vert,3).astype(float)
        out.append((n.str[name] if name>=0 else '',v@rot.T*sc+tr))
    return out
def load(names):
    A=BA2(DATA/'DLCNukaWorld - Main.ba2');return {k:np.concatenate([v for _,v in shapes(A.get(P+k+'.nif'))]) for k in names}
