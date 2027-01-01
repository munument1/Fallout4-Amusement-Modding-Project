"""What a new release changes for a save made with an older one: record numbers, records and packed files.   python test/compare.py <older dist ZIP> <newer dist ZIP>"""
import sys,zipfile,tempfile,hashlib,struct
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'src'),str(R.parent/'old-west/src/tools')];sys.dont_write_bytecode=True
U=struct.unpack_from
def records(d):
    o={};p=24+U('<I',d,4)[0]
    def walk(a,b):
        while a<b:
            s=d[a:a+4];n=U('<I',d,a+4)[0]
            if s==b'GRUP':walk(a+24,a+n);a+=n
            else:o[U('<I',d,a+12)[0]]=(s.decode(),d[a+24:a+24+n]);a+=24+n
    walk(p,len(d));return o
def name(b):return b[6:6+U('<H',b,4)[0]-1].decode('latin1') if b[:4]==b'EDID' else '?'
def main_files(z):
    from ba2 import BA2
    with tempfile.TemporaryDirectory() as t:
        p=Path(t)/'m.ba2';p.write_bytes(z.read('P1NCoaster - Main.ba2'));a=BA2(p);o={n.lower():hashlib.sha1(a.get(n)).hexdigest() for n in a.names};a.f.close();return o
def textures(z):
    import dx10,release
    return {n.lower():hashlib.sha1(b).hexdigest() for n,b in dx10.unpack(z.read('P1NCoaster - Textures.ba2'),release.key).items()}
A,B=(zipfile.ZipFile(p) for p in sys.argv[1:3]);a,b=records(A.read('P1NCoaster.esp')),records(B.read('P1NCoaster.esp'))
gone=sorted(set(a)-set(b));new=sorted(set(b)-set(a));moved=[i for i in a if i in b and (a[i][0]!=b[i][0] or name(a[i][1])!=name(b[i][1]))]
print('records',len(a),'->',len(b),'gone',[(hex(i),name(a[i][1])) for i in gone],'kind or name changed',[(hex(i),name(a[i][1]),name(b[i][1])) for i in moved])
print('new:',[(hex(i&0xfff),b[i][0],name(b[i][1])) for i in new]);print('changed:',[(hex(i&0xfff),b[i][0],name(b[i][1])) for i in a if i in b and a[i]!=b[i]])
for n,f in(('main',main_files),('textures',textures)):x,y=f(A),f(B);print(n,len(x),'->',len(y),'gone',sorted(set(x)-set(y)),'new',sorted(set(y)-set(x)),'changed',sorted(k for k in x if k in y and x[k]!=y[k]))
print('plugin the same:',A.read('F4SE/Plugins/P1NCoasterView.dll')==B.read('F4SE/Plugins/P1NCoasterView.dll'));h=b''
e=B.read('P1NCoaster.esp');print('ESL flag',bool(U('<I',e,8)[0]&0x200),'highest new number',hex(max(i&0xffffff for i in b)))
assert not gone and not moved,'a record an existing save may hold is missing';print('ALL OK')
