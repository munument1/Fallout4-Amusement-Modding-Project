"""Build the coaster kit: bent Nuka-World rails with snap points, the plugin and its workshop menu. Models come from the user's own game files."""
import sys,json,struct,zipfile,math,shutil
sys.dont_write_bytecode=True
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;WORK=ROOT.parent;OUT=ROOT/'build/kit'
sys.path[:0]=[str(HERE),str(WORK/'p1n-workshop/src'),str(WORK/'american-roads/src/tools')]
import numpy as np,nif,hk,havok,pieces as K,prefabs as F,vanilla_rails as V
from ba2 import BA2
from pex import Pex
import switches
import sounds
S=struct.pack;NAME='P1NCoaster';TITLE='Wasteland Coasters';ME=0x02000000;CRC=0x064003d4;STEEL=0x1fabd;WOOD=0x1fac2;CONCRETE=0x5a0c4;GEAR=0x1fab0
z=lambda s:s.encode()+b'\0';u32=lambda n:S('<I',n);text=lambda s:S('<H',len(s.encode()))+s.encode()
fld=lambda k,b:k.encode()+S('<H',len(b))+b
def rec(tag,fid,fields,flags=0):
    body=b''.join(fld(k,b) for k,b in fields);return tag.encode()+S('<IIIIHH',len(body),flags,fid,0,131,0)+body
def grup(tag,rows):b=b''.join(rows);return b'GRUP'+S('<I4sIII',len(b)+24,tag.encode(),0,0,0)+b
def vmad(script,props):
    out=S('<hhH',6,2,1)+text(script)+b'\0'+S('<H',len(props))
    for k,v in props:
        if isinstance(v,tuple):out+=text(k)+bytes((3,1))+S('<i',v[0])
        elif isinstance(v,float):out+=text(k)+bytes((4,1))+S('<f',v)
        elif isinstance(v,int):out+=text(k)+bytes((1,1))+S('<HhI',0,-1,v)
        elif isinstance(v,list):out+=text(k)+bytes((13 if isinstance(v[0],int) else 14,1))+S('<I',len(v))+S(f'<{len(v)}'+('i' if isinstance(v[0],int) else 'f'),*v)
        elif isinstance(v,str):out+=text(k)+bytes((2,1))+text(v)
    return out
# numbers of the records inside the plugin (light plugin: 0x800-0xfff)
ORDER=[k for k in K.P];PIECE={k:0x800+i for i,k in enumerate(ORDER)};RECIPE=0x840;VIEW=0x880;CART,SEATMARK,SAY,RAILS,MENUROOT,MENULIST,QUEST=0x8c0,0x8c1,0x920,0x8c2,0x8d0,0x8e8,0x8e9
RACE=0x8c8;SEAT=(0.,-40.,-376.3)
HALL,HALLVIEW,HALLCO=0x980,0x9a0,0x9c0      # platforms, stairs and legs out of station-kit
RIDE,RIDEVIEW,RIDECO,GARLAND=0x9e0,0x9f0,0xa00,0xa20      # whole rides made in rides-kit
RIDEOUT=ROOT/'build/rides';RIDES=dict(ride_ship=('Constitution Swing Ship','컨스티튜션 바이킹',120,60,24,30),ride_drop_base=('Drop Tower Base','자유낙하 탑 기단',40,0,12,30),ride_drop_mid=('Drop Tower Section','자유낙하 탑 중간',16,0,1,0),ride_drop_top=('Drop Tower Top','자유낙하 탑 꼭대기',20,6,8,0),ride_ferris=('Small Ferris Wheel','소형 관람차',90,20,20,0),ride_carousel=('Carousel','회전목마',60,70,20,0),ride_big_ferris=('Nuka-World Ferris Wheel','누카월드 대관람차',400,0,60,120),ride_coaster_wheel=('Rolling Car Wheel','롤링 대관람차',420,20,70,120),ride_teacups=('Spinning Teacups','회전 찻잔',150,0,40,60))          # new rides go to the end: their place is their number in the plugin
#          # steel, wood, gears, concrete
import os
for _k in os.environ.get('COASTER_TRIAL','').split():RIDES[_k]=(_k,_k,1,0,0,0)          # models under test, never in a real build
SKIN,POSTS,SETS,SETVIEW,SETCO=0x8c3,0x8c4,0x940,0x950,0x960      # unseen skin, three supports (0x8c4-6), whole coasters
MONO,MONOVIEW,MONOCO=0xa40,0xa60,0xa80;MONOCAR,MONOLIST,RIDELIST=0xaa0,0xaa1,0xaa2          # monorail, its closed car, and lists of its rails and of all rides
# name, Korean name, steel, wood, gears, concrete; the first eight are the kinds P1NRCMono knows, in its order
MONOS=dict(mono_straight=('Monorail Track','모노레일 선로',4,0,0,0),mono_half=('Monorail Track, Short','모노레일 짧은 선로',2,0,0,0),mono_right=('Monorail Curve, Right','모노레일 오른쪽 굽이',4,0,0,0),mono_left=('Monorail Curve, Left','모노레일 왼쪽 굽이',4,0,0,0),mono_up=('Monorail Climb','모노레일 오르막',4,0,0,0),mono_down=('Monorail Descent','모노레일 내리막',4,0,0,0),
 mono_station=('Monorail Station','모노레일 승강장',30,4,8,20),mono_long=('Monorail Track, Long','모노레일 긴 선로',8,0,0,0),mono_post_256=('Monorail Pillar 3.7 m','모노레일 기둥 3.7m',6,0,0,4),mono_post_512=('Monorail Pillar 7.3 m','모노레일 기둥 7.3m',10,0,0,4),mono_post_1024=('Monorail Pillar 14.6 m','모노레일 기둥 14.6m',18,0,0,6),mono_shaft_512=('Monorail Pillar Extension 7.3 m','모노레일 기둥 연장 7.3m',8,0,0,0),mono_shaft_1024=('Monorail Pillar Extension 14.6 m','모노레일 기둥 연장 14.6m',16,0,0,0),mono_foot=('Monorail Pillar Foot','모노레일 기둥 받침',0,0,0,8))
MONORAIL=list(MONOS)[:8]
HANDLES={k:0xad0+i for i,k in enumerate(('hold_booth','hold_cart','hold_car','ride_booth','hold_mine'))};MINE=0xad8;HANDLENAME=dict(hold_booth=('Ticket Machine','Ride'),hold_cart=('Coaster Cart','Board'),hold_car=('Monorail Car','Board'),hold_mine=('Mine Cart','Board'),ride_booth=('Ticket Machine','Ride'))          # what answers to the player
WIRES,WIREVIEW,WIRECO,WIRELIST=0xac0,0xac4,0xac8,0xacc          # the switches that hang on rails
MOST={0x1fabd:30,0x1fac2:10,0x5a0c4:10,0x1fab0:5}      # steel, wood, concrete, gears
def cheap(cost):
    """what the workshop asks: a quarter of the weight of the thing (gears a sixth), at least one and never more than a visit to one junkyard"""
    return [(c,min(MOST.get(c,99),max(1,int(n/(6 if c==0x1fab0 else 4)+.5))) if c in MOST else n) for c,n in cost if n]
