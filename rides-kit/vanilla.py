"""Shapes of the game's own models, read from the player's archives while building; nothing of them is stored in this project's repository."""
import struct,numpy as np
import export as E
Q=E.Q
def read(word):
    """-> [(name, material, alpha property or None, (pos, uv, normal, tangent, bitangent, colour) per corner)]"""
    A=Q.A;k=next(q for q in A.names if q.lower().endswith('\\'+word+'.nif') and '\\lod\\' not in q.lower());n=Q.nif.Nif(A.get(k));L=[];u=lambda q:q/np.maximum(np.linalg.norm(q,axis=1,keepdims=True),1e-9)
    for i,(t,x) in enumerate(zip(n.types,n.b)):
        if 'TriShape' not in t:continue
        c=16+4*struct.unpack_from('<I',x,4)[0]+56;sh,al=struct.unpack_from('<2i',x,c+20);ds,nt,nv=struct.unpack_from('<QIH',x,c+28);w=(ds&15)*4;v=np.frombuffer(x,'u1',nv*w,c+46).reshape(nv,w);tri=np.frombuffer(x,'<u2',nt*3,c+46+nv*w).astype(int);full=ds>>54&1;p=16 if full else 8
        q=v[:,:p].copy().view('<f4' if full else '<f2').astype(float);b=v[:,p+4:p+12].astype(float)/255*2-1;col=v[:,p+12:p+16]/255. if ds>>49&1 and w>=p+16 else np.ones((nv,4))
        g=(q[:,:3],v[:,p:p+4].copy().view('<f2').astype(float),u(b[:,:3]),u(b[:,4:7]),u(np.c_[q[:,3],b[:,3],b[:,7]]),col)          # in our order the picture's right comes first; see TB below
        L.append((f'{word}_{i}',n.str[struct.unpack_from('<I',n.b[sh],4)[0]],n.b[al] if al>=0 else None,tuple(a[tri] for a in (g[0],g[1],g[2],g[4],g[3],g[5]))))
    return L
