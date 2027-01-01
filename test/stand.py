"""Builds an elevated station through the real workshop menu, window hidden: legs, platforms, stairs and supports.
python test/stand.py <host> <host port> <piece> <piece port> [...]   Every group of four is one joint; a pass means the held piece jumps to the exact joint and stays once built."""
import sys,json,math,time,struct
sys.dont_write_bytecode=True
from pathlib import Path
import workshop as W
import numpy as np
B,K,L,C=W.B,W.K,W.L,W.C
KIT=B.OUT/'Meshes'/B.NAME
def dlc(k,L={}):
    if not L:
        from ba2 import BA2;A=BA2(str(B.V.DATA/'DLCworkshop02 - Main.ba2'));L['a']=A;L['n']={n.split('\\')[-1].lower()[:-4]:n for n in A.names if 'scaff' in n.lower()}
    return L['a'].get(L['n'][k])
SCAFF=dict(dlc05scaffplatform1x1a=0x8d8,dlc05scaffplatform2x2a=0x8ec,dlc05scaffstaira=0x8df,dlc05scaffstairhalfa=0x8f1,dlc05scaffframe2x1x1a=0x8dc,dlc05scaffframe1x1x1a=0x8dd,dlc05scaffrailx1a=0x8e9,dlc05scaffframe2x2x2a=0x8e3)
def snaps(k):
    """The snap points as they are in the finished model: name, place, direction."""
    n=B.nif.Nif(dlc(k) if k[:5]=='dlc05' else ((B.RIDEOUT/'Meshes'/B.NAME if k in B.RIDES or k in B.MONOS else KIT)/(k+'.nif')).read_bytes());b=n.b[n.types.index('BSConnectPoint::Parents')];q=8;out=[]
    for _ in range(struct.unpack_from('<I',b,4)[0]):
        t=[]
        for _ in(0,1):m=struct.unpack_from('<I',b,q)[0];t.append(b[q+4:q+4+m].decode());q+=4+m
        w,x,y,z,*p,_=struct.unpack_from('<8f',b,q);q+=32;out.append((t[1],np.array(p),np.array([1-2*(y*y+z*z),2*(x*y+w*z),2*(x*z-w*y)])))
    return out[1:]
def turn(p,h):h=math.radians(h);c,s=math.cos(h),math.sin(h);return np.array([p[0]*c+p[1]*s,-p[0]*s+p[1]*c,p[2]])
def places(host,at,yaw,i,want):
    """Every resting place of the wanted piece at one point of the host: (place, heading or None when any heading fits)."""
    n,p,d=snaps(host)[i];p=at+turn(p,yaw);d=turn(d,yaw);out=[]
    for m,q,e in snaps(want):      # noqa
        if not(m==n and '-Dif' not in n or m==n+'-Dif' or n==m+'-Dif'):continue
        if abs(d[2])>.9:
            if d[2]*e[2]<-.9:out.append((p,q,None))
        else:
            h=(math.degrees(math.atan2(e[1],e[0]))-math.degrees(math.atan2(-d[1],-d[0])))%360;out.append((p-turn(q,h),q,h))
    return out
def form(k):
    if k in B.RIDES:return B.RIDE+list(B.RIDES).index(k)
    if k in B.PIECE:return B.PIECE[k]
    if k in B.MONOS:return B.MONO+list(B.MONOS).index(k)
    if k in B.switches.KIND:return B.WIRES+list(B.switches.KIND).index(k)
    return B.POSTS+int(k[4]) if k[:5] in('post0','post1','post2') else B.HALL+list(B.STAND).index(k)
class Shop(W.Shop):
    def put(s,k,p,yaw=0):
        base=int(s.call('world.find',spec=f'DLCworkshop02.esm|{SCAFF[k]:#x}')['formId'],16) if k in SCAFF else s.base+form(k)
        r=s.call('world.place',form=hex(base))['formId'][2:];s.c(r+'.disable');s.move(r,p,yaw);s.c(r+'.enable');return r