hear=lambda **q:[(k,sounds.at(v,ME)) for k,v in q.items()]
BIGBOOTH=(-660.,260.,90.)          # the ticket machine of the game's own wheel, beside its platform
WHEEL=dict(Begin='wheel_start',Running='wheel',Ending='wheel_stop',Creak='creak_small')
NOISE=dict(ride_ship=dict(Begin='power',Running='ride_a',Creak='creak'),ride_drop_base=dict(Begin='power',Running='motor',Creak='creak_small',Rush='rush'),ride_ferris=WHEEL,ride_big_ferris=WHEEL,ride_coaster_wheel=dict(WHEEL,Wheels='roll'),ride_carousel=dict(Begin='power',Running='ride_low',Music='waltz',Creak='creak_ride'),ride_teacups=dict(Begin='power',Running='ride_low',Music='waltz',Creak='creak_ride'))
CROWD=[('Chair',0x32575),('Person',0x13794),('Hound',0x21ad0),('Settler',0x54ba6),('SitDown',0x157fff),('CheerMan',0x10ba3a),('CheerWoman',0x1f04bb),('StandEasy',0xe9855),('Hurray',0x11037d),('Applause',0x248d34)]
GROUPS=[('Station','정거장',['station','platform','brake','hold']),('Stairs','계단',['deck_stairs','stairs_ground','stairs_u','stair_landing','deck_rail']),('Track','레일',['straight','half','right','left','wideright','wideleft']),('Hills','오르막과 내리막',['climbstart','climb','climbend','dropstart','drop','dropend','up64','down64','up128','down128']),
        ('Chain Lift','체인 리프트',['liftstart','lift','liftend']),('Launch','발사 레일',['boost','launchhalf','launchup','launchdown','launchdive','launchover','launchfall']),('Steep Drop','급강하',['divestart','dive','diveend','overstart','overend']),('Loops','루프',['loop']),('Fitting','맞춤 레일',['quarter','eighth','up32','down32']),
        ('Supports','지지대',['post0','post1','post2','post_ext_128','post_ext_256','post_ext_512','post_ext_wide_256','post_ext_wide_512','platform_post_128','platform_post_230','platform_post_256','platform_post_512']),('Small Coasters','소형 완성 코스',[k for k in F.B if F.B[k][3]=='S']),('Medium Coasters','중형 완성 코스',[k for k in F.B if F.B[k][3]=='M']),('Large Coasters','대형 완성 코스',[k for k in F.B if F.B[k][3]=='L']),('Rides','놀이기구',list(RIDES)),('Monorail','모노레일',['mono_station']+[k for k in MONOS if k!='mono_station'])]
GROUPS.append(('Rail Switches','레일 스위치',list(switches.KIND)))
# parts made by station-kit/build_station.py: name, Korean name, steel, wood
STAND=dict(platform=('Extra Platform','승강장 넓히기',8,12),deck_stairs=('Platform Steps','승강장 계단',4,6),stairs_ground=('Stair Tower Base','계단통 맨 아래층',10,8),stairs_u=('Stair Tower Floor','계단통 한 층',14,12),stair_landing=('Stair Landing','계단 발판',3,4),deck_rail=('Platform Railing','승강장 난간',2,0),
 post_ext_128=('Support Extension 1.8 m','지지대 연장 1.8m',2,0),post_ext_256=('Support Extension 3.7 m','지지대 연장 3.7m',3,0),post_ext_512=('Support Extension 7.3 m','지지대 연장 7.3m',5,0),post_ext_wide_256=('Wide Support Extension 3.7 m','굵은 지지대 연장 3.7m',4,0),post_ext_wide_512=('Wide Support Extension 7.3 m','굵은 지지대 연장 7.3m',6,0),
 platform_post_128=('Platform Leg 1.8 m','승강장 다리 1.8m',1,0),platform_post_230=('Platform Leg 3.3 m','승강장 다리 3.3m',2,0),platform_post_256=('Platform Leg 3.7 m','승강장 다리 3.7m',2,0),platform_post_512=('Platform Leg 7.3 m','승강장 다리 7.3m',3,0))
def quat(deg):t=math.radians(deg)/2;return math.cos(t),0.,0.,math.sin(t)
def ports(name,more=()):
    e,h=K.end(name);_,_,_,_,a,b,_,_=K.P[name];lab=lambda q:'P-P1NRC-'+('Flat' if q==0 else 'Slope' if abs(q)<40 else 'Steep' if abs(q)<95 else 'Over')
    raw=[('','P-WS-Origin',1.,0,0,0,0,0,-30.,1.),('WorkshopConnectPoints',lab(a),*quat(270),0,0,0,1.),('WorkshopConnectPoints',lab(b),*quat(90-h),*e,1.)]
    p,A=K.frame(name,.5)
    if A[2,2]>.8:raw.append(('WorkshopConnectPoints','P-P1NRC-Post-Dif',*quat(math.degrees(math.atan2(A[1,1],A[0,1]))),p[0],p[1],p[2]-29/A[2,2]-18*math.sqrt(max(0,1-A[2,2]**2))/A[2,2],1.))      # a support hangs here, just clear of the rail's collision
    raw+=[(q['parent'],q['name'],*q['wxyz'],*q['pos'],1.) for q in more]
    if K.P[name][7] not in('station','boost'):raw+=switches.rows(lambda u:K.frame(name,u),K.P[name][2],switches.RAIL)
    return S('<II',2,len(raw))+b''.join(b''.join(u32(len(x))+x.encode() for x in q[:2])+S('<8f',*q[2:]) for q in raw)
def boxes(name):
    """Collision: a slab per third of the piece, short of both ends so that neighbours never overlap."""
    n=max(1,round(K.P[name][2]/171));out=[]
    for i in range(n):
        a,b=[(i+k)/n for k in(0,1)];g=3/K.P[name][2];a=max(a,g);b=min(b,1-g);(p,F),(q,G)=K.frame(name,a),K.frame(name,b);w,t=36.,26.
        c=[(q if y else p)+(G if y else F)@np.array([x*w,0,t if up else -t]) for x,y,up in((1,1,1),(1,0,1),(1,1,0),(-1,1,1),(1,0,0),(-1,1,0),(-1,0,1),(-1,0,0))];out.append(np.array(c))
    return out
def rail(base,donor,name,merged=None,deck=None):
    """The game's straight rail bent into the piece, with our snap points and plain collision."""
    n=nif.Nif(base);kids=[];types=[];blocks=[];tri=0;lo=[];keep=[(4,(5,6,7)),(8,(9,10))][:1 if merged else 2]
    root=n.b[0];add=lambda t,b:(types.append(t),blocks.append(b),len(types)-1)[2]
    add('NiNode',b'');add('BSXFlags',n.b[1][:4]+u32(0x82));n.str.append('CPA');add('BSConnectPoint::Parents',u32(len(n.str)-1)+(S('<I',1)+u32(0)+u32(11)+b'P-WS-Origin'+S('<8f',1,0,0,0,0,0,0,1) if merged else ports(name,deck.ports if deck else ())[4:]))      # the game looks the snap points up by this name
    n.str.append('WorkshopConnectPoints');kids.append(add('NiNode',S('<iIiI',len(n.str)-1,0,-1,0xe)+S('<3f9ffiI',0,0,0,1,0,0,0,1,0,0,0,1,1.,-1,0)))      # snapping without this node crashes the game
    P=hk.Pack(donor)
    for hit in boxes(name)+(deck.hit if deck else []):
        j=len(types);add('NiNode',S('<iIiI',-1,0,-1,0xe)+S('<3f9ffiI',0,0,0,1,0,0,0,1,0,0,0,1,1.,j+1,0));kids.append(j)
        add('bhkNPCollisionObject',S('<iHiI',j,0x80,j+2,0));add('bhkPhysicsSystem',havok.system(P,[hit],CRC))
    parts=1 if merged else max(1,math.ceil(K.P[name][2]/1029))
    for i,(k,extra) in enumerate(keep*parts):
        q=i//len(keep);b,new,t=merged or K.bend(n.b[k],name,k==8,q/parts,(q+1)/parts);tri+=t;lo.append(new);j=add(n.types[k],b);kids.append(j);at={}
        for e in extra:at[e]=add(n.types[e],n.b[e])
        q=8+4*struct.unpack_from('<I',b,4)[0]+8+52+4+16;skin,sh,al=struct.unpack_from('<iii',b,q-0);blocks[j]=b[:q]+S('<iii',skin,at.get(sh,-1),at.get(al,-1))+b[q+12:]
        b=blocks[at[extra[0]]];old=S('<i',extra[1]);c=b.count(old);assert c==1,(c,extra);blocks[at[extra[0]]]=b.replace(old,S('<i',at[extra[1]]))
    if deck:
        import build_station as Q
        tri+=Q.shapes(deck,nif.Nif(base),add,blocks.__setitem__,lambda t:(n.str.append(t),len(n.str)-1)[1],kids,lo)
    ex=struct.unpack_from('<I',root,4)[0];assert ex==1;head=root[:4]+S('<III',2,1,2)+root[12:12+8+52];blocks[0]=head+S('<i',-1)+u32(len(kids))+S(f'<{len(kids)}i',*kids)
    n.types=types;n.b=blocks;v=np.concatenate(lo);return n.write(),v.min(0),v.max(0),tri
