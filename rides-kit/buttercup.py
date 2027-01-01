"""Giddyup Buttercup, the toy horse of the base game, read from the player's own archives: nothing of it is stored in this project.
python rides-kit/buttercup.py  ->  build/vanilla/buttercup.npz and pictures for the preview"""
import sys,struct,glob,math
sys.dont_write_bytecode=True
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path[:0]=[str(D),str(D.parent/'src'),str(D.parent.parent/'american-roads/src/tools')]
import numpy as np
DATA='C:/Program Files (x86)/Steam/steamapps/common/Fallout 4/Data/';OUT=D.parent/'build/vanilla'
NAMES={0:'materials\\props\\giddyupbuttercup\\buttercup.bgsm',1:'materials\\props\\giddyupbuttercup\\eye.bgsm'}
def read():
    from ba2 import BA2
    import export as E
    A=BA2(DATA+'Fallout4 - Meshes.ba2');n=E.Q.nif.Nif(A.get([k for k in A.names if k.lower().endswith('giddyupbuttercup\\buttercup.nif')][0]));L=[]
    for t,x in zip(n.types,n.b):
        if t!='BSTriShape':continue
        c=16+4*struct.unpack_from('<I',x,4)[0]+56;ds,nt,nv=struct.unpack_from('<QIH',x,c+28);w=(ds&15)*4;v=np.frombuffer(x,'u1',nv*w,c+46).reshape(nv,w);tri=np.frombuffer(x,'<u2',nt*3,c+46+nv*w).reshape(-1,3).astype(int);assert w==20 and tri.max()<nv
        half=v[:,:12].copy().view('<f2').astype(float);b=v[:,12:].astype(float)/255*2-1;f=lambda q:q/np.maximum(np.linalg.norm(q,axis=1,keepdims=True),1e-9)
        # turned to face +x like the other horses
        R=np.array([[0,1,0],[-1,0,0],[0,0,1.]]);L.append(dict(pos=half[:,:3]@R,uv=half[:,4:6],N=f(b[:,:3])@R,B=f(b[:,4:7])@R,T=f(np.c_[half[:,3],b[:,3],b[:,7]])@R,tri=tri))
    return L
# ---- the running pose: her legs are separate parts already, so every joint simply turns about its own axle (all axles run along y)
HIP,KNEE=(-18.1,34.6),(-24.6,16.5);HOCK=(-20.0,8.0);SHOULDER,ELBOW=(3.1,33.2),(5.6,16.3);WRIST=(7.0,8.2)
# degrees for shoulder or hip, knee, ankle; positive brings the lower end forward.  Front right, front left, back right, back left
POSES=[((58,-92,-24),(34,-78,-20),(-34,-16,-14),(-18,-30,-16)),          # gallop, stretched
 ((66,-120,-30),(8,-20,-8),(-30,-10,-18),(16,-44,14)),                   # prance, one knee high
 ((-14,-58,-30),(-28,-70,-24),(26,-34,12),(38,-46,10)),                  # gathered, all four under the body
 ((44,-34,-10),(-20,-46,-26),(24,-36,8),(-38,-12,-20)),                  # trot, across
 ((78,-112,-34),(70,-124,-30),(-22,-22,-8),(-30,-14,-10)),               # rearing jump
 ((22,-64,-22),(50,-50,-14),(-6,-40,-16),(-42,-8,-22)),                  # canter
 ((62,-46,-6),(54,-60,-12),(-46,-6,-24),(-40,-18,-20)),                  # flat out
 ((6,-34,-20),(40,-102,-28),(22,-50,18),(-16,-28,-14))]                  # high step