def one(s,first,host,at,yaw,i,want,eye,look):
    """Stand at eye, hold the piece, aim around the joint."""
    s.put(host,at,yaw);s.move('player',eye);s.c('player.setangle x 0');s.wait(60);s.open();low=s.mark();s.seen=[r[0] for r in s.ours(low,low)];r=s.pick(want,first)
    goal=places(host,np.array(at,float),yaw,i,want);s.note('==',want,'on',host,'point',i,'held',r)
    if not r or not goal:s.shut();return 0
    aim=lambda e,to:(math.degrees(math.atan2(to[0]-e[0],to[1]-e[1])),-math.degrees(math.atan2(to[2]-e[2]-110,math.hypot(to[0]-e[0],to[1]-e[1]))))
    def at_():q=s.pos(r[0]);return np.array([u-v for u,v in zip(q['position'],C)]),math.degrees(q['angle'][2])%360
    gap=lambda p,w:min((g[0]+turn(g[1],g[2])-p-turn(g[1],w) for g in goal),key=np.linalg.norm)      # from the held piece's joint to the one it belongs to
    # a held piece floats a fixed way ahead: walk to and fro until its joint is level with the other one, as a player does
    e=np.array(eye,float);good=0;first=None;near=[];spots=[];to=np.array(look,float)
    for _ in range(7):
        Y,X=aim(e,to);s.move('player',e.tolist());s.wait(25);s.c(f'player.setangle z {Y}');s.c(f'player.setangle x {X}');time.sleep(.6);p,w=at_();d=gap(p,w)
        if np.linalg.norm(d)<1:break
        if want[:9]=='ride_drop' and math.hypot(e[0]+d[0]-at[0],e[1]+d[1]-at[1])<105:break      # nobody can stand inside the tower
        e[:2]+=d[:2];to[2]+=d[2]
    s.note('   stands at',[round(float(v)) for v in e],'off by',[round(float(v)) for v in d]);Y,X=aim(e,to)
    for y in(-4,-2,0,2,4):
        for x in((-8,-4,0,4,8) if host=='ride_drop_base' else (-4,-2,0,2,4)):          # over the edge of the shaft, not into it
            s.c(f'player.setangle z {Y+y}');s.c(f'player.setangle x {X+x}');time.sleep(.45);p,w=at_();m=np.linalg.norm(gap(p,w));ok=any(np.linalg.norm(p-g[0])<1 and abs((w-g[2]+180)%360-180)<1 for g in goal);good+=ok;near.append('*' if ok else round(float(m)));spots.append([*[round(float(v),1) for v in p],round(w,1)])
            if ok and first is None:first=(y,x)
    s.note('   goal',[[round(float(v)) for v in g[0]]+[round(g[2])] for g in goal],'snapped in',good,'of 25 aims; joints apart',near)
    if good<25:s.note('   held at',spots)
    if first:
        s.c(f'player.setangle z {Y+first[0]}');s.c(f'player.setangle x {X+first[1]}');time.sleep(.6);s.key('Enter',d=1.3);s.shut();s.wait(60)
        b=[q for q in s.ours(low,s.mark()) if q[1]==want and any(np.linalg.norm(np.array(q[2])-g[0])<1 for g in goal)];s.note('   built',b);good=good if b else -good
    s.shut();return good
