"""Neon tubes and coloured bulbs for the rides.  python rides-kit/neon.py writes the materials."""
import sys,math,struct
sys.dont_write_bytecode=True
import numpy as np
import export as E
from ship import Mesh,sweep,ring
GLOW=dict(red=(1.,.07,.05),gold=(1.,.55,.07),green=(.16,1.,.10),blue=(.10,.24,1.),violet=(.62,.12,1.),pink=(1.,.10,.42));ROUND=('red','gold','green','blue','violet','pink')
def materials():
    """a flat light picture, lit in the colour; neon is brighter than a bulb"""
    from PIL import Image
    w=E.OUT/'png'
    for n,c in GLOW.items():
        for kind,mult in(('neon',2.6),('bulb',1.9)):
            k=f'ride_{kind}_{n}';Image.new('RGB',(16,16),tuple(int(255*(.35+.65*q)) for q in c)).save(w/f'{k}_d.png');Image.new('RGB',(16,16),(128,128,255)).save(w/f'{k}_n.png');Image.new('RGB',(16,16),(110,190,0)).save(w/f'{k}_s.png');E.bgsm(k,True)
            f=E.OUT/'Materials'/E.NAME/(k+'.bgsm');b=bytearray(f.read_bytes());old=struct.pack('<3f',1.,.84,.62)+struct.pack('<f',1.3);assert b.count(old)==1;i=b.find(old);b[i:i+16]=struct.pack('<4f',*c,mult);f.write_bytes(bytes(b))
    E.dds()
def tube(M,path,colour,r=3.,closed=False,up=(0,1,0),n=5):M.add(*sweep([np.asarray(p,float) for p in path],ring(r,n),up=up,closed=closed),'neon_'+colour)
def hoop(M,r,y,colours,w=3.,n=64,gap=.0,turn=0.):
    """a circle about y, in as many pieces as there are colours"""
    k=len(colours);m=max(2,n//k)
    for i,c in enumerate(colours):a=turn+(i+gap)*math.tau/k;b=turn+(i+1-gap)*math.tau/k;tube(M,[(r*math.cos(q),y,r*math.sin(q)) for q in np.linspace(a,b,m+1)],c,w)
def pieces(P):
    """the separate parts of a shape given corner by corner"""
    _,w=np.unique(P.round(1),axis=0,return_inverse=True);w=w.ravel();p=np.arange(w.max()+1)
    def f(a):
        while p[a]!=a:p[a]=p[p[a]];a=p[a]
        return a
    for a,b,c in w.reshape(-1,3):x=f(a);p[f(b)]=x;p[f(c)]=x
    r=np.array([f(a) for a in w]);return [r==k for k in np.unique(r)]
def middle(P):return (P.min(0)+P.max(0))/2
def low(r,z):return np.where(r>r.max()-4,-z,-1e9)          # the lowest corner on the outside
def edge(P,pick,out=2.,lift=0.):
    """the corners of a hoop of the model itself, one for every direction: pick(how far out, how high) says which.  The game's hoops hang a little askew,
    so a true circle would stand off them"""
    c=middle(P);r=np.hypot(P[:,0]-c[0],P[:,1]-c[1]);k=(np.arctan2(P[:,1]-c[1],P[:,0]-c[0])/math.radians(1.5)).round();k[k==-120]=120;far=r>.9*r.max();o=[]
    for b in np.unique(k[far]):
        w=np.flatnonzero(far&(k==b));q=P[w[np.argmax(pick(r[w],P[w,2]))]];d=(q-c)*(1,1,0);o.append((math.atan2(d[1],d[0]),q+d/np.linalg.norm(d)*out+(0,0,lift)))
    return [q for _,q in sorted(o,key=lambda q:q[0])]
def along(M,path,colours,w):
    """a closed line of corners, in as many tubes as there are colours"""
    L=np.array(path+[path[0]]);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))];k=len(colours);at=lambda u:np.array([np.interp(u,s,L[:,i]) for i in range(3)])
    for i,c in enumerate(colours):u,v=(i+.03)*s[-1]/k,(i+.97)*s[-1]/k;tube(M,[at(u),*[at(x) for x in s if u+3<x<v-3],at(v)],c,w,up=(0,0,1))
def neon(M):
    """-> {colour: geometry}"""
    o={}
    for k in dict.fromkeys(M.m):
        if k.startswith('neon_'):o[k]=E.soup(M.v,[M.f[i] for i,x in enumerate(M.m) if x==k],64.)
    return o
def colours(M,order=ROUND,pair=1):
    """the bulbs of a mesh, each (or each pair) in the next colour -> {colour: geometry}"""
    F=[M.f[i] for i,m in enumerate(M.m) if m=='bulb'];o={c:[] for c in order};i=-1;top=-1
    for f in F:
        if min(f)>top:i+=1;top=max(f)
        top=max(top,*f);o[order[i//pair%len(order)]].append(f)
    return {c:E.soup(M.v,f,64.) for c,f in o.items() if f}
def put(m,name,M=None,lamps=None,into=None,d=(0,0,0),move=(0,0,0),pair=1,order=ROUND):
    """adds the tubes of M and the bulbs of lamps to a ride model"""
    S_=lambda g:(g[0]+np.asarray(d,float),*g[1:])
    if M is not None:[m.shape(f'{name}_{k}',S_(g),'ride_'+k,into,move) for k,g in neon(M).items()]
    if lamps is not None:[m.shape(f'{name}_bulb_{k}',S_(g),'ride_bulb_'+k,into,move) for k,g in colours(lamps,order,pair).items()]
if __name__=='__main__':materials();print('written')
