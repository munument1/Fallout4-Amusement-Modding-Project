import sys
sys.dont_write_bytecode=True
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'src'))
from coaster_kit import BA2,V,K,nif,hk,havok,CRC,PIPE,boxes
import numpy as np, math,struct,json
S=struct.pack
A=BA2(V.DATA/'DLCNukaWorld - Main.ba2')
base=A.get(V.P+'dlc04_rc_rail01_straight.nif')
donor=hk.Pack(nif.Nif(BA2(V.DATA/'DLCworkshop01 - Main.ba2').get(r'meshes\dlc02\setdressing\workshop\concretewalls\workshopconcretemidfloor01.nif')).b[4])
materials=[r'materials\dlc04\architecture\paintedmetal01.bgsm',r'materials\dlc04\setdressing\games\dlc04_nukacade_metaltrim01.bgsm',r'materials\dlc04\setdressing\zootreehouse\dlc04shackwoodplanks01.bgsm',r'materials\P1NCoaster\tile_wood.bgsm',r'materials\P1NCoaster\tile_red.bgsm',r'materials\P1NCoaster\ride_bulb.bgsm',r'materials\P1NCoaster\tile_mustard.bgsm',r'materials\P1NCoaster\tile_black.bgsm']          # the planks of the base game are a sheet of many boards, which came out as a patchwork
YELLOW,BLACK=6,7
PLANK=3
node='WorkshopConnectPoints'
def port(kind,pos,d):
    x,y,z=d
    q=[math.sqrt(.5),0,-z*math.sqrt(.5),0] if z else [math.cos(math.atan2(y,x)/2),0,0,math.sin(math.atan2(y,x)/2)]
    return dict(name='P-P1NRC-'+kind,pos=list(pos),direction=list(d),wxyz=q,parent=node,scale=1)
X,Y,Z=np.eye(3,dtype=int).tolist()
def external():
    ports={'station':[port('Deck',(80,256,0),X)]}
    for k in PIPE:
        v=np.vstack([v for _,v in V.shapes(A.get(V.P+k+'.nif'))])
        w=v[v[:,2]==v[:,2].min()]
        p=port('Pole',(w.min(0)+w.max(0))/2,[0,0,-1])
        p['foot_span']=(np.ptp(w,axis=0)[:2]).tolist()
        ports[k]=[p]
    return ports
