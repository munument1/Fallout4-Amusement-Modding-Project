"""Do the collision shapes of two joined pieces overlap?  Overlap stops the workshop from snapping them.  python test/clash.py"""
import sys,itertools
sys.dont_write_bytecode=True
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'test'),str(R/'src'),str(R/'station-kit')];sys.argv=['x']
import stand as T,numpy as np,build_station as Q
def axes(p):
    d=[p[j]-p[i] for i,j in itertools.combinations(range(8),2)];n=[];e=[]
    for v in d:
        l=np.linalg.norm(v)
        if l>1e-6:e.append(v/l)
    for a,b in itertools.combinations(e,2):
        c=np.cross(a,b);l=np.linalg.norm(c)
        if l>1e-3:
            c/=l;q=p@c
            if min(np.sum(abs(q-q.max())<.01),np.sum(abs(q-q.min())<.01))>=3 or max(np.sum(abs(q-q.max())<.01),np.sum(abs(q-q.min())<.01))>=4:n.append(c)
    return n,e
def depth(a,b):
    (na,ea),(nb,eb)=axes(a),axes(b);best=1e9
    for c in na+nb+[v/np.linalg.norm(v) for v in(np.cross(x,y) for x in ea[:12] for y in eb[:12]) if np.linalg.norm(v)>1e-2]:
        p,q=a@c,b@c;best=min(best,min(p.max(),q.max())-max(p.min(),q.min()))
    return best      # below 0: the gap left between them
def hits():
    h={}
    for p in Q.everything():h[p.name]=[np.asarray(v,float) for v in Q.slim(Q.reframe(p)).hit]
    h['station']=[np.asarray(v,float) for v in Q.boarding().hit]+[np.asarray(v,float) for v in T.B.boxes('station')];h['straight']=[np.asarray(v,float) for v in T.B.boxes('straight')];return h
if __name__=='__main__':
    H=hits()
    for v in H['station']:print('station',v.min(0).round(),v.max(0).round())
    for k,(h,at,y,i,w,e,l) in T.cases().items():
        if h not in H or w not in H:print(k,'no data');continue
        at=np.array(at,float)
        for g in T.places(h,at,y,i,w):
            o=[]
            for a,x in enumerate(H[h]):
                X=np.array([T.turn(q,y) for q in x])
                for b,v in enumerate(H[w]):
                    V=np.array([g[0]-at+T.turn(q,g[2]) for q in v])
                    if (X.min(0)<V.max(0)+9).all() and (V.min(0)<X.max(0)+9).all():
                        d=depth(X,V)
                        o.append((round(float(-d),1),a,b))
            print(k,g[0].round().tolist(),round(g[2]),'closest (gap, shape, shape)',sorted(o)[:4])
