import sys
sys.dont_write_bytecode=True
from build_station import *
def read(raw):
    n=nif.Nif(raw);out=[]
    for typ,blob in zip(n.types,n.b):
        if typ!='BSTriShape':continue
        u=K.unpack(blob);v=u['vert']
        pts=np.frombuffer(v[:,:6].tobytes(),'<f2').reshape(-1,3).astype(float)
        out.append([pts.tolist(),u['tri'].tolist(),n.str[struct.unpack_from('<i',blob)[0]]])
    return out
def scene():
    data={f.stem:read(f.read_bytes()) for f in (D/'out').glob('*.nif')}
    data['station']=[]
    for i in (4,8):
        b,v,t=K.bend(nif.Nif(base).b[i],'station',i==8)
        data['station'].append([v.tolist(),K.unpack(b)['tri'].tolist(),'rail:'+str(i==8 and 1 or 0)])
    data['support']=read(A.get(V.P+PIPE[0]+'.nif'))
    for i,v in enumerate(data['support']):v[2]='support:'+str(i)
    dump('scene.json',data)
if __name__=='__main__':scene()
