"""The files for players: main file (ESP, two archives, view plugin with its source) and the Korean ESP.
python -X utf8 src/release.py [version]  -> dist/.  Every file is unpacked again and compared with what went in."""
import sys,struct,zlib,pathlib,zipfile,hashlib,re,json
sys.dont_write_bytecode=True
HERE=pathlib.Path(__file__).resolve().parent;ROOT=HERE.parent;sys.path[:0]=[str(HERE),str(ROOT.parent/'old-west/src/tools')]
import coaster_kit as B,names_ko as KO,dx10
from ba2 import BA2
VERSION=sys.argv[1] if len(sys.argv)>1 else '1.1.1';DIST=ROOT/'dist';TITLE='WastelandCoasters';DATE=(2027,1,2,0,0,0);NAME=B.NAME;U=lambda b,p:struct.unpack_from('<I',b,p)[0]
crc=lambda s:zlib.crc32(s.lower().encode(),0xffffffff)^0xffffffff
def key(n):d,f=n.lower().rsplit('\\',1);s,e=f.rsplit('.',1);return crc(s),e.encode()[:4].ljust(4,b'\0'),crc(d)
def archive(names,blobs):
    assert len(set(map(key,names)))==len(names);off=24+36*len(names);E,D=bytearray(),bytearray()
    for n,b in zip(names,blobs):
        c=b if n.lower().endswith('.wav') else zlib.compress(b,9);c=c if len(c)<len(b) else b
        E+=struct.pack('<I4sIIQIII',*key(n),0x00100100,off+len(D),0 if c is b else len(c),len(b),0xBAADF00D);D+=c
    return struct.pack('<4sI4sIQ',b'BTDX',1,b'GNRL',len(names),off+len(D))+E+D+b''.join(struct.pack('<H',len(n))+n.encode() for n in names)
def modern(b):
    """An older DDS head (DXT1, BC5U) as the DX10 one the archive writer reads; the picture itself stays."""
    fmt={b'DXT1':71,b'DXT5':77,b'BC5U':83,b'ATI2':83}.get(b[84:88])
    if b[84:88]==b'DX10':return b
    h,w=struct.unpack_from('<2I',b,12);m=max(1,U(b,28));return struct.pack('<4s7I11x',b'DDS ',124,0xa1007,h,w,dx10.mip_size(w,h,fmt),0,m).ljust(76,b'\0')+struct.pack('<II4s5I5I5I',32,4,b'DX10',*([0]*5),0x401008,0,0,0,0,fmt,3,0,1,0)+b[128:]