def whole(base,donor,d):
    """One model of a finished coaster, only shown while it is being placed: all rails in one shape, without sleepers."""
    n=nif.Nif(base);V_=[];T=[];P=[];count=0
    for k,(x,y,h,o) in d['rails']:
      for part in range(max(1,math.ceil(K.P[k][2]/1029))):
        parts=max(1,math.ceil(K.P[k][2]/1029));b,new,t=K.bend(n.b[4],k,False,part/parts,(part+1)/parts);u=K.unpack(b);t=math.radians(45*o);c,s=math.cos(t),math.sin(t);M=np.array([[c,s,0],[-s,c,0],[0,0,1.]]);v=u['vert'];full=u['desc']>>54&1;nb=16 if full else 8
        q=np.frombuffer(v[:,:nb].tobytes(),'<f4' if full else '<f2').reshape(len(v),4).astype('<f4').copy();q[:,:3]=new@M.T+np.array([x,y,h+BASE]);off=lambda w:(u['desc']>>w&15)*4;rest=v.copy()
        nq,tq=off(16),off(20);un=lambda a:a.astype(float)/127.5-1;pk=lambda a:np.clip(np.rint((a+1)*127.5),0,255).astype(np.uint8)
        bt=np.column_stack([q[:,3],un(v[:,nq+3]),un(v[:,tq+3])])@M.T;rest[:,nq:nq+3]=pk(un(v[:,nq:nq+3])@M.T);rest[:,tq:tq+3]=pk(un(v[:,tq:tq+3])@M.T);q[:,3]=bt[:,0];rest[:,nq+3]=pk(bt[:,1]);rest[:,tq+3]=pk(bt[:,2])
        V_.append(np.column_stack([np.frombuffer(q.astype('<f4').tobytes(),np.uint8).reshape(len(v),16),rest[:,nb:]]));T.append(u['tri'].astype(int)+count);P.append(q[:,:3]);count+=len(v)
    assert count<65536,count
    D=u['desc']
    if not D>>54&1:      # half precision is too coarse for a whole coaster: positions grow by two words
        D+=2
        for w in range(8,44,4):
            if D>>w&15:D+=2<<w
        D|=1<<54
    p=np.concatenate(P).astype(float);v=np.concatenate(V_);t=np.concatenate(T).astype('<u2');c=(p.min(0)+p.max(0))/2;m=K.unpack(n.b[4]);b=m['b']
    return rail(base,donor,'station',(b[:m['sphere']]+S('<4f',*c,np.linalg.norm(p-c,axis=1).max())+b[m['sphere']+16:m['head']]+S('<QIHI',D,len(t),len(v),v.size+t.size*2)+v.tobytes()+t.tobytes()+m['tail'],p,len(t)))
def icon(a,b):
    s,c=b-a,(a+b)/2;yaw=2.0944 if s[1]>2.5*s[0] else .5236;diag=math.hypot(s[0],s[1]);d=265*max((diag+max(s[0],s[1]))/2/88,(s[2]*.866+diag*.4)/60);y=min(max(d,150.),1600.);k=y/d;x=c[0]*math.cos(yaw)+c[1]*math.sin(yaw)
    return S('<9f',-x*k,y,-c[2]*.866*k,5.7596,0,yaw,k,-1,1)
def models():
    sys.modules.setdefault('coaster_kit',sys.modules[__name__]);sys.path.insert(0,str(HERE.parent/'station-kit'))
    import build_station as Q
    A=V.BA2(V.DATA/'DLCNukaWorld - Main.ba2');base=A.get(V.P+'dlc04_rc_rail01_straight.nif');W=BA2(V.DATA/'DLCworkshop01 - Main.ba2');donor=nif.Nif(W.get(r'meshes\dlc02\setdressing\workshop\concretewalls\workshopconcretemidfloor01.nif')).b[4]
    d0=d=OUT/'Meshes'/NAME;shutil.rmtree(d,ignore_errors=True);d.mkdir(parents=True);info={};(d/'cart.nif').write_bytes(cart(A));(d/'cart_mine.nif').write_bytes(cart(A,'dlc04_rc_minecartcar01',*MINEAT));(d/'carrier.nif').write_bytes(carrier());(d/'seat.nif').write_bytes(seat())
    for k in ORDER:
        raw,a,b,t=rail(base,donor,k,None,Q.scaffold(Q.steady(Q.boarding())) if k=='station' else Q.motors(k) if K.P[k][7]=='boost' else None);(d/(k+'.nif')).write_bytes(raw);info[k]=dict(lo=a.tolist(),hi=b.tolist(),tri=t,bytes=len(raw))
    feet=json.loads((HERE.parent/'station-kit/station_ports.json').read_text('utf8'))
    for i,k in enumerate(PIPE):(d/f'post{i}.nif').write_bytes(support(A.get(V.P+k.lower()+'.nif'),feet[k][0]['pos']))
    info['stand']={p.name:Q.encode(Q.scaffold(Q.steady(Q.slim(Q.reframe(Q.corners(p))))),d) for p in Q.everything() if p.name in STAND};assert set(info['stand'])==set(STAND)
    info['wires']={};box=BA2(V.DATA/'Fallout4 - Meshes.ba2').get('meshes\\setdressing\\power\\powerswitchbox01.nif')
    for k in switches.KIND:
        if k=='rail_stop':info['wires'][k]=json.loads((RIDEOUT/'rail_stop.json').read_text('utf8'));continue          # the photo camera: rides-kit/export_stop.py
        raw,a,b=switches.model(k,Q,nif,box);(d0/(k+'.nif')).write_bytes(raw);info['wires'][k]=dict(lo=a.tolist(),hi=b.tolist())
    info['sets']={}
    for k,d in F.load().items():
        raw,a,b,_=whole(base,donor,d);(OUT/'Meshes'/NAME/f'set_{k}.nif').write_bytes(raw);info['sets'][k]=dict(d,lo=a.tolist(),hi=b.tolist())
    info['rides']={k:json.loads((RIDEOUT/(k+'.json')).read_text('utf8')) for k in RIDES}
    info['monos']={k:json.loads((RIDEOUT/(k+'.json')).read_text('utf8')) for k in [*MONOS,'mono_car']}
    return info
PROMPT='Connect to the station','정거장까지 자동 연결하기'
SAYS=[('MainMenu',TITLE,'Use the cart to ride. What should the station do?',['Remove the automatic track','Check the track','Use the mine cart or the rocket','Leave']),
 ('SayOpen','','Build some rails from the front of the station first, then use any rail to connect it.',[]),('SayLoose','','This rail does not lead back to the front of a station.',[]),
 ('SayWork','','Working out the way to the station...',[]),('SayStall','','The cart would run out of speed at rail %.0f. Add a chain lift or lower the track there.',[]),('SayDone','','Connected with %.0f new rails. The cart is waiting in the station. Top speed: %.0f km/h.',[]),
 ('SayNoWay','','Cannot connect: there is no clear way back to the station from here.',[]),('SayBusy','','The station is still working.',[]),('SayGood','','The track is complete: %.0f rails, top speed %.0f km/h.',[]),('DropNoTop','','Put sections on the base and a top on the last one before you ride.',[]),
 ('CarMenu','Rolling Car Wheel','Which kind of car? The seat itself is drawn by lot.',['Car on the rim','Rolling car','Watch the others ride','Leave']),
 ('BoothMenu','Automatic Tickets','Seats are drawn by lot. Companions and settlers nearby ride along.',['Ride','Watch the others ride','Leave']),
 ('MonoBoth','Monorail','Where to?',['Left, next station','Left, end of the line','Right, next station','Right, end of the line','Stay here']),('MonoLeft','Monorail','Where to?',['Left, next station','Left, end of the line','Stay here']),('MonoRight','Monorail','Where to?',['Right, next station','Right, end of the line','Stay here']),
 ('MonoAlone','','No other station on this line yet. Join the track to a second one.',[]),('MonoCalled','','A car is on its way.',[]),('MonoHere','','The car is waiting at the platform. Use the car to board.',[]),('MonoPass','','A car is passing through. The next one will stop here.',[]),
 ('AskSwitch','Rail Switch: Timed','Goes off %.0f seconds after the cart has passed.',['Type a number','One second more','One second less','Done','Switch on now']),('AskHold','Holding Brake','The cart waits here for %.0f seconds, then goes on by itself.',['Type a number','One second more','One second less','Done','Connect to the station']),
 ('AskStop','Photo Camera Stop','The cart stops here for %.0f seconds, then is pushed off again.',['Type a number','One second more','One second less','Done']),('TypeTime','','Type the seconds with the number keys (1 to 120), then press Enter.',[]),('ShowTime','','%.0f seconds',[]),
 ('MonoView','','Press the view key (V, or View on a gamepad) to switch between your seat and the front window.',[]),
 ('NoView','','You can only watch this ride: the seat view needs F4SE and Address Library, both for your version of the game.',[])]          # new ones go last: their numbers follow the order
