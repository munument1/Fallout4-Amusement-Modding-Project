"""Reads the built plugin back: which items carry happiness, and that nothing else changed against an older ZIP.   python test/happiness.py [older kit ZIP]"""
import sys,struct,zipfile,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1];U=struct.unpack_from
def records(d):
    o={};p=24+U('<I',d,4)[0]
    def walk(a,b):
        while a<b:
            s=d[a:a+4];n=U('<I',d,a+4)[0]
            if s==b'GRUP':walk(a+24,a+n);a+=n
            else:o[U('<I',d,a+12)[0]]=(s.decode(),d[a+24:a+24+n]);a+=24+n
    walk(p,len(d));return o
def fields(b):
    p=0
    while p<len(b):t,n=b[p:p+4].decode(),U('<H',b,p+4)[0];yield t,b[p+6:p+6+n];p+=6+n
def props(b):
    v=next((x for t,x in fields(b) if t=='PRPS'),b'');return dict(struct.iter_unpack('<If',v))
def rest(b):return [(t,x) for t,x in fields(b) if t!='PRPS']
z=zipfile.ZipFile(R/'build/kit/P1NCoaster.zip');new=records(z.read('P1NCoaster.esp'));total=0
for i,(s,b) in new.items():
    v=props(b)
    if 0x12722c in v:f=dict(fields(b));assert v[0x129a8c]==1 and v[0x337]>1;print(f'{v[0x12722c]:5.0f}',f['FULL'][:-1].decode('utf8','replace') if len(f['FULL'])!=4 else f['EDID'][:-1].decode());total+=1
assert total==9,total
if len(sys.argv)>1:
    o=zipfile.ZipFile(sys.argv[1]);old=records(o.read('P1NCoaster.esp'));assert set(old)==set(new)
    d=[i for i in new if new[i]!=old[i]];assert len(d)==8 and all(rest(new[i][1])==rest(old[i][1]) and {k:v for k,v in props(new[i][1]).items() if k not in(0x12722c,0x129a8c)}==props(old[i][1]) for i in d),d
    print('records that differ: the same 8, only in their values; files that differ:',sorted(n for n in z.namelist() if n not in o.namelist() or z.read(n)!=o.read(n)),'missing:',sorted(set(o.namelist())-set(z.namelist())))
print('ALL OK')