def pose(m,style=0,mirror=False):
    """turn the legs of the full model: m as read() gives it"""
    P,t=m['pos'],m['tri'];_,w=np.unique(P.round(2),axis=0,return_inverse=True);w=w.ravel();p=np.arange(w.max()+1)
    def f(a):
        while p[a]!=a:p[a]=p[p[a]];a=p[a]
        return a
    for a,b,c in w[t]:x=f(a);p[f(b)]=x;p[f(c)]=x
    r=np.array([f(a) for a in w]);out={k:np.array(m[k],float) for k in('pos','N','T','B')}
    for k in np.unique(r):
        g=r==k;lo,hi=P[g].min(0),P[g].max(0);y=(lo[1]+hi[1])/2
        if abs(y)<4 or lo[2]>=25 or hi[2]>31:continue          # body, tail, neck, head, and the round housings, which stay on the body
        end='front' if (lo[0]+hi[0])/2>-8 else 'back';J=(SHOULDER,ELBOW,WRIST) if end=='front' else (HIP,KNEE,HOCK);deg=POSES[style][(0 if end=='front' else 2)+int((y>0)!=mirror)];level=1 if hi[2]>20 else 2 if hi[2]>12 else 3
        for j in range(level-1,-1,-1):          # from the lowest joint up
            a=-math.radians(deg[j]);c,q=math.cos(a),math.sin(a);R=np.array([[c,0,-q],[0,1,0],[q,0,c]]).T;o=np.array([J[j][0],0,J[j][1]])
            out['pos'][g]=(out['pos'][g]-o)@R.T+o
            for v in('N','T','B'):out[v][g]=out[v][g]@R.T
    return m|out
def horse(scale,lift=(0,0,0),style=0,mirror=False):
    """material -> corner arrays, as the ride models want them: the reduced body in one of its poses, and the original eyes"""
    e=np.load(OUT/'buttercup1.npz');i=e['tri'].ravel();b=dict(np.load(OUT/'buttercup_low.npz'));b['tri']=np.arange(len(b['pos'])).reshape(-1,3);b=pose(b,style,mirror);L={0:b,1:{k:e[k][i] for k in('pos','uv','N','T','B')}}
    return {NAMES[k]:tuple([m['pos']*scale+np.asarray(lift,float)]+[m[q] for q in('uv','N','T','B')]) for k,m in L.items()}
if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    for i,m in enumerate(read()):print(i,len(m['tri']),m['pos'].min(0).round(1),m['pos'].max(0).round(1),'uv',m['uv'].min(0).round(2),m['uv'].max(0).round(2));np.savez(OUT/f'buttercup{i}.npz',**m)
    if (OUT/'buttercup_low.npz').exists():
        for k in range(16):b=horse(1.,style=k%8,mirror=k>7)[NAMES[0]];print('pose',k,b[0].min(0).round(1),b[0].max(0).round(1));np.savez(OUT/f'pose{k}.npz',pos=b[0],uv=b[1],N=b[2],tri=np.arange(len(b[0])).reshape(-1,3))
    if (OUT/'buttercup_d.png').exists():sys.exit()
    from PIL import Image
    import io,zlib
    for b in glob.glob(DATA+'Fallout4 - Textures*.ba2'):
        with open(b,'rb') as h:
            _,_,kind,n,at=struct.unpack('<4sI4sIQ',h.read(24));assert kind==b'DX10';rec=[]
            for _ in range(n):
                q=struct.unpack('<I4sIBBHHHBBBB',h.read(24));rec.append((q,[struct.unpack('<QIIHHI',h.read(24)) for _ in range(q[4])]))
            h.seek(at);names=[h.read(struct.unpack('<H',h.read(2))[0]).decode('latin1') for _ in range(n)]
            for k,(q,C) in zip(names,rec):
                if 'giddyupbuttercup' not in k.lower():continue
                H,W,mips,fmt=q[6],q[7],q[8],q[9];d=b''
                for off,pk,un,*_ in C[:1]:h.seek(off);d+=zlib.decompress(h.read(pk)) if pk else h.read(un)
                hd=struct.pack('<4s7I44x',b'DDS ',124,0x1007,H,W,0,0,1)+struct.pack('<2I4s5I',32,4,b'DX10',0,0,0,0,0)+struct.pack('<5I',0x1000,0,0,0,0)+struct.pack('<5I',fmt,3,0,1,0)
                print(Path(b).name,k,W,H,'format',fmt)
                try:Image.open(io.BytesIO(hd+d)).convert('RGB').save(OUT/(Path(k.replace('\\','/')).stem.lower()+'.png'))
                except Exception as e:print('  ',e)