# host, its place, heading, point of the host (0 based, without the origin), wanted piece, where the player stands, where to look
def cases():
    P=lambda k,name,j=0:[i for i,v in enumerate(snaps(k)) if (name!='Drop' or v[0][-4:]=='-Dif') and v[0] in('P-P1NRC-'+name,'P-P1NRC-'+name+'-Dif')][j]
    R=lambda k,name,at:min((i for i,v in enumerate(snaps(k)) if v[0]==name),key=lambda i:0 if at is None else math.hypot(snaps(k)[i][1][0]-at[0],snaps(k)[i][1][1]-at[1]))
    return dict(
     steps=('station',(-336,300,110),0,P('station','Deck'),'deck_stairs',(330,556,0),(0,556,112)),
     wide=('station',(-336,300,110),0,P('station','Deck'),'platform',(330,556,0),(0,556,112)),
     mside=('mono_station',(-336,300,76),0,P('mono_station','Deck'),'deck_stairs',(330,556,0),(0,556,112)),
     mend=('mono_station',(-208,812,76),0,P('mono_station','Deck',2),'deck_stairs',(0,500,0),(0,812,112)),
     mlift=('mono_station',(-336,300,222),0,P('mono_station','Deck'),'stairs_u',(-230,556,262),(0,556,262)),
     mfloor=('mono_station',(-336,300,76),0,P('mono_station','Deck'),'platform',(330,556,0),(0,556,112)),
     mleg=('mono_station',(-336,300,206),0,P('mono_station','Leg',2),'platform_post_256',(230,240,0),(-22,310,200)),
     mpost=('mono_straight',(0,100,400),0,P('mono_straight','MonoPost'),'mono_post_256',(120,80,0),(0,228,375)),
     mshaft=('mono_post_256',(0,330,620),0,P('mono_post_256','MonoLeg'),'mono_shaft_512',(0,60,0),(0,330,364)),
     mrail=('mono_station',(0,300,60),0,P('mono_station','Mono',1),'mono_straight',(150,560,0),(0,812,70)),
     plat2=('platform',(0,300,110),0,P('platform','Deck',1),'platform',(0,200,0),(0,556,112)),
     steps2=('platform',(0,300,110),0,P('platform','Deck',1),'deck_stairs',(0,200,0),(0,556,112)),
     side=('platform',(-256,428,110),0,P('platform','Deck',3),'platform',(330,556,0),(0,556,112)),
     under=('station',(-336,300,240),0,P('station','Leg',2),'platform_post_256',(230,240,0),(-22,310,225)),
     lift=('station',(-336,300,256),0,P('station','Deck'),'stairs_u',(-230,556,262),(0,556,262)),
     leg=('platform',(0,250,230),0,P('platform','Leg'),'platform_post_256',(260,40,0),(240,272,215)),
     legs=('platform_post_256',(0,330,512),0,1,'platform_post_256',(0,60,0),(0,330,250)),
     legsx=('platform_post_256',(0,330,512),0,1,'platform_post_128',(0,60,0),(0,330,250)),
     legsy=('platform_post_128',(0,330,384),0,1,'platform_post_256',(0,60,0),(0,330,250)),
     tower=('stairs_ground',(0,560,110),0,P('stairs_ground','Stair2'),'stairs_u',(0,230,0),(0,560,112)),
     tower2=('stairs_u',(0,500,0),0,P('stairs_u','Stair2',1),'stairs_u',(0,200,0),(0,500,258)),
     landing=('stairs_u',(0,500,0),0,P('stairs_u','Step'),'stair_landing',(0,200,0),(0,500,258)),
     floor=('stairs_u',(0,500,0),0,P('stairs_u','Deck'),'platform',(0,200,0),(0,500,258)),
     rail=('stair_landing',(0,420,60),180,P('stair_landing','Deck'),'deck_rail',(0,0,0),(0,292,62)),
     sfloor=('dlc05scaffplatform2x2a',(0,300,114),0,R('dlc05scaffplatform2x2a','P-SFloor01',(0,128)),'platform',(0,180,0),(0,428,112)),
     sstair=('dlc05scaffstaira',(0,300,60),90,R('dlc05scaffstaira','P-SStairs01',(-128,0)),'platform',(330,428,0),(0,428,66)),
     stower=('dlc05scaffplatform2x2a',(0,300,264),0,R('dlc05scaffplatform2x2a','P-SFloor01',(0,128)),'stairs_u',(0,200,270),(0,428,262)),
     sland=('dlc05scaffplatform2x2a',(0,300,114),0,R('dlc05scaffplatform2x2a','P-SFloor01',(0,128)),'stair_landing',(0,180,0),(0,428,112)),
     sframe=('dlc05scaffframe2x1x1a',(0,330,20),0,R('dlc05scaffframe2x1x1a','P-SFrameStack01-Dif',None),'platform',(0,100,0),(0,330,290)),
     wire=('straight',(0,100,190),0,P('straight','Wire',1),'switch_on',(220,120,0),(17,228,144)),
     wireoff=('straight',(0,100,190),0,P('straight','Wire',3),'switch_off',(220,360,0),(17,484,144)),
     mwire=('mono_straight',(0,100,190),0,P('mono_straight','Wire',1),'switch_on',(280,120,0),(59,228,156)),
     post=('straight',(0,100,400),0,P('straight','Post'),'post0',(120,80,0),(0,356,371)),
     pole=('post0',(0,330,560),0,P('post0','Pole'),'post_ext_256',(0,60,0),(0,330,162)),
     drop1=('ride_drop_base',(0,420,0),0,P('ride_drop_base','Drop'),'ride_drop_mid',(150,420,66),(0,420,320)),
     drop2=('ride_drop_mid',(0,360,0),0,P('ride_drop_mid','Drop'),'ride_drop_mid',(0,20,0),(0,360,258)),
     drop3=('ride_drop_mid',(0,360,0),0,P('ride_drop_mid','Drop'),'ride_drop_top',(0,20,0),(0,360,258)))
def run(x):
    q=cases();keys=[k for k in sys.argv[1:] if k in q] or list(q);s=Shop(x,'stand-'+keys[0]);s.boot();done={}
    for t in('131abe','131b14','131b01','131b12','131b13','131ace','131acc'):s.c(t+'.disable')      # dead trees and shrubs stand where the decks go (test/site.py)
    for i,k in enumerate(keys):
        host,at,yaw,p,want,eye,look=q[k];shift=np.array([0,0,0]);done[k]=one(s,i==0,host,at,yaw,p,want,eye,look)
        s.c('player.moveto player')
        for r in s.ours(0x1000000 if s.top<0 else s.top-90,s.mark()):s.c(f'{r[0]:x}.setpos z -9000');s.c(f'{r[0]:x}.disable');s.c(f'{r[0]:x}.markfordelete')
        s.wait(20);s.note(k,done[k])
    s.note('RESULT',done)
if __name__=='__main__':L.run(run,size=(1280,720))