COASTER={q[0] for q in SAYS[:9]};TIMED=[(q,ME+SAY+[v[0] for v in SAYS].index(q)) for q in('TypeTime','ShowTime')]
KO={'AskStop':('레일 정지 카메라','카트가 여기서 %.0f초 멈췄다가 다시 출발합니다.',['숫자 직접 입력','1초 늘리기','1초 줄이기','완료']),'AskSwitch':('시간제 레일 스위치','카트가 지나가고 %.0f초 뒤에 꺼집니다.',['숫자 직접 입력','1초 늘리기','1초 줄이기','완료','지금 켜 보기']),'AskHold':('정지 레일','카트가 여기서 %.0f초 기다렸다가 저절로 출발합니다.',['숫자 직접 입력','1초 늘리기','1초 줄이기','완료','정거장까지 연결하기']),'TypeTime':'숫자 키로 초를 입력하고(1~120) Enter를 누르세요.','ShowTime':'%.0f초','CarMenu':('롤링 대관람차','어느 객차에 탈까요? 자리는 추첨으로 정해집니다.',['고정 객차','구르는 객차','구경하기','나가기']),'BoothMenu':('무인 매표소','자리는 추첨으로 정해집니다. 가까이 있는 동료와 정착민도 함께 탑니다.',['탑승하기','구경하기','나가기']),'MonoBoth':('모노레일','어디로 갈까요?',['왼쪽 다음 정거장','왼쪽 끝까지','오른쪽 다음 정거장','오른쪽 끝까지','나가기']),'MonoLeft':('모노레일','어디로 갈까요?',['왼쪽 다음 정거장','왼쪽 끝까지','나가기']),
 'MonoRight':('모노레일','어디로 갈까요?',['오른쪽 다음 정거장','오른쪽 끝까지','나가기']),'NoView':'이 놀이기구는 구경만 할 수 있습니다. 좌석 시점에는 사용 중인 게임 버전에 맞는 F4SE와 Address Library가 필요합니다.','MonoView':'시점 변경 키(V, 패드는 보기 버튼)를 누르면 좌석과 앞 창 사이로 시점이 바뀝니다.','MonoAlone':'이 선로에는 아직 다른 승강장이 없습니다. 선로를 두 번째 승강장까지 이으세요.','MonoCalled':'객차를 불렀습니다.','MonoHere':'객차가 승강장에 와 있습니다. 객차를 사용해 탑승하세요.','MonoPass':'다른 객차가 지나가는 중입니다. 다음 객차가 이곳에 섭니다.','DropNoTop':'기단 위에 중간 마디를 쌓고 맨 위에 꼭대기를 올려야 탈 수 있습니다.','MainMenu':('황무지 롤러코스터','타려면 카트를 사용하세요. 정거장에서 무엇을 할까요?',['자동으로 이은 선로 치우기','선로 점검하기','광산차와 로켓 바꾸기','나가기']),'SayOpen':'정거장 앞쪽에서부터 레일을 먼저 지은 뒤, 아무 레일이나 보고 연결하세요.','SayLoose':'이 레일은 정거장 앞쪽과 이어져 있지 않습니다.',
 'SayWork':'정거장까지 가는 길을 계산하고 있습니다...','SayStall':'%.0f번째 레일에서 속도가 모자라 멈춥니다. 체인 리프트를 놓거나 그곳을 낮추세요.','SayDone':'레일 %.0f개로 연결했습니다. 정거장에 카트가 준비되었습니다. 최고 속도: 시속 %.0fkm.',
 'SayNoWay':'연결 불가능: 여기서 정거장까지 막히지 않은 길이 없습니다.','SayBusy':'정거장이 아직 작업 중입니다.','SayGood':'선로가 완성되어 있습니다. 레일 %.0f개, 최고 속도 시속 %.0fkm.'}
said=lambda k:ME+SAY+[q[0] for q in SAYS].index(k)
CX_,CZ_=-3.5,30.4          # the game's cart hangs off its own middle: this puts the upper wheels on top of the tubes and the lower ones just under them
MINEAT=(0.,20.,23.35)          # the mine cart's wheels are the same; 20 forward brings its rear bench to where the rocket's seat is, 16 higher up
def cart(A,name='dlc04_rc_cart01',cx=CX_,cy=0.,cz=CZ_):
    """Our copy of the game's cart: settlement size, front along +Y, no collision (with it the picture trails behind the movement)."""
    n=nif.Nif(A.get(V.P+name+'.nif'));r=n.b[0];at=8+4*struct.unpack_from('<I',r,4)[0]+8+52+4;kids=struct.unpack_from(f'<{struct.unpack_from("<I",r,at)[0]}i',r,at+4);M=np.array([[0,1,0],[-1,0,0],[0,0,1.]])
    for i,(t,b) in enumerate(zip(n.types,n.b)):
        if t=='BSXFlags':n.b[i]=b[:4]+u32(struct.unpack_from('<I',b,4)[0]&~2)
        if t not in('NiNode','BSFadeNode','BSTriShape','BSMeshLODTriShape'):continue
        q=8+4*struct.unpack_from('<I',b,4)[0]+8;p=np.frombuffer(b,'<f4',13,q).astype(float)
        if i in kids:assert np.allclose(p[3:12],np.eye(3).ravel(),atol=1e-4);b=b[:q]+S('<13f',*(M@p[:3]*K.SCALE+np.array([cx,cy,cz])),*M.ravel(),p[12]*K.SCALE)+b[q+52:]
        n.b[i]=b[:q+52]+S('<i',-1)+b[q+56:]
    return n.write()
def support(raw,foot):
    """The game's coaster support with a snap point at its head and one at its foot."""
    n=nif.Nif(raw);b=n.b[0];e=struct.unpack_from('<I',b,4)[0];q=8+4*e;j=len(n.b);n.str+=['CPA','WorkshopConnectPoints'];w=struct.unpack_from('<I',b,q+64)[0];kids=b[q+68:q+68+4*w];assert len(b)==q+68+4*w
    raw=[('','P-WS-Origin',1.,0,0,0,0,0,-30.,1.),('WorkshopConnectPoints','P-P1NRC-Post',*quat(270),0,0,0,1.),('WorkshopConnectPoints','P-P1NRC-Pole-Dif',*quat(90),*foot,1.)]
    n.types+=['BSConnectPoint::Parents','NiNode'];n.b+=[u32(len(n.str)-2)+u32(len(raw))+b''.join(b''.join(u32(len(x))+x.encode() for x in v[:2])+S('<8f',*v[2:]) for v in raw),S('<iIiI',len(n.str)-1,0,-1,0xe)+S('<3f9ffiI',0,0,0,1,0,0,0,1,0,0,0,1,1.,-1,0)]
    n.b[0]=b[:4]+u32(e+1)+b[8:q]+u32(j)+b[q:q+64]+u32(w+1)+kids+u32(j+1);return n.write()
# Happiness.  The game adds the sum of these to what the settlers feel (80 at most when they have everything) after dividing it by their number;
# its largest bar gives 40.  Only what people ride carries it, so track, supports and tower sections do not pile it up.
JOY={'station':100.,'ride_big_ferris':100.,'ride_ship':80.,'ride_coaster_wheel':80.,'ride_drop_base':80.,'ride_ferris':60.,'ride_carousel':60.,'ride_teacups':60.,'mono_station':40.}
def worth(k,health):
    v=[(0x33d,1.),(0x337,health)]+([(0x129a8c,1.),(0x12722c,JOY[k])] if k in JOY else [])          # the third marks a thing the settlement counts
    return 'PRPS',b''.join(S('<If',*q) for q in v)
