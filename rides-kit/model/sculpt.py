"""Sculpting with volumes: rounded lumps that melt into each other and carve each other, turned into one skin.  Runs inside Blender."""
import numpy as np
def smin(a,b,k):
    h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k):return -smin(-a,-b,k)
class Clay:
    """Field over a box, in the units of the drawing.  p arrays are (x, y, z); every stroke is mirrored in y."""
    def __init__(s,lo,hi,step):
        s.lo=np.array(lo,float);s.step=step;n=np.ceil((np.array(hi)-s.lo)/step).astype(int)+1
        g=[s.lo[i]+step*np.arange(n[i]) for i in range(3)];s.X,s.Y,s.Z=(a.astype('f4') for a in np.meshgrid(*g,indexing='ij'));s.Y=np.abs(s.Y);s.f=np.full(s.X.shape,1e3,'f4')
    def near(s,lo,hi,pad=16.):
        """only the cells round a stroke: y is mirrored, so both sides are taken"""
        lo,hi=np.array(lo,float)-pad,np.array(hi,float)+pad;m=max(abs(lo[1]),abs(hi[1]));lo[1],hi[1]=-m,m;o=[]
        for i in range(3):a=int(np.floor((lo[i]-s.lo[i])/s.step));b=int(np.ceil((hi[i]-s.lo[i])/s.step))+1;o.append(slice(max(0,a),max(0,min(s.f.shape[i],b))))
        return tuple(o)
    def cone(s,w,a,b,ra,rb,flat):
        """Rounded cone from a to b; flat squeezes a direction (0.6 = 60 % as wide there)."""
        k=np.array(flat,float);a=np.array(a,float)/k;b=np.array(b,float)/k;d=b-a;L=max(float(d@d),1e-6);x,y,z=s.X[w]/k[0]-a[0],s.Y[w]/k[1]-a[1],s.Z[w]/k[2]-a[2]
        t=np.clip((x*d[0]+y*d[1]+z*d[2])/L,0,1);return (np.sqrt((x-t*d[0])**2+(y-t*d[1])**2+(z-t*d[2])**2)-(ra+(rb-ra)*t))*float(k.min())
    def chain(s,q,flat=(1,1,1),k=6.):
        """q: (x, y, z, radius)..."""
        q=smooth(q,4);r=q[:,3].max();w=s.near((q[:,:3]-r).min(0),(q[:,:3]+r).max(0));f=np.full(s.f[w].shape,1e3,'f4')
        for a,b in zip(q,q[1:]):f=np.minimum(f,s.cone(w,a[:3],b[:3],a[3],b[3],flat))
        return w,f
    def ball(s,c,r):
        r=np.array(r,float)*np.ones(3);c=np.array(c,float);w=s.near(c-r,c+r);q=np.sqrt(((s.X[w]-c[0])/r[0])**2+((s.Y[w]-c[1])/r[1])**2+((s.Z[w]-c[2])/r[2])**2);return w,((q-1)*float(r.min())).astype('f4')
    def add(s,g,k=8.):w,g=g if isinstance(g,tuple) else (...,g);s.f[w]=smin(s.f[w],g,k);return s
    def cut(s,g,k=4.):w,g=g if isinstance(g,tuple) else (...,g);s.f[w]=smax(s.f[w],-g,k);return s
    def skin(s,adapt=0.):
        import openvdb as vdb
        g=vdb.FloatGrid(1e3);g.copyFromArray(s.f);g.transform=vdb.createLinearTransform(s.step);v,t,q=g.convertToPolygons(isovalue=0.,adaptivity=adapt)
        return v+s.lo,[tuple(map(int,a[::-1])) for a in t]+[tuple(map(int,a[::-1])) for a in q]
def smooth(q,n=6):
    """Catmull-Rom through the given points."""
    q=np.array(q,float)
    if len(q)<3:return q
    p=np.vstack([2*q[0]-q[1],q,2*q[-1]-q[-2]]);o=[]
    for i in range(1,len(p)-2):
        a,b,c,d=p[i-1:i+3]
        for t in np.arange(n)/n:o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.vstack([o,q[-1]])
