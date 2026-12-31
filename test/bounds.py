"""How far the visible models and the record's placement boxes of two joined pieces reach into each other."""
import sys,struct;sys.dont_write_bytecode=True;sys.argv=['x'];sys.path.insert(0,'test')
import stand as S,numpy as np
esp=(S.B.OUT/(S.B.NAME+'.esp')).read_bytes() if (S.B.OUT/(S.B.NAME+'.esp')).exists() else next(S.B.OUT.glob('*.esp')).read_bytes()
def records():
    o={};q=0
    def walk(a,b):
        while a<b:
            t=esp[a:a+4];n=struct.unpack_from('<I',esp,a+4)[0]
            if t==b'GRUP':walk(a+24,a+n)
            else:
                d=esp[a+24:a+24+n];i=struct.unpack_from('<I',esp,a+12)[0]&0xffffff;k={};p=0
                while p+6<=len(d):
                    s=d[p:p+4];m=struct.unpack_from('<H',d,p+4)[0];k.setdefault(s,d[p+6:p+6+m]);p+=6+m
                o[i]=(t,k)
            a+=24+n if t!=b'GRUP' else n
    walk(0,len(esp));return o
R=records()
def verts(k):
    n=S.B.nif.Nif((S.KIT/(k+'.nif')).read_bytes());out=[]
    for i,t in enumerate(n.types):
        if 'TriShape' in t:
            m=n.mesh(i) if hasattr(n,'mesh') else None
            if m is not None:out.append(m)
    return out
if __name__=='__main__':
    for name,(host,at,yaw,p,want,*_) in S.cases().items():
        f=S.form(want)&0xfff;g=S.form(host)&0xfff;a=R.get(g);b=R.get(f);box=lambda r:struct.unpack('<6h',r[1][b'OBND']) if r and b'OBND' in r[1] else None
        A,Bx=box(a),box(b);res=[]
        for q,_,h in S.places(host,np.array(at,float),yaw,p,want):
            c=lambda x,o,t:np.array([o+S.turn((x[i],x[j],x[l]),t) for i in(0,3) for j in(1,4) for l in(2,5)])
            u,v=c(A,np.array(at,float),yaw),c(Bx,q,h or 0);res.append(np.round(np.minimum(u.max(0),v.max(0))-np.maximum(u.min(0),v.min(0)),1).tolist())
        print(name,host,A,want,Bx,'overlap',res)