PIPE=['DLC04_RC_Support03','DLC04_RC_Support02','DLC04_RC_Support01'];BASE=240.      # how far a whole coaster's lowest rail stands above the ground: one floor of the stair tower, its first step in the earth
def extra(R,g,rank,k,info):
    """Menu items that are not rails: the game's coaster supports and the finished coasters."""
    if k in STAND:
        i=list(STAND).index(k);full,_,steel,wood=STAND[k];p=info['stand'][k];fid,view,co=ME+HALL+i,ME+HALLVIEW+i,ME+HALLCO+i;a,b=np.array(p['lo']),np.array(p['hi']);tr=icon(a,b);a[2]=max(a[2],-110) if 'ground' in k or k=='deck_stairs' else a[2];cost=[(STEEL,steel)]+([(WOOD,wood)] if wood else [])
        R['STAT'].append(rec('STAT',fid,[('EDID',z('P1NRC_'+k)),('OBND',S('<6h',*[int(math.floor(v)) for v in a],*[int(math.ceil(v)) for v in b])),('PTRN',u32(view)),('MODL',z(NAME+'\\'+k+'.nif')),('MODT',S('<5I',4,0,0,0,0)),('PRPS',S('<IfIf',0x33d,1.,0x337,3.)),('FULL',z(full)),('DNAM',bytes.fromhex('0000b442000000000000803f0000803f'))]))
    elif k in RIDES:
        i=list(RIDES).index(k);full,_,steel,wood,gear,concrete=RIDES[k];p=info['rides'][k];fid,view,co=ME+RIDE+i,ME+RIDEVIEW+i,ME+RIDECO+i;a,b=np.array(p['lo'],float),np.array(p['hi'],float);tr=icon(a,b);cost=[(q,c) for q,c in((STEEL,steel),(WOOD,wood),(GEAR,gear),(CONCRETE,concrete)) if c]
        look=[('OBND',S('<6h',*[int(math.floor(v)) for v in a],*[int(math.ceil(v)) for v in b])),('PTRN',u32(view)),('MODL',z(p.get('model',NAME+'\\'+k+'.nif'))),('MODT',S('<5I',4,0,0,0,0)),worth(k,40. if 'seconds' in p else 4.)]
        if 'seconds' in p:          # something to ride
            at=lambda q:ME+RIDE+list(RIDES).index(q);sec=p['seconds'];props=[('Seconds',sec if isinstance(sec,list) else [sec]),('SeatCount',(p['seats'],)),*CROWD,('SayBusy',said('SayBusy')),('NoView',said('NoView')),('BoothMenu',said('BoothMenu')),('BoothForm',ME+HANDLES['hold_booth' if 'booth' in p else 'ride_booth']),('BoothAt',[float(v) for v in p.get('booth',BIGBOOTH)])]+([('CarMenu',said('CarMenu'))] if k=='ride_coaster_wheel' else [])+([('GuestY',-28.),('GuestPose',(2,))] if k=='ride_carousel' else [])+([('Section',at('ride_drop_mid')),('Head',at('ride_drop_top')),('DropNoTop',ME+SAY+[q[0] for q in SAYS].index('DropNoTop'))] if 'drop' in k else [])+([('Course',p['course']),('SeatNode',p['node']),('SeatAt',[float(v) for v in p['at']]),('Garland',ME+GARLAND)] if 'node' in p else [])
            if 'node' in p:R['ACTI'].append(rec('ACTI',ME+GARLAND,[('EDID',z('P1NRC_BigLights')),look[0],('MODL',z(NAME+'\\ride_big_lights.nif')),('MODT',S('<5I',4,0,0,0,0)),('PNAM',bytes(4)),('FNAM',bytes(2))],0x100))
            R['ACTI'].append(rec('ACTI',fid,[('EDID',z('P1NRC_'+k)),('VMAD',vmad('P1NRCRide',props+hear(**NOISE[k])+([('Falls',p['falls'])] if 'falls' in p else []))),*look[:2],('FULL',z(full)),*look[2:],('PNAM',bytes(4)),('ATTX',z('Ride')),('FNAM',bytes(2))],0x100))          # 0x100: keep the animation running
        else:R['STAT'].append(rec('STAT',fid,[('EDID',z('P1NRC_'+k)),*look,('FULL',z(full)),('DNAM',bytes.fromhex('0000b442000000000000803f0000803f'))]))
    elif k in MONOS:
        i=list(MONOS).index(k);full,_,steel,wood,gear,concrete=MONOS[k];p=info['monos'][k];fid,view,co=ME+MONO+i,ME+MONOVIEW+i,ME+MONOCO+i;a,b=np.array(p['lo'],float),np.array(p['hi'],float);tr=icon(a,b);cost=[(q,c) for q,c in((STEEL,steel),(WOOD,wood),(GEAR,gear),(CONCRETE,concrete)) if c]
        look=[('OBND',S('<6h',*[int(math.floor(v)) for v in a],*[int(math.ceil(v)) for v in b])),('PTRN',u32(view)),('MODL',z(NAME+'\\'+k+'.nif')),('MODT',S('<5I',4,0,0,0,0)),worth(k,20. if 'station' in k else 2.)]
        if k=='mono_station':
            kinds=p['kinds'];props=[('Rails',ME+MONOLIST),('Long',[float(v[0]) for v in kinds]),('Bend',[float(v[1]) for v in kinds]),('Rise',[float(v[2]) for v in kinds]),('CarForm',ME+MONOCAR),('CarrierForm',ME+SEATMARK),*CROWD]+[(q,said(q)) for q in('MonoBoth','MonoLeft','MonoRight','MonoAlone','MonoCalled','MonoHere','MonoPass','SayBusy','MonoView')]
            R['ACTI'].append(rec('ACTI',fid,[('EDID',z('P1NRC_'+k)),('VMAD',vmad('P1NRCMono',props+hear(Panel='panel',DoorOpen='door_open',DoorClose='door_close'))),*look[:2],('FULL',z(full)),*look[2:],('PNAM',bytes(4)),('ATTX',z('Use the panel')),('FNAM',bytes(2))]));c=info['monos']['mono_car']
            R['ACTI'].append(rec('ACTI',ME+MONOCAR,[('EDID',z('P1NRC_MonoCar')),('VMAD',vmad('P1NRCCart',hear(Roll='tram',Brake='arrive',Creak='creak_small')+[('Fast',260.),('HandleForm',ME+HANDLES['hold_car']),('Switches',ME+WIRELIST)])),('OBND',S('<6h',*[int(math.floor(v)) for v in c['lo']],*[int(math.ceil(v)) for v in c['hi']])),('MODL',z(NAME+'\\mono_car.nif')),('MODT',S('<5I',4,0,0,0,0)),('PNAM',bytes(4)),('FNAM',bytes(2))]))
        else:R['STAT'].append(rec('STAT',fid,[('EDID',z('P1NRC_'+k)),*look,('FULL',z(full)),('DNAM',bytes.fromhex('0000b442000000000000803f0000803f'))]))
    elif k in switches.KIND:
        i=list(switches.KIND).index(k);full,_,what,_=switches.KIND[k];p=info['wires'][k];fid,view,co=ME+WIRES+i,ME+WIREVIEW+i,ME+WIRECO+i;a,b=np.array(p['lo'],float),np.array(p['hi'],float);tr=icon(a,b);cost=[(STEEL,2),(0x1fa9c,1)]
        R['ACTI'].append(rec('ACTI',fid,[('EDID',z('P1NRC_'+k)),('VMAD',vmad('P1NRCStop',[('AskTime',said('AskStop')),*TIMED,('StationForm',ME+PIECE['station'])]) if what==3 else vmad('P1NRCSwitch',[('Kind',(what,))]+([('AskTime',said('AskSwitch')),*TIMED] if what==2 else []))),('OBND',S('<6h',*[int(math.floor(v)) for v in a],*[int(math.ceil(v)) for v in b])),('PTRN',u32(view)),('FULL',z(full)),('MODL',z(NAME+'\\'+k+'.nif')),('MODT',S('<5I',4,0,0,0,0)),
            *([('PRPS',S('<IfIf',0x33d,1.,0x337,1.)),('PNAM',bytes(4)),('ATTX',z('Set the time')),('FNAM',bytes(2))] if what==3 else [('KSIZ',u32(4)),('KWDA',S('<4I',0x54ba4,0x1690a4,0x3037e,0x1f6b0e)),('PRPS',S('<IfIfIf',0x32f,256.,0x354,1.,0x249e73,1.)),('NTRM',u32(0x1f6b0c)),('PNAM',bytes.fromhex('cc4c3300')),('FNAM',bytes(2))])]))          # wired, thrown and counted like the game's own switch box; the second value passes the current on to a conduit
    elif k[:4]=='post':
        i=int(k[4]);n=F.POST[i];fid,view,co=ME+POSTS+i,ME+VIEW+60+i,ME+RECIPE+60+i;box=(-28,-28,-int(n),28,28,0);name=f'Support {round(n/70)} m';cost=[(STEEL,3*(i+1))];tr=icon(np.array(box[:3],float),np.array(box[3:],float))
        R['STAT'].append(rec('STAT',fid,[('EDID',z('P1NRC_'+k)),('OBND',S('<6h',*box)),('PTRN',u32(view)),('MODL',z(NAME+'\\'+k+'.nif')),('MODT',S('<5I',4,0,0,0,0)),('PRPS',S('<IfIf',0x33d,1.,0x337,3.)),('FULL',z(name)),('DNAM',bytes.fromhex('0000b442000000000000803f0000803f'))]))
    else:
        i=list(F.B).index(k);d=info['sets'][k];fid,view,co=ME+SETS+i,ME+SETVIEW+i,ME+SETCO+i;a,b=np.array(d['lo']),np.array(d['hi']);tr=icon(a,b);q=[(ORDER.index(n),x,y,h,45.*o) for n,(x,y,h,o) in d['rails']]+[(-1-n,x,y,h,0.) for n,x,y,h in d['posts']]+[(-4,336.,256.,-256.,90.)]+[(-5,x,y,-26.,0.) for x in(102.,314.) for y in(10.,502.)]+[(-5,x,y,-26.,0.) for x in(102.,314.) for y in(10.,502.)]
        props=[('Rails',ME+RAILS),('StationForm',ME+PIECE['station']),('WorkshopItem',0x54ba6)]+[('Post'+c,ME+POSTS+j) for j,c in enumerate('ABC')]+[('Steps',ME+HALL+list(STAND).index('stairs_u')),('Leg',ME+HALL+list(STAND).index('platform_post_256'))]+[('K',[int(v[0]) for v in q])]+[(c,[float(v[j+1])+(BASE if c=='Z' else 0) for v in q]) for j,c in enumerate('XYZH')]
        R['ACTI'].append(rec('ACTI',fid,[('EDID',z('P1NRC_Set_'+k)),('VMAD',vmad('P1NRCPrefab',props)),('OBND',S('<6h',*[int(math.floor(v)) for v in a],*[int(math.ceil(v)) for v in b])),('PTRN',u32(view)),('FULL',z(F.B[k][0])),('MODL',z(NAME+'\\set_'+k+'.nif')),('MODT',S('<5I',4,0,0,0,0)),('PNAM',bytes(4)),('FNAM',bytes(2))]))
        cost=[(STEEL,min(400,4*len(d['rails']))),(GEAR,min(40,2*sum(n[0][:4]=='lift' for n in d['rails'])))]
    R['TRNS'].append(rec('TRNS',view,[('EDID',z('P1NRC_View_'+k)),('DATA',tr)]))
    R['COBJ'].append(rec('COBJ',co,[('EDID',z('co_P1NRC_'+k)),('YNAM',u32(0x2b014)),('ZNAM',u32(0x2b015)),('FVPA',b''.join(S('<II',*c) for c in cheap(cost))),('DESC',b'\0'),('CNAM',u32(fid)),('BNAM',u32(0x5a0c8)),('FNAM',u32(ME+MENUROOT+g+1)),('INTV',S('<HH',1,rank+1))]))
