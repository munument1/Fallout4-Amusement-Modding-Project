"""What stands on the test ground: terrain height and every placed thing near the origin.  python test/site.py"""
import struct,zlib,sys,math
from pathlib import Path
sys.dont_write_bytecode=True
import numpy as np
ESM=Path('C:/Program Files (x86)/Steam/steamapps/common/Fallout 4/Data/Fallout4.esm');C=(75008.,-62848.,964.)
def run(R=1500):
    f=ESM.open('rb');lands=[];refs=[];base={}
    def subs(b):
        q=0;big=None
        while q+6<=len(b):
            s=b[q:q+4];l=struct.unpack_from('<H',b,q+4)[0];q+=6
            if s==b'XXXX':big=struct.unpack_from('<I',b,q)[0];q+=l;continue
            if big is not None:l=big;big=None
            yield s,b[q:q+l];q+=l
    def walk(end,cell):
        while f.tell()<end:
            at=f.tell();h=f.read(24);t=h[:4];n=struct.unpack_from('<I',h,4)[0]
            if t==b'GRUP':
                k=struct.unpack_from('<i',h,12)[0];lab=h[8:12]
                if k==0 and lab!=b'WRLD':f.seek(at+n);continue
                if k==1 and struct.unpack('<I',lab)[0]!=0x3c:f.seek(at+n);continue
                if k in(4,5):
                    y,x=struct.unpack('<hh',lab);s=4096*(32 if k==4 else 8)
                    if not(x*s-R<=C[0]<=(x+1)*s+R and y*s-R<=C[1]<=(y+1)*s+R):f.seek(at+n);continue
                walk(at+n,cell);f.seek(at+n);continue
            fl,i=struct.unpack_from('<II',h,8);b=f.read(n)
            if t not in(b'CELL',b'LAND',b'REFR'):continue
            if fl&0x40000:b=zlib.decompress(b[4:])
            d=dict(subs(b))
            if t==b'CELL' and b'XCLC' in d:cell=struct.unpack_from('<ii',d[b'XCLC'])
            elif t==b'LAND' and b'VHGT' in d:lands.append((cell,d[b'VHGT']))
            elif t==b'REFR' and b'DATA' in d:
                p=struct.unpack('<6f',d[b'DATA'])
                if math.hypot(p[0]-C[0],p[1]-C[1])<R:refs.append((i,struct.unpack('<I',d[b'NAME'])[0],p,fl))
    f.seek(0);h=f.read(24);f.seek(struct.unpack_from('<I',h,4)[0],1);walk(ESM.stat().st_size,None);f.close();return lands,refs
def ground(lands):
    g={}
    for c,v in lands:
        o=struct.unpack_from('<f',v)[0];d=np.frombuffer(v,'i1',1089,4).reshape(33,33).astype(float);col=np.cumsum(d[:,0])+o;z=np.cumsum(np.c_[col,d[:,1:]],axis=1)*8;g[c]=z
    def at(x,y):
        X,Y=x+C[0],y+C[1];c=(math.floor(X/4096),math.floor(Y/4096))
        if c not in g:return None
        u,v=(X-c[0]*4096)/128,(Y-c[1]*4096)/128;i,j=min(int(u),31),min(int(v),31);a,b=u-i,v-j;z=g[c];return float((z[j,i]*(1-a)+z[j,i+1]*a)*(1-b)+(z[j+1,i]*(1-a)+z[j+1,i+1]*a)*b)-C[2]
    return at
if __name__=='__main__':
    lands,refs=run();at=ground(lands);print('ground height above the test origin; x across, y down')
    xs=range(-640,641,128);print('      ',*[f'{x:6}' for x in xs])
    for y in range(1408,-513,-128):print(f'{y:6}',*[f'{at(x,y):6.0f}' if at(x,y) is not None else '     -' for x in xs])
    names={};b=ESM.read_bytes()
    for i,n,p,fl in sorted(refs,key=lambda r:r[2][1]):
        x,y,z=p[0]-C[0],p[1]-C[1],p[2]-C[2]
        if abs(x)<700 and -500<y<1500:
            if n not in names:
                q=b.find(struct.pack('<I',n)+b[0:0]);names[n]=None
                while q>0:
                    t=b[q-12:q-8]
                    if t in(b'STAT',b'SCOL',b'TREE',b'FLOR',b'MSTT',b'ACTI',b'CONT',b'MISC',b'FURN',b'LIGH',b'SOUN',b'TERM',b'DOOR',b'IDLM',b'TXST') and b[q+12:q+16]==b'EDID':m=struct.unpack_from('<H',b,q+16)[0];names[n]=(t.decode(),b[q+18:q+17+m].decode('latin1'));break
                    q=b.find(struct.pack('<I',n),q+4)
            print(f'{i:06x}',names[n],[round(v) for v in(x,y,z)],'off' if fl&0x800 else '')
