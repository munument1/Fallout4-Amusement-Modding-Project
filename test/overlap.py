"""Faces that lie in one plane on top of each other and would flicker.  python test/overlap.py [model ...]"""
import sys,struct,collections
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'src'),str(R/'rides-kit')]
import numpy as np
from export import Q
def shapes(f):
    n=Q.nif.Nif(f.read_bytes())
    for t,x in zip(n.types,n.b):
        if 'TriShape' not in t:continue
        c=16+4*struct.unpack_from('<I',x,4)[0]+56;ds,nt,nv=struct.unpack_from('<QIH',x,c+28);w=(ds&15)*4;v=np.frombuffer(x,'u1',nv*w,c+46).reshape(nv,w);tri=np.frombuffer(x,'<u2',nt*3,c+46+nv*w).reshape(-1,3)
        p=v[:,:12].copy().view('<f4').astype(float);M=struct.unpack_from('<3f',x,16);yield n.str[struct.unpack_from('<I',x,0)[0]],p[tri]
for f in sorted((R/'build/rides/Meshes/P1NCoaster').glob('*.nif')):
    if sys.argv[1:] and f.stem not in sys.argv[1:]:continue
    L=list(shapes(f));T=np.concatenate([p for _,p in L]);who=np.repeat([k for k,_ in L],[len(p) for _,p in L]);n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);A=np.linalg.norm(n,axis=1)/2;ok=A>4;T,who,n,A=T[ok],who[ok],n[ok]/(2*A[ok][:,None]),A[ok]
    d=(n*T[:,0]).sum(1);G=collections.defaultdict(list)
    for i,(a,b) in enumerate(zip(np.rint(n*40).astype(int),d)):
        for k in{int(np.floor(b/.3)),int(np.floor(b/.3+.5))+10**6}:G[(*a,k)].append(i)
    bad={}
    for g in G.values():
        if len(g)<2 or len(g)>1500:continue
        g=np.array(g);a,b,c=T[g,0],T[g,1],T[g,2];m=(a+b+c)/3;N=n[g]
        for j in range(len(g)):
            s=lambda p,q:(np.cross(q-p,m[j]-p)*N).sum(1)>1e-3
            for i in np.flatnonzero(s(a,b)&s(b,c)&s(c,a)&(abs(((m[j]-a)*N).sum(1))<.3)):
                if i!=j:bad[tuple(sorted((g[i],g[j])))]=min(A[g[i]],A[g[j]])
    C=collections.Counter()
    for (i,j),v in bad.items():C[tuple(sorted((who[i],who[j])))]+=v
    w=sorted(bad,key=bad.get)[-3:];print(f.stem,len(bad),[(k,round(v)) for k,v in C.most_common(4)],[(T[i].mean(0).round().tolist(),round(bad[i,j])) for i,j in w],flush=True)
