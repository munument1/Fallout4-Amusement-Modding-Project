"""How far every neon tube stands from the model it belongs to.   python test/neon_gap.py ride_teacups ..."""
import sys,struct;sys.dont_write_bytecode=True;sys.path[:0]=['src','rides-kit'];import numpy as np,export as E
class Near:
    """distance to the nearest of many points, looked for within 40 units"""
    def __init__(s,P):P=P[np.argsort(P[:,0])].astype('f4');s.P=P;s.x=P[:,0]
    def query(s,q):
        o=np.full(len(q),40.)
        for i,p in enumerate(q.astype('f4')):
            a,b=np.searchsorted(s.x,(p[0]-40,p[0]+40));w=s.P[a:b];w=w[(abs(w[:,1]-p[1])<40)&(abs(w[:,2]-p[2])<40)]
            if len(w):o[i]=min(40.,np.sqrt(((w-p)**2).sum(1).min()))
        return [o]
Q=E.Q
def shapes(path,raw=None):
    """name of the shape -> triangles, at rest, in the model's own space"""
    n=Q.nif.Nif(raw or open(path,'rb').read());up={};at={};o={}
    for i,(t,x) in enumerate(zip(n.types,n.b)):
        if t in('NiNode','BSFadeNode'):
            p=16+4*struct.unpack_from('<I',x,4)[0];at[i]=(np.array(struct.unpack_from('<9f',x,p+12)).reshape(3,3),np.array(struct.unpack_from('<3f',x,p)));c=p+56;up.update({k:i for k in struct.unpack_from(f'<{struct.unpack_from("<I",x,c)[0]}i',x,c+4)})
    for i,(t,x) in enumerate(zip(n.types,n.b)):
        if 'TriShape' not in t:continue
        c=16+4*struct.unpack_from('<I',x,4)[0]+56;ds,nt,nv=struct.unpack_from('<QIH',x,c+28);st=(ds&15)*4;b=np.frombuffer(x,'u1',nv*st,c+46).reshape(nv,-1);full=ds>>54&1;v=b[:,:12 if full else 6].copy().view('<f4' if full else '<f2').astype(float);tri=np.frombuffer(x,'<u2',nt*3,c+46+nv*st).astype(int);k=up.get(i)
        while k is not None:
            if k!=0:v=v@at[k][0]+at[k][1]
            k=up.get(k)
        sh=struct.unpack_from('<i',x,c+20)[0];nm=n.str[struct.unpack_from('<I',n.b[sh],4)[0]].split('\\')[-1][:-5];o[(i,n.str[struct.unpack_from('<I',x,0)[0]],nm)]=v[tri].reshape(-1,3,3)
    return o
def dense(T,step=9.):
    """points spread over the triangles"""
    O=[]
    a=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2;L=np.max([np.linalg.norm(T[:,i]-T[:,j],axis=1) for i,j in((0,1),(1,2),(2,0))],0);k=np.clip(np.ceil(L/step).astype(int),1,90)
    for q in np.unique(k):
        t=T[k==q];i,j=np.mgrid[0:q+1,0:q+1];m=i+j<=q;u,v=i[m]/q,j[m]/q;O.append((t[:,None,0]*(1-u-v)[None,:,None]+t[:,None,1]*u[None,:,None]+t[:,None,2]*v[None,:,None]).reshape(-1,3))
    return np.concatenate(O)
if __name__=='__main__':
    for k in sys.argv[1:]:
        G=shapes(f'build/rides/Meshes/P1NCoaster/{k}.nif');lit=lambda q:q[2].startswith(('ride_neon','ride_bulb_'));solid=[v for q,v in G.items() if not q[2].startswith(('ride_neon','ride_bulb_'))]
        if k=='ride_big_lights':solid=list(shapes('',Q.A.get(next(a for a in Q.A.names if a.lower().endswith('\\dlc04rideferriswheel01anim.nif') and '\\lod\\' not in a.lower()))).values())
        if not solid or not any(map(lit,G)):print(k,'no neon or no model');continue
        tree=Near(dense(np.concatenate(solid)));by={}
        for q,v in G.items():
            if lit(q):
                P=dense(v,20.);P=P[np.linspace(0,len(P)-1,min(len(P),(90 if k=='ride_big_lights' else 260))).astype(int)];d=tree.query(P)[0];by.setdefault(q[1].split('_neon')[0].split('_bulb_ride')[0].rsplit('_bulb_',1)[0]+(' bulbs' if '_bulb_' in q[1] else ''),[]).append((d,P))
        for n,L in by.items():d=np.concatenate([a for a,_ in L]);print(f'{k:20}{n:22} median {np.median(d):6.1f}  90% {np.quantile(d,.9):6.1f}  worst {d.max():6.1f}  farther than 9: {(d>9).mean()*100:4.0f}%')
