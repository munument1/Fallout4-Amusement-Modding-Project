"""Puts a ride together as one game model: baked sheets, glowing bulbs, collision, snap points and any number of animations."""
import sys,math,struct,json
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
import numpy as np,export as E
from export import Q,S,OUT,NAME,sheet,soup,pack,bulbs
INF=0xff7fffff
def part(k,side):
    """only the faces of a sheet that carry one of the given marks"""
    z=np.load(D/f'model/bake/{k}.npz');t=z['tri'][np.isin(z['side'],side)].ravel();P,uv,N,T,sg=z['pos'][t],z['uv'][t],z['normal'][t],z['tangent'][t],z['sign'][t][:,None];return P,np.c_[uv[:,0],1-uv[:,1]],N,T,-np.cross(N,T)*sg
def shift(g,d):return (g[0]+np.asarray(d,float),*g[1:])
def spin(g,a):
    """turn about z, counter-clockwise from above"""
    c,q=math.cos(a),math.sin(a);R=np.array([[c,q,0],[-q,c,0],[0,0,1.]]);return (g[0]@R,g[1],g[2]@R,g[3]@R,g[4]@R,*g[5:])
def easing(L,T,r):
    """how far at time t: total L in T seconds, with soft starts and stops of r seconds"""
    v=L/(T-r);return lambda t:np.where(t<r,v*t*t/(2*r),np.where(t<T-r,v*(t-r/2),L-v*np.maximum(T-t,0)**2/(2*r)))
def finish(sheets):
    for k in sheets:
        E.sheets(k)
        for c in'dns':(OUT/'png'/f'{k}_{c}.png').replace(OUT/'png'/f'ride_{k}_{c}.png')
        E.bgsm('ride_'+k)
    E.dds()
def merge(*L):return tuple(np.concatenate([g[i] for g in L]) for i in range(len(L[0])))
def lamp(M,d=(0,0,0)):return shift(soup(*bulbs(M),64.),d)
def box(x,X,y,Y,z,Z):return E.block(x,X,y,Y,z,Z)[[4*(a>0)+2*(c>0)+t for a,c,t in Q.havok.CORN]]
def wedge(x,X,y,Y,z0,z1,thick=14.):
    """a slope that climbs from z0 at y to z1 at Y"""
    return Q.havok.hexa((x,X,y,Y,(z0-thick,z0),(z1-thick,z1)))
def plate(x0,x1,z0,z1,y):
    """a picture facing -y"""
    c=np.array([(0,0),(1,0),(1,1),(0,0),(1,1),(0,1)],float);r=lambda v:np.tile(np.array(v,float),(6,1));return np.c_[x0+c[:,0]*(x1-x0),np.full(6,float(y)),z0+c[:,1]*(z1-z0)],np.c_[c[:,0],1-c[:,1]],r((0,-1,0)),r((1,0,0)),r((0,0,-1)),np.ones((6,1))
def booth(x,y,a=0.):
    """the ticket booth at a place, its front turned by a from -y: [(name, geometry, material)], collision, where its light hangs"""
    import booth as B
    from ship import Mesh
    M=Mesh();B.booth(M,False);L=[(f'Booth_{m}',g,'tile_'+m) for m,g in E.skins('booth').items()]+[('BoothSign',plate(*B.SIGN),'ride_sign'),('BoothMachine',plate(*B.FRONT),'ride_machine'),('BoothBulbs',lamp(M),'ride_bulb')];put=lambda g:shift(spin(g,a),(x,y,0));c,s=math.cos(a),math.sin(a)
    q=lambda h:np.c_[h[:,0]*c-h[:,1]*s+x,h[:,0]*s+h[:,1]*c+y,h[:,2]];W,D,H=B.W,B.D,B.H
    return [(n,put(g),m) for n,g,m in L],[q(box(-W-9,W+9,-D-14,D+9,-22,4)),q(box(-W,W,-D,D,5,H)),q(box(-44,44,-10,-2,H+4,H+38))],q(np.array([(0,-D-34,HEADLIGHT)]))[0]
