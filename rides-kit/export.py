"""The swinging ship as a game model: baked sheets to DDS, materials, one NIF with the frame, the turning ship, the rider's place and the collision.
python rides-kit/export.py   -> build/rides/{Meshes,Materials,Textures}/P1NCoaster"""
import sys,math,struct,subprocess,types,shutil
sys.dont_write_bytecode=True
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parent;sys.path[:0]=[str(R/'src'),str(R/'station-kit'),str(D/'model'),str(D)]
import numpy as np
from PIL import Image
for n in('bpy','mathutils'):
    m=types.ModuleType(n);m.Vector=None;sys.modules.setdefault(n,m)
import build_station as Q,swing,ship as SH,ship_frame as FR
S=struct.pack;OUT=R/'build/rides';NAME='P1NCoaster';TEX=Path.home()/('Documents/Codex/2026-12-22/https-drive-google-com-drive-u/work/tools/texconv.exe');AX=SH.AXLE*SH.K;U=lambda v:v/np.maximum(np.linalg.norm(v,axis=1),1e-9)[:,None]
def sheets(k,size=2048):
    """colour with a little of the baked shade, normal, and gloss from the baked roughness"""
    t=OUT/'Textures'/NAME;w=OUT/'png';t.mkdir(parents=True,exist_ok=True);w.mkdir(exist_ok=True);im=lambda s:Image.open(D/f'model/bake/{k}_{s}.png').convert('RGB').resize((size,size),3)
    a=np.asarray(im('ao'),float)[...,:1]/255;c=np.asarray(im('diffuse'),float)*(.52+.48*a**.8);r=np.asarray(im('roughness'),float)[...,0]/255
    Image.fromarray(np.clip(c,0,255).astype('u1')).save(w/f'{k}_d.png');im('normal').save(w/f'{k}_n.png');g=np.clip((1-r)*1.25,0,1)*255;sp=np.clip(255*(.16+.55*(1-r))*(.4+.6*a[...,0]),0,255);Image.fromarray(np.stack([sp,g,0*g],-1).astype('u1')).save(w/f'{k}_s.png')
def flat(k,pic,rough,size=1024):
    t=OUT/'Textures'/NAME;w=OUT/'png';t.mkdir(parents=True,exist_ok=True);w.mkdir(exist_ok=True);c=Image.open(D/f'model/tex/{pic}.png').convert('RGB').resize((size,size),3);c.save(w/f'{k}_d.png');h=np.asarray(c.convert('L'),float)/255;x=(np.roll(h,-1,1)-np.roll(h,1,1))*2.2;y=(np.roll(h,-1,0)-np.roll(h,1,0))*2.2;n=np.dstack([-x,-y,np.ones_like(x)]);n/=np.linalg.norm(n,axis=2)[...,None]
    Image.fromarray(np.uint8(n*127.5+127.5)).save(w/f'{k}_n.png');Image.fromarray(np.stack([h*90,h*0+255*(1-rough),h*0],-1).astype('u1')).save(w/f'{k}_s.png')
def dds():
    w=OUT/'png';t=OUT/'Textures'/NAME
    for c,f in(('d','BC1_UNORM'),('n','BC5_UNORM'),('s','BC5_UNORM')):subprocess.run([str(TEX),'-nologo','-y','-m','0','-f',f,'-o',str(t),*map(str,w.glob(f'*_{c}.png'))],check=True,stdout=subprocess.DEVNULL)