def unit(a):return a/np.linalg.norm(a)
def packvec(v):return np.clip(np.rint((v+1)*127.5),0,255).astype('u1')
class Part:
    def __init__(self,name):
        self.name=name
        self.faces=[[] for _ in materials];self.hit=[];self.walk=[];self.ports=[]
    def snap(self,k,p,d):self.ports.append(port(k,p,d))
    def solid(self,*args,walk=False):
        h=havok.hexa(args)
        self.hit.append(h)
        if walk:self.walk.append(h[[6,1,0,3]].tolist())
    def beam(self,a,b,w,h=None,m=0,sides=4):
        a,b=np.array(a,float),np.array(b,float)
        t=unit(b-a);u=unit(np.cross([0,0,1] if abs(t[2])<.99 else [1,0,0],t));v=np.cross(t,u)
        if sides==4:r=[u*i*w/2+v*j*(h or w)/2 for i,j in ((1,1),(-1,1),(-1,-1),(1,-1))]
        else:r=[w/2*(u*math.cos(q)+v*math.sin(q)) for q in np.arange(sides)*math.tau/sides]
        f=self.faces[m]
        f.extend([np.array([a+p,a+q,b+q,b+p]) for p,q in zip(r,r[1:]+r[:1])])
        f.extend([a+r[::-1],b+r])
    def box(self,x,X,y,Y,z,Z,m=0):
        self.beam((x,(y+Y)/2,(z+Z)/2),(X,(y+Y)/2,(z+Z)/2),Y-y,Z-z,m)
    def pole(self,x,y,a,b,w,m=1):
        self.beam((x,y,a),(x,y,b),w,m=m,sides=12)
    def boards(self,x,X,y,Y,z):
        for j in range(y,Y,16):self.box(x,X,j+.22,j+15.78,z-6,z,PLANK)
        for i in (x+10,(x+X)/2,X-10):self.box(i-5,i+5,y+.5,Y-.5,z-19,z-6)
        for j in (y+10,Y-10):self.box(x+1,X-1,j-5,j+5,z-26,z-19,1)
    def fence(self,x,y,z,a,b,c,lift=0):
        n=math.ceil(math.hypot(a-x,b-y)/80)
        for i in range(n+1):
            p,q,r=np.array([x,y,z])+np.array([a-x,b-y,c-z])*i/n
            self.pole(p,q,r-5,r+80,4,0)
            self.pole(p,q,r+1,r+6,7)
        for h in (36,79):
            self.beam((x,y,z+h),(a,b,c+h),5 if h==79 else 3,m=1,sides=8)
        if x==a:self.solid(x-3,x+3,y,b,(z,z+81),(c,c+81))
        else:self.solid(x,a,y-3,y+3,z+lift,z+81)
    def flight(self,x,y,z,end,ground=False):
        # 8 treads. The ramp intersects each leading edge.
        dz=(end-z)/8
        for j in range(8):
            f=y+(0 if ground else 3)+j*189/8;h=z+dz*(j+(dz<0))
            self.box(x+1,x+127,f,f+23.34,h-6,h,PLANK)
            self.box(x+2,x+126,f+(.3 if dz>0 else 21),f+(3 if dz>0 else 23.25),h-7,h-5,0)
        for i in (x+10,x+118):
            self.beam((i,y+7,z-18),(i,y+185,end-18),9,22)
        for i in (x+4,x+124):self.fence(i,y if ground else y+3,z,i,y+(189 if ground else 192),end)
        lo=y if ground else y+3
        self.solid(x+3,x+125,lo,y+(189 if ground else 192),(z-20,z),(end-20,end),walk=True)
        self.walk[-1]=[[x+8 if a<x+64 else x+120,b,c] for a,b,c in self.walk[-1]]
        if ground:
            # Extend the same plane into the soil.
            h=self.hit[-1];h[h[:,1]==y]+=np.array([0,-12,-dz*12*8/189])
            for i in (x+11,x+117):
                self.box(i-6,i+6,y+2,y+18,-190,-111)
                self.solid(i-6,i+6,y+2,y+18,-190,-111)
                self.box(i-10,i+10,y,y+20,-190,-181,1)
    def leg(self,x,y,z=-26):
        self.pole(x,y,-190,z-2,14)
        self.box(x-11,x+11,y-11,y+11,z-7,z,0)
        self.solid(x-7,x+7,y-7,y+7,-190,z)
def deck(stair):
    p=Part('platform_stairs' if stair else 'platform')
    p.boards(80,336,0,512,0)
    p.solid(83,333,3,509,-23,0,walk=True)
    for y in (6,390):p.fence(330,y,0,330,y+116,0)
    for x,d in [(80,[-1,0,0]),(336,X)]:p.snap('Deck',(x,256,0),d)
    p.snap('Deck',(208,512,0),Y)
    if stair:p.flight(144,-192,-110,0,True)
    else:p.snap('Deck',(208,0,0),[0,-1,0])
    for x in (102,314):
        for y in (10,502):
            if stair:
                p.leg(x,y)
                p.beam((x,y,-92),(x,y+(72 if y==10 else -72),-14),7)
            else:p.snap('Leg',(x,y,-26),[0,0,-1])
    return p
def landing():
    p=Part('stair_landing')
    p.boards(0,256,-128,0,0)
    p.solid(3,253,-125,-3,-26,0,walk=True)
    p.walk[-1]=[[8,-125,0],[248,-125,0],[248,-3,0],[8,-3,0]]
    for x,i in ((4,-5),(252,261)):
        p.fence(x,-122,0,x,-6,0)
        # Offset the saddles from the upright faces. Brackets are visual only.
        p.box(min(i,x)-3.5,max(i,x)+3.5,-121,11,-35,-26)
        p.beam((i,8,-102),(x,-116,-31),8,10)
        p.box(i-5.5,i+5.5,2.5,13.5,-111,-94,1)
    p.snap('Step',(128,0,0),Y)
    p.snap('Deck',(128,-128,0),[0,-1,0])
    return p
def rail_end():
    p=Part('deck_rail')
    p.fence(3.5,-6,0,252.5,-6,0)
    for x in np.linspace(3.5,252.5,5):
        p.box(x-3.5,x+3.5,-10,1,-9,-3,1)
    p.snap('Deck',(128,0,0),Y)
    return p
