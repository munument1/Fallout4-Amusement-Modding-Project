"""Solid space of the Vault 88 caves, from the player's own game files.  python film/vault_map.py <v88.pkl> <fo4n.pkl>  -> build/vault_map.npz (nothing of it goes into the repository)
The two pickles hold the DLC's references and the base game's object names."""
import sys,struct,pickle,zlib,collections,json,time
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'src'),str(R/'rides-kit')]
import numpy as np
S=32.;LO=np.array([-14600.,-8400.,-2900.]);N=np.array([720,780,240])
LOOSE=('setdressing','props','furniture','vehicles','landscape\\plants','landscape\\forest','landscape\\water','architecture\\shacks','dlc06\\setdressing','interiors\\steamt\\brickpiles','weapons','actors')     # things the workshop scraps or that are simply switched off for the shot
def load(nif,Q):
    """-> sampled surface points of a model, about 22 units apart"""
    n=nif;T={}
    def own(x):
        c=16+4*struct.unpack_from('<I',x,4)[0];f=struct.unpack_from('<13f',x,c);return np.array(f[3:12]).reshape(3,3),np.array(f[:3]),f[12]
    par={}
    for i,(t,x) in enumerate(zip(n.types,n.b)):
        if t.endswith('Node') or t in('BSOrderedNode','NiSwitchNode','BSTreeNode'):
            c=16+4*struct.unpack_from('<I',x,4)[0]+52+4;k=struct.unpack_from('<I',x,c)[0]
            for j in struct.unpack_from(f'<{k}i',x,c+4):
                if j>=0:par[j]=i
    out=[];nn=[]
    for i,(t,x) in enumerate(zip(n.types,n.b)):
        if 'TriShape' not in t:continue
        c=16+4*struct.unpack_from('<I',x,4)[0]+56;sh,al=struct.unpack_from('<2i',x,c+20)
        if sh>=0 and 'Effect' in n.types[sh]:continue
        ds,nt,nv=struct.unpack_from('<QIH',x,c+28);w=(ds&15)*4
        if not nt or not w or len(x)<c+46+nv*w+nt*6:continue
        v=np.frombuffer(x,'u1',nv*w,c+46).reshape(nv,w);tri=np.frombuffer(x,'<u2',nt*3,c+46+nv*w).astype(int).reshape(-1,3);full=ds>>54&1
        q=v[:,:12 if full else 6].copy().view('<f4' if full else '<f2').astype(float);j=i
        while j is not None:r,p,s=own(n.b[j]);q=q@r.T*s+p if j==i or True else q;j=par.get(j)
        t3=q[tri];e=np.linalg.norm(t3-np.roll(t3,1,1),axis=2).max(1);k=np.clip(np.ceil(e/22),1,60).astype(int)
        for m in np.unique(k):
            a,b=np.meshgrid(np.arange(m+1),np.arange(m+1));g=a+b<=m;u=np.c_[a[g],b[g]]/m;z=t3[k==m];f=np.cross(z[:,1]-z[:,0],z[:,2]-z[:,0]);f/=np.maximum(np.linalg.norm(f,axis=1,keepdims=True),1e-9)
            nn.append(np.repeat(f,len(u),0).astype('f4'))
            out.append((z[:,None,0]+(z[:,1]-z[:,0])[:,None]*u[None,:,:1]+(z[:,2]-z[:,0])[:,None]*u[None,:,1:]).reshape(-1,3).astype('f4'))
    if not out:return np.zeros((0,6),'f4')
    P=np.concatenate(out);_,i=np.unique(np.round(P/14).astype('i4'),axis=0,return_index=True);return np.c_[P,np.concatenate(nn)][i]
def rot(a):
    x,y,z=a;c,s=np.cos,np.sin      # the game's order: Z, then Y, then X, clockwise
    X=np.array([[1,0,0],[0,c(x),s(x)],[0,-s(x),c(x)]]);Y=np.array([[c(y),0,-s(y)],[0,1,0],[s(y),0,c(y)]]);Z=np.array([[c(z),s(z),0],[-s(z),c(z),0],[0,0,1]]);return X@Y@Z if False else Z@Y@X
