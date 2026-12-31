"""Small variations of the ship's model, to find out what the game needs before it plays the animation.  python rides-kit/trial.py"""
import sys,struct,json,shutil
from pathlib import Path
import numpy as np
H=Path(__file__).resolve().parent;sys.path[:0]=[str(H.parent/'src'),str(H)]
import export as E
Q=E.Q;S=struct.pack;OUT=E.OUT;D=OUT/'Meshes'/E.NAME;raw=(D/'ride_ship.nif').read_bytes();J=json.loads((OUT/'ride_ship.json').read_text())
def save(k,b):(D/(k+'.nif')).write_bytes(b);(OUT/(k+'.json')).write_text(json.dumps(J))
def quat(n):
    for i,t in enumerate(n.types):
        if t!='NiTransformData':continue
        b=n.b[i];at=8+24;c,_=struct.unpack_from('<II',b,at);k=np.frombuffer(b,'<f4',c*2,at+8).reshape(-1,2);tail=b[at+8+c*8+24:]
        n.b[i]=S('<II',c,1)+np.c_[k[:,0],np.cos(k[:,1]/2),0*k[:,0],np.sin(k[:,1]/2),0*k[:,0]].astype('<f4').tobytes()+tail
n=Q.nif.Nif(raw);quat(n);save('ride_t_quat',n.write())
n=Q.nif.Nif(raw);quat(n);i=next(k for k,(t,b) in enumerate(zip(n.types,n.b)) if t=='NiNode' and struct.unpack_from('<I',b,12)[0]==0x8e);m=len(n.b)
h=np.array([(a*60,c*60,t*20-560.) for a,c,t in Q.havok.CORN],float);n.types+=['bhkNPCollisionObject','bhkPhysicsSystem'];n.b+=[S('<iHiI',i,128,m+1,0),Q.havok.system(Q.donor,[h],Q.CRC)];n.b[i]=n.b[i][:68]+S('<i',m)+n.b[i][72:];save('ride_t_body',n.write())
save('ride_t_gate',(H.parents[1]/'modern-us-base/game/Data/Meshes/P1NModernUSBase/GateArms_New.nif').read_bytes())
A=Q.A;k=next(q for q in A.names if q.lower().endswith('dlc04rideferriswheel01anim.nif'));b=A.get(k);save('ride_t_wheel',b);n=Q.nif.Nif(b);print([n.str[struct.unpack_from('<I',x)[0]] for t,x in zip(n.types,n.b) if t=='NiControllerSequence'])
for t,x in zip(n.types,n.b):
    if t in('NiControllerSequence','NiTransformData','NiFloatData'):print(t,len(x),x[:60].hex())