def tower():
    p=Part('stairs_u')
    p.flight(0,0,0,128);p.flight(128,0,256,128)
    p.boards(0,256,192,320,128);p.solid(3,253,192,317,102,128,walk=True)
    p.walk[-1]=[[8,194,128],[248,194,128],[248,311,128],[8,311,128]]
    for x in (4,252):p.fence(x,196,128,x,310,128)
    p.fence(5,314,128,251,314,128)
    for x in (-5,261):
        for y in (8,188,314):
            p.box(x-4,x+4,y-4,y+4,.15,255.85)
            p.solid(x-3,x+3,y-4,y+4,3,253)
            p.box(x-5,x+5,y-5,y+5,0,7,1)
        for y,b in [(8,188),(188,314)]:
            p.beam((x,y,8),(x,b,248),5,m=1)
            p.beam((x,y,248),(x,b,8),5,m=1)
    for y in (192,310):p.box(-8,264,y-4,y+4,98,106,1)
    p.box(122,134,182,194,0,255.8);p.solid(122,134,182,194,3,253)
    for x in (4,252):p.beam((128,188,42),(x,188,105),7)
    p.snap('Deck',(128,0,256),[0,-1,0])
    p.snap('Step',(128,0,256),[0,-1,0])
    p.snap('Stair',(128,0,0),[0,0,-1]);p.snap('Stair',(128,0,256),Z)
    return p
def ground():
    p=Part('stairs_ground')
    p.flight(0,-320,-110,0,True)
    for x in (5,251):
        for y in (-118,-10):p.leg(x,y)
    # Carry the stair stringers and both short guards even before the pad is fitted.
    for y in (-118,-10):
        p.box(2,254,y-5,y+5,-46,-36,1)
        for x in (136,245):
            p.pole(x,-122 if y==-118 else -6,-42,-2,4.5,0)
    for x in (10,118):
        p.beam((x,-136,-20),(x,-118,-41),8,10)
    for x in (5,251):
        p.box(x-4,x+4,-118,-10,-55,-46)
    p.fence(136,-6,0,245,-6,0,lift=3)
    p.fence(136,-122,0,245,-122,0,lift=3)
    for x in (-5,261):
        for y in (8,188,314):p.leg(x,y,-3);p.box(x-7,x+7,y-7,y+7,-4,-.1,1)
        p.beam((x,-10,-100),(x,188,-12),7)
        p.box(x-4,x+4,8,314,-28,-14)
    for y in (188,314):p.box(-5,261,y-4,y+4,-40,-28,1)
    p.leg(128,188,-3);p.box(121,135,181,195,-4,-.1,1)
    p.snap('Stair',(128,0,0),Z)
    p.snap('Step',(128,0,0),[0,-1,0])
    return p
def post(L,w):
    p=Part(('platform_post' if w==16 else 'post_ext' if w==36 else 'post_ext_wide')+'_'+str(L))
    p.post_uv=[{} for _ in materials]
    def cylinder(a,b,d,m):
        # Unroll the wall once. End caps and bolts keep their planar UVs.
        first=len(p.faces[m])
        p.pole(0,0,a,b,d,m)
        sides=len(p.faces[m])-first-2
        # MetalRoofTrim01 has vents on its right half. Join the leg at its two
        # matching vertical rails, and sample the plain rust strip for collars.
        u0,span=(.125,.25) if m==1 and d==w else (0.,1.)
        v0=.27 if m==1 and d!=w else a/128
        v1=v0+(b-a)/128
        for j in range(sides):
            lo=u0+span*j/sides
            hi=u0+span*(j+1)/sides
            p.post_uv[m][first+j]=((lo,v0),(hi,v0),(hi,v1),(lo,v1))
    cylinder(-L+.1,-.1,w,1 if w==16 else 0)
    for z in (-L,-8):
        cylinder(z,z+8,w+7,0 if w==16 else 1)
        for t in range(0,360,45):
            a=math.radians(t);r=w/2+2
            p.beam((r*math.cos(a),r*math.sin(a),z+4),((r+3)*math.cos(a),(r+3)*math.sin(a),z+4),3,m=1 if w==16 else 0,sides=6)
    for z in range(-128,-L,-128):cylinder(z-3,z+3,w+3,0 if w==16 else 1)
    p.solid(-w/2,w/2,-w/2,w/2,-L+3,-3)
    for z,d in [(0,Z),(-L,[0,0,-1])]:p.snap('Leg' if w==16 else 'Pole',(0,0,z),d)
    return p
