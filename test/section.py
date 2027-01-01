"""How the cart sits on the rail: cross-sections of both, as built.  python test/section.py -> build/section.png"""
import sys,struct,numpy as np
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'src')];sys.dont_write_bytecode=True
import coaster_kit as B,nif
from PIL import Image,ImageDraw
def tris(n):
    for t,b in zip(n.types,n.b):
        if 'TriShape' not in t:continue
        q=8+4*struct.unpack_from('<I',b,4)[0]+8;tr=np.frombuffer(b,'<f4',13,q);c=q+84;ds,nt,nv=struct.unpack_from('<QIH',b,c);w=(ds&15)*4;v=np.frombuffer(b,'u1',nv*w,c+18).reshape(nv,w);full=ds>>54&1
        p=v[:,:16 if full else 8].copy().view('<f4' if full else '<f2').astype(float)[:,:3];yield (p*tr[12])@tr[3:12].reshape(3,3).T+tr[:3],np.frombuffer(b,'<u2',nt*3,c+18+nv*w).reshape(-1,3).astype(int)
get=lambda k:list(tris(nif.Nif((B.OUT/'Meshes'/B.NAME/(k+'.nif')).read_bytes())))
C,T_=get('cart'),[(p-[0,256,0],t) for p,t in get('straight')];s=5.;im=Image.new('RGB',(1800,1260),'white');d=ImageDraw.Draw(im)
for n,y in enumerate((-62,-50,1,25,50,100)):
    ox,oy=300+n%3*600,470+n//3*630;d.text((ox-280,oy-450),f'y={y}',fill='black')
    for L,col in((C,'red'),(T_,'blue')):
        for p,t in L:
            q=p[t];h=q[:,:,1]-y
            for a,g in zip(q,h):
                e=[a[i]+(a[(i+1)%3]-a[i])*g[i]/(g[i]-g[(i+1)%3]) for i in range(3) if g[i]*g[(i+1)%3]<0]
                if len(e)==2:d.line([(ox+v[0]*s,oy-v[2]*s) for v in e],fill=col,width=2)
im.save(R/'build/section.png')