def main():
    import coaster_kit as B,vanilla as V,glob
    from ba2 import BA2
    t0=time.time();cells,names,refs=pickle.load(open(sys.argv[1],'rb'));base=pickle.load(open(sys.argv[2],'rb'));c=next(c for c,n in cells.items() if n=='DLC06VaultWorkshop')
    D=Path(str(B.V.DATA));A=[BA2(str(D/f)) for f in('DLCworkshop03 - Main.ba2','Fallout4 - Meshes.ba2','Fallout4 - MeshesExtra.ba2') if (D/f).exists()];ix=[{q.lower():q for q in a.names} for a in A]
    def model(f):
        r=names.get(f) if f>>24 else base.get(f);return r if r else ('?',hex(f),'')
    HIDE=set(json.loads((R/'film/vault_hide.json').read_text())) if (R/'film/vault_hide.json').exists() else set();store=R/'build/vault_models.pkl';old=pickle.load(open(store,'rb')) if store.exists() else {};solid=np.zeros(N,'u1');face=np.zeros(N,'u1');cache={};miss=collections.Counter();used=[];skip=collections.Counter();pts=0
    for fid,b,pos,sc,fl in refs[c]:
        ty,ed,m=model(b);m=m.lower()
        if ty not in('STAT','SCOL','MSTT','FURN','ACTI','CONT','DOOR','TREE','FLOR','TERM') or not m or fl&0x820 or 'marker' in m or m.startswith('effects') or '\\fx' in m or 'fxlight' in m:skip[ty]+=1;continue
        if fid&0xffffff in HIDE:skip['hidden']+=1;continue
        if m not in cache and m in old:cache[m]=old[m]
        if m not in cache:
            cache[m]=None
            for a,i in zip(A,ix):
                k=i.get('meshes\\'+m)
                if k:
                    try:cache[m]=load(V.Q.nif.Nif(a.get(k)),V.Q)
                    except Exception as e:miss['bad '+m+' '+repr(e)[:60]]+=1
                    break
        P=cache[m]
        if P is None:miss[m]+=1;continue
        if not len(P):continue
        O=rot(pos[3:]);w=P[:,:3]@O.T*sc+np.array(pos[:3]);nz=P[:,3:]@O.T[:,2];g=np.floor((w-LO)/S).astype(int);ok=((g>=0)&(g<N)).all(1);g=g[ok];nz=nz[ok];pts+=len(g)
        code=3 if 'dirtpile' in m and 'flat' not in m else 2 if ty in('CONT','FURN','MSTT') or 'scrap' in ed.lower() or m.startswith(LOOSE) else 1
        v=solid[g[:,0],g[:,1],g[:,2]];solid[g[:,0],g[:,1],g[:,2]]=np.where(v==1,1,np.where(v==0,code,np.minimum(v,code)))
        if code!=1:used.append((fid,code,m.split('\\')[-1],[round(x) for x in w.min(0)],[round(x) for x in w.max(0)]));continue
        q=g[nz>.15];face[q[:,0],q[:,1],q[:,2]]|=1;q=g[nz<-.15];face[q[:,0],q[:,1],q[:,2]]|=2
        used.append((fid,ty,m.split('\\')[-1],[round(x) for x in w.min(0)],[round(x) for x in w.max(0)]))
    if len(cache)>len(old):pickle.dump(cache,open(store,'wb'))
    np.savez(R/'build/vault_map.npz',solid=solid,face=face,lo=LO,s=S);(R/'build/vault_used.json').write_text(json.dumps(used))
    print('%.0f s'%(time.time()-t0),len(used),'pieces',len(cache),'models',pts,'points',dict(skip));print(miss.most_common(12))
if __name__=='__main__':main()