def boarding():
    """What the kit's station rail carries besides the rail: the platform on its right and the brakes in its first half."""
    p=deck(False);p.name='station';p.ports=[q for q in p.ports if q['pos'][0]!=80]
    for y in range(24,232,26):
        for x in(-10,10):
            p.box(x-1.5,x+1.5,y,y+20,-17,-3,1);p.box(x-(5 if x<0 else 2),x+(2 if x<0 else 5),y+6,y+14,-20,-10,0)
    return p
def motors(name='boost'):
    """What makes a launch rail: linear motors between the tubes, lit arrows that point along the track, and a warning board in yellow and black
    hanging under each tube.  Built straight, then bent like the rail itself."""
    p=Part(name);n=K.P[name][2];m=round((n-32)/48);d=(n-16)/m
    for i in range(m):
        y=10+i*d;p.box(-9,9,y,y+d-10,-22,-8,4);p.box(-3,3,y+3,y+d-13,-8,-3,0)
        for s in(-1,1):p.box(min(s*9,s*30),max(s*9,s*30),y+4,y+d-14,-20,-15,0);p.beam((s*27,y+2,-4),(s*3,y+26,-1.5),7,2.6,5)
    k=round(n/64)
    for s in(-1,1):
        a,b=sorted((s*45,s*48))
        for i in range(k):
            y,Y=[8+(n-16)*w/k for w in(i,i+1)];p.box(a,b,y,Y,-66,-40,YELLOW)
            if i%2==0:p.box(min(s*20,s*46),max(s*20,s*46),(y+Y)/2-3,(y+Y)/2+3,-44,-39,0)
        q=round((n-60)/40)
        for i in range(q):
            y=12+(n-24-46)*i/(q-1)
            for x,o in((b+.5,1),(a-.5,-1)):
                f=[(x,y,-65.4),(x,y+20,-65.4),(x,y+46,-40.6),(x,y+26,-40.6)];p.faces[BLACK].append(np.array(f if o>0 else f[::-1],float))
    if K.P[name][3:6]!=(0,0,0):
        def warp(f):r=[(K.frame(name,v[1]/n),v) for v in f];return np.array([c+F@np.array([v[0],0,v[2]]) for (c,F),v in r])
        p.faces=[[warp(f) for f in g] for g in p.faces]
    return p
def steps():
    p=Part('deck_stairs');p.flight(-64,-192,-110,0,True);p.snap('Deck',(0,0,0),Y);return p
CORNER=[(-5,8),(261,8),(261,314),(-5,314)]
def corners(p):
    """One joint named by corner on every post of the tower, in place of the one in the empty middle."""
    out=[]
    for q in p.ports:
        if q['name'].endswith('-Stair'):out+=[port('Stair'+str(i+1),(x,y,q['pos'][2]),q['direction']) for i,(x,y) in enumerate(CORNER)]
        else:out.append(q)
    p.ports=out;return p
SLIM={0:(-124,-122),1:(-6,-4),2:(-123,-7),3:(4,6),4:(122,124),5:(7,123)}
def slim(p):
    """The workshop refuses a floor whose collision comes within about 4 units of the floor below: give every pair 6 or more.  Sizes after reframe()."""
    def fit(h,axis,a,b):v=h[:,axis];l,m=v.min(),v.max();h=h.copy();h[:,axis]=a+(v-l)*(b-a)/(m-l);return h
    if p.name=='stairs_u':p.hit=[fit(h,0,*SLIM[i]) if i in SLIM else h for i,h in enumerate(p.hit)]
    if p.name=='stairs_ground':p.hit=[fit(fit(h,0,(h[:,0].min()+h[:,0].max())/2-4,(h[:,0].min()+h[:,0].max())/2+4),1,(h[:,1].min()+h[:,1].max())/2-4,(h[:,1].min()+h[:,1].max())/2+4) if i>=11 else h for i,h in enumerate(p.hit)]
    return p
def steady(p):
    """In the game a joint that points up or down lets the piece turn freely, so towers snapped on askew.  One above the other, the pieces are
    joined by a pair that looks sideways instead: up becomes -Y, down +Y.  The game pairs a name with itself, so the legs of two decks side by side were taken for a joint and nothing snapped;
    as in the vanilla kits the lower one is called X-Dif, which only takes an X."""
    p.ports=[port(q['name'][8:]+('' if q['direction'][2]>0 else '-Dif'),q['pos'],(0,-1 if q['direction'][2]>0 else 1,0)) if abs(q['direction'][2])>.9 else q for q in p.ports];return p