def bgsm(k,glow=False):
    p=S;b=bytearray(63);struct.pack_into('<4sII5fBII',b,0,b'BGSM',2,3,0.,0.,1.,1.,1.,0,6,7);b[41]=128;b[43]=1;b[44]=1;struct.pack_into('<f',b,58,1.);q=[f'{NAME}/{k}_{c}.dds' for c in'dns']
    for path in q+['','',q[0] if glow else '']+['']*3:d=path.encode()+b'\0';b+=p('<I',len(d))+d
    q=bytearray(128);struct.pack_into('<f',q,2,2.);struct.pack_into('<fB12f',q,11,.30,1,1.,1.,1.,.8,1.,5.,*[-1.]*6);q[64]=1;struct.pack_into('<f',q,71,1.);q[80]=1;struct.pack_into('<3f',q,87,*([128/255]*3));struct.pack_into('<f',q,123,128/255)
    if glow:q[70]=1;q[83]=1;struct.pack_into('<f',q,71,1.3);q[71:71]=p('<3f',1.,.84,.62)
    (OUT/'Materials'/NAME).mkdir(parents=True,exist_ok=True);(OUT/'Materials'/NAME/(k+'.bgsm')).write_bytes(bytes(b+q))
# ---- geometry: corner arrays (pos, uv, normal, tangent along U, tangent along V) per triangle
def sheet(k):
    """a baked low poly with the mirrored halves put back"""
    z=np.load(D/f'model/bake/{k}.npz');t=z['tri'].ravel();P,uv,N,T,sg=z['pos'][t],z['uv'][t],z['normal'][t],z['tangent'][t],z['sign'][t][:,None];B=-np.cross(N,T)*sg;uv=np.c_[uv[:,0],1-uv[:,1]];c=np.repeat(z['side'],3);A=[(P,uv,N,T,B)]       # V runs down in the game
    for w,m in(((c==1)|(c==2),(1,-1,1)),(c==2,(-1,1,1)),(c==2,(-1,-1,1))):
        o=-1 if np.prod(m)<0 else 1;A.append(tuple((q[w]*(m if q.shape[1]==3 else 1)).reshape(-1,3,q.shape[1])[:,::o].reshape(-1,q.shape[1]) for q in(P,uv,N,T,B)))
    return tuple(np.concatenate([q[i] for q in A]) for i in range(5))
def skins(k,side=None):
    """the large parts laid with repeating materials: material -> corner arrays, the sixth being the shade; mirrored halves put back"""
    z=np.load(D/f'model/bake/{k}_skin.npz');o={}
    for m in sorted(set(z['kind'])):
        w=z['kind']==m;w=w&np.isin(z['side'],side) if side is not None else w
        if not w.any():continue
        c=np.repeat(z['side'][w],3);r=lambda q:q[w].reshape(-1,q.shape[-1]);q=[r(z[i]) for i in('pos','uv','normal','tangent','bitangent')]+[z['shade'][w].reshape(-1,1)];A=[tuple(q)]
        for t,s in(((c==1)|(c==2),(1,-1,1)),(c==2,(-1,1,1)),(c==2,(-1,-1,1))):
            f=-1 if np.prod(s)<0 else 1;A.append(tuple((x[t]*(s if x.shape[1]==3 else 1)).reshape(-1,3,x.shape[1])[:,::f].reshape(-1,x.shape[1]) for x in q))
        o[str(m)]=tuple(np.concatenate([x[i] for x in A]) for i in range(6))
    return o
def soup(v,f,size,angle=50,box=True):
    """plain geometry with a picture projected from the nearest side"""
    v=np.asarray(v,float);t=np.array([(q[0],q[i],q[i+1]) for q in f for i in range(1,len(q)-1)]);P=v[t];n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);ok=np.linalg.norm(n,axis=1)>1e-6;t,P,n=t[ok],P[ok],n[ok];un=U(n);s=np.zeros_like(v)
    for i in range(3):np.add.at(s,t[:,i],n)
    N=U(s)[t];hard=(N*un[:,None]).sum(2)<math.cos(math.radians(angle));N[hard]=np.repeat(un[:,None],3,1)[hard];ax=abs(un).argmax(1);a=np.array([1,0,0])[ax];b=np.array([2,2,1])[ax];i=np.arange(len(P))[:,None];j=np.arange(3)[None]
    uv=np.stack([P[i,j,a[:,None]],-P[i,j,b[:,None]]],2)/size;T=np.eye(3)[a][:,None].repeat(3,1);B=-np.eye(3)[b][:,None].repeat(3,1);r=lambda q:q.reshape(-1,q.shape[-1]);N=r(N);T=r(T);B=r(B);T=U(T-N*(N*T).sum(1)[:,None]);B=U(B-N*(N*B).sum(1)[:,None]);return r(P),r(uv),N,T,B
