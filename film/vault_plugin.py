"""The designed tour as a plugin, so that FO4 Lightbox and the game both load it as it stands.
python film/vault_plugin.py <folder>   reads build/vault_tour.json -> <folder>/P1NVaultTour.esp
It overrides the vault's cell (without its combined meshes, or moved rock would stay on screen), switches pieces off, lifts the cliff and adds the line and the halls. Made from the player's own DLC; not part of the download."""
import sys,json,struct,zlib,math
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'src')];import coaster_kit as B
P=struct.pack;U=struct.unpack_from;NAME='P1NVaultTour.esp';CELL=0x1000f31
def subs(x):
    q=0;o=[];big=None
    while q<len(x):
        k=x[q:q+4];n=U('<H',x,q+4)[0]
        if k==b'XXXX':big=U('<I',x,q+6)[0];q+=10;continue
        n=big or n;big=None;o.append((k,x[q+6:q+6+n]));q+=6+n
    return o
fld=lambda t,v:(b'XXXX'+P('<HI',4,len(v))+t+P('<H',0) if len(v)>65535 else t+P('<H',len(v)))+v
rec=lambda t,f,b,fl=0:t+P('<IIIIHH',len(b),fl,f,0,131,0)+b
grp=lambda lab,ty,b:b'GRUP'+P('<I',len(b)+24)+lab+P('<iII',ty,0,0)+b
def read(want):
    """-> the cell's record, and {id: (flags, body, persistent?)} of the wanted references"""
    d=open(str(B.V.DATA/'DLCworkshop03.esm'),'rb').read();out={};cell=[None]
    def walk(p,end,g):
        while p<end:
            t,s=U('<4sI',d,p)
            if t==b'GRUP':
                l,ty=U('<Ii',d,p+8)
                if ty==0 and d[p+8:p+12]!=b'CELL' or ty in(6,8,9) and l!=CELL:p+=s;continue
                walk(p+24,p+s,ty);p+=s;continue
            fl,f=U('<II',d,p+8)
            if f==CELL or f in want:
                x=d[p+24:p+24+s];x=zlib.decompress(x[4:]) if fl&0x40000 else x
                if f==CELL:cell[0]=(fl&~0x40000,x)
                else:out[f]=(t,fl&~0x40000,x,g)
            p+=24+s
    walk(U('<I',d,4)[0]+24,len(d),None);return cell[0],out
def main():
    T=json.loads((R/'build/vault_tour.json').read_text());off={0x1000000|k for k in T['off']};lift={0x1000000|int(k,16):v for k,v in T['lift'].items()};(fl,body),old=read(off|set(lift));miss=(off|set(lift))-set(old);print(len(off),'switched off,',len(lift),'lifted,','not found: '+str([hex(m) for m in miss]) if miss else 'all found')
    cell=b''.join(fld(k,v) for k,v in subs(body) if k not in(b'XCRI',b'XPRI',b'PCMB',b'VISI'));keep={8:[],9:[]}
    for f,(t,g,x,w) in old.items():
        s=subs(x)
        if f in lift:s=[(k,P('<6f',*[a+(lift[f] if i==2 else 0) for i,a in enumerate(U('<6f',v))]) if k==b'DATA' else v) for k,v in s]
        else:
            s=[q for q in s if q[0]!=b'XESP'];g|=0x800
        keep[w].append(rec(t,f,b''.join(fld(k,v) for k,v in s),g))
    M=list(B.MONOS);nid=0x3000800
    for q in T['place']:
        base=0x1000000|q['id'] if q['src']=='dlc' else q['id'] if q['src']=='base' else 0x2000000|(B.MONO+M.index(q['id'])) if q['id'] in M else 0x2000000|q['form']
        keep[9].append(rec(b'REFR',nid,fld(b'NAME',P('<I',base))+(fld(b'XRDS',P('<f',q['radius'])) if 'radius' in q else b'')+fld(b'DATA',P('<6f',*q['at'],0.,0.,math.radians(q['heading'])))));nid+=1
    c=P('<I',CELL);kids=grp(c,6,b''.join(grp(c,w,b''.join(keep[w])) for w in(8,9) if keep[w]));W=grp(b'CELL',0,grp(P('<I',9),2,grp(P('<I',8),3,rec(b'CELL',CELL,cell,fl)+kids)));n=len(keep[8])+len(keep[9])+7
    esp=rec(b'TES4',0,fld(b'HEDR',P('<fiI',1.,n,nid&0xffffff))+fld(b'CNAM',b'P1N\0')+b''.join(fld(b'MAST',m.encode()+b'\0')+fld(b'DATA',bytes(8)) for m in('Fallout4.esm','DLCworkshop03.esm',B.V.ESP if hasattr(B.V,'ESP') else 'P1NCoaster.esp')))+W
    o=Path(sys.argv[1]);o.mkdir(parents=True,exist_ok=True);(o/NAME).write_bytes(esp);print(o/NAME,len(esp),'bytes,',len(T['place']),'placed')
if __name__=='__main__':main()