def edges(x,X,y,Y,z,sides='xXyY',step=128,frames=()):
    """Joints for the scaffolding of the Contraptions Workshop along the free edges of one of our floors.  The game's pieces look along the edge, clockwise, and end 128 apart; their
    floor lies 2 under its joint and their stairs end 16 under theirs, so both come out level with ours.  Only the names that our own parts do not answer are used."""
    out=[]
    def put(name,p,d):q=port('',p,d);q['name']=name;out.append(q)
    rows=dict(x=[((x,v),(0,1,0)) for v in np.arange(y+64,Y,step)],X=[((X,v),(0,-1,0)) for v in np.arange(y+64,Y,step)],y=[((v,y),(-1,0,0)) for v in np.arange(x+64,X,step)],Y=[((v,Y),(1,0,0)) for v in np.arange(x+64,X,step)])
    for s in sides:
        for p,d in rows[s]:put('P-SFloor01-Dif',(*map(float,p),z+2.),d);put('P-SStairs01-Dif',(*map(float,p),z+16.),d);put('P-Balcony01-Dif',(*map(float,p),z+2.),d)
    for a,b in frames:put('P-SFrameStack01',(a+64.,b-64.,z-27.),(1,0,0))          # one of its frames stands under this place as a leg
    return out
def beside(x,X,y,Y,levels):
    """places for its frames along the closed sides of a stair tower"""
    out=[]
    for z in levels:
        for p,d in [((x,v),(0,1,0)) for v in(64.,192.)]+[((X,v),(0,-1,0)) for v in(64.,192.)]+[((v,Y),(1,0,0)) for v in(-64.,64.)]:q=port('',(*p,z),d);q['name']='P-SFrame01-Dif';out.append(q)
    return out
def scaffold(p):
    """call last: places are those of the finished part"""
    p.ports=list(p.ports)+dict(station=lambda:edges(80,336,0,512,0,'XyY',frames=((144,64),(272,64),(144,448),(272,448))),platform=lambda:edges(-256,256,0,256,0,frames=((-192,64),(192,64),(-192,192),(192,192))),
        stair_landing=lambda:edges(-128,128,0,128,0,'xXY'),stairs_u=lambda:edges(-128,128,0,256,256,'y')+beside(-139.,139.,0,321.,(66.,194.)),stairs_ground=lambda:beside(-145.,145.,0,326.,(-62.,))).get(p.name,list)();return p
# In the kit every part starts at the joint it is attached by and stretches away from the player: point that becomes the origin, turn
FRAME=dict(platform=((80,256,0),90),platform_stairs=((80,256,0),90),stairs_ground=((128,0,0),0),stairs_u=((128,0,0),0),stair_landing=((128,0,0),180),deck_rail=((128,0,0),180),deck_stairs=((0,0,0),0))
def reframe(p):
    o,h=FRAME.get(p.name,((0,0,0),0));c,s={0:(1,0),90:(0,1),180:(-1,0)}[h];M=np.array([[c,-s,0],[s,c,0],[0,0,1.]]);f=lambda v:(np.asarray(v,float)-o)@M.T
    p.axis=M@[1.,0,0];p.faces=[[f(q) for q in m] for m in p.faces];p.hit=[f(q) for q in p.hit];p.walk=[f(q).tolist() for q in p.walk]
    p.ports=[port(q['name'][8:],[round(float(v),4) for v in f(q['pos'])],[int(round(v)) for v in M@q['direction']])|{} for q in p.ports];return p