def pack(g):
    P,uv,N,T,B=g[:5];by=lambda q:np.clip(np.rint((q+1)*127.5),0,255).astype('u1');raw=np.zeros((len(P),32),'u1');raw[:,:16]=np.c_[P,T[:,0]].astype('<f4').view('u1');raw[:,16:20]=uv.astype('<f2').copy().view('u1').reshape(-1,4);raw[:,20:28]=by(np.c_[N,T[:,1],B,T[:,2]]);raw[:,28:]=255;raw[:,28:31]=255 if len(g)<6 or g[5].shape[1]>1 else np.clip(255*(.42+.72*np.clip(g[5],0,1)**.7),0,255).astype('u1')
    if len(g)>5 and g[5].shape[1]==4:raw[:,28:]=np.clip(np.rint(g[5]*255),0,255).astype('u1')          # the game's own colours and blending
    v,i=np.unique(raw.view('V32').ravel(),return_inverse=True);t=i.reshape(-1,3);t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])];return v,t
def bulbs(M):return M.v,[M.f[i] for i,m in enumerate(M.m) if m=='bulb']
def boats(hi=False):
    B=SH.Mesh();B.k=SH.K;[g(B,hi) for g in(SH.hull,SH.post,SH.shields,SH.arms)];return B
def frames(hi=False):
    G=SH.Mesh();G.k=SH.K;FR.frame(G,hi);return G
# ---- collision
def block(x,X,y,Y,z,Z):return np.array([(a,b,c) for a in(x,X) for b in(y,Y) for c in(z,Z)],float)
def hits():
    K=SH.K;T=FR.TOP*K;h=[block(-FR.WX*K,FR.WX*K,-FR.WY*K,FR.WY*K,-150,T)]+[block(x,X,y,Y,-150,T*s) for x,X,y,Y,s in FR.STEPS];hw=23.
    for x in(-1,1):
        for y in(-1,1):
            a=np.array([x*FR.FOOT*K,y*FR.Y0*K,T-6]);b=np.array([x*FR.FOOT*.075*K,y*FR.Y1*K,AX-10]);h.append(np.array([p+(dx*hw,dy*hw,0) for dx in(-1,1) for dy in(-1,1) for p in(a,b)]))
            h.append(block(x*FR.FOOT*K-70,x*FR.FOOT*K+70,y*FR.Y0*K-52,y*FR.Y0*K+52,T-4,T+11))
    Z=SH.FLOOR;h.append(block(-88,88,178,290,Z-12,Z));E=88+9*22.;h.append(np.array([(88,y,z) for y in(178,290) for z in(Z-14,Z)]+[(E+8,y,z) for y in(178,290) for z in(T-4,T+8)],float))
    h+=[block(-88,E,286,290,Z,Z+60)] if 0 else [block(-86,86,285,289,Z+2,Z+62),block(-88,-83,182,288,Z+2,Z+62)]
    h.append(np.array([(88+dx,y,z) for y in(285,289) for dx,z in((0,Z),(0,Z+60))]+[(E,y,z) for y in(285,289) for z in(T,T+62)],float));C=Q.havok.CORN;return [q[[4*(a>0)+2*(c>0)+t for a,c,t in C]] for q in h]
SEATS={}
def seat(row,y,s):
    """the eyes of a rider in a row: x of the row, across, and which way it looks (toward the middle)"""
    return np.array([row+s*(4.),y,SH.FLOOR+39+82.])
