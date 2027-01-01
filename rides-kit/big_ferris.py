"""The big Ferris wheel is Nuka-World's own model, untouched and not copied: only its size, its animation and the places of two riders are written down.
python rides-kit/big_ferris.py"""
import sys,struct,json
sys.dont_write_bytecode=True
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path[:0]=[str(D.parent/'src'),str(D)]
import export as E
Q=E.Q;KEY='meshes\\dlc04\\setdressing\\rides\\ferriswheel\\dlc04rideferriswheel01anim.nif';A=Q.A;n=Q.nif.Nif(A.get(next(k for k in A.names if k.lower()==KEY)));up={};at={}
for i,(t,x) in enumerate(zip(n.types,n.b)):
    if t=='NiNode':
        p=16+4*struct.unpack_from('<I',x,4)[0];at[i]=np.array(struct.unpack_from('<3f',x,p));c=p+56;up.update({k:i for k in struct.unpack_from(f'<{struct.unpack_from("<I",x,c)[0]}i',x,c+4)})
lo,hi,tri=np.full(3,1e9),np.full(3,-1e9),0
for i,(t,x) in enumerate(zip(n.types,n.b)):
    if t!='BSTriShape':continue
    o,k=np.zeros(3),up.get(i)
    while k is not None:o=o+at[k];k=up.get(k)
    c=16+4*struct.unpack_from('<I',x,4)[0]+56;desc,nt,nv=struct.unpack_from('<QIH',x,c+16+12);b=np.frombuffer(x,'u1',nv*(desc&15)*4,c+16+12+18).reshape(nv,-1);full=desc>>54&1;v=b[:,:12 if full else 6].copy().view('<f4' if full else '<f2').astype(float)+o;lo,hi,tri=np.minimum(lo,v.min(0)),np.maximum(hi,v.max(0)),tri+nt
j=dict(model=KEY[7:],lo=lo.tolist(),hi=hi.tolist(),seconds=44.67,seats=36,course='PlayAnim01',node='Cart',at=[-46,-30,-118,90, -46,30,-118,90],triangles=dict(vanilla=tri));(E.OUT/'ride_big_ferris.json').write_text(json.dumps(j),'utf8');print(j)
