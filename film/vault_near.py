"""Everything of the cave within reach of the planned line, and how close the car comes to it.
python film/vault_near.py <v88.pkl> <fo4n.pkl>   -> build/vault_near.npz, and a list of what the car would touch"""
import sys,json,pickle,math,numpy as np
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'film')];import vault_map as M,vault_plan as P
CAR=((-77,77),(-131.6,131.6),(-12,211))          # the car's box about the rail top
def frames(step=32):
    """-> along the whole line: place, heading and slope every `step` units, with the piece's number"""
    o=[]
    for i,q in enumerate(json.loads((R/'build/vault_line.json').read_text())['line']):
        L,b,r=P.KIT[q['piece']];n=max(1,round(L/step));pts,_,_=P.run(q['at'],q['heading'],q['piece'],n)
        for j,p in enumerate([q['at']]+pts[:-1]):o.append((*p,q['heading']+b*j/n,math.atan2(r,L),i))
    return np.array(o)
def local(P3,f):
    """points in the frame of the car: right, ahead, up"""
    d=P3-f[:3];a=math.radians(f[3]);x=d[:,0]*math.cos(a)-d[:,1]*math.sin(a);y=d[:,0]*math.sin(a)+d[:,1]*math.cos(a);c,s=math.cos(f[4]),math.sin(f[4]);return np.c_[x,y*c+d[:,2]*s,-y*s+d[:,2]*c]
def near(f,reach=900.,cell=128.):
    """-> points, number of the piece each belongs to, names"""
    cells,names,refs=pickle.load(open(sys.argv[1],'rb'));base=pickle.load(open(sys.argv[2],'rb'));C=pickle.load(open(R/'build/vault_models.pkl','rb'));used={u[0]:u for u in json.loads((R/'build/vault_used.json').read_text()) if u[1] not in(2,3)};c=next(c for c,n in cells.items() if n=='DLC06VaultWorkshop')
    lo=f[:,:2].min(0)-reach-cell;n=((f[:,:2].max(0)+reach+cell-lo)/cell).astype(int)+1;X,Y=np.meshgrid(np.arange(n[0]),np.arange(n[1]),indexing='ij');G=np.c_[X.ravel(),Y.ravel()]*cell+lo+cell/2;g=f[::6,:2];m=np.zeros(len(G),bool)
    for a in np.array_split(g,20):m|=(((G[:,None]-a[None])**2).sum(2)<reach**2).any(1)
    m=m.reshape(n);P_,I,N=[],[],[]
    for fid,b,pos,sc,fl in refs[c]:
        u=used.get(fid)
        if not u or u[3][0]>lo[0]+n[0]*cell or u[4][0]<lo[0] or u[3][1]>lo[1]+n[1]*cell or u[4][1]<lo[1]:continue
        q=C[(names.get(b) if b>>24 else base.get(b))[2].lower()][:,:3]@M.rot(pos[3:]).T*sc+np.array(pos[:3]);k=((q[:,:2]-lo)/cell).astype(int);ok=((k>=0)&(k<n)).all(1);q=q[ok];q=q[m[k[ok][:,0],k[ok][:,1]]]
        if len(q):P_.append(q.astype('f4'));I.append(np.full(len(q),len(N),'i4'));N.append('%x %s'%(fid&0xffffff,u[2]))
    return np.concatenate(P_),np.concatenate(I),N
def touch(f,Q,I,N,room=0.):
    """-> {piece of the cave: (how many points, where first, how deep)} inside the car's box grown by `room`"""
    b=np.array(CAR)+np.array([[-room,room]]*3);b[2,0]=CAR[2][0];o=np.argsort(Q[:,0]);x=Q[o,0];hit={}
    for r in f:
        a,c=np.searchsorted(x,[r[0]-260-room,r[0]+260+room]);j=o[a:c];j=j[abs(Q[j,1]-r[1])<260+room];j=j[abs(Q[j,2]-r[2])<330+room]
        if not len(j):continue
        l=local(Q[j],r);k=((l>b[:,0])&(l<b[:,1])).all(1)
        for w in np.unique(I[j[k]]):
            e=l[k&(I[j]==w)];h=hit.setdefault(N[w],[0,int(r[5]),[round(v) for v in r[:3]],[999,-999,999]]);h[0]+=len(e);h[3]=[round(min(h[3][0],e[:,0].min())),round(max(h[3][1],e[:,0].max())),round(min(h[3][2],e[:,2].min()))]
    return hit
if __name__=='__main__':
    import time;t=time.time();f=frames();Q,I,N=near(f);np.savez(R/'build/vault_near.npz',Q=Q,I=I,N=np.array(N));print('%.0f s'%(time.time()-t),len(f),'places',len(Q),'points',len(N),'pieces',flush=True)
    for w in(0.,16.):
        h=touch(f[::2],Q,I,N,w);print('room',w,len(h),'pieces touch  %.0f s'%(time.time()-t))
        for k,v in sorted(h.items(),key=lambda a:a[1][1]):print('   piece %3d'%v[1],k,v[0],v[2],'x %d..%d z from %d'%tuple(v[3]))