def model():
    import nifkit;stand,walls,glow=nifkit.booth(-150,FR.WY*SH.K+46,math.pi);n=Q.nif.Nif(Q.base);types_=[];blocks=[];n.str[0]='P1NRC_Ship'
    def add(t,b):types_.append(t);blocks.append(b);return len(types_)-1
    def string(s):n.str.append(s);return len(n.str)-1
    node=lambda name,t,M,kids,ctl=-1,col=-1,fl=14:S('<iIiI3f9ffiI',name,0,ctl,fl,*t,*np.asarray(M,float).flat,1,col,len(kids))+S(f'<{len(kids)}i',*kids)
    add('NiNode',b'');add('BSXFlags',S('<II',1,0x9b));rows=[('','P-WS-Origin',1,0,0,0,0,0,-20.,1)];add('BSConnectPoint::Parents',S('<II',string('CPA'),1)+b''.join(b''.join(S('<I',len(s))+s.encode() for s in r[:2])+S('<8f',*r[2:]) for r in rows))
    kids=[];i=add('NiNode',node(string('WorkshopConnectPoints'),(0,0,0),np.eye(3),[]));kids.append(i)
    for h in hits()+walls:
        i=len(types_);kids.append(add('NiNode',node(-1,(0,0,0),np.eye(3),[],-1,i+1)));add('bhkNPCollisionObject',S('<iHiI',i,128,i+2,0));add('bhkPhysicsSystem',Q.havok.system(Q.donor,[h],Q.CRC))
    count={};allp=[]
    def shape(name,g,mat):
        v,t=pack(g);assert len(v)<65536,len(v);P=g[0];c=(P.min(0)+P.max(0))/2;rad=np.linalg.norm(P-c,axis=1).max()+.05;d=v.tobytes()+t.astype('<u2').tobytes();k=add('BSTriShape',b'')
        blocks[k]=S('<IIiI3f9ffi',string(name),0,-1,14,0,0,0,*np.eye(3).flat,1,-1)+S('<4f3iQIHI',*c,rad,-1,k+1,-1,0x43b<<44|0x7650408,len(t),len(v),len(d))+d;sh=n.b[9];assert sh[40:44]==S('<I',10);add(n.types[9],sh[:4]+S('<I',string(f'materials\\{NAME}\\{mat}.bgsm'))+sh[8:40]+S('<I',k+2)+sh[44:]);add(n.types[10],n.b[10]);count[name]=len(t);return k
    dress=lambda nm,k,mv=(lambda g:g):[shape(f'{nm}_{m}',mv(g),'tile_'+m) for m,g in skins(k).items()];move=lambda g:(g[0]-(0,0,AX),*g[1:]);b=boats();f=frames();gb=lambda M:soup(*bulbs(M),64.);ck=add('NiNode',b'');ship=dress('Ship','boat',move)+[shape('Dragon',move(sheet('dragon')),'ride_dragon'),shape('ShipBulbs',move(gb(b)),'ride_bulb')]
    # riders' places: +Y looks where the rider looks, +Z up
    for j,(row,y) in enumerate([(r*s_,y) for r in(392,314,236,158,80) for s_ in(1,-1) for y in((34,-34) if r>380 else (48,-48))]):
        s=1 if row>0 else -1;M=np.array([[0,s,0],[-s,0,0],[0,0,1.]]).T          # columns in the file: right, forward, up (the game turns them into rows)
        nm='Seat%d'%j;ship.append(add('NiNode',node(string(nm),seat(row,y,s)-(0,0,AX),M,[])))
    kids.append(ck);kids+=dress('Frame','frame')+[shape('FrameBulbs',gb(f),'ride_bulb')];C=SH.Mesh();C.k=SH.K;FR.base(C);kids.append(shape('Concrete',soup(C.v,C.f,400.,30),'tile_concrete'))
    kids+=[shape(*q) for q in stand]+[add('BSValueNode',node(string('AddOnNode106'),glow,np.eye(3),[])+S('<IB',106,0))]
    for y in(-1,1):kids.append(add('BSValueNode',node(string('AddOnNode184'),(0,y*(max(abs(p[1]) for p in frames().v if p[2]>400)+70),380),np.eye(3),[])+S('<IB',184,0)))          # warm lights before and behind
    # the swing
    T,A=swing.run();inf=0xff7fffff;start,end,ctl,label=string('start'),string('end'),string('NiTransformController'),string('Ship_Turn');hub=len(types_);tm=lambda nxt,fl:S('<iH2fIIi',nxt,fl,1,0,0x7f7fffff,inf,0);sec=float(T[-1]);words=[('Go',T,A),('Rest',np.array([0.,.1]),np.zeros(2))]
    blocks[ck]=node(label,(0,0,AX),np.eye(3),ship,fl=0x8e);add('NiControllerManager',tm(hub+1,0x4c)+S('<B4i',0,2,hub+2,hub+6,hub+10));add('NiMultiTargetTransformController',tm(-1,0x6c)+S('<Hi',1,ck))
    for j,(w,t,a) in enumerate(words):
        q=len(types_);assert q==hub+2+4*j;L=float(t[-1]);add('NiControllerSequence',S('<III',string(w),1,1)+S('<iiBiiiii',q+2,hub+1,0,label,-1,ctl,-1,-1)+S('<fiIfffiiH',1.,q+1,2,1.,0.,L,hub,0,0));add('NiTextKeyExtraData',S('<IIfIfI',4,2,0,start,L,end));add('NiTransformInterpolator',S('<9I',*([inf]*8),q+3))
        still=S('<II',2,1)+S('<4f',0,0,L,0);add('NiTransformData',S('<II',1,4)+still+S('<II',len(t),1)+np.c_[t,a].astype('<f4').tobytes()+still+S('<II',2,1)+S('<8f',0,0,0,AX,L,0,0,AX)+S('<II',2,1)+S('<4f',0,1,L,1))
    add('NiDefaultAVObjectPalette',S('<II',0,1)+S('<I',9)+b'Ship_Turn'+S('<i',ck))
    blocks[0]=n.b[0][:4]+S('<III',2,1,2)+S('<i',hub)+n.b[0][16:72]+S('<iI',-1,len(kids))+S(f'<{len(kids)}i',*kids);n.types=types_;n.b=blocks;p=OUT/'Meshes'/NAME;p.mkdir(parents=True,exist_ok=True);(p/'ride_ship.nif').write_bytes(n.write());all_=np.concatenate([frames().v,boats().v]+[q[1][0] for q in stand]);dr=sheet('dragon')[0];lo,hi=np.minimum(all_.min(0),dr.min(0)),np.maximum(all_.max(0),dr.max(0));(OUT/'ride_ship.json').write_text(__import__('json').dumps(dict(lo=lo.tolist(),hi=hi.tolist(),seconds=round(sec,2),seats=20,triangles=count)),'utf8');print('box',lo.round(),hi.round(),'triangles',count,sum(count.values()),'seconds',round(sec,1));return sec
if __name__=='__main__':
    if 'model' in sys.argv:bgsm('ride_bulb',True);model();sys.exit()
    for k in('dragon',):sheets(k,4096)
    for q in('dragon',):
        for c in'dns':
            a=OUT/'png'/f'{q}_{c}.png';a.replace(OUT/'png'/f'ride_{q}_{c}.png')
    flat('ride_concrete','concrete',.9);w=OUT/'png';Image.new('RGB',(16,16),(230,196,140)).save(w/'ride_bulb_d.png');Image.new('RGB',(16,16),(128,128,255)).save(w/'ride_bulb_n.png');Image.new('RGB',(16,16),(120,200,0)).save(w/'ride_bulb_s.png');
    flat('ride_sign','../../ref/sign_tickets',.75,2048);flat('ride_machine','../../ref/ticket_machine',.55);dds()
    for k in('ride_dragon','ride_concrete','ride_sign','ride_machine'):bgsm(k)
    bgsm('ride_bulb',True);model()