def carrier():
    """The game's vertibird body with every face hidden and its engine effects cut: the passenger seats live in this model."""
    A=BA2(V.DATA/'Fallout4 - Meshes.ba2');n=nif.Nif(A.get(next(q for q in A.names if q.lower()=='meshes\\actors\\vertibird\\characterassets\\vertbird.nif')))
    for i,(t,b) in enumerate(zip(n.types,n.b)):
        if t.endswith('TriShape'):q=12+4*struct.unpack_from('<I',b,4)[0];n.b[i]=b[:q]+u32(struct.unpack_from('<I',b,q)[0]|1)+b[q+4:]
    b=n.b[0];k=struct.unpack_from('<I',b,4)[0];keep=[e for e in struct.unpack_from(f'<{k}i',b,8) if n.types[e]!='BSBehaviorGraphExtraData'];n.b[0]=b[:4]+S(f'<I{len(keep)}i',len(keep),*keep)+b[8+4*k:];return n.write()
def seat():
    """The vertibird's skeleton with the gunner's place turned from the side door to the front, and moved so that the eyes sit in the skeleton's
    origin: then the carrier's own nose-up and nose-down turns the view on the spot."""
    A=BA2(V.DATA/'Fallout4 - Meshes.ba2');n=nif.Nif(A.get(next(q for q in A.names if q.lower()=='meshes\\actors\\vertibird\\characterassets\\skeleton.nif')))
    i=n.types.index('BSConnectPoint::Parents');b=n.b[i];k=b.index(b'p-AttachGunner')+len(b'p-AttachGunner');n.b[i]=b[:k]+S('<8f',1.,0,0,0,*SEAT,1.)+b[k+32:];return n.write()
def race():
    """The vertibird race on that skeleton."""
    sys.path.insert(0,str(WORK/'american-roads/src/tools'));import esm
    b=next(b for s,f,fl,v,b in esm.recs(V.DATA/'Fallout4.esm',{'RACE'}) if f==0xd77e3);out=[]
    for k,d in esm.subs(b):
        if k=='EDID':d=z('P1NRC_CarrierRace')
        if k=='ANAM' and b'skeleton' in d.lower():d=z(NAME+'\\seat.nif')
        assert len(d)<65536;out.append((k,d))
    return rec('RACE',ME+RACE,out)
