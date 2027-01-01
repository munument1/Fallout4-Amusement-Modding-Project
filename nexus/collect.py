"""Reads every model of the kit back at rest, with the pictures its materials name, for the parts guide.  Output build/guide (game pictures stay out of the repository)"""
import sys,struct,glob,io,zlib,re
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'src'),str(R/'rides-kit')];sys.dont_write_bytecode=True
import numpy as np,export as E
from PIL import Image
Q=E.Q;O=R/'build/guide';S=struct.unpack_from;mats={};ROWS=set()
def dump(f):
    n=Q.nif.Nif(f.read_bytes());up={};M={}
    for i,(t,x) in enumerate(zip(n.types,n.b)):
        if t in('NiNode','BSFadeNode','BSTriShape'):
            p=16+4*S('<I',x,4)[0];M[i]=(np.array(S('<3f',x,p)),np.array(S('<9f',x,p+12)).reshape(3,3),S('<f',x,p+48)[0])
            if t!='BSTriShape':c=p+56;up.update({k:i for k in S(f'<{S("<I",x,c)[0]}i',x,c+4)})
    o={}
    for i,(t,x) in enumerate(zip(n.types,n.b)):
        if t!='BSTriShape':continue
        c=16+4*S('<I',x,4)[0]+56;ds,nt,nv=S('<QIH',x,c+28);w=(ds&15)*4
        if not nt:continue
        b=np.frombuffer(x,'u1',nv*w,c+46).reshape(nv,w);full=ds>>54&1;v=b[:,:12 if full else 6].copy().view('<f4' if full else '<f2').astype(float);uo=(ds>>8&15)*4;uv=b[:,uo:uo+4].copy().view('<f2').astype(float);tr=np.frombuffer(x,'<u2',nt*3,c+46+nv*w).astype(int);k=i
        while k is not None:T,A,z=M[k];v=v@A.T*z+T if k!=0 else v;k=up.get(k)          # the root stands where the ride stands
        sh=S('<i',x,c+20)[0];nm=n.str[S('<I',n.b[sh],4)[0]].lower().replace('/','\\');nm=nm[nm.find('materials\\')+10:] if 'materials\\' in nm else nm;mats.setdefault(nm,None)
        if nm.endswith('paintedmetal01.bgsm') and ds>>49&1:          # the vertex colour picks the row of the palette
            co=(ds>>24&15)*4;r=b[:,co][tr].reshape(-1,3).mean(1).round().astype(int)
            for q in np.unique(r):ROWS.add(int(q));j=np.repeat(r==q,3);o[f'{i}x{q}|{nm}@{q}']=np.c_[v[tr],uv[tr]][j]
        else:o[f'{i}|{nm}']=np.c_[v[tr],uv[tr]]
    np.savez(O/'npz'/(f.stem+'.npz'),**{k.replace('\\','+').replace('/','+'):a for k,a in o.items()});return o
def textures():
    want={}
    low={};C=__import__('coaster_kit')
    for b in sorted(C.V.DATA.glob('*.ba2')):
        with open(b,'rb') as h:
            if h.read(12)[8:]!=b'GNRL':continue
        a=C.BA2(b);low.update({q.lower().replace('/','\\'):(a,q) for q in a.names if q.lower().startswith('materials')})
    for m in mats:
        own=R/'build/rides/Materials'/m.replace('\\','/');k=low.get('materials\\'+m);b=own.read_bytes() if own.is_file() else k[0].get(k[1]) if k else b''
        t=re.search(rb'([\w\\/ .-]+?_d\.dds)',b,re.I);name=t[1].decode().lower().replace('/','\\') if t else None;name=name[9:] if name and name.startswith('textures\\') else name;mats[m]=name;g=re.search(rb'([\w\\/ .-]*(?:gradient|_lgrad|palette)[\w\\/ .-]*\.dds)',b,re.I);g and want.setdefault('dlc04\\architecture\\paintedmetal01_lgrad.dds',None)
        if not name:print('no picture',m,len(b));continue
        q=R/'build/rides/Textures'/name.replace('\\','/');want[name]=q if q.is_file() else None
    left={'textures\\'+k for k,v in want.items() if v is None}
    for k,f in want.items():
        if f:Image.open(f).convert('RGBA').resize((512,512) if Image.open(f).size[0]>512 else Image.open(f).size).save(O/'tx'/(k.replace('\\','+')+'.png'))
    for b in glob.glob(str(E.Q.nif and __import__('coaster_kit').V.DATA/'*extures*.ba2')):
        with open(b,'rb') as h:
            _,_,kind,n,at=struct.unpack('<4sI4sIQ',h.read(24))
            if kind!=b'DX10':continue
            rec=[]
            for _ in range(n):q=struct.unpack('<I4sIBBHHHBBBB',h.read(24));rec.append((q,[struct.unpack('<QIIHHI',h.read(24)) for _ in range(q[4])]))
            h.seek(at);names=[h.read(struct.unpack('<H',h.read(2))[0]).decode('latin1').lower().replace('/','\\') for _ in range(n)]
            for k,(q,C) in zip(names,rec):
                if k not in left:continue
                left.discard(k);H,W,fmt=q[6],q[7],q[9];off,pk,un,*_=C[0];h.seek(off);d=zlib.decompress(h.read(pk)) if pk else h.read(un)
                hd=struct.pack('<4s7I44x',b'DDS ',124,0x1007,H,W,0,0,1)+struct.pack('<2I4s5I',32,4,b'DX10',0,0,0,0,0)+struct.pack('<5I',0x1000,0,0,0,0)+struct.pack('<5I',fmt,3,0,1,0);im=Image.frombuffer('RGBA',(W,H),d[:W*H*4],'raw','BGRA',0,1) if fmt in(87,91) else Image.open(io.BytesIO(hd+d)).convert('RGBA');im.thumbnail((768,768));im.save(O/'tx'/(k[9:].replace('\\','+')+'.png'))
    print('not found',left)
if __name__=='__main__':
    for f in [*sorted((R/'build/kit/Meshes/P1NCoaster').glob('*.nif')),*sorted((R/'build/rides/Meshes/P1NCoaster').glob('*.nif'))]:
        try:dump(f)
        except Exception as e:print('!!',f.stem,repr(e)[:120])
    textures();import json
    T='dlc04+architecture+paintedmetal01_';G=np.asarray(Image.open(O/'tx'/(T+'lgrad.dds.png')).convert('RGB'));D=np.asarray(Image.open(O/'tx'/(T+'d.dds.png')).convert('RGB'))[...,1].astype(int);m='dlc04\\architecture\\paintedmetal01.bgsm';print('rows',sorted(ROWS))
    for q in ROWS:Image.fromarray(G[round(q/255*(len(G)-1))][D*(G.shape[1]-1)//255]).save(O/'tx'/f'rail{q}.png');mats[f'{m}@{q}']=f'rail{q}'
    (O/'mats.json').write_text(json.dumps(mats,indent=1))
    print(len(mats))