def mesh(faces,axis=np.array([1.,0,0]),wood=False,post_uv=None):
    data=[];tri=[];points=[]
    for i_,f in enumerate(faces):
        n=unit(np.cross(f[1]-f[0],f[2]-f[0]))
        t=unit(f[1]-f[0]);b=np.cross(n,t)
        if abs(n[2])>.999:t=axis;b=np.cross(n,t)
        size,off=128,(0,0)
        if wood:          # the grain runs along each board, and every board starts at its own place in the picture
            e=max((f[(j+1)%len(f)]-f[j] for j in range(len(f))),key=np.linalg.norm);t=unit(e);t=t*(1 if t.sum()>0 else -1);b=np.cross(n,t);size=300;off=np.random.default_rng(i_//6).uniform(0,1,2)
        start=len(data)
        uv=post_uv.get(i_) if post_uv else None
        for j,v in enumerate(f):
            coord=uv[j] if uv else (v@t/size+off[0],v@b/size+off[1])
            data.append(S('<4e2e',*v,t[0],*coord)+packvec(np.r_[n,t[1],b,t[2]]).tobytes())          # as in the game's own models: the first axis of the picture in the split slot
            points.append(v)
        tri.extend((start,start+i,start+i+1) for i in range(1,len(f)-1))
    return np.array(points),tri,b''.join(data)+np.array(tri,'<u2').tobytes()
def shapes(p,n,add,put,string,kids,verts):
    count=0
    for m,faces in enumerate(p.faces):
        if not faces:continue
        v,tri,buf=mesh(faces,getattr(p,'axis',np.array([1.,0,0])),m==PLANK,p.post_uv[m] if hasattr(p,'post_uv') else None);verts.append(v);count+=len(tri)
        c=(v.min(0)+v.max(0))/2;rad=np.linalg.norm(v-c,axis=1).max()
        src=K.unpack(n.b[8])
        k=add('BSTriShape',b'');kids.append(k)
        blob=S('<I',string(p.name+':'+str(m)))+n.b[8][4:src['sphere']]+S('<4fiiiQIHI',*c,rad+.5,-1,k+1,-1,src['desc'],len(tri),len(v),len(buf))+buf
        put(k,blob)
        sh=n.b[9];assert sh[40:44]==S('<I',10)
        add(n.types[9],sh[:4]+S('<I',string(materials[m]))+sh[8:40]+S('<I',k+2)+sh[44:])
        add(n.types[10],n.b[10])
    return count
def encode(p,where=None):
    n=nif.Nif(base);types=[];blocks=[];kids=[];verts=[];count=0
    def add(typ,raw):
        types.append(typ);blocks.append(raw);return len(types)-1
    def string(s):
        n.str.append(s);return len(n.str)-1
    def child(label,collision):
        kids.append(add('NiNode',S('<iIiI3f9ffiI',label,0,-1,14,0,0,0,*np.eye(3).flat,1,collision,0)))
    n.str[0]=p.name
    add('NiNode',b'');add('BSXFlags',S('<II',1,0x82))
    rows=[('', 'P-WS-Origin',1,0,0,0,0,0,-30,1)]+[(r['parent'],r['name'],*r['wxyz'],*r['pos'],1) for r in p.ports]
    add('BSConnectPoint::Parents',S('<II',string('CPA'),len(rows))+b''.join(b''.join(S('<I',len(s))+s.encode() for s in row[:2])+S('<8f',*row[2:]) for row in rows))
    child(string(node),-1)
    for hit in p.hit:
        i=len(types);child(-1,i+1)
        add('bhkNPCollisionObject',S('<iHiI',i,128,i+2,0))
        add('bhkPhysicsSystem',havok.system(donor,[hit],CRC))
    count=shapes(p,n,add,blocks.__setitem__,string,kids,verts)
    blocks[0]=n.b[0][:4]+S('<III',2,1,2)+n.b[0][12:72]+S('<iI',-1,len(kids))+S(f'<{len(kids)}I',*kids)
    n.types=types;n.b=blocks
    v=np.vstack(verts);assert count<=6000
    ((where or D/'out')/(p.name+'.nif')).write_bytes(n.write())
    return dict(name=p.name,tri=count,lo=v.min(0).tolist(),hi=v.max(0).tolist(),size=np.ptp(v,axis=0).tolist(),ports=[dict(name='P-WS-Origin',parent='',pos=[0,0,-30],wxyz=[1,0,0,0],direction=X,scale=1)]+p.ports,collision=[h.tolist() for h in p.hit])
def dump(file,data):(D/file).write_text(json.dumps(data,indent=1),'utf8')
def everything():return [deck(False),deck(True),tower(),ground(),landing(),rail_end(),steps()]+[post(l,w) for w in (16,36,44.5) for l in ((128,230,256,512) if w==16 else (128,256,512))]
if __name__=='__main__':
    (D/'out').mkdir(exist_ok=True)
    parts=everything()
    info={p.name:encode(p) for p in parts}
    dump('parts.json',info);dump('station_ports.json',external());dump('walk.json',{p.name:p.walk for p in parts})
    print({k:d['tri'] for k,d in info.items()})