def halve(b,top):
    """Leaves out the largest steps of a picture that is larger than it needs to be."""
    while max(struct.unpack_from('<2I',b,12))>top:h,w=struct.unpack_from('<2I',b,12);m=U(b,28);f=U(b,128);b=struct.pack('<4s7I11x',b'DDS ',124,0xa1007,h//2,w//2,dx10.mip_size(w//2,h//2,f),0,m-1).ljust(76,b'\0')+b[76:148]+b[148+dx10.mip_size(w,h,f):]
    return b
def write(path,items):
    with zipfile.ZipFile(path,'w') as q:
        for n,b in items:i=zipfile.ZipInfo(n,DATE);i.create_system=0;i.external_attr=0x20;q.writestr(i,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
    with zipfile.ZipFile(path) as q:assert q.testzip() is None and q.namelist()==[n for n,_ in items] and all(q.read(n)==b for n,b in items)
    print(path.name,path.stat().st_size,hashlib.sha256(path.read_bytes()).hexdigest(),flush=True)
def translate(raw,T):
    """Names, verbs, menu texts only. Record numbers and everything else stay."""
    done=set()
    def body(t,b):
        o=b'';q=0;big=None
        while q<len(b):
            k=b[q:q+4];l=struct.unpack_from('<H',b,q+4)[0]
            if k==b'XXXX':big=U(b,q+6);o+=b[q:q+10];q+=10;continue
            n=big or l;v=b[q+6:q+6+n];head=b[q:q+6];q+=6+n;big=None
            if (k in(b'FULL',b'ATTX',b'ITXT') and t!=b'RACE' or k==b'DESC' and t==b'MESG') and v.strip(b'\0'):s=v[:-1].decode();done.add(s);v=T[s].encode('utf8')+b'\0';head=k+struct.pack('<H',len(v))
            o+=head+v
        return o
    def walk(p,e):
        o=b''
        while p<e:
            n=U(raw,p+4)
            if raw[p:p+4]==b'GRUP':q=walk(p+24,p+n);o+=raw[p:p+4]+struct.pack('<I',len(q)+24)+raw[p+8:p+24]+q;p+=n
            else:q=body(raw[p:p+4],raw[p+24:p+24+n]);o+=raw[p:p+4]+struct.pack('<I',len(q))+raw[p+8:p+24]+q;p+=24+n
        return o
    return walk(0,len(raw)),done
def needed(files):
    """Textures no material or model names are left at home."""
    text=b'\n'.join(b.lower().replace(b'/',b'\\') for n,b in files.items() if n.lower().endswith(('.nif','.bgsm','.bgem','.esp')));out=[]
    for n in files:
        if n.lower().endswith('.dds') and n.lower().replace('/','\\').split('\\',1)[1].encode() not in text:out.append(n)
    return out
def main():
    with zipfile.ZipFile(B.OUT/(NAME+'.zip')) as q:files={n:q.read(n) for n in q.namelist()}
    for n in files:
        if n.endswith('.bgsm') and not any(n.split('/',1)[1].lower().replace('/','\\').encode() in b.lower().replace(b'/',b'\\') for k,b in files.items() if k.endswith('.nif')):print('material without a model',n)
    gone=[n for n in files if n.endswith('.bgsm') and not any(n.split('/',1)[1].lower().replace('/','\\').encode() in b.lower().replace(b'/',b'\\') for k,b in files.items() if k.endswith('.nif'))]
    for n in gone:del files[n]
    idle=needed(files);print('unused textures',idle)
    for n in idle:del files[n]
    raw=files.pop(NAME+'.esp');T=sorted(n for n in files if n.endswith('.dds'));F=sorted(n for n in files if n not in T);bs=lambda n:n.replace('/','\\')
    tb=[halve(modern(files[n]),2048) for n in T];ma=archive(list(map(bs,F)),[files[n] for n in F]);tx=dx10.create(list(map(bs,T)),tb,key);DIST.mkdir(exist_ok=True)
    back=dx10.unpack(tx,key);assert back==dict(zip(map(bs,T),tb)),'textures'
    (DIST/'check.ba2').write_bytes(ma);a=BA2(DIST/'check.ba2');assert {n.lower():a.get(n) for n in a.names}=={bs(n).lower():files[n] for n in F},'archive';a.f.close();(DIST/'check.ba2').unlink()
    V=ROOT/'view-plugin';src=[('F4SE/Plugins/P1NCoasterView source/'+n,(V/n).read_bytes()) for n in('src/main.cpp','CMakeLists.txt','build.bat','LICENSE.txt','NOTICE.txt')]
    write(DIST/f'{TITLE}-{VERSION}.zip',[(NAME+'.esp',raw),(f'{NAME} - Main.ba2',ma),(f'{NAME} - Textures.ba2',tx),('F4SE/Plugins/P1NCoasterView.dll',(ROOT/'build/view/P1NCoasterView.dll').read_bytes())]+src)
    K=KO.table();same,all_=translate(raw,{s:s for s in KO.texts(raw)});assert same==raw;ko,_=translate(raw,K);write(DIST/f'{TITLE}-Korean-{VERSION}.zip',[(NAME+'.esp',ko)])
    print('models',sum(n.endswith('.nif') for n in F),'materials',sum(n.endswith('.bgsm') for n in F),'scripts',sum(n.endswith('.pex') for n in F),'sounds',sum(n.endswith('.wav') for n in F),'textures',len(T),'texts',len(all_))
if __name__=='__main__':main()