def plugin(info):
    R={k:[] for k in 'KYWD RACE TRNS ACTI STAT FURN FLST MESG COBJ NPC_ ARMA ARMO QUST'.split()};path=lambda k:NAME+'\\'+k+'.nif'
    kw=lambda i,title:rec('KYWD',ME+MENUROOT+i,[('EDID',z(f'WorkshopRecipeFilterP1NRC{i:02d}')),('CNAM',u32(0xffffff)),('TNAM',u32(9)),('FULL',z(title))])
    R['KYWD']=[kw(0,TITLE)]+[kw(i+1,g[0]) for i,g in enumerate(GROUPS)]
    R['FLST']=[rec('FLST',ME+MENULIST,[('EDID',z('P1NRC_Menu')),('FULL',z(TITLE))]+[('LNAM',u32(ME+MENUROOT+i)) for i in range(len(GROUPS)+1)]),
               rec('FLST',ME+MONOLIST,[('EDID',z('P1NRC_MonoRails'))]+[('LNAM',u32(ME+MONO+i)) for i in range(8)]),
               rec('FLST',ME+WIRELIST,[('EDID',z('P1NRC_Switches'))]+[('LNAM',u32(ME+WIRES+i)) for i in range(3)]),
               rec('FLST',ME+RAILS,[('EDID',z('P1NRC_Rails'))]+[('LNAM',u32(ME+PIECE[k])) for k in ORDER])]
    for g,(en,ko,items) in enumerate(GROUPS):
        for rank,k in enumerate(items):
            if k not in K.P:extra(R,g,rank,k,info);continue
            i=ORDER.index(k);a,b=np.array(info[k]['lo']),np.array(info[k]['hi']);n=K.P[k][2]/K.L
            R['TRNS'].append(rec('TRNS',ME+VIEW+i,[('EDID',z('P1NRC_View_'+k)),('DATA',icon(a,b))]))
            hut=k=='station';hold=[('AskTime',said('AskHold')),*TIMED] if k=='hold' else [];say=lambda *w:[(q[0],ME+SAY+j) for j,q in enumerate(SAYS) if q[0] in COASTER and (q[0]=='SayLoose')==bool(w)]
            props=[('Rails',ME+RAILS),('CartForm',ME+CART),('MineForm',ME+MINE),('CarrierForm',ME+SEATMARK),('WorkshopItem',0x54ba6),('StationIndex',(ORDER.index('station'),)),('StopForm',ME+WIRES+3)]+hear(Power='power')+say() if hut else [('StationForm',ME+PIECE['station']),('Shape',(i,))]+say(1)+hold
            R['ACTI'].append(rec('ACTI',ME+PIECE[k],[('EDID',z('P1NRC_'+k)),('VMAD',vmad('P1NRCStation' if hut else 'P1NRCRail',props)),('OBND',S('<6h',*[int(math.floor(v)) for v in a],*[int(math.ceil(v)) for v in b])),('PTRN',u32(ME+VIEW+i)),('FULL',z(K.P[k][0])),('MODL',z(path(k))),('MODT',S('<5I',4,0,0,0,0)),
                worth(k,8.),('PNAM',bytes(4))]+([] if hut else [('ATTX',z('Set the time' if k=='hold' else PROMPT[0]))])+[('FNAM',bytes(2))]))
            cost=[(STEEL,max(1,round(6*n)))]+([(GEAR,{'lift':2,'boost':6}[K.P[k][7]])] if K.P[k][7] in('lift','boost') else [])
            R['COBJ'].append(rec('COBJ',ME+RECIPE+i,[('EDID',z('co_P1NRC_'+k)),('YNAM',u32(0x2b014)),('ZNAM',u32(0x2b015)),('FVPA',b''.join(S('<II',*c) for c in cheap(cost))),('DESC',b'\0'),('CNAM',u32(ME+PIECE[k])),('BNAM',u32(0x5a0c8)),('FNAM',u32(ME+MENUROOT+g+1)),('INTV',S('<HH',1,rank+1))]))
    R['RACE'].append(race())
    for k,(name,verb) in HANDLENAME.items():
        p=json.loads((RIDEOUT/(k+'.json')).read_text('utf8'));R['ACTI'].append(rec('ACTI',ME+HANDLES[k],[('EDID',z('P1NRC_'+k)),('VMAD',vmad('P1NRCHandle',[])),('OBND',S('<6h',*[int(math.floor(v)) for v in p['lo']],*[int(math.ceil(v)) for v in p['hi']])),('FULL',z(name)),('MODL',z(NAME+'\\'+k+'.nif')),('MODT',S('<5I',4,0,0,0,0)),('PNAM',bytes(4)),('ATTX',z(verb)),('FNAM',bytes(2))]))
    for fid,edid,hold,model,box in((CART,'P1NRC_Cart','hold_cart','cart',(-60,-150,-5,60,145,122)),(MINE,'P1NRC_MineCart','hold_mine','cart_mine',(-52,-54,-5,52,94,102))):R['ACTI'].append(rec('ACTI',ME+fid,[('EDID',z(edid)),('VMAD',vmad('P1NRCCart',hear(Roll='roll',Roar='roar',Chain='chain',Motor='motor',Boost='boost',Brake='brake',Creak='creak')+[('HandleForm',ME+HANDLES[hold]),('Switches',ME+WIRELIST)])),('OBND',S('<6h',*box)),('MODL',z(path(model))),('MODT',S('<5I',4,0,0,0,0)),('PNAM',bytes(4)),('FNAM',bytes(2))]))
    # The unseen carrier: a vertibird actor without a body.  Its gunner's seat is the only place where the game turns the player's view along.
    R['ARMO'].append(rec('ARMO',ME+SKIN,[('EDID',z('P1NRC_NoBody')),('OBND',bytes(12)),('BOD2',u32(8)),('RNAM',u32(ME+RACE)),('DESC',b'\0'),('INDX',bytes(2)),('MODL',u32(ME+SKIN+4)),('DATA',bytes(12)),('FNAM',bytes(8))],4))
    R['ARMA'].append(rec('ARMA',ME+SKIN+4,[('EDID',z('P1NRC_NoBodyModel')),('BOD2',u32(8)),('RNAM',u32(ME+RACE)),('DNAM',bytes(12))]+[v for m in('2','3') for v in(('MOD'+m,z(path('carrier'))),('MO'+m+'T',S('<5I',4,0,0,0,0)))]))
    R['NPC_'].append(rec('NPC_',ME+SEATMARK,[('EDID',z('P1NRC_Carrier')),('OBND',S('<6h',-8,-8,-8,8,8,8)),('ACBS',bytes.fromhex('0a0000800100000000000000230000000000810e')),('RNAM',u32(ME+RACE)),('WNAM',u32(ME+SKIN)),('ATKR',u32(ME+RACE)),
        ('PRPS',bytes.fromhex('da0200000000c842d402000000006144')),('AIDT',bytes.fromhex('000032030001000000000000000000000000000000000000')),('KSIZ',u32(9)),('KWDA',bytes.fromhex('c2ec0e006bc00900d7560a00da021a00ab432200aa432200e54920008fdb220075cd2300')),('APPR',bytes.fromhex('9b9a12009d9a120096ce0d0097ce0d0092ce0d0093ce0d00969a1200979a120095ce0d00989a12009e9a1200')),('CNAM',u32(0xca9d3)),('FULL',z('Cart')),('DATA',b''),('DNAM',bytes.fromhex('c201320000000120')),('ZNAM',u32(0xf2590)),('NAM5',bytes.fromhex('ff00')),('NAM6',S('<f',1.)),('NAM4',S('<f',1.)),('MWGT',bytes.fromhex('0000003f0000003f00000000')),('NAM8',u32(1)),('QNAM',bytes.fromhex('8180003f8180003f8180003f0000803f'))]))
    for j,(k,full,desc,buttons) in enumerate(SAYS):
        R['MESG'].append(rec('MESG',ME+SAY+j,[('EDID',z('P1NRC_'+k)),('DESC',z(desc))]+([('FULL',z(full))] if full else [])+[('INAM',bytes(4)),('DNAM',u32(1 if buttons else 0))]+([] if buttons else [('TNAM',u32(6))])+[('ITXT',z(b)) for b in buttons]))
    R['QUST']=[rec('QUST',ME+QUEST,[('EDID',z('P1NRC_MenuInstaller')),('VMAD',vmad('P1NRCWorkshopKit',[('ModMenu',ME+MENULIST),('TargetMenu',0x106da3),('Author','Party1Noodle'),('ModName',TITLE),('PluginName',NAME+'.esp')])),('DNAM',bytes.fromhex('110100000000000000000000')),('NEXT',b''),('ANAM',u32(0))])]
    R['SNDR']=sounds.records(rec,ME,V.DATA)
    groups=[(k,v) for k,v in R.items() if v];ids=[struct.unpack_from('<I',r,12)[0]-ME for _,v in groups for r in v];assert len(set(ids))==len(ids) and 0x800<=min(ids) and max(ids)<=0xfff
    head=[('HEDR',S('<fII',1.,len(ids)+len(groups),0xfff)),('CNAM',z('Party1Noodle'))]
    for m in('Fallout4.esm','DLCNukaWorld.esm'):head+=[('MAST',z(m)),('DATA',bytes(8))]
    return rec('TES4',0,head,0x200)+b''.join(grup(*g) for g in groups)