HEADLIGHT=150.
class Model:
    def __init__(s,name,root):s.n=Q.nif.Nif(Q.base);s.name=name;s.types=[];s.blocks=[];s.n.str[0]=root;s.count={};s.P=[];s.kids=[];s.seq=[];s.moving=[];s.add('NiNode',b'');s.add('BSXFlags',b'');s.add('BSConnectPoint::Parents',b'');s.root_nodes=s.add('NiNode',s.node('WorkshopConnectPoints',(0,0,0)));s.kids.append(s.root_nodes);s.ports=[('','P-WS-Origin',1,0,0,0,0,0,-20.,1)]
    def add(s,t,b):s.types.append(t);s.blocks.append(b);return len(s.types)-1
    def string(s,v):
        if v in s.n.str[7:]:return s.n.str.index(v,7)
        s.n.str.append(v);return len(s.n.str)-1
    def node(s,name,t,M=np.eye(3),kids=(),col=-1,fl=14):return S('<iIiI3f9ffiI',-1 if name is None else s.string(name),0,-1,fl,*t,*np.asarray(M,float).flat,1,col,len(kids))+S(f'<{len(kids)}i',*kids)
    def hit(s,h):i=len(s.types);s.kids.append(s.add('NiNode',s.node(None,(0,0,0),col=i+1)));s.add('bhkNPCollisionObject',S('<iHiI',i,128,i+2,0));s.add('bhkPhysicsSystem',Q.havok.system(Q.donor,[h],Q.CRC))
    def port(s,kind,pos,up):s.ports.append(('WorkshopConnectPoints','P-P1NRC-'+kind,math.sqrt(.5),0,0,-math.sqrt(.5)*up,*pos,1.))
    def shape(s,name,g,mat,into=None,move=(0,0,0),alpha=None):
        v,t=pack(g);assert len(v)<65536,(name,len(v));P=g[0];s.P.append(P+move);c=(P.min(0)+P.max(0))/2;rad=np.linalg.norm(P-c,axis=1).max()+.05;d=v.tobytes()+t.astype('<u2').tobytes();k=s.add('BSTriShape',b'')
        s.blocks[k]=S('<IIiI3f9ffi',s.string(name),0,-1,14,0,0,0,*np.eye(3).flat,1,-1)+S('<4f3iQIHI',*c,rad,-1,k+1,k+3 if alpha else -1,0x43b<<44|0x7650408,len(t),len(v),len(d))+d;sh=s.n.b[9];s.add(s.n.types[9],sh[:4]+S('<I',s.string(mat if '\\' in mat else f'materials\\{NAME}\\{mat}.bgsm'))+sh[8:40]+S('<I',k+2)+sh[44:]);s.add(s.n.types[10],s.n.b[10]);alpha and s.add('NiAlphaProperty',b'\xff'*4+alpha[4:]);s.count[name]=len(t);(s.kids if into is None else into).append(k);return k
    def seat(s,name,eye,look,into):
        """columns: right, forward, up; the game keeps them as rows"""
        f=np.array(look,float);f/=np.linalg.norm(f);u=np.array([0,0,1.]);u=u-f*(u@f);u/=np.linalg.norm(u);into.append(s.add('NiNode',s.node(name,eye,np.array([np.cross(f,u),f,u]).T)))
    def dress(s,name,k,into=None,move=(0,0,0),side=None,d=(0,0,0)):
        """a large part in its repeating materials, one shape for each"""
        for m,g in E.skins(k,side).items():s.shape(f'{name}_{m}',shift(g,d),'tile_'+m,into,move)
    def booth(s,x,y,a=0.):
        s.at=[float(x),float(y),-math.degrees(a)]
        L,h,l=booth(x,y,a);[s.shape(n,g,m) for n,g,m in L];[s.hit(q) for q in h];s.light(l,kind=106)
    def light(s,pos,into=None,kind=184):
        """a real light that moves with the model: a node carrying the number of one of the game's own light add-ons (184: warm, radius 759)"""
        s.lit=True;(s.kids if into is None else into).append(s.add('BSValueNode',s.node(f'AddOnNode{kind}',pos)+S('<IB',kind,0)))
    def mover(s,name,rest,kids,into=None):k=s.add('NiNode',s.node(name,rest,kids=kids,fl=0x8e));s.moving.append((name,k,np.array(rest,float)));(s.kids if into is None else into).append(k);return k
    def sequence(s,name,length,tracks,loop=False):
        """tracks: node -> dict(axis='XYZ', turn=(times, radians), move=(times, offsets from rest))"""
        s.seq.append((name,length,tracks,loop))
    def write(s,**info):
        lo=np.min([p.min(0) for p in s.P],0);hi=np.max([p.max(0) for p in s.P],0);hub=-1
        if s.seq:
            start,end,ctl=s.string('start'),s.string('end'),s.string('NiTransformController');m=len(s.moving);w=len(s.seq);hub=len(s.types);step=2+2*m;tm=lambda nxt,fl:S('<iH2fIIi',nxt,fl,1,0,0x7f7fffff,INF,0)
            s.add('NiControllerManager',tm(hub+1,0x4c)+S(f'<B{w+2}i',0,w,*[hub+2+step*j for j in range(w)],hub+2+step*w));s.add('NiMultiTargetTransformController',tm(-1,0x6c)+S('<H',m)+b''.join(S('<i',k) for _,k,_ in s.moving))
            for name,L,tracks,loop in s.seq:
                q=len(s.types);s.add('NiControllerSequence',S('<III',s.string(name),m,1)+b''.join(S('<iiBiiiii',q+2+2*i,hub+1,0,s.string(k),-1,ctl,-1,-1) for i,(k,_,_) in enumerate(s.moving))+S('<fiIfffiiH',1.,q+1,0 if loop else 2,1.,0.,L,hub,0,0));s.add('NiTextKeyExtraData',S('<IIfIfI',4,2,0,start,L,end))
                still=S('<II',2,1)+S('<4f',0,0,L,0)
                for i,(k,_,rest) in enumerate(s.moving):
                    t=tracks.get(k,{});s.add('NiTransformInterpolator',S('<9I',*([INF]*8),q+3+2*i));rot=b''
                    for ax in 'XYZ':
                        if 'turn' in t and t['axis']==ax:a,b=t['turn'];rot+=S('<II',len(a),1)+np.c_[a,b].astype('<f4').tobytes()
                        else:rot+=still
                    a,b=t.get('move',(np.array([0,L]),np.zeros((2,3))));s.add('NiTransformData',S('<II',1,4)+rot+S('<II',len(a),1)+np.c_[a,b+rest].astype('<f4').tobytes()+S('<II',2,1)+S('<4f',0,1,L,1))
            s.add('NiDefaultAVObjectPalette',S('<II',0,m)+b''.join(S('<I',len(k))+k.encode()+S('<i',j) for k,j,_ in s.moving))
        s.blocks[1]=S('<II',1,(0x8b if s.seq else 0x82)|0x10*getattr(s,'lit',False));s.blocks[2]=S('<II',s.string('CPA'),len(s.ports))+b''.join(b''.join(S('<I',len(x))+x.encode() for x in r[:2])+S('<8f',*r[2:]) for r in s.ports);b=s.n.b[0]
        s.blocks[0]=b[:4]+S('<III',2,1,2)+S('<i',hub)+b[16:72]+S('<iI',-1,len(s.kids))+S(f'<{len(s.kids)}i',*s.kids);s.n.types,s.n.b=s.types,s.blocks;p=OUT/'Meshes'/NAME;p.mkdir(parents=True,exist_ok=True);(p/(s.name+'.nif')).write_bytes(s.n.write())
        j=dict(lo=lo.tolist(),hi=hi.tolist(),triangles=s.count,**info,**(dict(booth=s.at) if hasattr(s,'at') else {}));(OUT/(s.name+'.json')).write_text(json.dumps(j),'utf8');print(s.name,'box',lo.round().tolist(),hi.round().tolist(),'triangles',sum(s.count.values()),s.count);return j
