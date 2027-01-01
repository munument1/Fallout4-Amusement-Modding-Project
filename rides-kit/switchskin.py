"""The game's switch box in the colours of our three switches instead of its blue-green: only the blue-green paint changes, dirt, rust and the lever stay.
python rides-kit/switchskin.py   (reads the game's own texture; nothing of it goes into the repository)"""
import sys,struct,glob,io,zlib
sys.dont_write_bytecode=True
from pathlib import Path
import numpy as np
from PIL import Image
D=Path(__file__).resolve().parent;sys.path[:0]=[str(D.parent/'src'),str(D)]
import export as E,coaster_kit as B
from ba2 import BA2
PAINT=dict(on=(176,128,44),off=(150,44,32),blink=(186,176,150));PATH='setdressing\\power\\powerswitchbox01'
def picture(key):
    for b in glob.glob(str(B.V.DATA/'Fallout4 - Textures*.ba2')):
        with open(b,'rb') as h:
            _,_,kind,n,at=struct.unpack('<4sI4sIQ',h.read(24));rec=[]
            for _ in range(n):q=struct.unpack('<I4sIBBHHHBBBB',h.read(24));rec.append((q,[struct.unpack('<QIIHHI',h.read(24)) for _ in range(q[4])]))
            h.seek(at);names=[h.read(struct.unpack('<H',h.read(2))[0]).decode('latin1').lower() for _ in range(n)]
            for k,(q,C) in zip(names,rec):
                if not k.endswith(key):continue
                off,pk,un,*_=C[0];h.seek(off);d=zlib.decompress(h.read(pk)) if pk else h.read(un)
                hd=struct.pack('<4s7I44x',b'DDS ',124,0x1007,q[6],q[7],0,0,1)+struct.pack('<2I4s5I',32,4,b'DX10',0,0,0,0,0)+struct.pack('<5I',0x1000,0,0,0,0)+struct.pack('<5I',q[9],3,0,1,0);return Image.open(io.BytesIO(hd+d)).convert('RGB')
if __name__=='__main__':
    im=picture(PATH+'_d.dds');a=np.asarray(im,float);print(im.size);r,g,b=a[...,0],a[...,1],a[...,2];w=np.clip(((g+b)/2-r-6)/26,0,1)[...,None];L=a@[.3,.59,.11];m=np.median(L[w[...,0]>.8]);w_=E.OUT/'png';w_.mkdir(parents=True,exist_ok=True);show=[im]
    raw=BA2(str(B.V.DATA/'Fallout4 - Materials.ba2')).get('materials\\'+PATH+'.bgsm');old=b'SetDressing/Power/PowerSwitchBox01_d.dds\0'
    for k,c in PAINT.items():
        o=a*(1-w)+np.clip(np.array(c)*(L/m)[...,None],0,255)*w;q=Image.fromarray(o.astype('u1'));q.save(w_/f'switch_{k}_d.png');show.append(q);new=f'P1NCoaster/switch_{k}_d.dds\0'.encode();part='switch_'+k
        (E.OUT/'Materials'/E.NAME/f'{part}.bgsm').write_bytes(raw.replace(struct.pack('<I',len(old))+old,struct.pack('<I',len(new))+new))
        import subprocess;subprocess.run([str(E.TEX),'-nologo','-y','-m','0','-f','BC1_UNORM','-o',str(E.OUT/'Textures'/E.NAME),str(w_/f'switch_{k}_d.png')],check=True,stdout=subprocess.DEVNULL)
    o=Image.new('RGB',(2000,500));[o.paste(q.resize((500,500)),(i*500,0)) for i,q in enumerate(show)];o.save(D.parent/'build/switchskin.jpg')