HEAD=119.      # eye above the rail
def tables():
    """Points and axes along every piece, for the station script. Pieces with the same course share one stretch."""
    keys='tx ty tz ux uy uz fx fy rx ry'.split();T={k:[] for k in keys};per=dict(midx=[],midy=[],midz=[],half=[],span=[],ex=[],ey=[],ez=[],eh=[],pa=[],pb=[],way=[],sfirst=[],slast=[]);seen={}
    for k in ORDER:
        _,_,n,turn,a,b,lean,kind=K.P[k];key=(n,turn,a,b,lean,kind if kind in('station','loop') else '');e,h=K.end(k);sg=lambda q:((q>0)-(q<0))*(3 if abs(q)>95 else 2 if abs(q)>40 else 1)
        if key not in seen:
            m=max(1,round(n/171)) if (turn or a!=b or lean or kind=='loop') else max(1,round(n/256));seen[key]=len(T['tx'])
            for i in range(m+1):
                p,A=K.frame(k,i/m)
                for q,v in zip(keys,(*p,*A[:,2],A[0,1],A[1,1],A[0,0],A[1,0])):T[q].append(v)
            seen[key]=(seen[key],len(T['tx'])-1)
        i,j=seen[key];Q=np.array([[T[c][t] for c in('tx','ty','tz')] for t in range(i,j+1)]);mid=(Q.min(0)+Q.max(0))/2
        for q,v in zip('midx midy midz half span'.split(),(*map(float,mid),float(np.linalg.norm(Q-mid,axis=1).max()),float(n))):per[q].append(v)
        for q,v in zip('ex ey ez eh pa pb way sfirst slast'.split(),(*e,float(h),sg(a),sg(b),F.WAY.get(kind,0),*seen[key])):per[q].append(v)
    assert len(T['tx'])<=128,len(T['tx'])
    decl=[];load=['Function Tables()']
    for q,v in {**T,**per}.items():
        whole=isinstance(v[0],int);typ='int' if whole else 'float';decl.append(f'{typ}[] {q}');load.append(f'    {q} = new {typ}[{len(v)}]');load+=[f'    {q}[{i}] = {x if whole else format(float(x),".5f")}' for i,x in enumerate(v) if abs(x)>1e-7]
    return '\n'.join(decl),'\n'.join(load+['EndFunction'])
def station_source():
    import re
    decl,load=tables();s=(HERE/'P1NRCStation.psc.in').read_text('utf8').replace('@CLOSE@',(HERE/'P1NRCClose.inc').read_text('utf8')).replace('@DECL@',decl)+'\n'+load+'\n'
    e=K.end('climbstart')[0];s=re.sub('@I:(\\w+)@',lambda m:str(ORDER.index(m[1])),s)
    for k,v in dict(HEAD=HEAD,PACE=F.PACE,RISE1=round(e[2],4),RUN1=round(e[1],4)).items():s=s.replace('@'+k+'@',str(v))
    assert '@' not in s,s[s.index('@')-60:][:120];return s
API={'Math':'sin cos asin acos atan sqrt abs Floor','FormList':'Find GetAt GetSize','Message':'Show','Keyword':'','Idle':'','Topic':'','ActorBase':'GetSex','Utility':'Wait RandomInt RandomFloat GetCurrentRealTime','Sound':'Play StopInstance SetInstanceVolume','ScriptObject':'GotoState GetState CallFunctionNoWait RegisterForRemoteEvent UnregisterForRemoteEvent StartTimer CancelTimer OnTimer RegisterForMenuOpenCloseEvent OnMenuOpenCloseEvent RegisterForDistanceGreaterThanEvent UnregisterForDistanceEvents OnDistanceGreaterThan',
 'ObjectReference':'FindAllReferencesOfType IsDisabled IsDeleted GetBaseObject GetPositionX GetPositionY GetPositionZ GetAngleZ PlaceAtMe BlockActivation OnLoad OnWorkshopObjectMoved SetPosition SetAngle Disable Enable Delete MoveTo TranslateTo StopTranslation SetLinkedRef GetLinkedRef Activate OnWorkshopObjectPlaced OnActivate OnWorkshopObjectDestroyed PlayGamebryoAnimation OnTranslationAlmostComplete OnTranslationComplete OnTranslationFailed FindAllReferencesWithKeyword GetDistance PlayAnimation GetOpenState HasSharedPowerGrid Is3DLoaded OnUnload GetAngleX GetAngleY Say RecalculateResources',
 'Actor':'OnPlayerLoadGame PlayIdle SnapIntoInteraction GetSitState EnableAI SetRestrained IsDead IsInCombat IsPlayerTeammate EvaluatePackage SetLookAt ClearLookAt GetLeveledActorBase','Game':'ForceFirstPerson GetPlayer FadeOutGame','InputEnableLayer':'Create EnableMovement EnableFighting EnableCamSwitch EnableActivate EnableSneaking EnableVATS EnableFavorites EnableFastTravel Delete'}
def scripts():
    import types
    src=(WORK/'p1n-workshop/src/compiler.py').read_text('utf8');a='("Game", "Debug")';assert src.count(a)==1
    b='suffix = " Global"';assert src.count(b)==1;src=src.replace('if name in ("Game", "Debug")','if f in ("Create", "StopInstance", "SetInstanceVolume") or name in ("Game", "Debug")');c=types.ModuleType('kitcompiler');c.__file__=str(WORK/'p1n-workshop/src/compiler.py');exec(compile(src.replace(a,'("Game", "Debug", "Math", "Utility")'),'kitcompiler','exec'),c.__dict__)      # the shared file stays as it is
    c.WORK=OUT/'papyrus';c.WORK.mkdir(parents=True,exist_ok=True)
    def header(blob,name):
        p=Pex(blob);off=16+sum(2+len(s.encode()) for s in p.header);return blob[:8]+S('<Q',1798588800)+b''.join(text(s) for s in(name+'.psc','Party1Noodle',NAME))+blob[off:]
    c.replace_header=header;misc=BA2(V.DATA/'Fallout4 - Misc.ba2')
    for k,v in API.items():
        known={n.lower():n for n in Pex(misc.get('Scripts\\'+k+'.pex')).functions};c.API[k]=' '.join(dict.fromkeys(known[n.lower()] for n in (c.API.get(k,'')+' '+v).split()))
    plain=c.declarations;given=('Input','Scriptname Input Native Hidden\nint Function GetMappedKey(string control, int deviceType = 0xFF) Global Native\n')
    c.declarations=lambda *q:(d for p in((given,),((n,s+('Function RegisterForKey(int key) Native\nFunction UnregisterForKey(int key) Native\nEvent OnKeyDown(int keyCode) Native\n' if n=='ScriptObject' else '')) for n,s in plain(*q))) for d in p)      # what the script extender adds
    src={'P1NRCTimed':(HERE/'P1NRCTimed.psc').read_text('utf8'),'P1NRCView':(HERE/'P1NRCView.psc').read_text('utf8'),'P1NRCWorkshopKit':c.generated('P1NRCWorkshopKit'),'P1NRCStation':station_source(),'P1NRCCart':(HERE/'P1NRCCart.psc').read_text('utf8'),**{q:(HERE/(q+'.psc')).read_text('utf8') for q in('P1NRCHandle','P1NRCStop','P1NRCSwitch','P1NRCCrowd','P1NRCRide','P1NRCMono')},'P1NRCRail':(HERE/'P1NRCRail.psc').read_text('utf8'),'P1NRCPrefab':(HERE/'P1NRCPrefab.psc').read_text('utf8')}
    (OUT/'P1NRCStation.psc').write_text(src['P1NRCStation'],'utf8');c.compile_sources(src,OUT/'Scripts');return list(src)
if __name__=='__main__':
    info=models();e=plugin(info);(OUT/(NAME+'.esp')).write_bytes(e);sc=scripts();(OUT/'pieces.json').write_text(json.dumps(info,indent=1),'utf8')
    with zipfile.ZipFile(OUT/(NAME+'.zip'),'w',zipfile.ZIP_DEFLATED) as q:
        q.write(OUT/(NAME+'.esp'),NAME+'.esp')
        for s in sc:q.write(OUT/'Scripts'/(s+'.pex'),f'Scripts/{s}.pex')
        for k in ORDER+['cart','cart_mine','carrier','seat','post0','post1','post2']+list(STAND)+[k for k in switches.KIND if k!='rail_stop']+['set_'+k for k in info['sets']]:q.write(OUT/'Meshes'/NAME/(k+'.nif'),f'Meshes/{NAME}/{k}.nif')
        for f in sounds.write():q.write(f,f'Sound/FX/{NAME}/{f.name}')
        for f in sorted(RIDEOUT.rglob('*')):
            if f.suffix in('.nif','.bgsm','.dds'):q.write(f,f.relative_to(RIDEOUT).as_posix())
    print('pieces',len(ORDER),'triangles',min(info[k]['tri'] for k in ORDER),'-',max(info[k]['tri'] for k in ORDER),'esp',len(e))
